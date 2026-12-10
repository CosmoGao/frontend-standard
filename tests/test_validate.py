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

from validate import base_values, contrast, css_blocks

REPORTS = ('VALIDATION.md', 'validation-results.json')


def validate(root, *options):
    return subprocess.run([sys.executable, str(ROOT / 'validate.py'), '--root', str(root), *options],
                          capture_output=True, text=True, encoding='utf-8', check=False)


class RepositoryTests(unittest.TestCase):
    def test_prefers_more_contrast(self):
        css = (ROOT / 'tokens.css').read_text(encoding='utf-8')
        blocks = list(css_blocks(re.sub(r'/\*[\s\S]*?\*/', '', css)))
        enhanced = []
        for selectors, body in blocks:
            if selectors == ['@media (prefers-contrast: more)']:
                enhanced.extend(css_blocks(body))
            else:
                enhanced.append((selectors, body))

        for theme in (None, 'light', 'dark'):
            with self.subTest(theme=theme):
                base, _ = base_values(blocks, theme)
                more, _ = base_values(enhanced, theme)
                self.assertEqual(more['--focus-width'], '3px')
                self.assertEqual(more['--focus-offset'], '2px')
                for surface in ('bg', 'surface', 'surface-hover', 'surface-active'):
                    background = more['--color-' + surface]
                    border_ratio = contrast(more['--color-control-border'], background)
                    self.assertGreater(border_ratio, contrast(base['--color-control-border'], background))
                    self.assertGreaterEqual(border_ratio, 3)
                    self.assertGreaterEqual(contrast(more['--color-focus'], background), 3)

    def test_repository(self):
        result = validate(ROOT, '--no-write')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        counts = json.loads(result.stdout)
        self.assertEqual((counts['contrastPass'], counts['contrastTests']), (166, 166))
        self.assertEqual(counts['structuralPass'], counts['structuralChecks'])
        self.assertGreater(counts['structuralChecks'], 272)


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

    def test_contrast_thresholds(self):
        data = json.loads((self.root / 'tokens.json').read_text(encoding='utf-8'))
        colors = data['themes']['light']
        colors['text'] = colors['control-border'] = colors['bg']
        self.write_json('tokens.json', data)
        result = validate(self.root)
        self.assertEqual(result.returncode, 1, result.stdout)
        report = json.loads((self.root / REPORTS[1]).read_text(encoding='utf-8'))
        failed = {(row['foreground'], row['required']) for row in report['results']
                  if row['background'] == 'bg' and not row['pass']}
        self.assertIn(('text', 4.5), failed)
        self.assertIn(('control-border', 3), failed)

    def test_conditional_css_does_not_replace_base(self):
        override = '\n@media (prefers-contrast: more) { :root[data-theme="dark"] { --color-bg: black; } }\n'
        self.append('tokens.css', override)
        self.passes('--no-write')
        self.replace('tokens.css', '--color-bg: #0F172A;', '/* --color-bg: #0F172A; */')
        self.fails('dark: CSS 颜色与 JSON 完全一致')

    def test_theme_defined_only_inside_media(self):
        name = 'tokens.css'
        self.replace(name, ':root[data-theme="dark"] {', '@media (prefers-contrast: more) {\n:root[data-theme="dark"] {')
        self.append(name, '\n}\n')
        self.fails('dark: CSS 颜色与 JSON 完全一致')

    def test_effective_shared_declaration(self):
        name = 'tokens.css'
        self.append(name, '\n:root { --control-h: 24px; }\n')
        self.fails('共享 control-h CSS/JSON一致')
        self.append(name, ':root { --control-h: 25px; --control-h:36px }\n')
        self.append(name, '@media (prefers-contrast: more) { :root { --control-h: 44px; } }\n')
        self.passes('--no-write')
        self.append(name, ':root[data-theme="dark"] { --control-h:24px }\n')
        self.fails('共享 control-h CSS/JSON一致')
        self.append(name, ':root { --control-h: 36px !important; --control-h: 24px; }\n')
        self.passes('--no-write')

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
        self.append(name, '正文\n' * (450 - len(lines)))
        self.passes('--no-write')
        self.append(name, '正文\n')
        self.fails('SKILL.md 总行数 ≤450')

    def test_invalid_frontmatter(self):
        path = self.root / 'SKILL.md'
        original = path.read_text(encoding='utf-8')
        body = original.split('---\n', 2)[2]
        for description in ['""', '[unfinished', 'nested: value', '"unfinished']:
            with self.subTest(description=description):
                path.write_text(f'---\nname: frontend-standard\ndescription: {description}\n---\n{body}', encoding='utf-8')
                self.fails('SKILL.md YAML frontmatter')
        path.write_text('---\nname: frontend-standard\ndescription: >-\n  设计与审查\n---\n' + body, encoding='utf-8')
        self.passes('--no-write')

    def test_quoted_yaml_comments(self):
        self.replace('SKILL.md', 'name: frontend-standard', 'name: "frontend-standard" # Skill 名称')
        path = self.root / 'SKILL.md'
        original = path.read_text(encoding='utf-8')
        for value in ['" # " # 描述', "' # ' # 描述", '"带\\"引号 # 的描述" # 描述', "'带''引号 # 的描述' # 描述"]:
            with self.subTest(value=value):
                path.write_text(re.sub(r'^description:.*$', lambda _: 'description: ' + value,
                                       original, flags=re.M), encoding='utf-8')
                self.passes('--no-write')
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
        self.replace(entry, link, '../SKILL.md')
        self.fails('Codex 插件入口链接到根 SKILL.md')
        entry.unlink()
        self.fails('Codex 插件入口名称与描述')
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
        self.replace('.claude-plugin/plugin.json', '"./"', '"references/"')
        self.fails('skills 指向根目录入口')
        self.replace('.agents/plugins/marketplace.json', '"path": "."', '"path": ".."')
        self.fails('source 指向根目录入口')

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
            '私有域名': ['https://service.' + suffix for suffix in ['local', 'internal', 'corp', 'lan', 'intranet']],
            '内网或回环链接': ['[测试](http://' + host + ')' for host in
                           ['10.1.2.3', '172.31.0.10', '192.168.1.1', '127.0.0.1', 'localhost', '[::1]']],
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
        fixture.write_text('https://172.15.0.1/\nhttps://172.32.0.1/', encoding='utf-8')
        self.passes('--vendor', '--no-write')

    def test_css_class_is_not_a_secret(self):
        self.append('README.md', '\nmask-linear-from-transparent\n')
        self.passes('--no-write')


if __name__ == '__main__':
    unittest.main()
