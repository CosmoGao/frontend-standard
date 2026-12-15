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
    'references/ai-ux.md', 'references/archetypes-and-theming.md', 'references/code-audit.md',
    'references/motion-and-typography.md', 'references/review-guide.md', 'references/writing-and-craft.md',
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


NEUTRAL_SURFACES = ('bg', 'surface', 'surface-subtle', 'surface-elevated', 'surface-hover', 'surface-active')
CONTAINER_SURFACES = ('bg', 'surface', 'surface-subtle', 'surface-elevated')
STATUSES = ('success', 'warning', 'danger', 'info')
SOLID_FILLS = ('primary', 'primary-hover', 'primary-active', 'danger', 'danger-hover', 'danger-active',
               'success', 'warning', 'info')
HIGH_CONTRAST_BORDERS = ('control-border', 'control-border-hover', 'control-border-active')
HEX_COLOR_RE = re.compile(r'#[0-9A-F]{6}(?:[0-9A-F]{2})?')
OPAQUE_HEX_RE = re.compile(r'#[0-9A-F]{6}')
BRAND_HEX_RE = re.compile(r'#[0-9A-Fa-f]{6}')
BRAND_HEX8_RE = re.compile(r'#[0-9A-Fa-f]{6}(?:[0-9A-Fa-f]{2})?')
BRAND_ROOT_SELECTOR = re.compile(r'^(?::root|html)$', re.I)
BRAND_THEME_SELECTOR = re.compile(
    r'^(?:(?::root|html))?\[\s*data-theme\s*=\s*(?:"(light|dark)"|\'(light|dark)\'|(light|dark))\s*\]$',
    re.I,
)

# W3 APCA 0.0.98G-4g 常量（纯标准库实现，零第三方依赖）
APCA_SRCO = 0.2126729
APCA_SGCO = 0.7151522
APCA_SBCO = 0.0721750
APCA_MAIN_TRC = 2.4
APCA_BLK_THRS = 0.022
APCA_BLK_CLMP = 1.414
APCA_DELTA_Y_MIN = 0.0005
APCA_NORM_BG = 0.56
APCA_NORM_TXT = 0.57
APCA_REV_BG = 0.65
APCA_REV_TXT = 0.62
APCA_SCALE_BOW = 1.14
APCA_SCALE_WOB = 1.14
APCA_LO_CLIP = 0.1
APCA_LO_BOW_OFFSET = 0.027
APCA_LO_WOB_OFFSET = 0.027


def luminance(color):
    channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
              for x in channels]
    return sum(x * weight for x, weight in zip(linear, (.2126, .7152, .0722)))


def contrast(a, b):
    low, high = sorted((luminance(a), luminance(b)))
    return (high + .05) / (low + .05)


def apca_luminance(color):
    r, g, b = (int(color[i:i + 2], 16) / 255.0 for i in (1, 3, 5))
    y = (r ** APCA_MAIN_TRC) * APCA_SRCO + (g ** APCA_MAIN_TRC) * APCA_SGCO + (b ** APCA_MAIN_TRC) * APCA_SBCO
    if y < APCA_BLK_THRS:
        y += (APCA_BLK_THRS - y) ** APCA_BLK_CLMP
    return y


def apca_contrast(fg, bg):
    """计算 W3 APCA (0.0.98G-4g) 带符号 Lc 值（BoW 为正，WoB 为负）。"""
    txt_y = apca_luminance(fg)
    bg_y = apca_luminance(bg)
    if abs(bg_y - txt_y) < APCA_DELTA_Y_MIN:
        return 0.0
    if bg_y > txt_y:
        sapc = (bg_y ** APCA_NORM_BG - txt_y ** APCA_NORM_TXT) * APCA_SCALE_BOW
        if sapc < APCA_LO_CLIP:
            return 0.0
        return (sapc - APCA_LO_BOW_OFFSET) * 100.0
    sapc = (bg_y ** APCA_REV_BG - txt_y ** APCA_REV_TXT) * APCA_SCALE_WOB
    if sapc > -APCA_LO_CLIP:
        return 0.0
    return (sapc + APCA_LO_WOB_OFFSET) * 100.0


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


def themed_variable_names(blocks, theme, prefix):
    """提取显式主题选择器下以指定前缀开头的自定义属性名集合。"""
    theme_selectors = {f':root[data-theme={value}]' for value in (theme, f'"{theme}"', f"'{theme}'")}
    statements = r'''(?:[^;"']|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')+'''
    names = set()
    for selectors, body in blocks:
        if theme_selectors.isdisjoint(selectors):
            continue
        for statement in re.findall(statements, body):
            name, colon, _ = statement.strip().partition(':')
            name = name.rstrip()
            if colon and name.startswith(prefix):
                names.add(name)
    return names


def normalize_media_query(selector):
    match = re.fullmatch(r'@media\s*\(\s*([^()]+?)\s*\)', selector.strip(), re.I)
    if not match:
        return None
    condition = re.sub(r'\s+', ' ', match[1].strip()).lower()
    return re.sub(r'\s*:\s*', ': ', condition)


def media_blocks(blocks):
    grouped = defaultdict(list)
    for selectors, body in blocks:
        if len(selectors) == 1:
            query = normalize_media_query(selectors[0])
            if query:
                grouped[query].extend(css_blocks(body))
    return grouped


def split_theme_tokens(theme_map):
    colors = {k: v for k, v in theme_map.items() if not k.startswith('shadow-')}
    shadows = {k: v for k, v in theme_map.items() if k.startswith('shadow-')}
    return colors, shadows


def contrast_rows(theme, colors, more_colors=None):
    rows = []

    def pair(fg, bg, minimum, apca_minimum, purpose, mode='default', palette=colors):
        ratio = contrast(palette[fg], palette[bg])
        lc = apca_contrast(palette[fg], palette[bg])
        wcag_pass = ratio + 1e-10 >= minimum
        apca_pass = True if apca_minimum is None else (abs(lc) + 1e-10 >= apca_minimum)
        rows.append({
            'theme': theme,
            'mode': mode,
            'foreground': fg,
            'background': bg,
            'fg': palette[fg],
            'bg': palette[bg],
            'ratio': round(ratio, 4),
            'required': minimum,
            'apcaLc': round(lc, 2),
            'apcaRequired': apca_minimum,
            'wcagPass': wcag_pass,
            'apcaPass': apca_pass,
            'purpose': purpose,
            'pass': wcag_pass and apca_pass,
        })

    for bg in NEUTRAL_SURFACES:
        pair('text', bg, 4.5, 75, '常规正文')
        for fg in ('text-muted', 'link', 'link-hover', 'link-active'):
            pair(fg, bg, 4.5, 60, '次要文字/链接')
        pair('text-placeholder', bg, 4.5, 45, '占位文字')
        for status in STATUSES:
            pair(status + '-text', bg, 4.5, 60, '状态说明/错误文字')
        for fg in ('control-border', 'control-border-hover', 'control-border-active', 'focus', 'danger-border'):
            pair(fg, bg, 3, None, '必要轮廓/焦点/错误边界')
    pair('selected-fg', 'selected-bg', 4.5, 60, '当前项文字/图标')
    pair('text', 'selected-bg', 4.5, 75, '选中容器常规正文')
    pair('text-muted', 'selected-bg', 4.5, 60, '选中容器次要文字')
    pair('focus', 'selected-bg', 3, None, '选中容器指示条/焦点')
    pair('text', 'code-bg', 4.5, 75, '代码容器常规正文')
    pair('text-muted', 'code-bg', 4.5, 60, '代码容器次要文字')
    pair('text', 'ai-subtle', 4.5, 75, 'AI 草稿容器常规正文')
    pair('ai-text', 'ai-subtle', 4.5, 60, 'AI 来源徽标与标头文字')
    pair('text-muted', 'ai-subtle', 4.5, 60, 'AI 草稿容器次要文字')
    for bg in ('primary', 'primary-hover', 'primary-active'):
        pair('primary-fg', bg, 4.5, 60, '主按钮标签')
    for bg in ('danger', 'danger-hover', 'danger-active'):
        pair('danger-fg', bg, 4.5, 60, '危险按钮标签')
    for status in STATUSES:
        pair(status + '-fg', status, 4.5, 60, '实心状态标签')
        pair(status + '-on-subtle', status + '-subtle', 4.5, 60, '浅底状态标签')
    for bg in CONTAINER_SURFACES:
        for fg in SOLID_FILLS:
            pair(fg, bg, 3, None, '实心按钮/状态块对表面轮廓')
    for i in range(1, 7):
        for bg in CONTAINER_SURFACES:
            pair(f'chart-{i}', bg, 3, None, '图表必要图形；不代表类别间对比')
    if more_colors is not None:
        for bg in NEUTRAL_SURFACES:
            for fg in HIGH_CONTRAST_BORDERS:
                pair(fg, bg, 4.5, None, '高对比必要控件轮廓', mode='prefers-contrast: more', palette=more_colors)
    return rows


def check_high_contrast_monotonicity(theme, base_colors, more_colors, check):
    for bg in NEUTRAL_SURFACES:
        bg_hex = more_colors[bg]
        base_cb = contrast(base_colors['control-border'], base_colors[bg])
        more_cb = contrast(more_colors['control-border'], bg_hex)
        more_hover = contrast(more_colors['control-border-hover'], bg_hex)
        more_active = contrast(more_colors['control-border-active'], bg_hex)
        check(f'{theme} 高对比 {bg}: control-border > 基线', more_cb > base_cb)
        check(f'{theme} 高对比 {bg}: control-border-hover > control-border', more_hover > more_cb)
        check(f'{theme} 高对比 {bg}: control-border-active > control-border-hover', more_active > more_hover)


def expected_media_css(entry, theme):
    result = {f'--{k}': v for k, v in entry.get('shared', {}).items()}
    theme_map = entry.get('themes', {}).get(theme, {})
    for key, value in theme_map.items():
        css_name = f'--{key}' if key.startswith('shadow-') else f'--color-{key}'
        result[css_name] = value
    return result


def check_tokens(data, css, spec, check):
    rows = []
    themes = data['themes']
    check('主题 token 键一一对应', set(themes['light']) == set(themes['dark']))
    css = re.sub(r'/\*[\s\S]*?\*/', '', css)
    blocks = list(css_blocks(css))
    root_values, _ = base_values(blocks)
    shared_scopes = [root_values]
    theme_color_maps = {}
    for theme, theme_tokens in themes.items():
        color_tokens, shadow_tokens = split_theme_tokens(theme_tokens)
        theme_color_maps[theme] = color_tokens
        values, theme_colors = base_values(blocks, theme)
        theme_shadows = themed_variable_names(blocks, theme, '--shadow-')
        shared_scopes.append(values)
        found_colors = {name[len('--color-'):]: values[name] for name in theme_colors}
        found_shadows = {name[2:]: values[name] for name in theme_shadows}
        effective_shadows = {name[2:]: val for name, val in values.items() if name.startswith('--shadow-')}
        check(f'{theme}: CSS 颜色与 JSON 完全一致', found_colors == color_tokens)
        check(f'{theme}: CSS 阴影与 JSON 完全一致',
              found_shadows == shadow_tokens and effective_shadows == shadow_tokens)
        if theme == 'light':
            check('light: 默认 :root 颜色与阴影与 light 一致',
                  all(root_values.get('--color-' + k) == v for k, v in color_tokens.items())
                  and all(root_values.get('--' + k) == v for k, v in shadow_tokens.items()))
        for key, value in color_tokens.items():
            check(f'{theme}.{key} 为 HEX/HEX8', isinstance(value, str) and HEX_COLOR_RE.fullmatch(value))
            if theme == 'light':
                check(f'{key} 主规范颜色表一致', f'| `{key}` | `{value}` | `{themes["dark"].get(key)}` |' in spec)
        for key, value in shadow_tokens.items():
            check(f'{theme}.{key} 为非空阴影字符串', isinstance(value, str) and bool(value.strip()))
            if theme == 'light':
                check(f'{key} 主规范阴影表一致', f'| `{key}` | `{value}` | `{themes["dark"].get(key)}` |' in spec)

    media_data = data.get('media')
    check('tokens.json 包含 media 偏好真源', isinstance(media_data, dict))
    media_data = media_data if isinstance(media_data, dict) else {}
    for required_query in ('prefers-reduced-motion: reduce', 'prefers-contrast: more'):
        check(f'media 包含 {required_query}', required_query in media_data and isinstance(media_data[required_query], dict))

    css_media = media_blocks(blocks)
    managed_queries = set(media_data) | {q for q in css_media if q.startswith('prefers-')}
    for query in sorted(managed_queries):
        in_json = query in media_data and isinstance(media_data[query], dict)
        in_css = query in css_media
        check(f'media({query}) JSON 与 CSS 双向存在', in_json and in_css)
        if not (in_json and in_css):
            continue
        entry = media_data[query]
        shared_over = entry.get('shared', {})
        themes_over = entry.get('themes', {})
        check(f'media({query}) shared 键均属于基线 shared',
              isinstance(shared_over, dict) and set(shared_over).issubset(data['shared']))
        check(f'media({query}) themes 结构有效',
              isinstance(themes_over, dict) and set(themes_over).issubset({'light', 'dark'}))
        if isinstance(themes_over, dict):
            for theme, overrides in themes_over.items():
                if theme not in themes or not isinstance(overrides, dict):
                    check(f'media({query}).{theme} 为合法对象', False)
                    continue
                check(f'media({query}).{theme} 键均属于基线主题', set(overrides).issubset(themes[theme]))
                for key, value in overrides.items():
                    if not key.startswith('shadow-'):
                        check(f'media({query}).{theme}.{key} 为 HEX/HEX8',
                              isinstance(value, str) and HEX_COLOR_RE.fullmatch(value))
        inner = css_media[query]
        eff_root, _ = base_values(inner, None)
        eff_light, _ = base_values(inner, 'light')
        eff_dark, _ = base_values(inner, 'dark')
        exp_light = expected_media_css(entry, 'light')
        exp_dark = expected_media_css(entry, 'dark')
        check(f'media({query}) CSS 与 JSON 双向完全一致',
              eff_root == exp_light and eff_light == exp_light and eff_dark == exp_dark)

    more_entry = media_data.get('prefers-contrast: more', {}) if isinstance(media_data.get('prefers-contrast: more'), dict) else {}
    more_themes = more_entry.get('themes', {}) if isinstance(more_entry.get('themes'), dict) else {}
    for theme in ('light', 'dark'):
        base_colors = theme_color_maps[theme]
        more_over = more_themes.get(theme, {}) if isinstance(more_themes.get(theme), dict) else {}
        more_colors = {**base_colors, **{k: v for k, v in more_over.items() if not k.startswith('shadow-')}}
        rows.extend(contrast_rows(theme, base_colors, more_colors))
        check_high_contrast_monotonicity(theme, base_colors, more_colors, check)

    for key, value in data['shared'].items():
        check(f'共享 {key} CSS/JSON一致', all(scope.get('--' + key) == value for scope in shared_scopes))
        check(f'共享 {key} 文档/JSON一致', f'| `{key}` | `{value}` |' in spec)
    sizes = {'control-h': '36px', 'control-h-compact': '32px', 'control-h-touch': '44px',
             'table-row-h': '40px', 'radius-control': '8px', 'radius-card': '12px',
             'font-size-body': '0.875rem', 'line-height-body': '1.5714', 'font-size-mobile': '1rem'}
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
    check('SKILL.md 总行数 ≤400', len(skill.splitlines()) <= 400)
    indexed = set(re.findall(r'\breferences/[\w./-]+\.md\b', skill))
    available = {p.relative_to(root).as_posix() for p in (root / 'references').rglob('*.md') if p.is_file()}
    check('SKILL.md 索引六份专项参考', indexed.issuperset(REFERENCE_FILES))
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

    def skills_dir_entry(path):
        return path == './skills/' and (root / path / 'frontend-standard/SKILL.md').is_file()

    def market_root_entry(path):
        return (path in ('.', './')
                and (root / path / 'SKILL.md').is_file()
                and (root / path / 'skills/frontend-standard/SKILL.md').is_file())

    root_skill_path = root / 'SKILL.md'
    root_meta = skill_metadata(root_skill_path.read_text(encoding='utf-8')) if root_skill_path.is_file() else {}
    entry_path = root / 'skills/frontend-standard/SKILL.md'
    entry_text = entry_path.read_text(encoding='utf-8') if entry_path.is_file() else ''
    entry_meta = skill_metadata(entry_text)
    check('插件桥接入口名称与描述', entry_meta.get('name') == 'frontend-standard' and entry_meta.get('description'))
    check('插件桥接入口 frontmatter 与根 SKILL.md 一致',
          bool(root_meta)
          and entry_meta.get('name') == root_meta.get('name')
          and entry_meta.get('description') == root_meta.get('description'))
    check('插件桥接入口链接到根 SKILL.md',
          '](../../SKILL.md)' in entry_text and (entry_path.parent / '../../SKILL.md').is_file())
    skills_root = root / 'skills'
    skill_entries = ({p.relative_to(root).as_posix() for p in skills_root.rglob('SKILL.md') if p.is_file()}
                     if skills_root.is_dir() else set())
    check('skills/ 目录仅含唯一桥接入口', skill_entries == {'skills/frontend-standard/SKILL.md'})
    manifest_path = root / 'MANIFEST.sha256'
    manifest_lines = manifest_path.read_text(encoding='utf-8').splitlines() if manifest_path.is_file() else []
    check('插件桥接入口不进入分发清单',
          'skills/frontend-standard/SKILL.md' not in DISTRIBUTION_FILES
          and not any(line.endswith('  skills/frontend-standard/SKILL.md') for line in manifest_lines))

    claude_name = '.claude-plugin/plugin.json'
    claude = manifest(claude_name)
    keywords = claude.get('keywords')
    check(f'{claude_name} 插件字段', identity(claude) and required_strings(claude, ['homepage', 'repository'])
          and isinstance(keywords, list) and keywords and all(isinstance(k, str) and k.strip() for k in keywords))
    check(f'{claude_name} skills 指向 ./skills/ 避免重复注册', skills_dir_entry(claude.get('skills')))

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
    check(f'{market_name} source 指向仓库根目录入口', isinstance(source, dict)
          and source.get('source') == 'local' and market_root_entry(source.get('path')))
    check(f'{market_name} policy 安装策略', isinstance(policy, dict)
          and policy.get('installation') == 'AVAILABLE' and policy.get('authentication') == 'ON_INSTALL')


PRIVATE_DOMAINS = re.compile(r'(?i)\b(?:[a-z0-9-]+\.)+(?:local|internal|corp|lan|intranet|ts\.net|home\.arpa)\b')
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
PRIVATE_NETWORKS = tuple(map(ipaddress.ip_network, ('10.0.0.0/8', '100.64.0.0/10', '172.16.0.0/12', '192.168.0.0/16')))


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
        'method': (
            'WCAG 2.x sRGB 相对亮度（线性化阈值0.04045，(L亮+0.05)/(L暗+0.05)）与 '
            'W3 APCA (0.0.98G-4g) 双指标校验；不透明组合；未四舍五入值用于判定'
        ),
        'scope': '计划中合法 token 组合（含 prefers-contrast: more 高对比覆盖），不检查 DOM、真实背景叠加、焦点几何、屏幕阅读器或整站合规',
        'contrastTests': len(rows),
        'contrastPass': sum(row['pass'] for row in rows),
        'structuralChecks': len(checks),
        'structuralPass': sum(item['pass'] for item in checks),
        'results': rows,
        'checks': checks,
        'exclusions': [
            '真正禁用控件 disabled-*',
            '仅装饰 border / code-border / ai-border',
            '遮罩 overlay 与其下方任意图片',
            '图表任意两类颜色之间',
            '产品后续自定义品牌资源/覆盖（需另行运行 --brand 校验）',
        ],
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
    results = report['results']
    default_text_min = min(r['ratio'] for r in results if r['mode'] == 'default' and r['required'] == 4.5)
    default_ui_min = min(r['ratio'] for r in results if r['mode'] == 'default' and r['required'] == 3)
    more_min = min(r['ratio'] for r in results if r['mode'] == 'prefers-contrast: more')
    apca_body_min = min(abs(r['apcaLc']) for r in results if r['apcaRequired'] == 75)
    apca_ui_min = min(abs(r['apcaLc']) for r in results if r['apcaRequired'] == 60)
    apca_placeholder_min = min(abs(r['apcaLc']) for r in results if r['apcaRequired'] == 45)
    md = f'''# 颜色与文件一致性校验结果

版本{version} · {date}（Asia/Shanghai，UTC+8）

复现：`python3 validate.py`（Python 3 标准库，无第三方依赖）。

- 颜色组合：{report['contrastPass']}/{report["contrastTests"]} 通过（含 default 与 prefers-contrast: more）。
- 结构与一致性断言：{report['structuralPass']}/{report["structuralChecks"]} 通过。
- WCAG 2.x 实测下限：默认文字 {default_text_min:.4f}:1（≥4.5:1）；默认非文本 {default_ui_min:.4f}:1（≥3:1）；高对比轮廓 {more_min:.4f}:1（≥4.5:1）。
- W3 APCA (`0.0.98G-4g`) 实测 `|Lc|` 下限：常规正文 {apca_body_min:.1f} Lc（≥75）；次要/链接/按钮/标签 {apca_ui_min:.1f} Lc（≥60）；占位文字 {apca_placeholder_min:.1f} Lc（≥45）。
- 方法：{report['method']}。
- 范围：{report['scope']}。不宣称整站无障碍认证。

## 光学色板 2.0 关键组合双指标实算

| 主题 | 模式 | 组合 | WCAG 2.x | APCA Lc | 门槛（WCAG / APCA） | 结果 |
|---|---|---|---|---|---|---|
'''
    key_combinations = [
        ('border', 'surface', 3, None, 'default'),
        ('control-border', 'surface', 3, None, 'default'),
        ('control-border', 'surface-active', 3, None, 'default'),
        ('control-border-hover', 'surface', 3, None, 'default'),
        ('danger-border', 'surface', 3, None, 'default'),
        ('text', 'surface', 4.5, 75, 'default'),
        ('text', 'surface-active', 4.5, 75, 'default'),
        ('text-muted', 'surface-active', 4.5, 60, 'default'),
        ('text-placeholder', 'surface-active', 4.5, 45, 'default'),
        ('link', 'surface-active', 4.5, 60, 'default'),
        ('primary-fg', 'primary', 4.5, 60, 'default'),
        ('primary', 'surface-elevated', 3, None, 'default'),
        ('danger-fg', 'danger', 4.5, 60, 'default'),
        ('danger', 'surface-elevated', 3, None, 'default'),
        ('selected-fg', 'selected-bg', 4.5, 60, 'default'),
        ('text', 'selected-bg', 4.5, 75, 'default'),
        ('text-muted', 'selected-bg', 4.5, 60, 'default'),
        ('ai-text', 'ai-subtle', 4.5, 60, 'default'),
        ('text', 'code-bg', 4.5, 75, 'default'),
        ('focus', 'surface', 3, None, 'default'),
        ('control-border', 'surface', 4.5, None, 'prefers-contrast: more'),
        ('control-border-hover', 'surface', 4.5, None, 'prefers-contrast: more'),
        ('control-border-active', 'surface', 4.5, None, 'prefers-contrast: more'),
    ]
    more_themes = data.get('media', {}).get('prefers-contrast: more', {}).get('themes', {})
    for theme in ('light', 'dark'):
        base_colors, _ = split_theme_tokens(data['themes'][theme])
        more_colors = {**base_colors, **more_themes.get(theme, {})}
        for fg, bg, minimum, apca_min, mode in key_combinations:
            palette = more_colors if mode == 'prefers-contrast: more' else base_colors
            ratio = contrast(palette[fg], palette[bg])
            lc = apca_contrast(palette[fg], palette[bg])
            apca_label = f'≥{apca_min}' if apca_min is not None else '观测'
            passed = (ratio + 1e-10 >= minimum) and (apca_min is None or abs(lc) + 1e-10 >= apca_min)
            result = '装饰线，不充当必要轮廓' if fg == 'border' else ('通过' if passed else '失败')
            md += f'| {theme} | {mode} | {fg} / {bg} | {ratio:.4f}:1 | {lc:+.1f} Lc | ≥{minimum}:1 / {apca_label} | {result} |\n'
    md += '''
## 2.0 修订说明

1. 光学色板精修：将 `control-border` 收敛至浅 `3.85:1` / 深 `3.87:1` 甜区（对 `surface-active` 仍 ≥3.0:1），将高对比留给 `hover` 与 `prefers-contrast: more`（三态严格单调递增、零色相漂移）。
2. 深色表面阶与按钮极性统一：深色表面建立 `bg #0B1120 → surface #131C2E → surface-elevated #1A263D` 三级景深，拉大 `surface-hover → surface-active` 亮度步进；深色实心主/危/成功/信息按钮统一纯白文字且对 `surface` 与 `surface-elevated` 均满足非文本 ≥3.0:1（免灰边补丁），深色悬停统一朝提亮方向演进。
3. 语义令牌与单一真源扩展：100% 保留 v1.1 全部 52 个颜色键与共享键，新增 11 个语义色（`surface-subtle`、`surface-elevated`、`text-placeholder`、`danger-border`、`code-bg/border`、`skeleton-bg/highlight`、`ai-subtle/border/text`）、分主题阴影（`shadow-card/sm/overlay`）、4 个动效令牌与 `media` 偏好真源；`font-mono` 修正字体栈顺序，字号/行高升级为 `rem` 与无单位数值。
4. 双指标与品牌覆写校验：升级为 WCAG 2.x + W3 APCA (`0.0.98G-4g`) 双指标引擎（382 组含 `prefers-contrast: more`），并新增 `python3 validate.py --brand <path>` 支持对自定义覆写 CSS/JSON 执行只读全套校验。

## 校验边界

禁用项为规范例外，不作为通过组合；装饰分割线（`border` / `code-border` / `ai-border`）、遮罩叠加、图表色两两对比不被泛化认证。项目品牌覆盖须使用 `python3 validate.py --brand <path>` 单独实算。实际组件仍需检查可见轮廓、字号、层叠、键盘和读屏。全部合法组合实数和每项文件断言见 validation-results.json。
'''
    return md


def _check_balanced_css(css):
    if re.search(r'/\*(?![\s\S]*?\*/)', css):
        raise ValueError('品牌 CSS 存在未闭合的注释')
    stripped = re.sub(r'/\*[\s\S]*?\*/', '', css)
    depth = 0
    pos = 0
    for token in re.finditer(r""""(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|[{};]""", stripped):
        ch = token[0]
        if ch == '{':
            if depth == 0 and not stripped[pos:token.start()].strip():
                raise ValueError('品牌 CSS 存在空选择器')
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth < 0:
                raise ValueError('品牌 CSS 花括号不匹配')
            if depth == 0:
                pos = token.end()
        elif ch == ';' and depth == 0:
            stmt = stripped[pos:token.start()].strip()
            if stmt and not stmt.startswith('@'):
                raise ValueError('品牌 CSS 存在未包裹在规则块中的声明')
            pos = token.end()
    if depth != 0:
        raise ValueError('品牌 CSS 花括号未闭合')
    if stripped[pos:].strip():
        raise ValueError('品牌 CSS 存在无效顶层语法')
    return stripped


def _brand_selector_target(selector):
    clean = selector.strip()
    if BRAND_ROOT_SELECTOR.fullmatch(clean):
        spec = (1, 0) if clean.lower() == ':root' else (0, 1)
        return 'light', False, spec
    matched = BRAND_THEME_SELECTOR.fullmatch(clean)
    if matched:
        theme = (matched[1] or matched[2] or matched[3]).lower()
        lower = clean.lower()
        if lower.startswith(':root'):
            spec = (2, 0)
        elif lower.startswith('html'):
            spec = (1, 1)
        else:
            spec = (1, 0)
        return theme, True, spec
    return None


def _extract_brand_css_colors(blocks):
    result = {'light': {}, 'dark': {}}
    priorities = {'light': {}, 'dark': {}}
    statements = r'''(?:[^;"']|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')+'''
    for selectors, body in blocks:
        targets = [t for selector in selectors if (t := _brand_selector_target(selector)) is not None]
        if not targets:
            continue
        for statement in re.findall(statements, body):
            name, colon, value = statement.strip().partition(':')
            name = name.rstrip()
            if not colon or not name.startswith('--color-'):
                continue
            key = name[len('--color-'):]
            important = re.search(r'!\s*important\s*$', value, re.I)
            clean_val = (value[:important.start()] if important else value).strip()
            for theme, themed, spec in targets:
                priority = (bool(important), themed, spec)
                if priority >= priorities[theme].get(key, (False, False, (0, 0))):
                    result[theme][key] = clean_val
                    priorities[theme][key] = priority
    return result


def _parse_brand_json_section(section, label):
    if not isinstance(section, dict):
        raise ValueError(f'品牌 JSON 的 {label} 必须为对象')
    unknown = set(section) - {'light', 'dark'}
    if unknown:
        raise ValueError(f'品牌 JSON 的 {label} 包含不支持的主题键：{", ".join(sorted(unknown))}')
    parsed = {'light': {}, 'dark': {}}
    for theme in ('light', 'dark'):
        if theme not in section:
            continue
        theme_map = section[theme]
        if not isinstance(theme_map, dict):
            raise ValueError(f'品牌 JSON 的 {label}.{theme} 必须为对象')
        for raw_key, value in theme_map.items():
            if not isinstance(raw_key, str):
                raise ValueError(f'品牌 JSON 的 {label}.{theme} 包含非字符串键')
            key = raw_key[len('--color-'):] if raw_key.startswith('--color-') else raw_key
            if key.startswith('shadow-'):
                continue
            parsed[theme][key] = value
    return parsed


def load_brand_overrides(brand_path):
    if not brand_path.exists() or not brand_path.is_file():
        raise ValueError(f'品牌覆写文件不存在或不是常规文件：{brand_path}')
    suffix = brand_path.suffix.lower()
    if suffix not in ('.css', '.json'):
        raise ValueError(f'品牌覆写文件仅支持 .css 或 .json：{brand_path}')
    try:
        text = brand_path.read_text(encoding='utf-8-sig')
    except UnicodeDecodeError as error:
        raise ValueError(f'品牌覆写文件无法按 UTF-8 读取：{error}') from error
    if suffix == '.css':
        stripped = _check_balanced_css(text)
        blocks = list(css_blocks(stripped))
        base_overrides = _extract_brand_css_colors(blocks)
        more_overrides = {'light': {}, 'dark': {}}
        css_media = media_blocks(blocks)
        if 'prefers-contrast: more' in css_media:
            more_overrides = _extract_brand_css_colors(css_media['prefers-contrast: more'])
        return base_overrides, more_overrides
    try:
        raw = json.loads(text)
    except ValueError as error:
        raise ValueError(f'品牌 JSON 解析失败：{error}') from error
    if not isinstance(raw, dict):
        raise ValueError('品牌 JSON 根节点必须为对象')
    if 'themeOverrides' in raw:
        base_overrides = _parse_brand_json_section(raw['themeOverrides'], 'themeOverrides')
    elif 'themes' in raw:
        base_overrides = _parse_brand_json_section(raw['themes'], 'themes')
    elif 'light' in raw or 'dark' in raw:
        base_overrides = _parse_brand_json_section({k: raw[k] for k in ('light', 'dark') if k in raw}, 'root')
    else:
        raise ValueError('品牌 JSON 须包含 themeOverrides、themes 或 light/dark 字段')
    more_overrides = {'light': {}, 'dark': {}}
    if 'media' in raw:
        media_obj = raw['media']
        if not isinstance(media_obj, dict):
            raise ValueError('品牌 JSON 的 media 必须为对象')
        more_block = media_obj.get('prefers-contrast: more')
        if more_block is not None:
            if not isinstance(more_block, dict):
                raise ValueError('品牌 JSON 的 media["prefers-contrast: more"] 必须为对象')
            if 'themes' in more_block:
                more_overrides = _parse_brand_json_section(more_block['themes'], 'media["prefers-contrast: more"].themes')
            elif 'light' in more_block or 'dark' in more_block:
                more_overrides = _parse_brand_json_section(
                    {k: more_block[k] for k in ('light', 'dark') if k in more_block},
                    'media["prefers-contrast: more"]',
                )
    return base_overrides, more_overrides


def validate_brand(root, brand_path, as_json):
    try:
        data = json.loads(read_text(root, 'tokens.json'))
    except (OSError, ValueError) as error:
        raise ValueError(f'无法读取基线 tokens.json：{error}') from error
    base_overrides, more_overrides = load_brand_overrides(brand_path)
    checks = []

    def check(label, ok):
        checks.append({'check': label, 'pass': bool(ok)})

    normalized_base = {'light': {}, 'dark': {}}
    normalized_more = {'light': {}, 'dark': {}}

    def apply_overrides(scope_label, raw_map, target_map, record_map):
        for key, value in raw_map.items():
            pattern = BRAND_HEX8_RE if key == 'overlay' else BRAND_HEX_RE
            valid = isinstance(value, str) and bool(pattern.fullmatch(value))
            expected_fmt = '#RRGGBB 或 #RRGGBBAA' if key == 'overlay' else '#RRGGBB'
            check(f'品牌覆写 {scope_label}.{key} 为合法 sRGB HEX（{expected_fmt}）', valid)
            if valid:
                upper = value.upper()
                record_map[key] = upper
                target_map[key] = upper

    rows = []
    more_media = data.get('media', {}).get('prefers-contrast: more', {}).get('themes', {})
    for theme in ('light', 'dark'):
        base_colors, _ = split_theme_tokens(data['themes'][theme])
        merged_base = dict(base_colors)
        apply_overrides(theme, base_overrides[theme], merged_base, normalized_base[theme])
        merged_more = {**merged_base, **more_media.get(theme, {})}
        apply_overrides(f'prefers-contrast: more.{theme}', more_overrides[theme], merged_more, normalized_more[theme])
        rows.extend(contrast_rows(theme, merged_base, merged_more))
        check_high_contrast_monotonicity(theme, merged_base, merged_more, check)

    failed = [item for item in rows + checks if not item['pass']]
    report = {
        'brandFile': str(brand_path),
        'standardVersion': data['meta']['version'],
        'overrides': {
            'light': normalized_base['light'],
            'dark': normalized_base['dark'],
            'prefersContrastMore': normalized_more,
        },
        'contrastTests': len(rows),
        'contrastPass': sum(row['pass'] for row in rows),
        'structuralChecks': len(checks),
        'structuralPass': sum(item['pass'] for item in checks),
        'pass': not failed,
        'failedCount': len(failed),
        'failed': failed,
        'results': rows,
        'checks': checks,
    }
    if as_json:
        print(json.dumps(report, ensure_ascii=False))
    else:
        summary = {key: report[key] for key in ('brandFile', 'contrastTests', 'contrastPass',
                                                'structuralChecks', 'structuralPass', 'pass')}
        print(json.dumps(summary, ensure_ascii=False))
        if failed:
            print(json.dumps(failed, ensure_ascii=False, indent=2))
    return int(bool(failed))


AUDIT_RULES = {
    'raw-hex-color': ('High', '§3', '颜色值直接写在业务样式中', '改用对应浅深主题的语义颜色变量。'),
    'raw-color-function': ('High', '§3, §14', '颜色函数字面量直接写在业务样式中',
                           '改用对应浅深主题的语义颜色变量。'),
    'tailwind-palette-color': ('High', '§3, §14', '使用了 Tailwind 硬编码内置色板类',
                               '改用 @theme inline 映射的语义颜色类或 CSS 变量。'),
    'hsl-wrap-var': ('Critical', '§3, §14', 'HSL 函数包裹了完整颜色变量', '直接消费 var(--…) 的完整颜色值。'),
    'outline-none-no-focus': ('Critical', '§6, §13', '移除了轮廓且缺少可见键盘焦点',
                              '为同一控件补充 focus-visible 轮廓或焦点环。'),
    'active-scale': ('Medium', '§4, §6', '按下态改变控件尺寸', '移除缩放，使用 active 背景色或边界色。'),
    'placeholder-opacity': ('Medium', '§3, §7', '占位文字叠加透明度', '使用不透明的 --color-text-placeholder。'),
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
COLOR_FUNC = re.compile(
    r'(?<![A-Za-z0-9-])(?:rgba?|hsla?|oklch|oklab)\(\s*(?!from(?:\s|_))(?![^()]*(?<![A-Za-z0-9-])var\()[^()]*\d[^()]*\)',
    re.I,
)
TW_PALETTE_COLOR = re.compile(
    r'^(?:bg|text|border(?:-[trblxyse])?|ring(?:-offset)?|outline|fill|stroke|'
    r'from|via|to|divide|accent|caret|decoration)-'
    r'(?:(?:slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|'
    r'emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)-'
    r'(?:50|[1-9]00|950)|white|black)'
    r'(?:/(?:\d+(?:\.\d+)?|\[[^\]]+\]))?$'
)
CLASS_TOKEN = re.compile(r"""(?:[^\s"'\x60{},()\[\]]+|\[[^\s"'\x60{}\[\]]*\]|\([^\s"'\x60{},()]*\)|[()\[\]])+""")
DECORATIVE_BORDER_CLASS = re.compile(
    r'^border-(?:border|\[\s*var\(\s*--(?:color-)?border\s*(?:,[^\]]+)?\)\s*\]|\(\s*--(?:color-)?border\s*\))$'
)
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
ICON_TARGET_TRIGGER = re.compile(r'^(?:[A-Z][A-Za-z0-9]*Trigger|(?:[A-Z][A-Za-z0-9]*\.)+Trigger)$')
PASCAL_TAG = re.compile(r'<([A-Z][A-Za-z0-9]*(?:\.[A-Z][A-Za-z0-9]*)*)(?=[\s/>])')
ICON_ATTRS = frozenset({
    'classname', 'class', 'size', 'strokewidth', 'stroke-width', 'absolutestrokewidth',
    'stroke', 'fill', 'color', 'aria-hidden', 'width', 'height', 'style',
    'focusable', 'viewbox', 'strokelinecap', 'strokelinejoin', 'stroke-linecap', 'stroke-linejoin',
})
NON_ICON_COMPONENTS = frozenset({'SelectValue', 'Select.Value', 'Slot', 'Outlet'})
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


def hides_outline(prop, value):
    if prop == 'outline':
        return bool(re.match(r'(?:none|hidden|0(?:px)?)(?:\s|!|$)', value, re.I))
    if prop == 'outline-style':
        return bool(re.match(r'(?:none|hidden)(?:\s|!|$)', value, re.I))
    return False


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
            for match in COLOR_FUNC.finditer(paint):
                hit('raw-color-function', value_pos + match.start())
        if prop in ('backdrop-filter', '-webkit-backdrop-filter') and re.search(r'\bblur\(', value, re.I):
            hit('glassmorphism-backdrop', pos)
        for selector in selectors[stack]:
            subject = re.split(r'(?:\s+|[>+~])(?![^()]*\))', selector)[-1]
            if hides_outline(prop, value) and not POINTER_ONLY.search(subject):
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


def opaque_tw_opacity(value):
    return bool(re.fullmatch(r'100|\[(?:1(?:\.0+)?|100%)\]', value.rstrip('!')))


def decorative(value):
    return re.search(r'var\(\s*--(?:color-)?border\s*(?:,|\))', value)


def unwrap_parens(token):
    """只剥离词首/词尾多余的外层括号，保留工具类内部成对的 (...)。"""
    while token.startswith('(') and token.endswith(')'):
        depth = 0
        wrapped = True
        for i, ch in enumerate(token):
            if ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
                if depth == 0 and i < len(token) - 1:
                    wrapped = False
                    break
        if not wrapped or depth != 0:
            break
        token = token[1:-1]
    while token.startswith('(') and token.count('(') > token.count(')'):
        token = token[1:]
    while token.endswith(')') and token.count(')') > token.count('('):
        token = token[:-1]
    return token


def examine_classes(classes, pos, control, row, hit):
    words = [(word.start(), word[0], unwrap_parens(word[0])) for word in CLASS_TOKEN.finditer(classes)]
    # ring 或正宽度 outline 会绘制可见焦点；仅声明颜色、偏移或 0 宽度不能恢复可见焦点。
    size = r'(?:[1-9]\d*(?:\.\d+)?|0?\.\d*[1-9]\d*)'
    width = (rf'(?:{size}|\[(?:(?:length:)?{size}(?:px|rem|em)|length:var\(--[\w-]+\)|var\(--focus-width\))\]|'
             r'\(length:--[\w-]+\))')
    indicator = rf'(?:^|:)focus-visible:!?(?:ring(?:-{width})?|outline(?:-(?:solid|dashed|dotted|double|{width}))?)!?$'
    focus = any(re.search(indicator, utility) for _, _, utility in words)
    placeholder_slash_re = re.compile(
        r'(?:^|:)placeholder:(?:[^:\s]+:)*!?text-'
        r'(?!(?:xs|sm|base|lg|[2-9]?xl)/|\[\d*\.?\d+(?:px|r?em|pt|ch|vh|vw)\]/|\[length:|\(length:)'
        r'[^/\s]+/([^\s!]+)!?$'
    )
    for word_start, raw, utility in words:
        if not utility:
            continue
        start = pos + word_start + raw.find(utility)
        base = utility.rsplit(':', 1)[-1].strip('!')
        if base in ('outline-none', 'outline-hidden') and not focus:
            hit('outline-none-no-focus', start)
        if re.search(r'(?:^|:)active:!?scale-', utility):
            hit('active-scale', start)
        opacity = re.search(r'(?:^|:)placeholder[:-]opacity-(.+)$', utility)
        if opacity and not opaque_tw_opacity(opacity[1]):
            hit('placeholder-opacity', start)
        else:
            slash_opacity = placeholder_slash_re.search(utility)
            if slash_opacity and not opaque_tw_opacity(slash_opacity[1]):
                hit('placeholder-opacity', start)
        if re.fullmatch(r'backdrop-blur(?:-(?!none$|0$)[\w\[\].%-]+)?', base):
            hit('glassmorphism-backdrop', start)
        if control and DECORATIVE_BORDER_CLASS.fullmatch(base.split('/', 1)[0]):
            hit('control-uses-decorative-border', start)
        if row and re.fullmatch(r'h-(?:\d+(?:\.\d+)?|\[\d*\.?\d+(?:px|r?em|pt|ch|vh|vw)\])', base):
            hit('fixed-table-row-height', start)
        if TW_PALETTE_COLOR.fullmatch(base):
            hit('tailwind-palette-color', start)
        if re.search(r'(?:^|:)!?(?:bg|text|border(?:-[trblxyse])?|ring(?:-offset)?|outline|fill|stroke|'
                     r'from|via|to|shadow|divide|accent|caret|decoration)-\[', utility):
            paint = re.sub(CSS_URL, blank, utility, flags=re.I)
            for color in HEX.finditer(paint):
                hit('raw-hex-color', start + color.start())
            for func in COLOR_FUNC.finditer(paint):
                hit('raw-color-function', start + func.start())
        for match in HSL_VAR.finditer(utility):
            hit('hsl-wrap-var', start + match.start(), match[1])
    return focus


def is_icon_attr(name):
    key = name.lstrip(':').lower()
    return key in ICON_ATTRS or key.startswith('data-')


def strip_icon_components(body):
    rest, icons = ICON.subn('', body)
    spans = []
    cursor = 0
    limit = len(rest)
    while match := PASCAL_TAG.search(rest, cursor):
        tag_name = match[1]
        pos = match.end()
        only_icon_attrs = tag_name not in NON_ICON_COMPONENTS
        self_closing = False
        while pos < limit:
            if rest[pos].isspace():
                pos += 1
                continue
            if rest.startswith('/>', pos):
                pos += 2
                self_closing = True
                break
            if rest[pos] == '>':
                pos += 1
                break
            attr = ATTRIBUTE.match(rest, pos)
            if not attr:
                only_icon_attrs = False
                if rest.startswith('{', pos):
                    depth = 1
                    for token in BRACE_TOKEN.finditer(rest, pos + 1, limit):
                        depth += (token[0] == '{') - (token[0] == '}')
                        if not depth:
                            pos = token.end()
                            break
                    if depth:
                        break
                    continue
                break
            if not is_icon_attr(attr[1]):
                only_icon_attrs = False
            pos = attr.end()
            if not attr[0].rstrip().endswith('='):
                continue
            if rest.startswith('{', pos):
                depth = 1
                for token in BRACE_TOKEN.finditer(rest, pos + 1, limit):
                    depth += (token[0] == '{') - (token[0] == '}')
                    if not depth:
                        pos = token.end()
                        break
                if depth:
                    break
            elif quoted := QUOTED_VALUE.match(rest, pos):
                pos = quoted.end()
            elif bare := BARE_ATTRIBUTE.match(rest, pos):
                pos = bare.end()
            else:
                only_icon_attrs = False
                break
        if self_closing and only_icon_attrs:
            spans.append((match.start(), pos))
            icons += 1
        cursor = max(pos, match.end())
    if spans:
        pieces = []
        last = 0
        for left, right in spans:
            pieces.append(rest[last:left])
            last = right
        pieces.append(rest[last:])
        rest = ''.join(pieces)
    return rest, icons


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
        control = bool(CONTROL.search(name) or name in ('secondarybutton', 'selecttrigger')
                       or role in ('checkbox', 'textbox', 'combobox'))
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
                clean = value.strip().strip("\"'")
                if HEX.fullmatch(clean):
                    hit('raw-hex-color', pos + value.index('#'))
                elif COLOR_FUNC.fullmatch(clean):
                    func = COLOR_FUNC.search(value)
                    if func:
                        hit('raw-color-function', pos + func.start())
                for match in HSL_VAR.finditer(value):
                    hit('hsl-wrap-var', pos + match.start(), match[1])
        is_trigger = bool(ICON_TARGET_TRIGGER.fullmatch(tag))
        is_icon_target = name in ('button', 'iconbutton', 'a') or tag == 'Link' or is_trigger
        if not is_icon_target or source[end-2:end] == '/>':
            continue
        if is_trigger and 'asChild' in attrs and attrs['asChild'][0].strip() != 'false':
            continue
        if any(attrs.get(key, ('',))[0].strip().strip('"\'').strip() not in ('', 'null', 'undefined', 'false')
               for key in ('aria-label', 'aria-labelledby', ':aria-label', ':aria-labelledby')):
            continue
        close_match = re.search(rf'</{re.escape(tag)}\s*>', source[end:])
        if close_match is not None:
            body = source[end:end + close_match.start()]
            rest, icons = strip_icon_components(body)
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
        if rule in ('raw-hex-color', 'raw-color-function') and path.name.lower() in ('tokens.css', 'brand-overrides.css'):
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
    mode.add_argument('--brand', type=Path, metavar='PATH', help='只读校验自定义品牌覆写 CSS 或 JSON 与基线合并后的对比度')
    mode.add_argument('--check-manifest', action='store_true', help='只读核对分发文件、清单内容与顺序')
    mode.add_argument('--update-manifest', action='store_true', help='按当前分发文件重新生成 MANIFEST.sha256')
    parser.add_argument('--json', action='store_true', help='以 JSON 输出源码审计或品牌覆写校验结果')
    args = parser.parse_args()
    if args.audit_src is not None:
        try:
            return audit_source(args.audit_src, args.json)
        except (OSError, ValueError) as error:
            parser.error(str(error))
    if args.brand is not None:
        try:
            return validate_brand(args.root, args.brand, args.json)
        except (OSError, ValueError, KeyError, TypeError) as error:
            parser.error(str(error))
    if args.json:
        parser.error('--json 需要配合 --audit-src 或 --brand 使用')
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
