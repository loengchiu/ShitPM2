#!/usr/bin/env python3
"""shitpm-host.py 的宿主隔离、精确 ownership 与安全清理测试。"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[2]
PYTHON = sys.executable
SCRIPT = ROOT / "scripts/python/shitpm-host.py"


def load_host_module():
    spec = importlib.util.spec_from_file_location("shitpm_host", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def create_junction(link: Path, target: Path) -> None:
    link.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        ["cmd", "/c", "mklink", "/J", str(link), str(target)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        raise AssertionError(f"创建 junction 失败: {result.stderr or result.stdout}")


def run_cli(command: str, host_dir: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [PYTHON, str(SCRIPT), command, "--host", "agents", "--host-dir", str(host_dir)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def test_current_v2_skill_junction_is_refreshed() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-host-") as temp:
        host = Path(temp) / "host"
        link = host / "skills" / "spm-design"
        create_junction(link, ROOT / "skills" / "spm-design")
        result = run_cli("install", host)
        assert result.returncode == 0, result.stderr + result.stdout
        assert (host / "shitpm").exists()
        assert (host / "skills" / "spm-start" / "SKILL.md").exists()
        target = os.readlink(link)
        assert "ShitPM-v3" not in target
        assert Path(target).name == "spm-design"


def test_same_name_real_directory_is_preserved_with_warning() -> None:
    module = load_host_module()
    with tempfile.TemporaryDirectory(prefix="spm-host-") as temp:
        host = Path(temp) / "host"
        module.write_bundle_mapping("agents", host)
        real = host / "skills" / "spm-align"
        real.mkdir(parents=True)
        (real / "keep.txt").write_text("keep", encoding="utf-8")
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            module.write_skill_mappings("agents", host)
        assert (real / "keep.txt").exists(), "同名真实目录被删除"
        assert "保留原路径" in stderr.getvalue(), stderr.getvalue()


def test_external_junction_and_v3_path_string_are_not_v2() -> None:
    module = load_host_module()
    with tempfile.TemporaryDirectory(prefix="spm-host-") as temp:
        host = Path(temp) / "host"
        module.write_bundle_mapping("agents", host)
        external = Path(temp) / "ShitPM-v3" / "skills" / "spm-design"
        external.mkdir(parents=True)
        link = host / "skills" / "spm-design"
        create_junction(link, external)
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            module.write_skill_mappings("agents", host)
        assert link.is_symlink() or module._is_junction(link)
        assert module._read_link_target(link) == external
        assert "保留原路径" in stderr.getvalue(), stderr.getvalue()
        assert module._is_shitpm_target(Path("D:/work/ShitPM-v3/skills/spm-design"), "spm-design") is False


def test_broken_junction_with_unknown_target_is_preserved() -> None:
    module = load_host_module()
    with tempfile.TemporaryDirectory(prefix="spm-host-") as temp:
        host = Path(temp) / "host"
        module.write_bundle_mapping("agents", host)
        orphan = Path(temp) / "orphan-target"
        orphan.mkdir()
        link = host / "skills" / "spm-design"
        create_junction(link, orphan)
        orphan.rmdir()
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            module.cmd_install("agents", host)
        assert module._exists_or_link(link), "断链被误删"
        assert module._read_link_target(link) == orphan
        assert "保留原路径" in stderr.getvalue(), stderr.getvalue()


def test_permission_failure_keeps_link_and_warns() -> None:
    module = load_host_module()
    with tempfile.TemporaryDirectory(prefix="spm-host-") as temp:
        host = Path(temp) / "host"
        module.write_bundle_mapping("agents", host)
        link = host / "skills" / "spm-design"
        create_junction(link, ROOT / "skills" / "spm-design")
        stderr = io.StringIO()
        original_unlink = Path.unlink

        def guarded_unlink(self, *args, **kwargs):
            if self == link:
                raise PermissionError("测试注入：权限不足")
            return original_unlink(self, *args, **kwargs)

        with mock.patch.object(Path, "unlink", guarded_unlink):
            with contextlib.redirect_stderr(stderr):
                module.write_skill_mappings("agents", host)
        assert module._exists_or_link(link), "权限不足时链接被删除"
        assert "删除旧链接失败" in stderr.getvalue(), stderr.getvalue()


def test_explicit_host_dir_install_verify_remove() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-host-") as temp:
        host = Path(temp) / "host"
        installed = run_cli("install", host)
        assert installed.returncode == 0, installed.stderr + installed.stdout
        assert (host / "AGENTS.md").is_file()
        assert "SHITPM GLOBAL RULES" in (host / "AGENTS.md").read_text(encoding="utf-8-sig")
        verified = run_cli("verify", host)
        assert verified.returncode == 0, verified.stderr + verified.stdout
        removed = run_cli("remove", host)
        assert removed.returncode == 0, removed.stderr + removed.stdout
        assert not (host / "shitpm").exists()
        assert not (host / "skills" / "spm-start").exists()


def test_default_user_home_derivation_never_touches_real_home() -> None:
    module = load_host_module()
    with tempfile.TemporaryDirectory(prefix="spm-host-") as temp:
        fake_home = Path(temp) / "fake-home"
        fake_home.mkdir()
        with mock.patch.object(module, "USER_HOME", fake_home):
            assert module.host_base("agents") == fake_home / ".agents"
            module.cmd_install("agents")
            assert (fake_home / ".agents" / "shitpm").exists()
            assert (fake_home / ".agents" / "AGENTS.md").is_file()


def main() -> int:
    tests = [
        test_current_v2_skill_junction_is_refreshed,
        test_same_name_real_directory_is_preserved_with_warning,
        test_external_junction_and_v3_path_string_are_not_v2,
        test_broken_junction_with_unknown_target_is_preserved,
        test_permission_failure_keeps_link_and_warns,
        test_explicit_host_dir_install_verify_remove,
        test_default_user_home_derivation_never_touches_real_home,
    ]
    failures = []
    for test in tests:
        try:
            test()
        except Exception as exc:
            failures.append(f"{test.__name__}: {exc}")
    if failures:
        print(f"宿主安装测试失败：{len(failures)}/{len(tests)}")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print(f"宿主安装测试通过：{len(tests)} 个用例")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
