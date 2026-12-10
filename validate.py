#!/usr/bin/env python3
"""校验本地规范、sRGB 组合与分发资产。"""
import argparse
import ipaddress
import json
import os
import re
import sys
import tempfile
from bisect import bisect_right
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlsplit


REFERENCE_FILES = (
    'references/ai-ux.md', 'references/code-audit.md', 'references/motion-and-typography.md',
    'references/review-guide.md', 'references/writing-and-craft.md',
)
DISTRIBUTION_FILES = (
    'AGENTS.md', 'AI-INSTRUCTIONS.md', 'CHANGELOG.md', 'CHECKLIST.md', 'FRONTEND-SPEC.md',
    'LICENSE', 'README.md', 'SKILL.md', 'VALIDATION.md', 'project-brand.json', *REFERENCE_FILES,
    'tokens.css', 'tokens.json', 'validate.py', 'validation-results.json',
)


def distribution_manifest(root, update):
    root = root.resolve()
    lines = []
    for name in sorted(DISTRIBUTION_FILES):
        path = root / name
        if not path.is_file() or path.resolve() != path:
            raise ValueError(f'分发文件缺失或不是独立常规文件：{name}')
        digest = sha256(path.read_bytes()).hexdigest()
        lines.append(f'{digest}  {name}\n')
    expected = ''.join(lines).encode('utf-8')
    manifest = root / 'MANIFEST.sha256'
    if manifest.is_symlink():
        raise ValueError('MANIFEST.sha256 不能是符号链接')
    if update:
        with tempfile.TemporaryDirectory(dir=root) as stage:
            new = Path(stage) / manifest.name
            new.write_bytes(expected)
            new.replace(manifest)
    elif manifest.read_bytes() != expected:
        raise ValueError('MANIFEST.sha256 与分发文件不一致，请核对改动后运行 --update-manifest')
    print(f'MANIFEST.sha256 共 {len(lines)} 项，与分发文件一致。')
    return 0


def luminance(color):
    channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
              for x in channels]
    return sum(x * weight for x, weight in zip(linear, (.2126, .7152, .0722)))


def contrast(a, b):
    low, high = sorted((luminance(a), luminance(b)))
    return (high + .05) / (low + .05)


def css_blocks(css):
    """只取顶层规则，引号内的花括号不改变嵌套深度。"""
    tokens = r""""(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|[{};]"""
    depth = start = 0
    for match in re.finditer(tokens, css):
        token = match[0]
        if token == '{':
            if depth == 0:
                selector = css[start:match.start()]
                body_start = match.end()
            depth += 1
        elif token == '}':
            depth -= 1
            if depth == 0:
                yield [s.strip() for s in selector.split(',')], css[body_start:match.start()]
                start = match.end()
        elif token == ';' and depth == 0:
            start = match.end()


def base_values(blocks, theme=None):
    """计算 :root 与显式主题选择器下的变量。相同优先级取最后一条声明。"""
    values = {}
    priorities = {}
    theme_colors = set()
    theme_selectors = set()
    if theme:
        theme_selectors = {f':root[data-theme={value}]' for value in (theme, f'"{theme}"', f"'{theme}'")}
    statements = r'''(?:[^;"']|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')+'''
    for selectors, body in blocks:
        themed = not theme_selectors.isdisjoint(selectors)
        if not themed and ':root' not in selectors:
            continue
        for statement in re.findall(statements, body):
            name, colon, value = statement.strip().partition(':')
            name = name.rstrip()
            if not colon or not name.startswith('--'):
                continue
            important = re.search(r'!\s*important\s*$', value, re.I)
            priority = (bool(important), themed)
            if priority >= priorities.get(name, (False, False)):
                values[name] = (value[:important.start()] if important else value).strip()
                priorities[name] = priority
            if themed and name.startswith('--color-'):
                theme_colors.add(name)
    return values, theme_colors


def contrast_rows(theme, colors):
    rows = []

    def pair(fg, bg, minimum, purpose):
        ratio = contrast(colors[fg], colors[bg])
        rows.append({'theme': theme, 'foreground': fg, 'background': bg,
                     'fg': colors[fg], 'bg': colors[bg], 'ratio': round(ratio, 4),
                     'required': minimum, 'purpose': purpose, 'pass': ratio + 1e-10 >= minimum})

    statuses = ['success', 'warning', 'danger', 'info']
    for bg in ['bg', 'surface', 'surface-hover', 'surface-active']:
        for fg in ['text', 'text-muted', 'link', 'link-hover', 'link-active']:
            pair(fg, bg, 4.5, '正文/次要文字/链接')
        for status in statuses:
            pair(status + '-text', bg, 4.5, '状态说明/错误文字')
        for fg in ['control-border', 'control-border-hover', 'control-border-active', 'focus', 'danger-text']:
            pair(fg, bg, 3, '必要轮廓/焦点/错误轮廓')
    pair('selected-fg', 'selected-bg', 4.5, '当前项文字/图标')
    for bg in ['primary', 'primary-hover', 'primary-active']:
        pair('primary-fg', bg, 4.5, '主按钮标签')
    for bg in ['danger', 'danger-hover', 'danger-active']:
        pair('danger-fg', bg, 4.5, '危险按钮标签')
    for status in statuses:
        pair(status + '-fg', status, 4.5, '实心状态标签')
        pair(status + '-on-subtle', status + '-subtle', 4.5, '浅底状态标签')
    for i in range(1, 7):
        for bg in ['bg', 'surface']:
            pair(f'chart-{i}', bg, 3, '图表必要图形；不代表类别间对比')
    return rows


def check_tokens(data, css, spec, check):
    rows = []
    themes = data['themes']
    check('主题 token 键一一对应', set(themes['light']) == set(themes['dark']))
    css = re.sub(r'/\*[\s\S]*?\*/', '', css)
    blocks = list(css_blocks(css))
    root_values, _ = base_values(blocks)
    shared_scopes = [root_values]
    for theme, colors in themes.items():
        values, theme_colors = base_values(blocks, theme)
        shared_scopes.append(values)
        found = {name[len('--color-'):]: values[name] for name in theme_colors}
        check(f'{theme}: CSS 颜色与 JSON 完全一致', found == colors)
        for key, value in colors.items():
            check(f'{theme}.{key} 为 HEX/HEX8', re.fullmatch(r'#[0-9A-F]{6}(?:[0-9A-F]{2})?', value))
            if theme == 'light':
                check(f'{key} 主规范颜色表一致', f'| `{key}` | `{value}` | `{themes["dark"].get(key)}` |' in spec)
        rows.extend(contrast_rows(theme, colors))
    for key, value in data['shared'].items():
        check(f'共享 {key} CSS/JSON一致', all(scope.get('--' + key) == value for scope in shared_scopes))
        check(f'共享 {key} 文档/JSON一致', f'| `{key}` | `{value}` |' in spec)
    sizes = {'control-h': '36px', 'control-h-compact': '32px', 'control-h-touch': '44px',
             'table-row-h': '40px', 'radius-control': '8px', 'radius-card': '12px',
             'font-size-body': '14px', 'line-height-body': '22px', 'font-size-mobile': '16px'}
    for key, value in sizes.items():
        check(f'基线尺寸 {key}', data['shared'].get(key) == value)
    return rows


def read_text(root, name):
    return (root / name).read_text(encoding='utf-8')


def skill_metadata(skill):
    """解析入口使用的 YAML 子集：平面字符串映射、引号及缩进块标量。"""
    lines = skill.splitlines()
    if not lines or lines[0] != '---' or '---' not in lines[1:]:
        return {}
    header = lines[1:lines.index('---', 1)]
    fields = {}
    i = 0
    while i < len(header):
        line = header[i]
        i += 1
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        field = re.fullmatch(r'([A-Za-z][\w-]*): +(.+)', line)
        if not field or field[1] in fields:
            return {}
        key, value = field[1], field[2].strip()
        # 引号内的井号属于标量，只有标量外、空白后的井号才开始注释。
        scalar = re.fullmatch(r'''("(?:\\.|[^"\\])*"|'(?:''|[^'])*')(?:\s+#.*)?''', value)
        if scalar:
            value = scalar[1]
        elif not value.startswith(('"', "'")):
            value = re.split(r'\s+#', value, maxsplit=1)[0]
        if value in ('|', '>', '|-', '>-', '|+', '>+'):
            parts = []
            while i < len(header) and (not header[i].strip() or header[i].startswith(' ')):
                parts.append(header[i])
                i += 1
            parts = [part for part in parts if part.strip()]
            indent = len(parts[0]) - len(parts[0].lstrip(' ')) if parts else 0
            if any(not part.startswith(' ' * indent) for part in parts):
                return {}
            value = ' '.join(part.strip() for part in parts)
        elif value.startswith('"'):
            try:
                value = json.loads(value)
            except ValueError:
                return {}
        elif value.startswith("'"):
            if not re.fullmatch(r"'(?:[^']|'')*'", value):
                return {}
            value = value[1:-1].replace("''", "'")
        else:
            if (not value or value[0] in '!&*[]{}#,|>@`%"\'' or re.search(r':(?:\s|$)|^[?:-](?:\s|$)', value)
                    or value.lower() in ('null', '~', 'true', 'false') or re.fullmatch(r'[+-]?\d+(\.\d+)?', value)):
                return {}
        fields[key] = value.strip()
    return fields


def check_skill(root, check):
    path = root / 'SKILL.md'
    skill = read_text(root, 'SKILL.md') if path.is_file() else ''
    check('SKILL.md 存在', path.is_file())
    meta = skill_metadata(skill)
    check('SKILL.md YAML frontmatter 名称与描述', meta.get('name') == 'frontend-standard' and meta.get('description'))
    check('SKILL.md 总行数 ≤450', len(skill.splitlines()) <= 450)
    indexed = set(re.findall(r'\breferences/[\w./-]+\.md\b', skill))
    available = {p.relative_to(root).as_posix() for p in (root / 'references').rglob('*.md') if p.is_file()}
    check('SKILL.md 索引五份专项参考', indexed.issuperset(REFERENCE_FILES))
    for name in sorted(indexed | available):
        check(f'{name} 在 SKILL.md 中有索引', name in indexed)
        check(f'{name} 存在且非空', name in available and read_text(root, name).strip())


def check_plugins(root, check):
    def manifest(name):
        try:
            data = json.loads(read_text(root, name))
        except (OSError, ValueError):
            data = None
        check(f'{name} 为有效 JSON 对象', isinstance(data, dict))
        return data if isinstance(data, dict) else {}

    def required_strings(obj, keys):
        return all(isinstance(obj.get(k), str) and obj[k].strip() for k in keys)

    def identity(obj):
        return (obj.get('name') == 'frontend-standard' and obj.get('license') == 'Apache-2.0'
                and required_strings(obj, ['description', 'version'])
                and re.fullmatch(r'\d+\.\d+\.\d+', obj['version']))

    def root_skill(path):
        return path in ('.', './') and (root / path / 'SKILL.md').is_file()

    entry_path = root / 'skills/frontend-standard/SKILL.md'
    entry_text = entry_path.read_text(encoding='utf-8') if entry_path.is_file() else ''
    entry_meta = skill_metadata(entry_text)
    check('Codex 插件入口名称与描述', entry_meta.get('name') == 'frontend-standard' and entry_meta.get('description'))
    check('Codex 插件入口链接到根 SKILL.md',
          '](../../SKILL.md)' in entry_text and (entry_path.parent / '../../SKILL.md').is_file())

    claude_name = '.claude-plugin/plugin.json'
    claude = manifest(claude_name)
    keywords = claude.get('keywords')
    check(f'{claude_name} 插件字段', identity(claude) and required_strings(claude, ['homepage', 'repository'])
          and isinstance(keywords, list) and keywords and all(isinstance(k, str) and k.strip() for k in keywords))
    check(f'{claude_name} skills 指向根目录入口', root_skill(claude.get('skills')))

    market_name = '.agents/plugins/marketplace.json'
    market = manifest(market_name)
    interface = market.get('interface')
    check(f'{market_name} 市场字段', market.get('name') == 'frontend-standard'
          and isinstance(interface, dict) and required_strings(interface, ['displayName']))
    plugins = market.get('plugins')
    entries = []
    if isinstance(plugins, list):
        entries = [p for p in plugins if isinstance(p, dict) and p.get('name') == 'frontend-standard']
    entry = entries[0] if len(entries) == 1 else {}
    check(f'{market_name} 插件字段', identity(entry) and required_strings(entry, ['category'])
          and entry.get('version') == claude.get('version'))
    source, policy = entry.get('source'), entry.get('policy')
    check(f'{market_name} source 指向根目录入口', isinstance(source, dict)
          and source.get('source') == 'local' and root_skill(source.get('path')))
    check(f'{market_name} policy 安装策略', isinstance(policy, dict)
          and policy.get('installation') == 'AVAILABLE' and policy.get('authentication') == 'ON_INSTALL')


PRIVATE_DOMAINS = re.compile(r'(?i)\b(?:[a-z0-9-]+\.)+(?:local|internal|corp|lan|intranet)\b')
HOME_PATHS = re.compile(r'''(?ix)
    (?:/(?:Users|home)/[^\s/"'<>]+ | [a-z]:[\\/]+(?:Users|Documents\x20and\x20Settings)[\\/]+ | file:/{3})
''')
SECRET = re.compile(r'''(?x)
    \b(?:
        (?:gh[pousr]_|github_pat_)[A-Za-z0-9_]{20,}
        | (?:AKIA|ASIA)[A-Z0-9]{16}
        | sk-[A-Za-z0-9_-]{20,}
        | xox[baprs]-[A-Za-z0-9-]{12,}
    )
    | -----BEGIN\s+(?:[A-Z0-9]+\s+)*PRIVATE\s+KEY-----
    | (?i:\b(?:api[_-]?key|access[_-]?token|secret[_-]?key|token|password)\b["']?\s*[:=]\s*["']?[A-Za-z0-9_+/=-]{16,})
''')
URL = re.compile(r"""https?://[^\s/<>"'`()），。]+""", re.I)
PRIVATE_NETWORKS = tuple(map(ipaddress.ip_network, ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16')))


def private_url(line):
    for match in URL.finditer(line):
        try:
            host = (urlsplit(match[0]).hostname or '').rstrip('.')
            if host == 'localhost' or host.endswith('.localhost'):
                return True
            addr = ipaddress.ip_address(host)
        except ValueError:
            continue
        if addr.is_loopback or any(addr in net for net in PRIVATE_NETWORKS):
            return True
    return False


def scan_public_files(root, check):
    rules = {'私有域名': PRIVATE_DOMAINS.search, '内网或回环链接': private_url,
             '本机绝对路径': HOME_PATHS.search, '疑似密钥': SECRET.search}
    hits = {label: [] for label in rules}
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in ('.git', '__pycache__'))
        for name in sorted(files):
            if name == '.git':
                continue
            path = Path(folder, name)
            if path.is_symlink():
                content = os.readlink(path)
            else:
                raw = path.read_bytes()
                if raw.startswith((b'\xff\xfe', b'\xfe\xff')):
                    content = raw.decode('utf-16', errors='replace')
                elif b'\0' in raw:
                    continue
                else:
                    content = raw.decode('utf-8', errors='replace')
            for number, line in enumerate(content.splitlines(), 1):
                for label, matches in rules.items():
                    if matches(line):
                        hits[label].append(f'{path.relative_to(root).as_posix()}:{number}')
    for label, locations in hits.items():
        check(f'公开安全扫描：{label}', not locations)
        if locations:
            print(f'{label}：' + '、'.join(locations), file=sys.stderr)


def validate(root, vendor, write):
    data = json.loads(read_text(root, 'tokens.json'))
    spec = read_text(root, 'FRONTEND-SPEC.md')
    checks = []

    def check(label, ok):
        checks.append({'check': label, 'pass': bool(ok)})

    rows = check_tokens(data, read_text(root, 'tokens.css'), spec, check)
    version = data['meta']['version']
    check('FRONTEND-SPEC.md 版本与 tokens.json 一致',
          re.search(rf'^版本：{re.escape(version)}(?:\s|$)', spec, re.M))
    license_file = root / 'LICENSE'
    license_text = read_text(root, 'LICENSE') if license_file.is_file() else ''
    check('LICENSE 包含标准 Apache License 2.0 标识',
          re.search(r'Apache License\s+Version 2\.0, January 2004', license_text))
    check_skill(root, check)
    if not vendor:
        check_plugins(root, check)
    scan_public_files(root, check)

    report = {
        'standardVersion': version,
        'method': 'WCAG 2.x sRGB 相对亮度，线性化阈值0.04045；(L亮+0.05)/(L暗+0.05)；不透明组合；未四舍五入值用于判定',
        'scope': '计划中合法 token 组合，不检查 DOM、真实背景叠加、焦点几何、屏幕阅读器或整站合规',
        'contrastTests': len(rows),
        'contrastPass': sum(row['pass'] for row in rows),
        'structuralChecks': len(checks),
        'structuralPass': sum(item['pass'] for item in checks),
        'results': rows,
        'checks': checks,
        'exclusions': ['真正禁用控件 disabled-*','仅装饰 border','遮罩 overlay 与其下方任意图片','图表任意两类颜色之间','产品后续自定义品牌资源/覆盖'],
    }
    failed = [item for item in rows + checks if not item['pass']]
    if write:
        (root / 'validation-results.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        md = markdown_report(data, report)
        if failed:
            md += '\n## 失败项\n\n```json\n' + json.dumps(failed, ensure_ascii=False, indent=2) + '\n```\n'
        (root / 'VALIDATION.md').write_text(md, encoding='utf-8')
    counts = ['contrastTests', 'contrastPass', 'structuralChecks', 'structuralPass']
    print(json.dumps({key: report[key] for key in counts}, ensure_ascii=False))
    if failed:
        print(json.dumps(failed, ensure_ascii=False, indent=2))
    return int(bool(failed))


def markdown_report(data, report):
    version, date = data['meta']['version'], data['meta']['date']
    md = f'''# 颜色与文件一致性校验结果

版本{version} · {date}（Asia/Shanghai，UTC+8）

复现：`python3 validate.py`（Python 3 标准库，无第三方依赖）。

- 颜色组合：{report['contrastPass']}/{report["contrastTests"]} 通过。
- 结构与一致性断言：{report['structuralPass']}/{report["structuralChecks"]} 通过。
- 最小文字组合：{min(r['ratio'] for r in report["results"] if r['required']==4.5):.4f}:1；最小非文本组合：{min(r['ratio'] for r in report["results"] if r['required']==3):.4f}:1。
- 方法：{report['method']}。
- 范围：{report['scope']}。不宣称整站无障碍认证。

## 必要轮廓修订与主要组合

| 主题 | 组合 | 计算值 | 门槛 | 结果 |
|---|---|---|---|---|
'''
    combinations = [('border', 'surface'), ('control-border', 'surface'), ('control-border', 'bg'),
                    ('text', 'bg'), ('text-muted', 'surface-active'), ('primary-fg', 'primary'),
                    ('selected-fg', 'selected-bg'), ('focus', 'surface')]
    for theme in ['light', 'dark']:
        colors = data['themes'][theme]
        for fg, bg in combinations:
            ratio = contrast(colors[fg], colors[bg])
            minimum = 3 if fg in ['border', 'control-border', 'focus'] else 4.5
            result = '通过' if ratio >= minimum else '失败'
            if fg == 'border':
                result = '装饰线，不充当必要轮廓'
            md += f'| {theme} | {fg} / {bg} | {ratio:.4f}:1 | {minimum}:1 | {result} |\n'
    md += '''
## 修订说明

装饰 border 沿用色值，在白色/暗表面上不足3:1；保留其分割用途，新增 control-border 用于必要控件边界。深色实心按钮采用该轮廓与周围中性背景区分；焦点环以2px背景间隙隔离。完整状态值已显式定义，placeholder不叠加透明度。状态正文用独立 *-text，避免把暗色填色当文字。浅色active表面由初次候选#E2E8F0修正为#EDF2F7：默认链接由4.1926:1提高到4.5889:1，成功说明由4.3917:1提高到4.8068:1。

## 校验边界

禁用项为规范例外，不作为通过组合；装饰分割线、遮罩叠加、品牌覆盖和图表色两两对比不被泛化认证。实际组件仍需检查可见轮廓、字号、层叠、键盘和读屏。全部合法组合实数和每项文件断言见 validation-results.json。
'''
    return md


AUDIT_RULES = {
    'raw-hex-color': ('High', '§3', '颜色值直接写在业务样式中', '改用对应浅深主题的语义颜色变量。'),
    'hsl-wrap-var': ('Critical', '§3, §14', 'HSL 函数包裹了完整颜色变量', '直接消费 var(--…) 的完整颜色值。'),
    'outline-none-no-focus': ('Critical', '§6, §13', '移除了轮廓且缺少可见键盘焦点',
                              '为同一控件补充 focus-visible 轮廓或焦点环。'),
    'active-scale': ('Medium', '§4, §6', '按下态改变控件尺寸', '移除缩放，使用 active 背景色或边界色。'),
    'placeholder-opacity': ('Medium', '§3, §7', '占位文字叠加透明度', '使用不透明的 --color-text-muted。'),
    'control-uses-decorative-border': ('High', '§3, §6, §7', '控件轮廓使用了装饰边界色',
                                       '将边界映射到 --color-control-border。'),
    'fixed-table-row-height': ('Medium', '§8', '表格行使用固定高度', '改用 min-height，让多行文字撑开行高。'),
    'icon-button-no-label': ('Critical', '§6, §13', '仅图标按钮缺少可访问名称',
                             '添加描述动作的 aria-label、aria-labelledby 或 sr-only 文字。'),
    'glassmorphism-backdrop': ('High', '§2, §2.3, §9', '表面使用了背景模糊',
                               '使用 --color-surface 和明确边界区分层级。'),
}

STYLE_EXT = {'.css', '.scss', '.less'}
AUDIT_EXT = STYLE_EXT | {'.ts', '.tsx', '.js', '.jsx', '.vue', '.svelte', '.html'}
AUDIT_SKIP = {'.git', 'node_modules', 'dist', 'build', '.next', '.nuxt', '.venv', 'venv', '__pycache__', 'coverage'}
HEX = re.compile(r'#(?:[\da-f]{8}|[\da-f]{6}|[\da-f]{3})(?![\w-])', re.I)
QUOTED = r""""(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'"""
JS_STRING = QUOTED + r'|\x60(?:\\.|[^\x60\\])*\x60'
CSS_URL = r'''url\(\s*(?:"[^"]*"|'[^']*'|[^)]*)\s*\)'''
IGNORE = re.compile(r'frontend-standard-ignore:\s*([\w-]+(?:\s*,\s*[\w-]+)*)\s*\((.*)\)\s*$')
CONTROL = re.compile(r'(?:^|[.#-])(?:input|textarea|select|checkbox|button|secondary(?:-button)?)(?![\w-])', re.I)
ROW = re.compile(r'(?:^|[.#-])(?:tr|table-?row|data-row)(?![\w-])', re.I)
COLOR_PROP = re.compile(r'(?:--[\w-]+|[\w-]*(?:color|background|border|shadow|outline|fill|stroke|gradient)[\w-]*)$', re.I)
FIXED_SIZE = re.compile(r'\d*\.?\d+(?:px|r?em|pt|ch|vh|vw)\b', re.I)
HSL_VAR = re.compile(r'\bhsla?\(\s*var\(\s*(--[\w-]+)\s*\)\s*\)', re.I)
TAG_START = re.compile(r'<([a-zA-Z][\w.:-]*)(?=[\s/>])')
JS_TAG_START = re.compile(JS_STRING + '|' + TAG_START.pattern, re.S)
JSX_CLOSE = re.compile(r'</([\w.:-]*)\s*>')
JSX_OPEN = TAG_START.pattern + r'|<>'
JSX_TOKENS = {
    'script': re.compile(JS_STRING + r'|//[^\n]*|/\*.*?(?:\*/|$)|' + JSX_OPEN + r'|[{}]', re.S),
    'tag': re.compile(QUOTED + r'|/>|[>{]', re.S),
    'text': re.compile(JSX_CLOSE.pattern + '|' + JSX_OPEN + r'|\{'),
}
ATTRIBUTE = re.compile(r'([:@\w.-]+)(?:\s*=\s*)?')
BARE_ATTRIBUTE = re.compile(r"""[^\s"'<>={}]+""")
QUOTED_VALUE = re.compile(QUOTED, re.S)
BRACE_TOKEN = re.compile(JS_STRING + r'|[{}]', re.S)
ICON = re.compile(r'<(svg|[\w.:-]*Icon|Icon[A-Z][\w.]*)\b(?:' + QUOTED + r'''|[^'"<>])*?(?:/>|>[\s\S]*?</\1\s*>)''')
EMBEDDED = re.compile(r'<!--.*?(?:-->|$)|<(script|style)\b([^>]*)>(.*?)</\1\s*>', re.I | re.S)
STYLED_TEMPLATE = re.compile(JS_STRING + r'|\bstyled(?:\.(\w+)|\(\s*[\w.]+\s*\))\s*\x60((?:\\.|[^\x60\\])*)\x60', re.S)


def audit_paths(target):
    def fail(error):
        raise error

    if target.is_file():
        if target.suffix.lower() in AUDIT_EXT:
            yield target
    elif target.is_dir():
        for folder, dirs, files in os.walk(target, onerror=fail):
            parent = Path(folder)
            dirs[:] = sorted(d for d in dirs if d not in AUDIT_SKIP and
                             (parent.name, d) != ('docs', 'frontend-standard'))
            for name in sorted(files):
                path = parent / name
                if path.suffix.lower() in AUDIT_EXT and not path.is_symlink() and path.is_file():
                    yield path
    else:
        raise ValueError(f'源码路径不是可读取的文件或目录：{target}')


def blank(match):
    """保留原始行列偏移。"""
    return re.sub(r'[^\n]', ' ', match[0])


def mask_jsx_text(source):
    """正文保留空白和可读文字的占位，脚本、属性和表达式保持原位。"""
    closing = {match[1]: match.start() for match in JSX_CLOSE.finditer(source)}
    if not closing:
        return source
    modes = ['script']
    parts = []
    cursor = copied = 0
    while cursor < len(source):
        mode = modes[-1]
        match = JSX_TOKENS[mode].search(source, cursor)
        end = match.start() if match else len(source)
        if mode == 'text' and end > cursor:
            parts.extend((source[copied:cursor], re.sub(r'\S', 'x', source[cursor:end])))
            copied = end
        if not match:
            break
        token = match[0]
        if token.startswith('</') or token == '/>':
            modes.pop()
        elif token == '>':
            modes[-1] = 'text'
        elif token == '<>':
            modes.append('text')
        elif token.startswith('<') and (mode == 'text' or closing.get(token[1:], -1) >= match.end()):
            # 脚本中的成对标签才引入正文。泛型和类型断言继续按脚本读取。
            modes.append('tag')
        elif token == '{' and len(modes) > 1:
            modes.append('script')
        elif token == '}' and len(modes) > 1:
            modes.pop()
        cursor = match.end()
    parts.append(source[copied:])
    return ''.join(parts)


def strip_comments(source, suffix, line_at, ignores, offset=0):
    comments = [r'/\*[\s\S]*?(?:\*/|$)', r'<!--[\s\S]*?(?:-->|$)']
    if suffix not in ('.css', '.html'):
        comments.append(r'(?<!:)//[^\n]*')
    tokens = re.compile(JS_STRING + '|' + CSS_URL + '|(' + '|'.join(comments) + ')', re.I)

    def replace(match):
        if match[1] is None:
            return match[0]
        content = match[0]
        for prefix, suffix in (('<!--', '-->'), ('/*', '*/'), ('//', '')):
            if content.startswith(prefix):
                content = content[len(prefix):].removesuffix(suffix)
                break
        for index, line in enumerate(content.splitlines()):
            directive = IGNORE.fullmatch(line.strip().lstrip('*').strip())
            if directive and directive[2].strip():
                ignores[line_at(offset + match.start()) + index].update(key.strip() for key in directive[1].split(','))
        return blank(match)

    return tokens.sub(replace, source)


def opening_tags(source, begin=0, limit=None, script=False):
    """逐属性读取开始标签，JSX 表达式中的引号、花括号和箭头不会提前结束标签。"""
    cursor = begin
    limit = len(source) if limit is None else limit
    pattern = JS_TAG_START if script else TAG_START
    while start := pattern.search(source, cursor, limit):
        if start[1] is None:
            cursor = start.end()
            continue
        pos = start.end()
        attrs = {}
        expressions = []
        while pos < limit:
            if source[pos].isspace():
                pos += 1
                continue
            if source.startswith(('/>', '>'), pos):
                pos += 2 if source[pos] == '/' else 1
                yield start[1], start.start(), pos, attrs
                for left, right in expressions:
                    yield from opening_tags(source, left, right, script=True)
                break
            name = ATTRIBUTE.match(source, pos)
            if name:
                pos = name.end()
                if not name[0].rstrip().endswith('='):
                    attrs[name[1]] = ('', pos)
                    continue
            value = pos
            if source.startswith('{', pos):
                depth = 1
                for token in BRACE_TOKEN.finditer(source, pos + 1, limit):
                    depth += (token[0] == '{') - (token[0] == '}')
                    if not depth:
                        pos = token.end()
                        if source.find('<', value + 1, pos - 1) >= 0:
                            expressions.append((value + 1, pos - 1))
                        break
                if depth:
                    break
            elif name and (quoted := QUOTED_VALUE.match(source, pos)):
                pos = quoted.end()
            elif name and (bare := BARE_ATTRIBUTE.match(source, pos)):
                pos = bare.end()
            else:
                break
            if name:
                left, right = value, pos
                if source[left] in ('"', "'", '{'):
                    left += 1
                    right -= 1
                attrs[name[1]] = (source[left:right], left)
        cursor = max(pos, start.end())


def css_declarations(css, offset):
    """分隔选择器与声明，保留条件规则和嵌套选择器的作用域。"""
    stack = []
    start = 0
    for token in re.finditer(QUOTED + '|' + CSS_URL + r'|[;{}]', css, re.I):
        mark = token[0]
        if mark not in (';', '{', '}'):
            continue
        part = css[start:token.start()]
        if mark == '{':
            stack.append(part.strip())
        else:
            prop = re.fullmatch(r'\s*([@$]?[\w-]+)\s*:\s*(.*?)\s*', part, re.S)
            if prop and (stack or prop[1].startswith(('$', '@'))):
                yield tuple(stack) or ('',), prop[1], prop[2], offset + start + prop.start(1), offset + start + prop.start(2)
            if mark == '}' and stack:
                stack.pop()
        start = token.end()


def visible_outline(prop, value):
    if prop in ('outline', 'outline-style'):
        style = r'(?:^|\s)(?:auto|solid|dashed|dotted|double|groove|ridge|inset|outset)\b'
        hidden = r'(?:^|\s)(?:none|hidden|0(?:px)?|transparent)(?=\s|!|$)'
        return re.search(style, value, re.I) and not re.search(hidden, value, re.I)
    return prop == 'box-shadow' and not re.match(r'(?:none|initial|unset)\b', value, re.I)


def resolved_selectors(stack):
    """展开父选择器与 &，媒体查询留作焦点补偿的条件。"""
    selectors = ['']
    for part in stack:
        if part.startswith('@'):
            continue
        children = [child.strip() for child in re.split(r',(?![^()]*\))', part)]
        if len(children) > 1 and len(selectors) > 1:
            # 保留父分支的匹配关系，避免多层选择器列表产生笛卡尔积。
            selectors = [':is(' + ','.join(selectors) + ')']
        selectors = [child.replace('&', parent) if '&' in child else (parent + ' ' + child).strip()
                     for child in children for parent in selectors]
    return selectors


POINTER_ONLY = re.compile(r':not\(\s*:focus-visible\s*\)', re.I)


def focus_key(selector):
    return re.sub(r':focus(?:-visible)?\b', '', selector).strip()


def examine_declarations(declarations, hit, definitions, class_focus=False):
    declarations = list(declarations)
    selectors = {stack: resolved_selectors(stack) for stack in {d[0] for d in declarations}}
    focus = set()
    for stack, prop, value, _, _ in declarations:
        if visible_outline(prop, value):
            for selector in selectors[stack]:
                if ':focus-visible' in selector and not POINTER_ONLY.search(selector):
                    scope = tuple(part for part in stack if part.startswith('@'))
                    focus.add((scope, focus_key(selector)))

    for stack, prop, value, pos, value_pos in declarations:
        if prop.startswith('--'):
            definitions[prop].add(value.strip())
        if COLOR_PROP.fullmatch(prop) or prop.startswith(('$', '@')) or prop in ('filter', 'backdrop-filter'):
            paint = re.sub(CSS_URL + '|' + QUOTED, blank, value, flags=re.I)
            for match in HSL_VAR.finditer(paint):
                hit('hsl-wrap-var', value_pos + match.start(), match[1])
            for match in HEX.finditer(paint):
                hit('raw-hex-color', value_pos + match.start())
        if prop in ('backdrop-filter', '-webkit-backdrop-filter') and re.search(r'\bblur\(', value, re.I):
            hit('glassmorphism-backdrop', pos)
        for selector in selectors[stack]:
            subject = re.split(r'(?:\s+|[>+~])(?![^()]*\))', selector)[-1]
            if (prop == 'outline' and re.match(r'(?:none|0(?:px)?)(?:\s|$)', value, re.I)
                    and not POINTER_ONLY.search(subject)):
                scope = tuple(part for part in stack if part.startswith('@'))
                base = focus_key(selector)
                if not class_focus and (scope, base) not in focus and (scope, '') not in focus:
                    hit('outline-none-no-focus', pos)
            if ':active' in subject and ((prop == 'scale' and value != 'none') or
                                         (prop == 'transform' and re.search(r'\bscale(?:[XYZ]|3d)?\(', value, re.I))):
                hit('active-scale', pos)
            if '::placeholder' in subject and prop == 'opacity' and not opaque(value):
                hit('placeholder-opacity', pos)
            candidates = re.sub(r':(?:is|where)\(|,', '.', subject)
            if CONTROL.search(candidates) and prop.startswith('border') and decorative(value):
                hit('control-uses-decorative-border', pos)
            if ROW.search(candidates) and prop == 'height' and (FIXED_SIZE.match(value) or value == 'var(--table-row-h)'):
                hit('fixed-table-row-height', pos)


def opaque(value):
    return bool(re.fullmatch(r'(?:1(?:\.0+)?|100%)\s*(?:!important)?', value.strip(), re.I))


def decorative(value):
    return re.search(r'var\(\s*--color-border\s*\)', value)


def examine_classes(classes, pos, control, row, hit):
    words = list(re.finditer(r"""[^\s"'\x60{},]+""", classes))
    # ring 的宽度会绘制焦点环；仅声明环色或间距不能恢复可见焦点。
    size = r'(?:[1-9]\d*(?:\.\d+)?|0?\.\d*[1-9]\d*)'
    width = rf'(?:{size}|\[(?:(?:length:)?{size}(?:px|rem|em)|length:var\(--[\w-]+\)|var\(--focus-width\))\])'
    indicator = rf'(?:^|:)focus-visible:!?(?:ring(?:-{width})?|outline(?:-(?:solid|dashed|dotted|double))?)$'
    focus = any(re.search(indicator, word[0].strip('()')) for word in words)
    for word in words:
        utility = word[0].strip('()')
        start = pos + word.start()
        base = utility.rsplit(':', 1)[-1].lstrip('!')
        if base == 'outline-none' and not focus:
            hit('outline-none-no-focus', start)
        if re.search(r'(?:^|:)active:!?scale-', utility):
            hit('active-scale', start)
        opacity = re.search(r'(?:^|:)placeholder[:-]opacity-(.+)$', utility)
        if opacity and opacity[1] not in ('100', '[1]', '[100%]'):
            hit('placeholder-opacity', start)
        if re.fullmatch(r'backdrop-blur(?:-(?!none$|0$)[\w\[\].%-]+)?', base):
            hit('glassmorphism-backdrop', start)
        if control and base in ('border-[var(--color-border)]', 'border-border'):
            hit('control-uses-decorative-border', start)
        if row and re.fullmatch(r'h-(?:\d+(?:\.\d+)?|\[\d*\.?\d+(?:px|r?em|pt|ch|vh|vw)\])', base):
            hit('fixed-table-row-height', start)
        if re.search(r'(?:bg|text|border|ring|outline|fill|stroke|from|via|to|shadow)-\[#', utility):
            color = HEX.search(utility)
            if color:
                hit('raw-hex-color', start + color.start())
        for match in HSL_VAR.finditer(utility):
            hit('hsl-wrap-var', start + match.start(), match[1])
    return focus


JS_PROP = re.compile(r"""(?<![\w-])([\w-]+)\s*:\s*(?:(['"])([^'"\n]*)\2|(\d+(?:\.\d+)?)(?=\s*[,}]))""")


def object_styles(source, offset, selector):
    for prop in JS_PROP.finditer(source):
        name = re.sub(r'[A-Z]', lambda m: '-' + m[0].lower(), prop[1])
        if prop[2]:
            value, pos = prop[3], prop.start(3)
        else:
            value, pos = prop[4] + 'px', prop.start(4)
        yield (selector,), name, value, offset + prop.start(1), offset + pos


def examine_markup(source, hit, definitions, script=False):
    tags = []
    for tag, start, end, attrs in opening_tags(source, script=script):
        if not tags or start >= tags[-1][1]:
            tags.append((start, end))
        name = tag.lower()
        classes, class_pos = next((attrs[key] for key in ('className', 'class', ':class') if key in attrs), ('', end))
        role = attrs.get('role', ('',))[0]
        control = bool(CONTROL.search(name) or name == 'secondarybutton' or role in ('checkbox', 'textbox', 'combobox'))
        row = name in ('tr', 'tablerow') or role == 'row'
        class_focus = examine_classes(classes, class_pos, control, row, hit)
        for attr, (value, pos) in attrs.items():
            if attr == 'style':
                selector = 'input' if control else 'tr' if row else 'element'
                if not value.lstrip().startswith('{'):
                    prefix = selector + '{'
                    declarations = css_declarations(prefix + value + '}', pos - len(prefix))
                else:
                    declarations = object_styles(value, pos, selector)
                examine_declarations(declarations, hit, definitions, class_focus)
            elif attr.lower() in ('color', 'fill', 'stroke', 'bgcolor'):
                if HEX.fullmatch(value.strip().strip("\"'")):
                    hit('raw-hex-color', pos + value.index('#'))
                for match in HSL_VAR.finditer(value):
                    hit('hsl-wrap-var', pos + match.start(), match[1])
        if name != 'button' or source[end-2:end] == '/>':
            continue
        if any(attrs.get(key, ('',))[0].strip().strip('"\'').strip() not in ('', 'null', 'undefined', 'false')
               for key in ('aria-label', 'aria-labelledby', ':aria-label', ':aria-labelledby')):
            continue
        close = source.find('</' + tag + '>', end)
        if close >= 0:
            body = source[end:close]
            rest, icons = ICON.subn('', body)
            if icons and not re.sub(r'</?(?:span|i|div|b)\b[^<>]*>|\{\s*\}', '', rest).strip():
                hit('icon-button-no-label', start)
    return tags


def full_color(variable, definitions):
    """已知通道值优先于变量命名约定，别名可跨文件解析。"""
    pending = [variable]
    visited = set()
    found = False
    while pending:
        name = pending.pop()
        if name in visited:
            continue
        visited.add(name)
        if name not in definitions:
            if not (name.startswith('--color-') or name in ('--foreground', '--background', '--input', '--ring',
                                                            '--border', '--primary', '--destructive')):
                return False
            found = True
        for value in definitions.get(name, ()):
            alias = re.fullmatch(r'var\(\s*(--[\w-]+)\s*\)', value)
            if alias:
                pending.append(alias[1])
            elif HEX.fullmatch(value):
                found = True
            else:
                return False
    return found


def examine_script(source, offset, hit, definitions, scan_styles):
    def template(match):
        if match[2] is None:
            return match[0]
        scan_styles(match[2], offset + match.start(2), '.css', match[1] or 'element')
        return blank(match)

    source = STYLED_TEMPLATE.sub(template, source)
    examine_declarations(object_styles(source, offset, 'element'), hit, definitions)
    # JS 主题配置也可能直接把完整颜色赋给变量或调色板键。
    assignment = re.compile(r'''\s*[=:]\s*(["'\x60])\s*(''' + HSL_VAR.pattern + r''')\s*\1''', re.I)
    for key in re.finditer(JS_STRING + r'|[\w$-]+', source):
        match = assignment.match(source, key.end())
        name = key[0].strip("\"'")
        if match and name not in ('content', 'textContent', 'innerText', 'title', 'aria-label', 'label'):
            hit('hsl-wrap-var', offset + match.start(2), match[3])
    literal = '(?:' + JS_STRING + ')'
    class_prefix = (r'\b(?:cn|clsx|cva|classNames|twMerge)\s*\(\s*|'
                    r'\b[\w$]*class(?:es|name|names)?\s*[:=]\s*')
    for match in re.finditer('(?:' + class_prefix + ')(' + literal + r'(?:\s*[,+]\s*' + literal + ')*)',
                             source, re.I):
        examine_classes(match[1], offset + match.start(1), False, False, hit)


def scan_source(path, display_path, definitions):
    source = path.read_text(encoding='utf-8-sig')
    lines = source.split('\n')
    newlines = [match.start() for match in re.finditer('\n', source)]

    def line_at(pos):
        return 1 + bisect_right(newlines, pos)

    ignores = defaultdict(set)
    hits = set()

    def hit(rule, pos, variable=''):
        if rule == 'raw-hex-color' and path.name.lower() in ('tokens.css', 'brand-overrides.css'):
            return
        hits.add((pos, rule, variable))

    def scan_styles(body, offset, suffix, selector=None):
        css = strip_comments(body, suffix, line_at, ignores, offset)
        if selector:
            prefix = selector + '{'
            css = prefix + css + '}'
            offset -= len(prefix)
        examine_declarations(css_declarations(css, offset), hit, definitions)

    def scan_script(body, offset):
        js = strip_comments(mask_jsx_text(body), '.js', line_at, ignores, offset)

        def markup_hit(rule, pos, variable=''):
            hit(rule, offset + pos, variable)

        begin = 0
        for start, end in examine_markup(js, markup_hit, definitions, script=True):
            examine_script(js[begin:start], offset + begin, hit, definitions, scan_styles)
            begin = end
        examine_script(js[begin:], offset + begin, hit, definitions, scan_styles)

    def embedded(match):
        if match[1] is None:  # HTML 注释由标记层读取豁免。
            return match[0]
        offset = match.start(3)
        if match[1].lower() == 'script':
            scan_script(match[3], offset)
        else:
            dialect = re.search(r'''\blang\s*=\s*["']?(scss|less)\b''', match[2], re.I)
            scan_styles(match[3], offset, '.' + dialect[1].lower() if dialect else '.css')
        return blank(match)

    suffix = path.suffix.lower()
    if suffix in STYLE_EXT:
        scan_styles(source, 0, suffix)
    elif suffix in ('.js', '.ts', '.jsx', '.tsx'):
        scan_script(source, 0)
    else:
        markup = EMBEDDED.sub(embedded, source)
        examine_markup(strip_comments(markup, '.html', line_at, ignores), hit, definitions)

    for pos, rule, variable in sorted(hits):
        line = line_at(pos)
        severity, spec, message, hint = AUDIT_RULES[rule]
        finding = dict(path=display_path, line=line, rule=rule, severity=severity,
                       spec='FRONTEND-SPEC.md ' + spec, message=message, hint=hint, snippet=lines[line-1].strip())
        ignored = ignores.get(line, set()) | ignores.get(line - 1, set())
        yield finding, variable, rule in ignored or 'all' in ignored


def audit_source(target, as_json):
    definitions = defaultdict(set)
    candidates = []
    scanned = 0
    for path in audit_paths(target):
        name = path.name if path == target else path.relative_to(target).as_posix()
        candidates.extend(scan_source(path, name, definitions))
        scanned += 1
    findings = []
    suppressed = 0
    for finding, variable, ignored in candidates:
        if variable and not full_color(variable, definitions):
            continue
        if ignored:
            suppressed += 1
        else:
            findings.append(finding)
    findings.sort(key=lambda f: (f['path'], f['line'], f['rule']))
    if as_json:
        print(json.dumps(dict(target=str(target), filesScanned=scanned, findingCount=len(findings),
                              suppressedCount=suppressed, findings=findings), ensure_ascii=False))
    else:
        for finding in findings:
            print('{path}:{line} [{severity}] {rule} ({spec}): {message} — {hint}'.format(**finding))
        print(f'扫描 {scanned} 个文件，命中 {len(findings)} 条，豁免 {suppressed} 条。')
    return int(bool(findings))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent, help='规范所在目录')
    parser.add_argument('--no-write', action='store_true', help='只校验，不写报告')
    parser.add_argument('--vendor', action='store_true', help='校验业务副本，跳过仓库级插件清单')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--audit-src', type=Path, metavar='PATH', help='只读审计业务源码目录或单个文件')
    mode.add_argument('--check-manifest', action='store_true', help='只读核对分发文件、清单内容与顺序')
    mode.add_argument('--update-manifest', action='store_true', help='按当前分发文件重新生成 MANIFEST.sha256')
    parser.add_argument('--json', action='store_true', help='以 JSON 输出源码审计结果')
    args = parser.parse_args()
    if args.audit_src is not None:
        try:
            return audit_source(args.audit_src, args.json)
        except (OSError, ValueError) as error:
            parser.error(str(error))
    if args.json:
        parser.error('--json 需要配合 --audit-src 使用')
    if args.update_manifest and args.no_write:
        parser.error('--update-manifest 与 --no-write 不能同时使用')
    try:
        if args.check_manifest or args.update_manifest:
            return distribution_manifest(args.root, args.update_manifest)
        return validate(args.root, args.vendor, not args.no_write)
    except (OSError, KeyError, ValueError, TypeError) as error:
        print(f'规范校验失败：{error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
