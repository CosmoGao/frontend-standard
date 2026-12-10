#!/usr/bin/env python3
"""将固定版本的前端规范同步到业务项目，或只读检查已有副本。"""
import argparse
import codecs
from dataclasses import dataclass
from hashlib import sha256
from http.client import HTTPException
from io import BytesIO
import json
import ntpath
import os
from pathlib import Path, PureWindowsPath
import re
import shlex
import stat
import sys
import tempfile
from typing import Optional
from urllib.parse import quote
from urllib.request import urlopen
from zipfile import BadZipFile, ZipFile


MANIFEST = 'MANIFEST.sha256'
SPEC = 'FRONTEND-SPEC.md'
BEGIN = b'<!-- frontend-standard:begin -->'
END = b'<!-- frontend-standard:end -->'
LOCK = '.frontend-standard-sync.lock'


def relative(name):
    """清单和归档统一使用可跨平台解析的相对路径。"""
    if (not name or name.startswith('/') or '\\' in name or ':' in name
            or any(ord(c) < 32 for c in name)):
        raise ValueError(f'路径必须是安全的相对路径：{name!r}')
    path = Path(name)
    for part in path.parts:
        reserved = ntpath.isreserved(part) if hasattr(ntpath, 'isreserved') else PureWindowsPath(part).is_reserved()
        if part == '..' or part.casefold() == '.git' or part.endswith(('.', ' ')) or reserved:
            raise ValueError(f'不安全的路径分量：{name!r}')
    return path


def local_path(root, rel):
    path = root
    for part in rel.parts:
        if path.exists() and not path.is_dir():
            raise ValueError(f'父路径不是目录：{path}')
        path = path / part
        if path.is_symlink():
            raise ValueError(f'路径含符号链接：{path}')
    return path


def read_regular(path):
    if not path.is_file():
        raise ValueError(f'缺少常规文件：{path}')
    return path.read_bytes()


def package(read):
    raw = read(Path(MANIFEST))
    files = {}
    for number, line in enumerate(raw.decode('utf-8').splitlines(), 1):
        match = re.fullmatch(r'([0-9a-fA-F]{64}) [ *](.+)', line)
        if not match:
            raise ValueError(f'{MANIFEST} 第 {number} 行格式无效')
        name = relative(match[2])
        if name in files or name in (Path('.'), Path(MANIFEST)):
            raise ValueError(f'{MANIFEST} 条目重复或无效：{name}')
        data = read(name)
        if sha256(data).hexdigest() != match[1].lower():
            raise ValueError(f'{name} 的 SHA-256 与 {MANIFEST} 不一致')
        files[name] = data
    if Path(SPEC) not in files:
        raise ValueError(f'{MANIFEST} 缺少 {SPEC} 条目')
    files[Path(MANIFEST)] = raw
    return files


def local_package(root):
    return package(lambda name: read_regular(local_path(root, name)))


def zip_package(stream):
    # 先检查所有成员（包括未列入清单的成员），再按名称从归档读取字节。
    with ZipFile(stream) as archive:
        members = {}
        for entry in archive.infolist():
            name = relative(entry.orig_filename)
            if stat.S_ISLNK(entry.external_attr >> 16):
                raise ValueError(f'ZIP 含符号链接：{name}')
            if name in members:
                raise ValueError(f'ZIP 路径重复：{name}')
            members[name] = entry
        files = {name: entry for name, entry in members.items() if not entry.is_dir()}
        roots = [name.parent for name in files if name.name == MANIFEST
                 and name.parent / SPEC in files]
        if len(roots) != 1:
            raise ValueError(f'ZIP 必须恰有一个目录同时含 {MANIFEST} 和 {SPEC}')

        def read(name):
            entry = files.get(roots[0] / name)
            if entry is None:
                raise ValueError(f'ZIP 缺少清单文件：{name}')
            return archive.read(entry)

        return package(read)


def tag_package(repo, version):
    if not re.fullmatch(r'[\w-]+/[\w.-]+', repo, re.ASCII) or repo.split('/')[1] in ('.', '..'):
        raise ValueError('--repo 应为 owner/name')
    if any(p in ('', '.', '..') for p in version.split('/')):
        raise ValueError('--version 应为固定标签名')
    url = f'https://github.com/{repo}/archive/refs/tags/{quote(version, safe="")}.zip'
    with urlopen(url, timeout=30) as response:
        return zip_package(BytesIO(response.read()))


def rules(dest, files):
    prefix = dest.as_posix()
    lines = ['前端实施与审查遵循项目已有规则。以下路径相对于项目根目录。',
             f'- 阅读 `{prefix}/{SPEC}`，使用 `{prefix}/tokens.json` 和 `{prefix}/tokens.css`。',
             f'- 交付前逐项核对 `{prefix}/CHECKLIST.md`。']
    if Path('SKILL.md') in files:
        validator = shlex.quote(f'{prefix}/validate.py')
        lines.append(f'- 从 `{prefix}/SKILL.md` 选择实施或独立审查模式，'
                     f'使用 `python3 {validator} --audit-src <业务源码目录>` 核查源码。')
    elif Path('AI-INSTRUCTIONS.md') in files:
        lines.append(f'- 参照 `{prefix}/AI-INSTRUCTIONS.md` 接入本版规范。')
    digest = sha256(files[Path(MANIFEST)]).hexdigest()
    lines.append(f'分发清单 SHA-256：`{digest}`')
    return '\n'.join(lines).encode('utf-8')


def merge_rules(name, original, body):
    # 保留带 BOM 规则文件的编码与字节序；其余规则按字节拼接。
    for bom, encoding in ((codecs.BOM_UTF32_LE, 'utf-32-le'), (codecs.BOM_UTF32_BE, 'utf-32-be'),
                          (codecs.BOM_UTF16_LE, 'utf-16-le'), (codecs.BOM_UTF16_BE, 'utf-16-be')):
        if original.startswith(bom):
            utf8 = original[len(bom):].decode(encoding).encode('utf-8')
            merged = merge_block(name, utf8, body)
            return bom + merged.decode('utf-8').encode(encoding)
    return merge_block(name, original, body)


def merge_block(name, original, body):
    begin, end = original.find(BEGIN), original.find(END)
    if begin == end == -1:
        newline = b'\r\n' if b'\r\n' in original else b'\n'
        gap = newline if original and not original.endswith(b'\n') else b''
        block = newline.join((BEGIN, body.replace(b'\n', newline), END))
        return original + gap + block + newline
    if begin < 0 or end < begin or original.count(BEGIN) != 1 or original.count(END) != 1:
        raise ValueError(f'{name} 的受管边界缺失、重复或顺序错误')
    start = begin + len(BEGIN)
    newline = b'\r\n' if original.startswith(b'\r\n', start) else b'\n'
    return original[:start] + newline + body.replace(b'\n', newline) + newline + original[end:]


@dataclass
class Change:
    name: Path
    kind: str
    before: Optional[bytes]
    after: bytes

    @property
    def status(self):
        if self.before is None:
            return 'added'
        return 'unchanged' if self.before == self.after else 'updated'


def existing(path):
    return read_regular(path) if path.exists() else None


def plan(args, root, dest, files):
    agents = [] if args.no_agent_files else args.agent_file or ['AGENTS.md']
    agent_paths = dict.fromkeys(map(relative, agents))
    # 跳过受管块也要保护项目根规则，比较路径时兼容大小写不敏感的文件系统。
    protected = {PureWindowsPath('AGENTS.md'), PureWindowsPath('CLAUDE.md'),
                 *map(PureWindowsPath, agent_paths)}
    changes = {}
    for name, data in files.items():
        rel = dest / name
        output = PureWindowsPath(rel)
        if any(output == rule or rule in output.parents or output in rule.parents for rule in protected):
            raise ValueError(f'规则文件与分发文件路径重叠：{rel}')
        changes[rel] = Change(rel, 'vendor', existing(local_path(root, rel)), data)
    body = rules(dest, files)
    for name in agent_paths:
        before = existing(local_path(root, name))
        if args.check and args.agent_file is None and before is None:
            continue
        changes[name] = Change(name, 'rules', before, merge_rules(name, before or b'', body))
    for name in changes:
        if not name.parts or name.parts[0] == LOCK or any(p in changes for p in name.parents):
            raise ValueError(f'目标路径冲突：{name}')
    return list(changes.values())


def replace_file(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    # 同一文件系统内原子替换，已有文件保留权限，新文件遵循 umask。
    with tempfile.TemporaryDirectory(dir=path.parent) as stage:
        new = Path(stage) / 'new'
        new.write_bytes(data)
        if path.exists():
            new.chmod(stat.S_IMODE(path.stat().st_mode))
        os.replace(new, path)


def apply(root, changes):
    if all(change.status == 'unchanged' for change in changes):
        return
    root.mkdir(parents=True, exist_ok=True)
    lock = root / LOCK
    try:
        lock.mkdir()
    except FileExistsError:
        raise ValueError(f'同步锁已存在：{lock}。若上次同步中断，确认进程结束后可移除空锁目录。') from None
    applied = []
    try:
        for change in changes:
            path = local_path(root, change.name)
            if existing(path) != change.before:
                raise ValueError(f'文件在规划后发生变更，请重试：{change.name}')
            if change.status != 'unchanged':
                replace_file(path, change.after)
                applied.append((path, change))
    except (OSError, ValueError):
        for path, change in reversed(applied):
            if existing(path) == change.after:
                if change.before is None:
                    path.unlink()
                else:
                    replace_file(path, change.before)
        raise
    finally:
        lock.rmdir()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--source', type=Path, help='本地规范目录')
    source.add_argument('--version', help='GitHub 固定标签')
    parser.add_argument('--repo', default='CosmoGao/frontend-standard', help='GitHub owner/name')
    parser.add_argument('--target', type=Path, default=Path('.'), help='业务项目根目录')
    parser.add_argument('--dest', default='docs/frontend-standard', help='项目内的规范目录')
    agents = parser.add_mutually_exclusive_group()
    agents.add_argument('--agent-file', action='append', help='项目内规则文件，可重复，默认 AGENTS.md')
    agents.add_argument('--no-agent-files', action='store_true', help='跳过规则文件')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--dry-run', action='store_true', help='只预览同步计划')
    mode.add_argument('--check', action='store_true', help='只读校验目标和可选的固定来源')
    parser.add_argument('--json', action='store_true', help='输出 JSON 摘要')
    args = parser.parse_args(argv)
    if not args.check and args.source is None and args.version is None:
        parser.error('同步或预览需要 --source 或 --version')

    summary = {'files': [], 'errors': []}
    try:
        root = args.target.resolve()
        dest = relative(args.dest)
        source_files = None
        if args.source is not None:
            source_files = local_package(args.source.resolve())
        elif args.version is not None:
            source_files = tag_package(args.repo, args.version)
        files = source_files
        if args.check:
            files = local_package(local_path(root, dest))
            if source_files and files[Path(MANIFEST)] != source_files[Path(MANIFEST)]:
                raise ValueError(f'{dest / MANIFEST} 与指定来源版本不一致')
        changes = plan(args, root, dest, files)
        if not (args.check or args.dry_run):
            apply(root, changes)
        for change in changes:
            summary['files'].append({'path': change.name.as_posix(), 'kind': change.kind,
                                     'status': change.status})
            if args.check and change.status != 'unchanged':
                summary['errors'].append(f'{change.name} 缺失或内容漂移')
    except (OSError, ValueError, BadZipFile, HTTPException, RuntimeError) as error:
        summary['errors'].append(str(error))

    if args.json:
        print(json.dumps(summary, ensure_ascii=False))
    else:
        for item in summary['files']:
            print(f"{item['status']:9} {item['kind']:6} {item['path']}")
        for error in summary['errors']:
            print(error, file=sys.stderr)
    return int(bool(summary['errors']))


if __name__ == '__main__':
    sys.exit(main())
