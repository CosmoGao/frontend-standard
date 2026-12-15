"""通过命令行校验真实规范与临时损坏的分发副本。"""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
# 直接运行脚本时，Python 的模块搜索路径从 tests 目录开始。
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from validate import apca_contrast, base_values, contrast, css_blocks

REPORTS = ('VALIDATION.md', 'validation-results.json')


def validate(root, *options):
    return subprocess.run([sys.executable, str(ROOT / 'validate.py'), '--root', str(root), *options],
                          capture_output=True, text=True, encoding='utf-8', check=False)


class RepositoryTests(unittest.TestCase):
    def test_distribution_manifest(self):
        result = validate(ROOT, '--check-manifest')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        names = [line.split('  ')[1] for line in
                 (ROOT / 'MANIFEST.sha256').read_text(encoding='utf-8').splitlines()]
        self.assertEqual(names, [
            'AGENTS.md', 'AI-INSTRUCTIONS.md', 'CHANGELOG.md', 'CHECKLIST.md', 'FRONTEND-SPEC.md',
            'LICENSE', 'README.md', 'SKILL.md', 'VALIDATION.md', 'project-brand.json',
            'references/ai-ux.md', 'references/archetypes-and-theming.md', 'references/code-audit.md',
            'references/motion-and-typography.md', 'references/review-guide.md', 'references/writing-and-craft.md',
            'tokens.css', 'tokens.json', 'validate.py', 'validation-results.json',
        ])

    def test_prefers_more_contrast(self):
        css = (ROOT / 'tokens.css').read_text(encoding='utf-8')
        blocks = list(css_blocks(re.sub(r'/\*[\s\S]*?\*/', '', css)))
        enhanced = []
        for selectors, body in blocks:
            if selectors == ['@media (prefers-contrast: more)']:
                enhanced.extend(css_blocks(body))
            else:
                enhanced.append((selectors, body))

        surfaces = ('bg', 'surface', 'surface-subtle', 'surface-elevated', 'surface-hover', 'surface-active')
        for theme in (None, 'light', 'dark'):
            with self.subTest(theme=theme):
                base, _ = base_values(blocks, theme)
                more, _ = base_values(enhanced, theme)
                self.assertEqual(more['--focus-width'], '3px')
                self.assertEqual(more['--focus-offset'], '2px')
                for surface in surfaces:
                    background = more['--color-' + surface]
                    base_cb = contrast(base['--color-control-border'], base['--color-' + surface])
                    more_cb = contrast(more['--color-control-border'], background)
                    more_hover = contrast(more['--color-control-border-hover'], background)
                    more_active = contrast(more['--color-control-border-active'], background)
                    self.assertGreater(more_cb, base_cb)
                    self.assertGreater(more_hover, more_cb)
                    self.assertGreater(more_active, more_hover)
                    self.assertGreaterEqual(more_cb, 4.5)
                    self.assertGreaterEqual(contrast(more['--color-focus'], background), 3)

    def test_apca_reference_vectors(self):
        vectors = [
            ('#000000', '#FFFFFF', 106.04),
            ('#FFFFFF', '#000000', -107.88),
            ('#888888', '#FFFFFF', 63.06),
            ('#FFFFFF', '#888888', -68.54),
            ('#111111', '#111111', 0.0),
            ('#010101', '#000000', 0.0),
        ]
        for fg, bg, expected in vectors:
            with self.subTest(fg=fg, bg=bg):
                self.assertAlmostEqual(apca_contrast(fg, bg), expected, places=2)

    def test_repository(self):
        result = validate(ROOT, '--no-write')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        counts = json.loads(result.stdout)
        self.assertEqual((counts['contrastPass'], counts['contrastTests']), (382, 382))
        self.assertEqual(counts['structuralPass'], counts['structuralChecks'])
        self.assertGreaterEqual(counts['structuralChecks'], 400)

        data = json.loads((ROOT / 'tokens.json').read_text(encoding='utf-8'))
        self.assertEqual(data['meta']['version'], '2.0')
        self.assertEqual(data['meta']['format'], 'project-semantic-tokens-v2')
        self.assertTrue(data['shared']['font-mono'].startswith('"IBM Plex Mono", ui-monospace'))
        for key in ('duration-slow', 'ease-out', 'ease-in', 'ease-standard'):
            self.assertIn(key, data['shared'])
        for theme in ('light', 'dark'):
            color_keys = {k for k in data['themes'][theme] if not k.startswith('shadow-')}
            shadow_keys = {k for k in data['themes'][theme] if k.startswith('shadow-')}
            self.assertEqual(len(color_keys), 63)
            self.assertEqual(shadow_keys, {'shadow-card', 'shadow-sm', 'shadow-overlay'})

        report = json.loads((ROOT / REPORTS[1]).read_text(encoding='utf-8'))
        self.assertEqual(len(report['results']), 382)
        self.assertEqual({r['mode'] for r in report['results']}, {'default', 'prefers-contrast: more'})
        for row in report['results']:
            for field in ('apcaLc', 'apcaRequired', 'wcagPass', 'apcaPass', 'mode'):
                self.assertIn(field, row)
            self.assertTrue(row['pass'])


class FixtureTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'standard'
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns('.git', '__pycache__'))

    def replace(self, name, old, new):
        path = self.root / name
        text = path.read_text(encoding='utf-8')
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding='utf-8')

    def append(self, name, content):
        with (self.root / name).open('a', encoding='utf-8') as file:
            file.write(content)

    def write_json(self, name, data):
        (self.root / name).write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')

    def passes(self, *flags):
        result = validate(self.root, *flags)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def fails(self, message, *flags):
        result = validate(self.root, '--no-write', *flags)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(message, result.stdout + result.stderr)
        return result

    def test_manifest_update_is_explicit(self):
        manifest = self.root / 'MANIFEST.sha256'
        original = manifest.read_bytes()
        self.append('README.md', '\n文档修订\n')
        self.passes()
        self.fails('MANIFEST.sha256', '--check-manifest')
        self.assertEqual(manifest.read_bytes(), original)
        result = validate(self.root, '--update-manifest')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotEqual(manifest.read_bytes(), original)
        result = validate(self.root, '--check-manifest')
        self.assertEqual(result.returncode, 0, result.stderr)
        updated = manifest.read_bytes()
        (self.root / 'LICENSE').unlink()
        for flag in ('--check-manifest', '--update-manifest'):
            result = validate(self.root, flag)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn('LICENSE', result.stderr)
            self.assertEqual(manifest.read_bytes(), updated)

    def test_manifest_requires_canonical_entries(self):
        manifest = self.root / 'MANIFEST.sha256'
        lines = manifest.read_bytes().splitlines(keepends=True)
        for label, entries in [('缺项', lines[:-1]), ('重复', lines + lines[:1]),
                               ('顺序', list(reversed(lines))),
                               ('多项', lines + [b'0' * 64 + b'  extra.md\n']),
                               ('分隔符', [lines[0].replace(b'  ', b' '), *lines[1:]])]:
            with self.subTest(label=label):
                manifest.write_bytes(b''.join(entries))
                self.fails('MANIFEST.sha256', '--check-manifest')
        manifest.unlink()
        self.fails('MANIFEST.sha256', '--check-manifest')
        self.assertFalse(manifest.exists())

    def test_contrast_thresholds(self):
        data = json.loads((self.root / 'tokens.json').read_text(encoding='utf-8'))
        colors = data['themes']['light']
        colors['text'] = colors['control-border'] = colors['bg']
        # 深色 text-muted 使用旧版 #94A3B8：在 surface 上 WCAG ≥4.5 通过但 APCA <60 失败。
        data['themes']['dark']['text-muted'] = '#94A3B8'
        self.write_json('tokens.json', data)
        result = validate(self.root)
        self.assertEqual(result.returncode, 1, result.stdout)
        report = json.loads((self.root / REPORTS[1]).read_text(encoding='utf-8'))
        failed = {(row['foreground'], row['required']) for row in report['results']
                  if row['theme'] == 'light' and row['mode'] == 'default' and row['background'] == 'bg' and not row['pass']}
        self.assertIn(('text', 4.5), failed)
        self.assertIn(('control-border', 3), failed)
        apca_only = [row for row in report['results']
                     if row['theme'] == 'dark' and row['foreground'] == 'text-muted'
                     and row['background'] == 'surface']
        self.assertEqual(len(apca_only), 1)
        self.assertTrue(apca_only[0]['wcagPass'])
        self.assertFalse(apca_only[0]['apcaPass'])
        self.assertFalse(apca_only[0]['pass'])

    def test_conditional_css_does_not_replace_base(self):
        override = '\n@media (min-width: 1200px) { :root[data-theme="dark"] { --color-bg: black; } }\n'
        self.append('tokens.css', override)
        self.passes('--no-write')
        self.replace('tokens.css', '--color-bg: #0B1120;', '/* --color-bg: #0B1120; */')
        self.fails('dark: CSS 颜色与 JSON 完全一致')

    def test_theme_defined_only_inside_media(self):
        name = 'tokens.css'
        self.replace(name, ':root[data-theme="dark"] {', '@media (min-width: 1200px) {\n:root[data-theme="dark"] {')
        self.append(name, '\n}\n')
        self.fails('dark: CSS 颜色与 JSON 完全一致')

    def test_effective_shared_declaration(self):
        name = 'tokens.css'
        self.append(name, '\n:root { --control-h: 24px; }\n')
        self.fails('共享 control-h CSS/JSON一致')
        self.append(name, ':root { --control-h: 25px; --control-h:36px }\n')
        self.append(name, '@media (min-width: 1200px) { :root { --control-h: 44px; } }\n')
        self.passes('--no-write')
        self.append(name, ':root[data-theme="dark"] { --control-h:24px }\n')
        self.fails('共享 control-h CSS/JSON一致')
        self.append(name, ':root { --control-h: 36px !important; --control-h: 24px; }\n')
        self.passes('--no-write')

    def test_v2_shadows_media_and_monotonicity(self):
        original_css = (self.root / 'tokens.css').read_text(encoding='utf-8')
        original_json = (self.root / 'tokens.json').read_text(encoding='utf-8')

        self.replace('tokens.css', '--shadow-sm: 0 1px 2px #02061766, inset 0 1px 0 #FFFFFF0D;', '--shadow-sm: none;')
        self.fails('dark: CSS 阴影与 JSON 完全一致')
        (self.root / 'tokens.css').write_text(original_css, encoding='utf-8')

        self.replace('tokens.css', '--duration-slow: 0ms;', '')
        self.fails('media(prefers-reduced-motion: reduce) CSS 与 JSON 双向完全一致')
        (self.root / 'tokens.css').write_text(original_css, encoding='utf-8')

        self.append('tokens.css', '\n@media (prefers-contrast: more) { :root[data-theme="dark"] { --color-bg: #000000; } }\n')
        self.fails('media(prefers-contrast: more) CSS 与 JSON 双向完全一致')
        (self.root / 'tokens.css').write_text(original_css, encoding='utf-8')

        # 破坏 prefers-contrast: more 下的单调递增关系（JSON 与 CSS 同步修改）
        self.replace('tokens.css', '--color-control-border-hover: #334155;\n    --color-control-border-active: #0F172A;',
                     '--color-control-border-hover: #475569;\n    --color-control-border-active: #0F172A;')
        data = json.loads(original_json)
        data['media']['prefers-contrast: more']['themes']['light']['control-border-hover'] = '#475569'
        self.write_json('tokens.json', data)
        self.fails('light 高对比 surface: control-border-hover > control-border')
        (self.root / 'tokens.css').write_text(original_css, encoding='utf-8')
        (self.root / 'tokens.json').write_text(original_json, encoding='utf-8')

        data = json.loads(original_json)
        data['shared']['font-size-body'] = '14px'
        self.write_json('tokens.json', data)
        self.fails('基线尺寸 font-size-body')

    def test_metadata_and_deterministic_reports(self):
        data = json.loads((self.root / 'tokens.json').read_text(encoding='utf-8'))
        old_version = data['meta']['version']
        data['meta'].update(version='9.9', date='2030-01-01')
        self.write_json('tokens.json', data)
        self.fails('FRONTEND-SPEC.md 版本与 tokens.json 一致')
        self.replace('FRONTEND-SPEC.md', '版本：' + old_version, '版本：9.9')
        self.passes()
        self.assertIn('版本9.9 · 2030-01-01', (self.root / REPORTS[0]).read_text(encoding='utf-8'))
        before = [(self.root / name).read_bytes() for name in REPORTS]
        self.passes()
        self.assertEqual(before, [(self.root / name).read_bytes() for name in REPORTS])

    def test_no_write_even_when_reports_missing_or_stale(self):
        (self.root / REPORTS[0]).unlink()
        (self.root / REPORTS[1]).write_bytes(b'stale')
        self.passes('--no-write')
        self.append('SKILL.md', '\nreferences/missing.md\n')
        self.fails('references/missing.md 存在且非空')
        self.assertFalse((self.root / REPORTS[0]).exists())
        self.assertEqual((self.root / REPORTS[1]).read_bytes(), b'stale')

    def test_reference_inventory(self):
        self.append('references/orphan.md', '孤立参考\n')
        self.fails('references/orphan.md 在 SKILL.md 中有索引')
        (self.root / 'references/review-guide.md').write_text(' \n', encoding='utf-8')
        self.fails('references/review-guide.md 存在且非空')

    def test_skill_size(self):
        name = 'SKILL.md'
        lines = (self.root / name).read_text(encoding='utf-8').splitlines()
        self.assertLessEqual(len(lines), 400)
        self.append(name, '正文\n' * (400 - len(lines)))
        self.passes('--no-write')
        self.append(name, '正文\n')
        self.fails('SKILL.md 总行数 ≤400')

    def test_invalid_frontmatter(self):
        path = self.root / 'SKILL.md'
        original = path.read_text(encoding='utf-8')
        body = original.split('---\n', 2)[2]
        for description in ['""', '[unfinished', 'nested: value', '"unfinished']:
            with self.subTest(description=description):
                path.write_text(f'---\nname: frontend-standard\ndescription: {description}\n---\n{body}', encoding='utf-8')
                self.fails('SKILL.md YAML frontmatter')
        path.write_text('---\nname: frontend-standard\ndescription: >-\n  设计与审查\n---\n' + body, encoding='utf-8')
        self.passes('--vendor', '--no-write')

    def test_quoted_yaml_comments(self):
        self.replace('SKILL.md', 'name: frontend-standard', 'name: "frontend-standard" # Skill 名称')
        path = self.root / 'SKILL.md'
        original = path.read_text(encoding='utf-8')
        for value in ['" # " # 描述', "' # ' # 描述", '"带\\"引号 # 的描述" # 描述', "'带''引号 # 的描述' # 描述"]:
            with self.subTest(value=value):
                path.write_text(re.sub(r'^description:.*$', lambda _: 'description: ' + value,
                                       original, flags=re.M), encoding='utf-8')
                self.passes('--vendor', '--no-write')
        self.replace('SKILL.md', '"frontend-standard" #', '"frontend-standard#额外内容" #')
        self.fails('SKILL.md YAML frontmatter')

    def test_codex_skill_entry(self):
        entry = self.root / 'skills/frontend-standard/SKILL.md'
        link, = re.findall(r'\]\(([^)]+)\)', entry.read_text(encoding='utf-8'))
        canonical = (entry.parent / link).resolve()
        self.assertEqual(canonical, self.root / 'SKILL.md')
        targets = set(re.findall(r'\]\(([^)]+)\)', canonical.read_text(encoding='utf-8')))
        expected = {'FRONTEND-SPEC.md', 'tokens.json', 'tokens.css', 'CHECKLIST.md'}
        expected.update(p.relative_to(self.root).as_posix() for p in (self.root / 'references').glob('*.md'))
        self.assertTrue(expected <= targets)
        for target in expected:
            self.assertTrue((canonical.parent / target).read_bytes())
        manifest_names = [line.split('  ')[1] for line in
                          (self.root / 'MANIFEST.sha256').read_text(encoding='utf-8').splitlines()]
        self.assertNotIn('skills/frontend-standard/SKILL.md', manifest_names)
        original = entry.read_text(encoding='utf-8')
        self.replace(entry, link, '../SKILL.md')
        self.fails('插件桥接入口链接到根 SKILL.md')
        entry.write_text(original, encoding='utf-8')
        self.replace(entry, 'description: ', 'description: 不同的描述：')
        self.fails('插件桥接入口 frontmatter 与根 SKILL.md 一致')
        entry.write_text(original, encoding='utf-8')
        dup = self.root / 'skills/extra/SKILL.md'
        dup.parent.mkdir(parents=True, exist_ok=True)
        dup.write_text(original, encoding='utf-8')
        self.fails('skills/ 目录仅含唯一桥接入口')
        shutil.rmtree(dup.parent)
        entry.unlink()
        self.fails('插件桥接入口名称与描述')
        self.passes('--vendor', '--no-write')

    def test_plugin_json_and_fields(self):
        for name in ('.claude-plugin/plugin.json', '.agents/plugins/marketplace.json'):
            with self.subTest(name=name):
                path = self.root / name
                original = path.read_bytes()
                data = json.loads(original)
                path.write_bytes(b'{')
                self.fails(name + ' 为有效 JSON 对象')
                if 'plugins' in data:
                    del data['plugins'][0]['category']
                else:
                    del data['repository']
                self.write_json(name, data)
                self.fails(name + ' 插件字段')
                path.write_bytes(original)

    def test_plugin_paths(self):
        claude = json.loads((self.root / '.claude-plugin/plugin.json').read_text(encoding='utf-8'))
        self.assertEqual(claude['skills'], './skills/')
        for bad in ('"./"', '"."', '"references/"'):
            with self.subTest(skills=bad):
                original = (self.root / '.claude-plugin/plugin.json').read_text(encoding='utf-8')
                self.replace('.claude-plugin/plugin.json', '"./skills/"', bad)
                self.fails('skills 指向 ./skills/ 避免重复注册')
                (self.root / '.claude-plugin/plugin.json').write_text(original, encoding='utf-8')
        self.replace('.agents/plugins/marketplace.json', '"path": "."', '"path": ".."')
        self.fails('source 指向仓库根目录入口')

    def test_vendor_checks_core_without_plugin_manifests(self):
        for directory in ('.claude-plugin', '.agents', 'skills'):
            shutil.rmtree(self.root / directory)
        self.passes('--vendor', '--no-write')
        self.fails('.agents/plugins/marketplace.json 为有效 JSON 对象')
        (self.root / 'LICENSE').unlink()
        self.fails('LICENSE 包含标准 Apache License 2.0 标识', '--vendor')
        self.fails('LICENSE 包含标准 Apache License 2.0 标识')

    def test_public_content(self):
        fixture = self.root / '.github/fixture.txt'
        samples = {
            '本机绝对路径': ['/ho' + 'me/demo/src', '/Us' + 'ers/demo/src',
                         'C:' + r'\Users\demo\src', 'file:' + '///demo.txt'],
            '私有域名': ['https://service.' + suffix for suffix in
                     ['local', 'internal', 'corp', 'lan', 'intranet', 'ts.' + 'net', 'home.' + 'arpa']],
            '内网或回环链接': ['[测试](http://' + host + ')' for host in
                           ['10.1.2.3', '100.64.0.1', '100.127.255.254', '172.31.0.10',
                            '192.168.1.1', '127.0.0.1', 'localhost', '[::1]']],
            '疑似密钥': ['ghp_' + 'A' * 36, 'sk-' + 'X' * 32, '-----BEGIN ' + 'RSA PRIVATE KEY-----',
                       'api_key=' + 'X' * 32],
        }
        for label, values in samples.items():
            for value in values:
                with self.subTest(label=label, value_index=values.index(value)):
                    fixture.write_text('一行普通说明\n' + value, encoding='utf-8')
                    result = self.fails('公开安全扫描：' + label, '--vendor')
                    self.assertIn('.github/fixture.txt:2', result.stderr)
                    self.assertNotIn(value, result.stdout + result.stderr)
        fixture.write_text(
            'https://172.15.0.1/\nhttps://172.32.0.1/\n'
            'https://100.63.0.1/\nhttps://100.128.0.1/\n'
            'https://example.ts.network/\nhttps://example.home.arpas/\n',
            encoding='utf-8',
        )
        self.passes('--vendor', '--no-write')

    def test_css_class_is_not_a_secret(self):
        self.append('README.md', '\nmask-linear-from-transparent\n')
        self.passes('--no-write')


class SourceAuditTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.src = self.root / 'app'
        self.src.mkdir()

    def write(self, name, content):
        path = self.src / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')
        return path

    def audit(self, target=None, status=0):
        target = target or self.src
        result = validate(self.root, '--audit-src', str(target), '--json')
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(set(report), {'target', 'filesScanned', 'findingCount', 'suppressedCount', 'findings'})
        self.assertEqual(report['target'], str(target))
        self.assertEqual(report['findingCount'], len(report['findings']))
        return report

    def test_rules_and_locations(self):
        self.write('views/panel.tsx', '''const view = <>
  <Input
    className="border-[var(--color-border)]" />
  <TableRow className="h-[40px]" />
  <Button onClick={() => close()}>
    <CloseIcon />
  </Button>
  <span className="bg-blue-600">标签</span>
</>
''')
        self.write('panel.css', '''.notice {
  color: #aBc;
  background: hsla(var(--color-bg));
  border-color: oklch(0.62 0.21 259);
}
.link:focus { outline: 0; }
@media (hover: hover) {
  .link:active {
    transform: translateX(0) scale(.98);
  }
}
input::placeholder { opacity: .5; }
''')
        self.write('nav.html', '<nav\n  class="backdrop-blur-sm">目录</nav>\n')
        expected = {
            'raw-hex-color': ('panel.css', 2, 'High', '§3'),
            'hsl-wrap-var': ('panel.css', 3, 'Critical', '§3, §14'),
            'raw-color-function': ('panel.css', 4, 'High', '§3, §14'),
            'outline-none-no-focus': ('panel.css', 6, 'Critical', '§6, §13'),
            'active-scale': ('panel.css', 9, 'Medium', '§4, §6'),
            'placeholder-opacity': ('panel.css', 12, 'Medium', '§3, §7'),
            'control-uses-decorative-border': ('views/panel.tsx', 3, 'High', '§3, §6, §7'),
            'fixed-table-row-height': ('views/panel.tsx', 4, 'Medium', '§8'),
            'icon-button-no-label': ('views/panel.tsx', 5, 'Critical', '§6, §13'),
            'tailwind-palette-color': ('views/panel.tsx', 8, 'High', '§3, §14'),
            'glassmorphism-backdrop': ('nav.html', 2, 'High', '§2, §2.3, §9'),
        }
        reference = (ROOT / 'references/code-audit.md').read_text(encoding='utf-8')
        self.assertEqual(set(expected), set(re.findall(r'^\| \x60([\w-]+)\x60 \|', reference, re.M)))
        report = self.audit(status=1)
        self.assertEqual((report['filesScanned'], report['findingCount'], report['suppressedCount']), (3, 11, 0))
        self.assertEqual({f['rule'] for f in report['findings']}, set(expected))
        result = validate(self.root, '--audit-src', str(self.src))
        self.assertEqual(result.returncode, 1)
        for f in report['findings']:
            with self.subTest(rule=f['rule']):
                path, line, severity, sections = expected[f['rule']]
                self.assertEqual((f['path'], f['line'], f['severity'], f['spec']),
                                 (path, line, severity, 'FRONTEND-SPEC.md ' + sections))
                self.assertEqual(f['snippet'], (self.src / path).read_text(encoding='utf-8').splitlines()[line-1].strip())
                self.assertTrue(f['message'] and f['hint'])
                if f['rule'] == 'placeholder-opacity':
                    self.assertIn('--color-text-placeholder', f['hint'])
                self.assertIn('{path}:{line} [{severity}] {rule} ({spec}): {message} — {hint}'.format(**f),
                              result.stdout)
        self.assertIn('扫描 3 个文件，命中 11 条，豁免 0 条', result.stdout)

    def test_compliant_examples(self):
        self.write('panel.scss', '''#abc {
  background: url("sprite.svg#abcdef");
  color: var(--color-text);
  content: "#def";
}
.notice { color: hsl(var(--color-channels)); }
.link:focus, .jump:focus { outline: none; }
.link:focus-visible, .jump:focus-visible { outline: 2px solid var(--color-focus); }
.action { outline: 0; &:focus-visible { outline: 2px solid var(--color-focus); } }
.link:active { background: var(--color-surface-active); }
.link:hover { transform: scale(1); }
input::placeholder { color: var(--color-text-muted); opacity: 1; }
input { border: 1px solid var(--color-control-border); }
input + .divider { border-color: var(--color-border); }
tr { min-height: 40px; }
tr > .icon { height: 16px; }
header { backdrop-filter: none; }
''')
        self.write('tokens.css', ':root { --ink: #123; --color-channels: 200 30% 50%; }')
        self.write('brand-overrides.css', ':root { --brand: #12345678; }')
        self.write('routes.ts', '''const route = "#abc", id = "#abcdef", path = "/panel#12345678";''')
        self.write('page.tsx', '''const view = <>
  <Button className={"focus:outline-none " +
                     "focus-visible:ring-2"} aria-label="关闭"><CloseIcon /></Button>
  <Button aria-labelledby={labelId}><IconClose /></Button>
  <button><svg><path /></svg><span className="sr-only">打开目录</span></button>
  <button>确认 <CheckIcon /></button>
  <button><svg />确认<svg></svg></button>
  <input style={{ outline: "none" }} className="focus-visible:ring-2" />
  <button>{actionLabel}<CheckIcon /></button>
  <tr className="min-h-10"><td className="h-10">内容</td></tr>
  <a id="#abc" href="#123456" className="text-[var(--color-link)]">转到</a>
  <input className="border-[var(--color-control-border)] placeholder:opacity-100" />
  <div className="border-[var(--color-border)] backdrop-blur-none" />
</>''')
        self.assertEqual(self.audit()['findings'], [])

    def test_css_and_utility_variants(self):
        cases = [
            ('a.less', 'textarea, select { border-color: var(--color-border) }', 'control-uses-decorative-border'),
            ('b.vue', '<style>tr:nth-child(2) { height: 40px; }</style>', 'fixed-table-row-height'),
            ('c.svelte', '<button class="active:scale-95">保存</button>', 'active-scale'),
            ('d.html', '<button aria-label=" "><svg><path /></svg></button>', 'icon-button-no-label'),
            ('e.jsx', '<input className="placeholder-opacity-50" />', 'placeholder-opacity'),
            ('f.css', '.panel { -webkit-backdrop-filter: blur(4px); }', 'glassmorphism-backdrop'),
            ('g.tsx', '<input className="outline-none focus-visible:ring-0" />', 'outline-none-no-focus'),
            ('h.ts', "const style = { backgroundColor: '#12345678' };", 'raw-hex-color'),
            ('i.js', "const style = { color: 'hsl(var(--foreground))' };", 'hsl-wrap-var'),
            ('j.html', '<tr style="height: 40px">', 'fixed-table-row-height'),
            ('k.tsx', '<input style={{ borderColor: "var(--color-border)" }} />', 'control-uses-decorative-border'),
            ('l.tsx', '<span className="text-[#123456]" />', 'raw-hex-color'),
            ('m.scss', '.btn { &:active { scale: .98; } }', 'active-scale'),
            ('n.ts', 'export const buttonClasses = cn("rounded", "active:scale-95");', 'active-scale'),
            ('o.tsx', '<tr style={{ height: 40 }} />', 'fixed-table-row-height'),
            ('p.jsx', '<div style={{ backdropFilter: "blur(4px)" }} />', 'glassmorphism-backdrop'),
            ('q.less', '@accent: #abc;', 'raw-hex-color'),
        ]
        for name, content, _ in cases:
            self.write(name, content)
        report = self.audit(status=1)
        self.assertEqual([(f['path'], f['rule']) for f in report['findings']],
                         [(name, rule) for name, _, rule in cases])

    def test_aliases_and_unrelated_focus_indicators(self):
        self.write('theme/tokens.css', ':root { --ink: #abc; --alias: var(--ink); --channels: 20 10% 30%; }')
        self.write('style.css', '''.label { color: hsl(var(--alias)); }
.label { color: hsl(var(--channels)); }
button:focus { outline: none; }
input:focus-visible { box-shadow: 0 0 0 2px var(--color-focus); }
''')
        report = self.audit(status=1)
        self.assertEqual([(f['line'], f['rule']) for f in report['findings']],
                         [(1, 'hsl-wrap-var'), (3, 'outline-none-no-focus')])

    def test_suppressions_are_local_reasoned_comments(self):
        self.write('a.css', '''.a { color: #abc; } /* frontend-standard-ignore: raw-hex-color (色板样本) */
.b { color: #def; }
.c { color: #abc; } /* frontend-standard-ignore: all () */
/* frontend-standard-ignore: all (   ) */
.d { color: #def; }
/* frontend-standard-ignore: raw-hex-color (目录样本) */

.e { color: #def; }
''')
        self.write('b.tsx', '''// frontend-standard-ignore: active-scale, raw-hex-color (样式预览)
const a = <b className="active:scale-95 text-[#fff]" />;
const b = <>
  {/* frontend-standard-ignore: all (预览样本) */}
  <Button><CloseIcon /></Button>
</>;
const note = "// frontend-standard-ignore: all (普通字符串)";
const c = <span className="backdrop-blur" />;
''')
        self.write('c.html', '''<!-- frontend-standard-ignore: all (对照样例) -->
<button><svg /></button>
<input class="outline-none" /> <!-- frontend-standard-ignore: outline-none-no-focus -->
''')
        report = self.audit(status=1)
        self.assertEqual(report['suppressedCount'], 6)
        self.assertEqual([(f['path'], f['line']) for f in report['findings']],
                         [('a.css', 3), ('a.css', 5), ('a.css', 8), ('b.tsx', 8), ('c.html', 3)])

    def test_independent_controls_on_one_line(self):
        self.write('actions.html', '<button><svg /></button><button><svg /></button>')
        self.write('form.ts', 'const classes = clsx("focus:outline-none", "focus-visible:ring-2");')
        report = self.audit(status=1)
        self.assertEqual([(f['rule'], f['path'], f['line']) for f in report['findings']],
                         [('icon-button-no-label', 'actions.html', 1)] * 2)

    def test_focus_resets_require_a_drawn_indicator(self):
        cases = [
            ('width.css', 'button:focus { outline: none }\nbutton:focus-visible { outline-width: 2px }', [1]),
            ('color.html', '<button class="outline-none focus-visible:ring-focus">保存</button>', [1]),
            ('pointer.css', 'button:focus:not(:focus-visible) { outline: none }', []),
            ('split.css', 'button:focus { outline: none }\n'
             'button:focus-visible { outline-style: solid; outline-width: 2px }', []),
            ('ring.html', '<button class="outline-none focus-visible:ring-[2px] focus-visible:ring-focus" />', []),
            ('descendant.css', 'button:not(:focus-visible) input:focus { outline: none }', [1]),
            ('tw4-outline-2.html', '<button class="outline-none focus-visible:outline-2 focus-visible:outline-focus">保存</button>', []),
            ('tw4-outline-1.html', '<button class="outline-none focus-visible:outline-1">保存</button>', []),
            ('tw4-outline-px.html', '<button class="outline-none focus-visible:outline-[2px]">保存</button>', []),
            ('tw4-outline-var.html', '<button class="outline-none focus-visible:outline-[var(--focus-width)]">保存</button>', []),
            ('tw4-outline-len-var.html', '<button class="outline-none focus-visible:outline-[length:var(--focus-width)]">保存</button>', []),
            ('tw4-outline-paren-len.html', '<button class="outline-none focus-visible:outline-(length:--focus-width)">保存</button>', []),
            ('tw4-ring-paren-len.html', '<button class="outline-hidden focus-visible:ring-(length:--focus-width)">保存</button>', []),
            ('tw4-outline-paren-color.html', '<button class="outline-none focus-visible:outline-(--color-focus)">保存</button>', [1]),
            ('tw4-outline-0.html', '<button class="outline-none focus-visible:outline-0">保存</button>', [1]),
            ('tw4-outline-offset.html', '<button class="outline-none focus-visible:outline-offset-2">保存</button>', [1]),
            ('tw4-outline-color.html', '<button class="outline-none focus-visible:outline-focus">保存</button>', [1]),
            ('tw4-hidden-bad.html', '<button class="outline-hidden">保存</button>', [1]),
            ('tw4-hidden-focus.html', '<button class="focus:outline-hidden">保存</button>', [1]),
            ('tw4-hidden-0.html', '<button class="outline-hidden focus-visible:outline-0">保存</button>', [1]),
            ('tw4-hidden-ok.html', '<button class="outline-hidden focus-visible:outline-2 focus-visible:outline-offset-2">保存</button>', []),
            ('css-style-none.css', 'button:focus { outline-style: none; }', [1]),
            ('css-style-hidden.css', 'button { outline-style: hidden; }', [1]),
            ('css-style-ok.css', 'button:focus { outline-style: none; }\nbutton:focus-visible { outline: 2px solid var(--color-focus); }', []),
            ('css-style-split-ok.css', 'button:focus { outline-style: hidden; }\nbutton:focus-visible { outline-style: solid; outline-width: 2px; }', []),
            ('css-style-pointer.css', 'button:focus:not(:focus-visible) { outline-style: none; }', []),
            ('jsx-style-none.tsx', 'const b = <button style={{ outlineStyle: "none" }}>保存</button>;', [1]),
            ('jsx-style-ok.tsx', 'const b = <button style={{ outlineStyle: "none" }} className="focus-visible:outline-2">保存</button>;', []),
        ]
        for name, source, lines in cases:
            with self.subTest(name=name):
                report = self.audit(self.write(name, source), status=int(bool(lines)))
                self.assertEqual([(f['rule'], f['line']) for f in report['findings']],
                                 [('outline-none-no-focus', line) for line in lines])
        # focus-visible:outline-red-500 既不能算有效焦点补偿，又命中硬编码色板
        bad_color = self.write('tw4-outline-palette.html',
                               '<button class="outline-none focus-visible:outline-red-500">保存</button>')
        report = self.audit(bad_color, status=1)
        self.assertEqual({f['rule'] for f in report['findings']}, {'outline-none-no-focus', 'tailwind-palette-color'})

    def test_icon_button_lucide_triggers_and_links(self):
        bad = self.write('bad-icons.tsx', '''export const Bad = () => (
  <div>
    <Button size="icon"><Trash2 /></Button>
    <IconButton><Settings className="h-4 w-4" /></IconButton>
    <DialogTrigger><X className="size-4" /></DialogTrigger>
    <DropdownMenuTrigger><MoreHorizontal size={16} strokeWidth={1.75} aria-hidden="true" data-testid="more" /></DropdownMenuTrigger>
    <PopoverTrigger><Filter color="currentColor" width={16} height={16} style={{ flexShrink: 0 }} /></PopoverTrigger>
    <TooltipTrigger><Info /></TooltipTrigger>
    <SheetTrigger><Menu /></SheetTrigger>
    <AlertDialogTrigger><Trash2 /></AlertDialogTrigger>
    <ContextMenuTrigger><MoreVertical /></ContextMenuTrigger>
    <MenubarTrigger><Menu /></MenubarTrigger>
    <SelectTrigger><ChevronDown /></SelectTrigger>
    <DrawerTrigger><PanelRight /></DrawerTrigger>
    <CustomPanelTrigger><Plus /></CustomPanelTrigger>
    <Dialog.Trigger><X /></Dialog.Trigger>
    <a href="/settings"><Settings /></a>
    <Link href="/profile"><User className="size-4" /></Link>
    <DialogTrigger asChild>
      <Button size="icon"><Trash2 /></Button>
    </DialogTrigger>
    <DialogTrigger asChild={false}><X /></DialogTrigger>
  </div>
);
''')
        report = self.audit(bad, status=1)
        expected_lines = [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 22]
        self.assertEqual([(f['rule'], f['line']) for f in report['findings']],
                         [('icon-button-no-label', line) for line in expected_lines])

        good = self.write('good-icons.tsx', '''export const Good = () => (
  <div>
    <DialogTrigger asChild><Button aria-label="删除"><Trash2 /></Button></DialogTrigger>
    <DropdownMenuTrigger asChild><Button><MoreHorizontal /> 更多</Button></DropdownMenuTrigger>
    <PopoverTrigger aria-label="筛选"><Filter className="size-4" /></PopoverTrigger>
    <TooltipTrigger aria-labelledby={tipId}><Info /></TooltipTrigger>
    <Dialog.Trigger asChild><Button aria-label="关闭"><X /></Button></Dialog.Trigger>
    <Button size="icon"><Trash2 /><span className="sr-only">删除</span></Button>
    <Button><Trash2 /> 删除</Button>
    <Button>{actionLabel}<Trash2 /></Button>
    <a href="/settings" aria-label="系统设置"><Settings /></a>
    <Link href="/settings"><Settings /> 设置</Link>
    <SelectTrigger><SelectValue /></SelectTrigger>
    <SelectTrigger><SelectValue placeholder="请选择" /></SelectTrigger>
    <Button><Avatar src={url} alt="用户" /></Button>
    <Button><FormattedMessage id="action.save" /></Button>
    <Button><CustomSlot {...props} /></Button>
  </div>
);
''')
        self.assertEqual(self.audit(good)['findings'], [])

    def test_raw_color_function_and_tailwind_palette_color(self):
        self.write('tokens.css', ':root { --shadow: 0 2px 6px rgba(15, 23, 42, 0.2); --ink: oklch(0.6 0.2 250); }')
        self.write('brand-overrides.css', ':root { --shadow-sm: 0 1px 2px rgb(15 23 42 / 0.1); }')
        self.write('colors.css', '''.a { color: rgb(15, 23, 42); }
.b { background: rgba(15, 23, 42, 0.5); }
.c { color: hsl(221, 83%, 53%); }
.d { background: hsla(221, 83%, 53%, .5); }
.e { border-color: oklch(0.62 0.21 259); }
.f { color: oklab(0.62 -0.05 -0.15); }
.g { color: hsl(var(--color-text)); }
.h { color: rgb(15, 23, 42); } /* frontend-standard-ignore: raw-color-function (色板演示) */
.ok1 { content: "rgb(15, 23, 42)"; }
.ok2 { color: rgb(var(--rgb-channels) / 0.5); }
.ok3 { color: oklch(from var(--color-primary) l c h / 0.5); }
''')
        self.write('colors.scss', '$accent: oklch(0.6 0.2 250);\n')
        self.write('colors.less', '@accent: rgb(37, 99, 235);\n')
        self.write('colors.tsx', '''const Card = styled.div`
  background: oklab(0.5 -0.1 -0.1);
`;
const obj = { borderColor: 'rgb(10, 20, 30)' };
const cls = cn("bg-[rgb(15,23,42)]", "text-[hsl(221,83%,53%)]");
const view = <>
  <div style={{ color: 'rgba(15, 23, 42, 0.8)' }} />
  <div className="bg-[oklch(0.62_0.21_259)] bg-[rgb(15,23,42)] bg-[rgba(15,23,42,0.5)] text-[hsl(221,83%,53%)] shadow-[0_4px_12px_rgba(15,23,42,0.15)]" />
  <div className="bg-blue-600 text-slate-500 border-gray-200 dark:bg-slate-900 hover:text-red-500 bg-slate-900/80" />
  <div className="bg-white text-black ring-emerald-500 outline-amber-400 fill-rose-500 stroke-cyan-600" />
  <div className="from-indigo-500 via-violet-500 to-fuchsia-500 divide-zinc-200 accent-teal-600 caret-sky-500 decoration-orange-500" />
  <div className="border-b-stone-300 text-neutral-950 bg-lime-50 bg-yellow-300 bg-green-700 bg-purple-800 text-pink-400" />
  {/* frontend-standard-ignore: tailwind-palette-color (文档色卡样本) */}
  <div className="bg-blue-600 text-white" />
  <div className="bg-transparent text-current border-inherit bg-surface text-muted-foreground border-control ring-[var(--color-focus)] text-sm divide-y decoration-2 from-0%" />
</>;
''')
        report = self.audit(status=1)
        self.assertEqual(report['suppressedCount'], 3)
        by_file = {}
        for f in report['findings']:
            by_file.setdefault(f['path'], []).append((f['line'], f['rule']))
        self.assertEqual(by_file['colors.css'], [
            (1, 'raw-color-function'),
            (2, 'raw-color-function'),
            (3, 'raw-color-function'),
            (4, 'raw-color-function'),
            (5, 'raw-color-function'),
            (6, 'raw-color-function'),
            (7, 'hsl-wrap-var'),
        ])
        self.assertEqual(by_file['colors.scss'], [(1, 'raw-color-function')])
        self.assertEqual(by_file['colors.less'], [(1, 'raw-color-function')])
        self.assertEqual(by_file['colors.tsx'], [
            (2, 'raw-color-function'),
            (4, 'raw-color-function'),
            (5, 'raw-color-function'),
            (5, 'raw-color-function'),
            (7, 'raw-color-function'),
            *[(8, 'raw-color-function')] * 5,
            *[(9, 'tailwind-palette-color')] * 6,
            *[(10, 'tailwind-palette-color')] * 6,
            *[(11, 'tailwind-palette-color')] * 7,
            *[(12, 'tailwind-palette-color')] * 7,
        ])
        self.assertNotIn('tokens.css', by_file)
        self.assertNotIn('brand-overrides.css', by_file)

    def test_placeholder_slash_opacity_and_border_alias(self):
        bad_ph = self.write('placeholder.tsx', '''const view = <>
  <input className="placeholder:text-muted-foreground/50" />
  <input className="placeholder:text-[var(--color-text-placeholder)]/60" />
  <input className="dark:placeholder:text-text-placeholder/[0.5]" />
  <input className="placeholder:text-slate-400/70" />
  <input className="placeholder:text-text-placeholder/100 placeholder:text-text-placeholder/[1] placeholder:text-text-placeholder/[100%]" />
  <input className="placeholder:text-sm/6 placeholder:text-[14px]/5 placeholder:text-text-placeholder" />
</>;
''')
        ph_report = self.audit(bad_ph, status=1)
        self.assertEqual([(f['line'], f['rule']) for f in ph_report['findings']], [
            (2, 'placeholder-opacity'),
            (3, 'placeholder-opacity'),
            (4, 'placeholder-opacity'),
            (5, 'placeholder-opacity'),
            (5, 'tailwind-palette-color'),
        ])

        border_css = self.write('control-border.css', '''input { border: 1px solid var(--border); }
.secondary-button { border-color: var(--border); }
input.ok { border-width: var(--border-width); border-color: var(--color-control-border); }
.divider { border-bottom: 1px solid var(--border); }
''')
        border_tsx = self.write('control-border.tsx', '''const view = <>
  <Input className="border-[var(--border)]" />
  <input style={{ borderColor: "var(--border)" }} />
  <Input className="border-(--border)" />
  <Input className="border-(--color-border)" />
  <Input className="border-[var(--border,var(--color-border))]" />
  <div className="border-[var(--border)] border-(--border)" />
  <Input className="border-[var(--color-control-border)] border-(--color-control-border)" />
</>;
''')
        self.assertEqual([(f['line'], f['rule']) for f in self.audit(border_css, status=1)['findings']], [
            (1, 'control-uses-decorative-border'),
            (2, 'control-uses-decorative-border'),
        ])
        self.assertEqual([(f['line'], f['rule']) for f in self.audit(border_tsx, status=1)['findings']], [
            (2, 'control-uses-decorative-border'),
            (3, 'control-uses-decorative-border'),
            (4, 'control-uses-decorative-border'),
            (5, 'control-uses-decorative-border'),
            (6, 'control-uses-decorative-border'),
        ])

    def test_jsx_in_attribute_expressions(self):
        path = self.write('panel.tsx', '''const view = <Layout side={<Panel footer={
  <Button><CloseIcon /></Button>
} />} note={'<button><CloseIcon /></button>'}
  header={<button aria-label="关闭"><CloseIcon /></button>} />;
const icon = <button><svg /></button>;
''')
        self.assertEqual([(f['rule'], f['line']) for f in self.audit(path, status=1)['findings']],
                         [('icon-button-no-label', 2), ('icon-button-no-label', 5)])

    def test_jsx_text_quotes_and_script_strings(self):
        cases = [
            ("export const Panel = <section>\n  <p>Don't forget to save.</p>\n"
             "  <button><CloseIcon /></button>\n  <p>We'll keep the draft.</p>\n</section>;", [3]),
            ("""const panel = <>"Close <button><CloseIcon /></button> now"</>;""", [1]),
            ("""const panel = <Panel footer={<>Don't <button><CloseIcon /></button> forget</>} />;
const example = "<button><CloseIcon /></button>";
const label = <button><CloseIcon />We'll save</button>;""", [1]),
            ("""const panel = <main>{'<button><CloseIcon /></button>'}
  {enabled && <button><CloseIcon /></button>}
</main>;""", [2]),
        ]
        for source, lines in cases:
            with self.subTest(source=source):
                report = self.audit(self.write('panel.tsx', source), status=1)
                self.assertEqual([(f['rule'], f['line']) for f in report['findings']],
                                 [('icon-button-no-label', line) for line in lines])

    def test_quoted_palette_keys(self):
        path = self.write('tailwind.config.ts', '''export default { theme: { extend: { colors: {
  'primary-foreground': 'hsl(var(--color-text))',
  "secondary-foreground": "hsla(var(--color-text-muted))",
  primary: 'hsl(var(--color-bg))',
  'foreground': 'var(--color-text)',
} } } };
const caption = {"title": "hsl(var(--color-text))"};
const sample = "'primary-foreground': 'hsl(var(--color-text))'";
''')
        report = self.audit(path, status=1)
        self.assertEqual([(f['rule'], f['line']) for f in report['findings']],
                         [('hsl-wrap-var', 2), ('hsl-wrap-var', 3), ('hsl-wrap-var', 4)])

    def test_script_comments_in_html(self):
        path = self.write('page.html', '''<script>
// frontend-standard-ignore: raw-hex-color (色卡样本)
const swatch = { color: "#abc" };
const note = "// frontend-standard-ignore: all (普通字符串)";
const accent = { color: "#def" };
</script>
<p>// frontend-standard-ignore: all (页面文字)</p>
<input class="outline-none" />
''')
        report = self.audit(path, status=1)
        self.assertEqual(report['suppressedCount'], 1)
        self.assertEqual([(f['rule'], f['line']) for f in report['findings']],
                         [('raw-hex-color', 5), ('outline-none-no-focus', 8)])

    def test_nested_control_selector(self):
        path = self.write('field.scss', '''input, textarea {
  &:focus { border-color: var(--color-border) }
  & + .divider { border-color: var(--color-border) }
}''')
        self.assertEqual([(f['rule'], f['line']) for f in self.audit(path, status=1)['findings']],
                         [('control-uses-decorative-border', 2)])

    def test_style_templates_and_display_text(self):
        self.write('styles.tsx', 'const Label = styled.span`\n  color: #abc;\n`;\n'
                   'const description = "styled.span`color: #fff;`";')
        self.write('caption.css', '''.example::after {
  content: "hsl(var(--color-text))";
  color: hsl(var(--color-text));
}''')
        self.write('theme.ts', 'const caption = { title: "hsl(var(--color-text))" };\n'
                   'const ink = "hsl(var(--color-text))";')
        self.assertEqual([(f['path'], f['rule'], f['line']) for f in self.audit(status=1)['findings']],
                         [('caption.css', 'hsl-wrap-var', 3), ('styles.tsx', 'raw-hex-color', 2),
                          ('theme.ts', 'hsl-wrap-var', 2)])

    def test_pruning_and_supported_extensions(self):
        for directory in ('.git', 'node_modules', 'dist', 'build', '.next', '.nuxt', '.venv', 'venv',
                          '__pycache__', 'coverage', 'docs/frontend-standard'):
            self.write(directory + '/nested/bad.css', '.x { color: #bad; }')
        for ext in ('svg', 'md', 'json', 'py'):
            self.write('file.' + ext, '.x { color: #bad; }')
        self.write('tokens.json', '{"ink":"#abc"}')
        self.write('docs/guide.css', 'p { color: var(--color-text); }')
        self.assertEqual(self.audit()['filesScanned'], 1)

    def test_audit_read_only_and_errors(self):
        file = self.write('sample.css', '.sample { color: #abcdef; }\n')
        script = self.root / 'validate.py'
        shutil.copyfile(ROOT / 'validate.py', script)
        for name in REPORTS:
            (self.root / name).write_bytes(b'stale')

        def snapshot():
            return {p.relative_to(self.root): (p.read_bytes(), p.stat().st_mtime_ns)
                    for p in self.root.rglob('*') if p.is_file()}

        before = snapshot()
        report = self.audit(file, status=1)
        self.assertEqual((report['filesScanned'], report['findings'][0]['path']), (1, file.name))
        self.assertEqual(report['findings'], self.audit(status=1)['findings'])
        default_root = subprocess.run([sys.executable, str(script), '--audit-src', 'app', '--json'],
                                      cwd=self.root, capture_output=True, text=True, check=False)
        self.assertEqual(default_root.returncode, 1, default_root.stderr)
        self.assertEqual(report['findings'], json.loads(default_root.stdout)['findings'])
        self.assertEqual(before, snapshot())
        file.write_text('/* frontend-standard-ignore: all (色卡) */\n.x { color: #abc; }', encoding='utf-8')
        before = snapshot()
        self.assertEqual(self.audit(file)['suppressedCount'], 1)
        for flags in [('--audit-src', str(self.root / 'missing')), ('--audit-src',), ('--json',)]:
            result = validate(self.root, *flags)
            self.assertEqual(result.returncode, 2)
            self.assertTrue(result.stderr)
            self.assertFalse(result.stdout)
        self.assertEqual(before, snapshot())


class BrandOverrideTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)
        self.root = self.tmp / 'standard'
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns('.git', '__pycache__'))

    def write(self, name, content):
        path = self.tmp / name
        path.write_text(content, encoding='utf-8')
        return path

    def run_brand(self, path, *extra):
        return validate(self.root, '--brand', str(path), *extra)

    def test_valid_css_overrides_all_selector_forms(self):
        css = self.write('brand-overrides.css', '''
/* 业务品牌覆写示例 */
:root {
  --color-primary: #1d4ed8;
  --color-primary-hover: #1e40af;
  --color-primary-active: #1e3a8a;
  --radius-control: 6px;
}
html[data-theme="light"] {
  --color-link: #1d4ed8;
}
[data-theme="dark"] {
  --color-primary: #2968ee;
  --color-primary-hover: #2f6df1;
  --color-primary-active: #2c6bef;
}
:root[data-theme='dark'] {
  --color-link: #93c5fd;
}
@media (prefers-contrast: more) {
  :root, [data-theme="light"] {
    --color-control-border: #334155;
    --color-control-border-hover: #1e293b;
    --color-control-border-active: #0f172a;
  }
  html[data-theme=dark] {
    --color-control-border: #9fb0c4;
    --color-control-border-hover: #cbd5e1;
    --color-control-border-active: #f8fafc;
  }
}
''')
        result = self.run_brand(css, '--json')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertTrue(report['pass'])
        self.assertEqual((report['contrastPass'], report['contrastTests']), (382, 382))
        self.assertEqual(report['overrides']['light']['primary'], '#1D4ED8')
        self.assertEqual(report['overrides']['light']['link'], '#1D4ED8')
        self.assertEqual(report['overrides']['dark']['primary'], '#2968EE')
        self.assertEqual(report['overrides']['dark']['link'], '#93C5FD')
        self.assertEqual(report['overrides']['prefersContrastMore']['light']['control-border'], '#334155')
        self.assertEqual(report['overrides']['prefersContrastMore']['dark']['control-border-active'], '#F8FAFC')

        plain = self.run_brand(css)
        self.assertEqual(plain.returncode, 0, plain.stdout + plain.stderr)
        self.assertTrue(json.loads(plain.stdout)['pass'])

    def test_valid_json_shapes(self):
        cases = [
            ('project-brand.json', ROOT / 'project-brand.json'),
            ('theme-overrides.json', self.write('theme-overrides.json', json.dumps({
                'themeOverrides': {
                    'light': {'primary': '#1d4ed8', 'link': '#1d4ed8'},
                    'dark': {'primary': '#2968ee'},
                },
            }))),
            ('direct.json', self.write('direct.json', json.dumps({
                'light': {'primary': '#1D4ED8'},
                'dark': {'link': '#93C5FD'},
            }))),
            ('themes-wrapper.json', self.write('themes-wrapper.json', json.dumps({
                'themes': {'light': {'primary': '#1D4ED8'}, 'dark': {'primary': '#2968EE'}},
                'media': {
                    'prefers-contrast: more': {
                        'themes': {
                            'light': {'control-border': '#334155', 'control-border-hover': '#1E293B', 'control-border-active': '#0F172A'},
                        },
                    },
                },
            }))),
        ]
        for label, path in cases:
            with self.subTest(label=label):
                result = self.run_brand(path, '--json')
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                report = json.loads(result.stdout)
                self.assertTrue(report['pass'])
                self.assertEqual(report['contrastPass'], 382)

    def test_captures_wcag_apca_and_monotonicity_failures(self):
        # 1) 浅色 WCAG + APCA 同时失败
        bad_light = self.write('bad-light.css', ':root { --color-primary: #93C5FD; }\n')
        res = self.run_brand(bad_light, '--json')
        self.assertEqual(res.returncode, 1)
        report = json.loads(res.stdout)
        self.assertFalse(report['pass'])
        primary_row = next(r for r in report['failed'] if r.get('foreground') == 'primary-fg' and r.get('background') == 'primary')
        self.assertFalse(primary_row['wcagPass'])
        self.assertFalse(primary_row['apcaPass'])

        # 2) 深色 WCAG 通过但 APCA 失败（text-muted 回退到 #94A3B8）
        bad_apca = self.write('bad-apca.css', '[data-theme="dark"] { --color-text-muted: #94A3B8; }\n')
        res = self.run_brand(bad_apca, '--json')
        self.assertEqual(res.returncode, 1)
        report = json.loads(res.stdout)
        self.assertFalse(report['pass'])
        muted_row = next(r for r in report['failed'] if r.get('theme') == 'dark'
                         and r.get('foreground') == 'text-muted' and r.get('background') == 'surface')
        self.assertTrue(muted_row['wcagPass'])
        self.assertFalse(muted_row['apcaPass'])

        # 3) 深色实心主按钮在 surface-elevated 上低于 3:1
        bad_solid = self.write('bad-solid.json', json.dumps({'dark': {'primary': '#1D4ED8'}}))
        res = self.run_brand(bad_solid, '--json')
        self.assertEqual(res.returncode, 1)
        report = json.loads(res.stdout)
        elev_row = next(r for r in report['failed'] if r.get('theme') == 'dark'
                        and r.get('foreground') == 'primary' and r.get('background') == 'surface-elevated')
        self.assertFalse(elev_row['wcagPass'])

        # 4) 高对比单调性退化
        bad_more = self.write('bad-more.css', '''
@media (prefers-contrast: more) {
  :root[data-theme="light"] {
    --color-control-border: #334155;
    --color-control-border-hover: #475569;
  }
}
''')
        res = self.run_brand(bad_more, '--json')
        self.assertEqual(res.returncode, 1)
        report = json.loads(res.stdout)
        self.assertTrue(any('control-border-hover > control-border' in item.get('check', '') for item in report['failed']))

    def test_invalid_color_literals_exit_1(self):
        cases = [
            ('short-hex.css', ':root { --color-primary: #123; }\n'),
            ('named.css', ':root { --color-primary: blue; }\n'),
            ('rgb.css', '[data-theme="dark"] { --color-link: rgb(100, 150, 255); }\n'),
            ('bad-hex.css', ':root { --color-text: #GGGGGG; }\n'),
            ('alpha-non-overlay.css', ':root { --color-primary: #2563EB80; }\n'),
            ('non-string.json', json.dumps({'light': {'primary': 123456}})),
        ]
        for name, content in cases:
            with self.subTest(name=name):
                path = self.write(name, content)
                res = self.run_brand(path, '--json')
                self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
                report = json.loads(res.stdout)
                self.assertFalse(report['pass'])
                self.assertTrue(any('合法 sRGB HEX' in item.get('check', '') for item in report['failed']))

    def test_brand_read_only_and_cli_errors(self):
        for name in REPORTS:
            (self.root / name).write_bytes(b'sentinel')

        def snapshot():
            return {p.relative_to(self.root): (p.read_bytes(), p.stat().st_mtime_ns)
                    for p in self.root.rglob('*') if p.is_file()}

        before = snapshot()
        good = self.write('good.css', ':root { --color-primary: #1D4ED8; }\n')
        bad = self.write('bad.css', ':root { --color-primary: #93C5FD; }\n')
        self.assertEqual(self.run_brand(good, '--json').returncode, 0)
        self.assertEqual(self.run_brand(bad).returncode, 1)
        self.assertEqual(snapshot(), before)

        bad_json = self.write('malformed.json', '{not json')
        unknown_json = self.write('unknown.json', json.dumps({'foo': 'bar'}))
        bad_css = self.write('malformed.css', ':root { --color-primary: #1D4ED8;')
        garbage_css = self.write('garbage.css', 'not valid css at all')
        wrong_ext = self.write('brand.txt', ':root {}')
        for flags in [
            ('--brand', str(self.tmp / 'missing.css')),
            ('--brand', str(self.tmp)),
            ('--brand', str(wrong_ext)),
            ('--brand', str(bad_json)),
            ('--brand', str(unknown_json)),
            ('--brand', str(bad_css)),
            ('--brand', str(garbage_css)),
            ('--brand',),
            ('--brand', str(good), '--audit-src', str(self.root)),
        ]:
            with self.subTest(flags=flags):
                res = validate(self.root, *flags)
                self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
                self.assertTrue(res.stderr)
                self.assertFalse(res.stdout)
        self.assertEqual(snapshot(), before)


if __name__ == '__main__':
    unittest.main()
