#!/usr/bin/env python3
"""校验本地规范、sRGB 组合与分发资产。"""
import argparse
import ipaddress
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit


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
    required = {'review-guide', 'code-audit', 'ai-ux', 'motion-and-typography', 'writing-and-craft'}
    check('SKILL.md 索引五份专项参考', {f'references/{name}.md' for name in required} <= indexed)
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent, help='规范所在目录')
    parser.add_argument('--no-write', action='store_true', help='只校验，不写报告')
    parser.add_argument('--vendor', action='store_true', help='校验业务副本，跳过仓库级插件清单')
    args = parser.parse_args()
    try:
        return validate(args.root, args.vendor, not args.no_write)
    except (OSError, KeyError, ValueError, TypeError) as error:
        print(f'规范校验失败：{error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
