"""业务项目同步、预览和 CI 漂移检测的离线回归测试。"""
import codecs
from contextlib import redirect_stdout
from hashlib import sha256
from io import BytesIO, StringIO
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import sync


def snapshot(root):
    return {p.relative_to(root): (p.read_bytes(), p.stat().st_mtime_ns)
            for p in root.rglob('*') if p.is_file()}


class SyncTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.source = Path(temp.name) / 'source'
        self.target = Path(temp.name) / 'project'
        self.vendor = self.target / 'docs/frontend-standard'
        self.files = {
            'FRONTEND-SPEC.md': b'spec\n', 'SKILL.md': b'skill\n',
            'references/example.md': b'reference\n', 'CHECKLIST.md': b'checklist\n',
            'tokens.json': b'{}\n', 'tokens.css': b'/* tokens */\n', 'validate.py': b'',
        }
        self.write_source()
        (self.source / 'extra.txt').write_bytes(b'not distributed')

    def write_source(self):
        lines = []
        for name, data in self.files.items():
            path = self.source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            lines.append(f'{sha256(data).hexdigest()}  {name}\n')
        (self.source / sync.MANIFEST).write_bytes(''.join(lines).encode())

    def cli(self, *args, check_source=True, code=0, source=None):
        command = [sys.executable, str(ROOT / 'scripts/sync.py'), '--target', str(self.target), '--json']
        if check_source:
            command.extend(['--source', str(self.source if source is None else source)])
        proc = subprocess.run(command + list(args), capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(proc.returncode, code, proc.stderr + proc.stdout)
        result = json.loads(proc.stdout)
        self.assertEqual(bool(result['errors']), code != 0)
        return result

    def test_repository_sync_and_vendor_validation(self):
        self.cli(source=ROOT)
        before = snapshot(self.target)
        self.cli('--check', source=ROOT)
        second = self.cli(source=ROOT)
        self.assertEqual({row['status'] for row in second['files']}, {'unchanged'})
        result = subprocess.run([sys.executable, 'validate.py', '--vendor', '--no-write'],
                                cwd=self.vendor, capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(snapshot(self.target), before)

    def test_initialize_idempotent_and_check(self):
        first = self.cli()
        for name in [*self.files, sync.MANIFEST]:
            self.assertEqual((self.vendor / name).read_bytes(), (self.source / name).read_bytes())
        self.assertFalse((self.vendor / 'extra.txt').exists())
        agent = (self.target / 'AGENTS.md').read_text(encoding='utf-8')
        for ref in ('SKILL.md', 'FRONTEND-SPEC.md', 'CHECKLIST.md', 'tokens.json', 'tokens.css'):
            self.assertIn('docs/frontend-standard/' + ref, agent)
        for marker in (sync.BEGIN, sync.END):
            self.assertEqual(agent.count(marker.decode()), 1)
        self.assertIn('--audit-src', agent)
        self.assertEqual(len(first['files']), len(self.files) + 2)
        self.assertEqual({row['status'] for row in first['files']}, {'added'})
        before = snapshot(self.target)
        for flags in [(), ('--check',)]:
            result = self.cli(*flags)
            self.assertEqual(len(result['files']), len(first['files']))
            self.assertEqual({row['status'] for row in result['files']}, {'unchanged'})
        self.cli('--check', check_source=False)
        self.assertEqual(snapshot(self.target), before)

    def test_existing_rules_and_custom_dest(self):
        self.target.mkdir()
        prefix = b'\xef\xbb\xbf# project\r\n\xff\r\n'
        suffix = b'\r\n\r\ncustom rule without trailing newline'
        agents = self.target / 'AGENTS.md'
        claude = self.target / 'CLAUDE.md'
        agents.write_bytes(prefix + sync.BEGIN + b'\r\nold\r\n' + sync.END + suffix)
        claude.write_bytes(b'custom rule')
        opts = ('--dest', 'vendor/ui standard', '--agent-file', 'AGENTS.md', '--agent-file', 'CLAUDE.md')
        self.cli(*opts)
        updated = agents.read_bytes()
        self.assertEqual(updated.split(sync.BEGIN)[0], prefix)
        self.assertEqual(updated.split(sync.END)[1], suffix)
        self.assertNotIn(b'\n', updated.replace(b'\r\n', b''))
        self.assertIn(b'\x60vendor/ui standard/SKILL.md\x60', updated)
        self.assertTrue(claude.read_bytes().startswith(b'custom rule\n' + sync.BEGIN))
        before = snapshot(self.target)
        self.cli(*opts)
        self.cli('--check', *opts)
        self.assertEqual(snapshot(self.target), before)

    def test_rules_with_unicode_byte_order_mark(self):
        self.target.mkdir()
        agent = self.target / 'AGENTS.md'
        prefix = '项目规则\r\n'
        suffix = '\r\n保留末尾'
        for bom, encoding in [(codecs.BOM_UTF16_LE, 'utf-16-le'), (codecs.BOM_UTF32_BE, 'utf-32-be')]:
            with self.subTest(encoding=encoding):
                original = prefix + sync.BEGIN.decode() + '\r\n旧版本\r\n' + sync.END.decode() + suffix
                agent.write_bytes(bom + original.encode(encoding))
                self.cli()
                data = agent.read_bytes()
                self.assertTrue(data.startswith(bom + (prefix + sync.BEGIN.decode()).encode(encoding)))
                self.assertTrue(data.endswith((sync.END.decode() + suffix).encode(encoding)))
                self.assertIn('SKILL.md'.encode(encoding), data)
                self.cli('--check')
                self.assertEqual(agent.read_bytes(), data)

    def test_preview_for_new_and_existing_project(self):
        preview = self.cli('--dry-run')
        self.assertFalse(self.target.exists())
        self.assertEqual(preview, self.cli())
        (self.target / 'AGENTS.md').write_bytes(b'local only')
        (self.vendor / 'tokens.css').unlink()
        before = snapshot(self.target)
        preview = self.cli('--dry-run')
        states = {row['path']: row['status'] for row in preview['files']}
        self.assertEqual(states['AGENTS.md'], 'updated')
        self.assertEqual(states['docs/frontend-standard/tokens.css'], 'added')
        self.assertEqual(states['docs/frontend-standard/SKILL.md'], 'unchanged')
        self.assertEqual(snapshot(self.target), before)
        self.assertEqual(preview, self.cli())

    def test_drift_in_vendor_rules_or_source(self):
        self.cli()
        vendor_file = self.vendor / 'tokens.json'
        rules = self.target / 'AGENTS.md'
        for name, path, value in [('篡改', vendor_file, b'edited'), ('缺失', vendor_file, None),
                                  ('规则修改', rules, rules.read_bytes().replace(b'SKILL.md', b'edited')),
                                  ('规则无边界', rules, b'custom')]:
            with self.subTest(name=name):
                if value is None:
                    path.unlink()
                else:
                    path.write_bytes(value)
                before = snapshot(self.target)
                errors = self.cli('--check', check_source=False, code=1)['errors']
                self.assertIn(path.name, ' '.join(errors))
                self.assertEqual(snapshot(self.target), before)
                self.cli()
        self.files['tokens.css'] = b'/* new version */\n'
        self.write_source()
        self.cli('--check', check_source=False)
        self.assertIn(sync.MANIFEST, ' '.join(self.cli('--check', code=1)['errors']))
        self.cli()
        self.cli('--check')
        (self.vendor / sync.MANIFEST).unlink()
        self.assertIn(sync.MANIFEST, ' '.join(self.cli('--check', code=1)['errors']))

    def test_agent_configuration_for_check(self):
        self.cli('--no-agent-files')
        self.assertFalse((self.target / 'AGENTS.md').exists())
        self.cli('--check')
        self.cli('--check', '--agent-file', 'AGENTS.md', code=1)
        self.cli('--agent-file', 'agents/CLAUDE.md')
        self.cli('--check', '--agent-file', 'agents/CLAUDE.md')
        (self.target / 'AGENTS.md').write_bytes(b'custom')
        self.cli('--check', code=1)
        self.cli('--check', '--no-agent-files')

    def test_malformed_rule_boundaries_abort_entire_plan(self):
        self.target.mkdir()
        claude = self.target / 'CLAUDE.md'
        for markers in [sync.BEGIN, sync.END, sync.END + sync.BEGIN, sync.BEGIN * 2 + sync.END]:
            with self.subTest(markers=markers):
                claude.write_bytes(b'custom\n' + markers)
                before = snapshot(self.target)
                self.cli('--agent-file', 'AGENTS.md', '--agent-file', 'CLAUDE.md', code=1)
                self.assertEqual(snapshot(self.target), before)
                self.assertFalse(self.vendor.exists())

    def test_distribution_cannot_overwrite_host_rules(self):
        self.target.mkdir()
        (self.target / 'AGENTS.md').write_bytes(b'project rules\r\n')
        (self.target / 'CLAUDE.md').write_bytes(b'other rules')
        before = snapshot(self.target)
        root_mtime = self.target.stat().st_mtime_ns
        for name, options in [('AGENTS.md', ['--no-agent-files']),
                              ('AGENTS.md', ['--agent-file', 'CLAUDE.md']),
                              ('CLAUDE.md', []), ('agents.md', ['--no-agent-files'])]:
            self.files[name] = b'distribution rules'
            self.write_source()
            for mode in [[], ['--dry-run']]:
                with self.subTest(name=name, options=options, mode=mode):
                    result = self.cli('--dest', '.', *options, *mode, code=1)
                    self.assertIn(name, ' '.join(result['errors']))
                    self.assertEqual(result['files'], [])
                    self.assertEqual({p.name for p in self.target.iterdir()}, {'AGENTS.md', 'CLAUDE.md'})
                    self.assertEqual(snapshot(self.target), before)
                    self.assertEqual(self.target.stat().st_mtime_ns, root_mtime)
            del self.files[name]

    def test_source_integrity_and_conflicting_outputs(self):
        (self.source / 'tokens.css').write_bytes(b'bad')
        self.assertIn('SHA-256', ' '.join(self.cli(code=1)['errors']))
        self.assertFalse(self.target.exists())
        self.write_source()
        for name in ['docs/frontend-standard/tokens.css', 'docs/frontend-standard/tokens.css/rules', 'docs']:
            with self.subTest(name=name):
                self.cli('--agent-file', name, code=1)
                self.assertFalse(self.target.exists())
        self.cli('--dest', '../outside', code=1)
        manifest = self.source / sync.MANIFEST
        valid = manifest.read_bytes()
        for invalid in [b'', b'invalid\n', valid * 2, valid.replace(b'tokens.json', b'../outside')]:
            with self.subTest(invalid=invalid[:8]):
                manifest.write_bytes(invalid)
                self.cli(code=1)
                self.assertFalse(self.target.exists())

    def test_symlinked_source_or_target_component(self):
        self.target.mkdir()
        outside = self.source.parent / 'outside'
        outside.mkdir()
        link = self.target / 'docs'
        try:
            link.symlink_to(outside, target_is_directory=True)
        except OSError as error:
            self.skipTest(str(error))
        self.cli(code=1)
        self.assertEqual(list(outside.iterdir()), [])
        link.unlink()
        path = self.source / 'tokens.css'
        other = outside / path.name
        path.rename(other)
        path.symlink_to(other)
        self.cli(code=1)
        self.assertFalse(self.vendor.exists())

    def archive(self, extra=None):
        stream = BytesIO()
        with ZipFile(stream, 'w') as archive:
            for name in [*self.files, sync.MANIFEST]:
                archive.writestr('standard-tag/' + name, (self.source / name).read_bytes())
            if extra is not None:
                archive.writestr(extra, b'fixture')
        stream.seek(0)
        return stream

    def test_tag_archive_through_cli(self):
        output = StringIO()
        argv = ['--version', 'test-tag', '--repo', 'example/standard', '--target', str(self.target), '--json']
        with patch.object(sync, 'urlopen', return_value=self.archive()) as download, redirect_stdout(output):
            self.assertEqual(sync.main(argv), 0)
        download.assert_called_once_with('https://github.com/example/standard/archive/refs/tags/test-tag.zip',
                                         timeout=30)
        self.assertTrue(json.loads(output.getvalue())['files'])
        self.cli('--check')
        (self.source / 'tokens.css').write_bytes(b'bad')
        with self.assertRaisesRegex(ValueError, 'SHA-256'):
            sync.zip_package(self.archive())

    def test_reject_unsafe_zip_metadata_before_reading_package(self):
        link = ZipInfo('standard-tag/link')
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        for name in ['../evil.txt', 'standard-tag/../sibling', '/absolute', 'C:/root', r'..\other', link]:
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, '路径|符号链接'):
                sync.zip_package(self.archive(name))

    def test_legacy_distribution(self):
        del self.files['SKILL.md']
        self.files['AI-INSTRUCTIONS.md'] = b'instructions'
        self.write_source()
        self.cli()
        rules = (self.target / 'AGENTS.md').read_bytes()
        self.assertIn(b'AI-INSTRUCTIONS.md', rules)
        self.assertNotIn(b'SKILL.md', rules)
        self.assertNotIn(b'--audit-src', rules)
        self.cli('--check')

    def test_apply_failure_restores_previous_files(self):
        self.cli()
        before = {path: data for path, (data, _) in snapshot(self.target).items()}
        self.files['FRONTEND-SPEC.md'] += b'new spec'
        self.files['tokens.css'] += b'new css'
        self.write_source()
        replace = os.replace

        def fail_css(src, dst):
            if dst.name == 'tokens.css':
                raise OSError('模拟写入失败')
            replace(src, dst)

        with patch.object(sync.os, 'replace', side_effect=fail_css), redirect_stdout(StringIO()):
            self.assertEqual(sync.main(['--source', str(self.source), '--target', str(self.target), '--json']), 1)
        self.assertEqual({p: data for p, (data, _) in snapshot(self.target).items()}, before)
        self.cli()


if __name__ == '__main__':
    unittest.main()
