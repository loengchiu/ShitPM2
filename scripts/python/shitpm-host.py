from __future__ import annotations

import argparse
import ctypes
import os
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
USER_HOME = Path.home()
START_MARKER = '<!-- SHITPM GLOBAL RULES START -->'
END_MARKER = '<!-- SHITPM GLOBAL RULES END -->'
BUNDLE_NAME = 'shitpm'
HOSTS = ('agents', 'codex', 'trae-cn', 'claude-code', 'workbuddy')
SKILL_NAMES = (
    'spm-start',
    'spm-align',
    'spm-design',
    'spm-prd',
    'spm-prototype',
    'spm-fix',
    'spm-design-review',
    'spm-prd-review',
    'spm-prototype-review',
    'spm-prototype-mark',
)


def host_base(host: str, host_dir: Path | None = None) -> Path:
    if host_dir is not None:
        return Path(host_dir)
    return {
        'agents': USER_HOME / '.agents',
        'codex': USER_HOME / '.codex',
        'claude-code': USER_HOME / '.claude',
        'trae-cn': USER_HOME / '.trae-cn',
        'workbuddy': USER_HOME / '.workbuddy',
    }[host]


def host_bundle(host: str, host_dir: Path | None = None) -> Path:
    return host_base(host, host_dir) / BUNDLE_NAME


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def _is_junction(path: Path) -> bool:
    """检测 Windows junction（reparse point）。

    Python 3.12+ 可直接用 Path.is_junction()；3.10/3.11 需要通过
    GetFileAttributesW 检查 FILE_ATTRIBUTE_REPARSE_POINT (0x400) 标志。
    junction 是 reparse point 的一种，所以此标志为真即视为 junction。
    """
    if sys.platform != 'win32':
        return False
    # Python 3.12+ 优先用原生方法
    native = getattr(path, 'is_junction', None)
    if callable(native):
        try:
            return bool(native())
        except OSError:
            return False
    # Python 3.10/3.11 fallback：检查 reparse point 属性
    FILE_ATTRIBUTE_REPARSE_POINT = 0x400
    INVALID_FILE_ATTRIBUTES = 0xFFFFFFFF
    attrs = ctypes.windll.kernel32.GetFileAttributesW(str(path))
    if attrs == INVALID_FILE_ATTRIBUTES:
        return False
    return bool(attrs & FILE_ATTRIBUTE_REPARSE_POINT)


def _exists_or_link(path: Path) -> bool:
    return path.exists() or path.is_symlink() or _is_junction(path)


def _read_link_target(path: Path) -> Path | None:
    """读取 junction/symlink 的目标；真实目录或无法读取时返回 None。"""
    if not (path.is_symlink() or _is_junction(path)):
        return None
    try:
        raw = os.readlink(path)
    except (OSError, ValueError):
        try:
            raw = str(path.resolve())
        except OSError:
            return None
    if raw.startswith('\\\\?\\'):
        raw = raw[4:]
    target = Path(raw)
    if not target.is_absolute():
        target = path.parent / target
    return target


def _normalized(path: Path) -> str:
    return os.path.normcase(os.path.normpath(str(path)))


def _is_shitpm_target(target: Path | None, skill_name: str | None = None) -> bool:
    """只接受解析后精确等于 REPO_ROOT 或 REPO_ROOT/skills/<name> 的目标。"""
    if target is None:
        return False
    try:
        resolved = target.resolve(strict=False)
    except OSError:
        return False
    expected = REPO_ROOT if skill_name is None else REPO_ROOT / 'skills' / skill_name
    try:
        expected_resolved = expected.resolve(strict=False)
    except OSError:
        return False
    return _normalized(resolved) == _normalized(expected_resolved)


def _warn(message: str) -> None:
    sys.stderr.write(f'warning: {message}\n')


def _remove_shitpm_link(link_path: Path, label: str, skill_name: str | None) -> bool:
    """只删除精确指向 V2 的链接；其他情况保留并 warning。"""
    if not _exists_or_link(link_path):
        return True
    target = _read_link_target(link_path)
    if target is None or not _is_shitpm_target(target, skill_name):
        _warn(f'{label}: 已存在但不是 ShitPM { "Skill" if skill_name else "bundle" } 链接，保留原路径: {link_path}')
        return False
    try:
        link_path.unlink()
    except OSError as exc:
        _warn(f'{label}: 删除旧链接失败，保留原路径: {link_path}: {exc}')
        return False
    return True


def ensure_junction(
    link_path: Path,
    target_path: Path,
    *,
    label: str,
    skill_name: str | None = None,
) -> bool:
    if _exists_or_link(link_path):
        target = _read_link_target(link_path)
        if target is None or not _is_shitpm_target(target, skill_name):
            _warn(f'{label}: 已存在但不是 ShitPM 管理的链接，保留原路径: {link_path}')
            return False
        try:
            link_path.unlink()
        except OSError as exc:
            _warn(f'{label}: 删除旧链接失败，保留原路径: {link_path}: {exc}')
            return False
    ensure_dir(link_path.parent)
    result = subprocess.run(
        ['cmd', '/c', 'mklink', '/J', str(link_path), str(target_path)],
        capture_output=True,
        text=True,
        encoding='utf-8',
        errors='replace',
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f'failed to create junction: {link_path} -> {target_path}: '
            f'{result.stderr or result.stdout}'
        )
    return True


def read_text(path: Path) -> str:
    return path.read_text(encoding='utf-8-sig')


def write_text(path: Path, content: str) -> None:
    ensure_dir(path.parent)
    normalized = content.replace('\r\n', '\n').replace('\r', '\n')
    path.write_text(normalized, encoding='utf-8-sig')


def upsert_block(path: Path, block: str) -> None:
    existing = read_text(path) if path.exists() else ''
    pattern = re.compile(
        re.escape(START_MARKER) + r'.*?' + re.escape(END_MARKER), re.S
    )
    if pattern.search(existing):
        updated = pattern.sub(lambda _m: block, existing)
    elif existing.strip():
        updated = existing.rstrip() + '\r\n\r\n' + block
    else:
        updated = block
    write_text(path, updated)


def remove_block(path: Path) -> None:
    if not path.exists():
        return
    existing = read_text(path)
    pattern = re.compile(
        r'\r?\n?' + re.escape(START_MARKER) + r'.*?'
        + re.escape(END_MARKER) + r'\r?\n?',
        re.S,
    )
    updated = pattern.sub('', existing).strip()
    if updated:
        write_text(path, updated + '\r\n')
    else:
        write_text(path, '')


# ── bundle 映射 ──────────────────────────────────────────────

def write_bundle_mapping(host: str, host_dir: Path | None = None) -> bool:
    return ensure_junction(
        host_bundle(host, host_dir),
        REPO_ROOT,
        label='bundle',
        skill_name=None,
    )


def verify_bundle_mapping(host: str, host_dir: Path | None = None) -> None:
    path = host_bundle(host, host_dir)
    if not path.exists():
        raise RuntimeError(f'bundle mapping missing: {path}')
    if not (path / 'README.md').exists() or not (path / 'skills').exists():
        raise RuntimeError(f'bundle mapping target wrong: {path}')


def remove_bundle_mapping(host: str, host_dir: Path | None = None) -> None:
    path = host_bundle(host, host_dir)
    _remove_shitpm_link(path, 'bundle', None)


# ── skill 映射 ───────────────────────────────────────────────

def write_skill_mappings(host: str, host_dir: Path | None = None) -> set[str]:
    bundle_skills = host_bundle(host, host_dir) / 'skills'
    skills_root = host_base(host, host_dir) / 'skills'
    ensure_dir(skills_root)
    preserved: set[str] = set()
    for skill_name in SKILL_NAMES:
        target_dir = skills_root / skill_name
        created = ensure_junction(
            target_dir,
            bundle_skills / skill_name,
            label=f'skill:{skill_name}',
            skill_name=skill_name,
        )
        if not created:
            preserved.add(skill_name)
    return preserved


def verify_skill_mappings(host: str, host_dir: Path | None = None, skip: set[str] | None = None) -> None:
    skills_root = host_base(host, host_dir) / 'skills'
    for skill_name in SKILL_NAMES:
        if skip and skill_name in skip:
            continue
        path = skills_root / skill_name / 'SKILL.md'
        if not path.exists():
            raise RuntimeError(f'skill mapping missing: {path}')


def remove_skill_mappings(host: str, host_dir: Path | None = None) -> None:
    skills_root = host_base(host, host_dir) / 'skills'
    for name in SKILL_NAMES:
        target_dir = skills_root / name
        _remove_shitpm_link(target_dir, f'skill:{name}', name)


# ── 全局规则 ─────────────────────────────────────────────────

def write_global_rules(host: str, host_dir: Path | None = None) -> None:
    # 写入真实路径而非 junction 路径：部分 agent 宿主的文件工具（glob/grep/stat 等）
    # 拒绝穿越 reparse point，写 junction 路径会让模型在列目录/搜索时直接报错。
    bundle_root = REPO_ROOT.as_posix()
    block = '\n'.join([
        START_MARKER,
        f'ShitPM bundle root: {bundle_root}',
        END_MARKER,
    ])
    if host == 'claude-code':
        upsert_block(host_base(host, host_dir) / 'CLAUDE.md', block)
        return
    if host == 'codex':
        upsert_block(host_base(host, host_dir) / 'AGENTS.md', block)
        return
    if host == 'agents':
        upsert_block(host_base(host, host_dir) / 'AGENTS.md', block)
        return
    if host == 'trae-cn':
        content = '\n'.join([
            '---',
            'alwaysApply: true',
            '---',
            f'ShitPM bundle root: {bundle_root}',
        ])
        write_text(host_base(host, host_dir) / 'rules' / 'shitpm-global.md', content)
        return
    if host == 'workbuddy':
        content = block + '\n'.join([
            '',
            '- 禁止使用 PS1/PowerShell 脚本，可用 js/sh/py 代替',
        ])
        upsert_block(host_base(host, host_dir) / 'MEMORY.md', content)
        return
    raise ValueError(host)


def verify_global_rules(host: str, host_dir: Path | None = None) -> None:
    target = {
        'agents': host_base(host, host_dir) / 'AGENTS.md',
        'codex': host_base(host, host_dir) / 'AGENTS.md',
        'claude-code': host_base(host, host_dir) / 'CLAUDE.md',
        'trae-cn': host_base(host, host_dir) / 'rules' / 'shitpm-global.md',
        'workbuddy': host_base(host, host_dir) / 'MEMORY.md',
    }[host]
    if not target.exists():
        raise RuntimeError(f'global rules missing: {target}')
    content = read_text(target)
    if 'ShitPM bundle root:' not in content and 'ShitPM 插件' not in content:
        raise RuntimeError(f'global rules missing ShitPM block: {target}')
    # 验证时统一兼容 POSIX 和 Windows 路径，与 write_global_rules 的写入格式保持一致。
    bundle_ref_posix = REPO_ROOT.as_posix()
    bundle_ref_native = str(REPO_ROOT)
    legacy_posix = host_bundle(host, host_dir).as_posix()
    legacy_native = str(host_bundle(host, host_dir))
    if not any(ref in content for ref in (bundle_ref_posix, bundle_ref_native, legacy_posix, legacy_native)):
        raise RuntimeError(f'global rules missing bundle ref: {target}')


def remove_global_rules(host: str, host_dir: Path | None = None) -> None:
    if host == 'agents':
        remove_block(host_base(host, host_dir) / 'AGENTS.md')
        return
    if host == 'codex':
        remove_block(host_base(host, host_dir) / 'AGENTS.md')
        return
    if host == 'claude-code':
        remove_block(host_base(host, host_dir) / 'CLAUDE.md')
        return
    if host == 'trae-cn':
        path = host_base(host, host_dir) / 'rules' / 'shitpm-global.md'
        if path.exists():
            path.unlink()
        return
    if host == 'workbuddy':
        # WorkBuddy MEMORY.md 可能包含其他内容，仅移除 ShitPM 段落
        remove_block(host_base(host, host_dir) / 'MEMORY.md')
        return
    raise ValueError(host)


# ── 命令 ─────────────────────────────────────────────────────

def cmd_install(host: str, host_dir: Path | None = None) -> None:
    bundle_ok = write_bundle_mapping(host, host_dir)
    if bundle_ok:
        preserved = write_skill_mappings(host, host_dir)
    else:
        preserved = set(SKILL_NAMES)
        _warn('bundle: 未写入 ShitPM bundle 链接，跳过 Skill 映射重建')
    write_global_rules(host, host_dir)
    if bundle_ok:
        verify_bundle_mapping(host, host_dir)
    verify_skill_mappings(host, host_dir, skip=preserved)
    verify_global_rules(host, host_dir)
    print('shitpm-install:ok')


def cmd_verify(host: str, host_dir: Path | None = None) -> None:
    verify_bundle_mapping(host, host_dir)
    verify_skill_mappings(host, host_dir)
    verify_global_rules(host, host_dir)
    print('shitpm-verify:ok')


def cmd_remove(host: str, host_dir: Path | None = None) -> None:
    remove_global_rules(host, host_dir)
    remove_skill_mappings(host, host_dir)
    remove_bundle_mapping(host, host_dir)
    print('shitpm-remove:ok')


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description='ShitPM host installer')
    sub = parser.add_subparsers(dest='command', required=True)
    for cmd in ('install', 'verify', 'remove'):
        p = sub.add_parser(cmd)
        p.add_argument('--host', required=True, choices=HOSTS)
        p.add_argument('--host-dir', type=Path, default=None, help='临时宿主根目录，默认按 USER_HOME 推导')
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        host_dir = args.host_dir.resolve() if args.host_dir is not None else None
        if args.command == 'install':
            cmd_install(args.host, host_dir)
        elif args.command == 'verify':
            cmd_verify(args.host, host_dir)
        elif args.command == 'remove':
            cmd_remove(args.host, host_dir)
        else:
            raise ValueError(args.command)
        return 0
    except Exception as exc:
        sys.stderr.write(f'{exc}\n')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
