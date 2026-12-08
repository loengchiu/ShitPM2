#!/usr/bin/env python3
"""design-set.py 的直接测试：清单校验、闭包、单文件/多文件事务、中断恢复、下游依据。"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = Path(__file__).with_name("design-set.py")
MOD_001_CONTENT = "# 模块设计：订单管理\n\n订单内容。\n"
MOD_002_CONTENT = "# 模块设计：库存管理\n\n库存内容。\n"
GUIDE_DESIGN_CONTENT = "# 体验指南：风格输入\n\n## 一、产品定位与默认模式\n\n操作型中后台。\n"
GUIDE_LAYOUT_CONTENT = "# 体验指南：页面布局方案\n\n### 页面布局：订单列表\n\n- 界面模式：操作型中后台\n"


def run_cli(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def parse(stdout: str) -> dict:
    return json.loads(stdout)


def copy_fixture(name: str) -> Path:
    tmp = Path(tempfile.mkdtemp(prefix=f"spm-{name}-"))
    design_dir = tmp / "output" / "design"
    module_dir = design_dir / "模块设计"
    (design_dir / "系统级基线").mkdir(parents=True, exist_ok=True)
    (design_dir / "契约").mkdir(parents=True, exist_ok=True)
    (module_dir / "订单").mkdir(parents=True, exist_ok=True)
    (module_dir / "库存").mkdir(parents=True, exist_ok=True)
    files = {
        "设计地图.md": "# 设计地图\n\n- MAP-001\n- SYS-001\n- CON-001\n- MOD-001 [订单](模块设计/订单/订单管理.md)\n- MOD-002 [库存](模块设计/库存/库存管理.md)\n",
        "系统级基线/系统边界.md": "# 系统边界\n\n订单与库存。\n",
        "契约/基础契约.md": "# 基础契约\n\n统一约束。\n",
        "模块设计/订单/订单管理.md": MOD_001_CONTENT,
        "模块设计/库存/库存管理.md": MOD_002_CONTENT,
    }
    for rel, content in files.items():
        path = design_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def entry(fid: str, rel: str, ftype: str, module: str | None, depends_on: list[str]) -> dict:
        return {
            "id": fid,
            "path": rel,
            "type": ftype,
            "module": module,
            "business_chains": ["订单链"] if module == "订单" else [],
            "depends_on": depends_on,
            "sha256": hashlib.sha256((design_dir / rel).read_bytes()).hexdigest(),
        }

    manifest = {
        "schema_version": "shitpm-design-set/v1",
        "set_sha256": "",
        "files": [
            entry("MAP-001", "设计地图.md", "map", None, []),
            entry("SYS-001", "系统级基线/系统边界.md", "system", None, []),
            entry("CON-001", "契约/基础契约.md", "contract", None, ["SYS-001"]),
            entry("MOD-001", "模块设计/订单/订单管理.md", "module", "订单", ["SYS-001", "CON-001"]),
            entry("MOD-002", "模块设计/库存/库存管理.md", "module", "库存", ["SYS-001", "CON-001"]),
        ],
        "decisions": [],
    }
    manifest["set_sha256"] = hashlib.sha256("".join(
        item["id"] + item["path"] + item["sha256"]
        for item in sorted(manifest["files"], key=lambda item: item["id"])
    ).encode("utf-8")).hexdigest()
    manifest_path = design_dir / "设计集清单.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if name == "invalid-duplicate-id":
        manifest["files"][4]["id"] = "MOD-001"
    elif name == "invalid-path":
        manifest["files"][1]["path"] = "/absolute.md"
        manifest["files"][2]["path"] = "bad/../contract.md"
        manifest["files"][4]["path"] = "missing.md"
    elif name == "invalid-dependency":
        manifest["files"][3]["depends_on"] = ["MOD-002"]
        manifest["files"][4]["depends_on"] = ["MOD-001", "MOD-999"]
    elif name == "invalid-fingerprint":
        manifest["files"][3]["sha256"] = "0" * 64
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if name == "interrupted-single":
        proc = run_cli(tmp, "stage-single", "--project-root", str(tmp), "--id", "MOD-001")
        if proc.returncode != 0:
            raise AssertionError(proc.stdout + proc.stderr)
    elif name == "interrupted-multi":
        proc = run_cli(tmp, "begin", "--project-root", str(tmp), "--ids", "MOD-001", "MOD-002")
        if proc.returncode != 0:
            raise AssertionError(proc.stdout + proc.stderr)
    return tmp


def add_guide_fixture(tmp: Path) -> tuple[str, str]:
    """给合法夹具追加两份 guide 文件并登记入清单与地图。"""
    design_dir = tmp / "output" / "design"
    guide_dir = design_dir / "体验指南"
    guide_dir.mkdir(parents=True, exist_ok=True)
    design_md = guide_dir / "DESIGN.md"
    layout_md = guide_dir / "页面布局方案.md"
    design_md.write_text(GUIDE_DESIGN_CONTENT, encoding="utf-8")
    layout_md.write_text(GUIDE_LAYOUT_CONTENT, encoding="utf-8")
    manifest_path = design_dir / "设计集清单.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["files"].extend([
        {
            "id": "GUI-001",
            "path": "体验指南/DESIGN.md",
            "type": "guide",
            "module": None,
            "business_chains": [],
            "depends_on": [],
            "sha256": hashlib.sha256(design_md.read_bytes()).hexdigest(),
        },
        {
            "id": "GUI-002",
            "path": "体验指南/页面布局方案.md",
            "type": "guide",
            "module": None,
            "business_chains": [],
            "depends_on": ["GUI-001"],
            "sha256": hashlib.sha256(layout_md.read_bytes()).hexdigest(),
        },
    ])
    map_path = design_dir / "设计地图.md"
    map_text = map_path.read_text(encoding="utf-8")
    map_text += (
        "\n## 六、体验指南入口（仅含原型目标时）\n\n"
        "- GUI-001 [体验指南](体验指南/DESIGN.md)：生成前风格输入。\n"
        "- GUI-002 [页面布局方案](体验指南/页面布局方案.md)：逐页版面规划。\n"
    )
    map_path.write_text(map_text, encoding="utf-8")
    map_entry = next(e for e in manifest["files"] if e["id"] == "MAP-001")
    map_entry["sha256"] = hashlib.sha256(map_path.read_bytes()).hexdigest()
    manifest["set_sha256"] = hashlib.sha256("".join(
        item["id"] + item["path"] + item["sha256"]
        for item in sorted(manifest["files"], key=lambda item: item["id"])
    ).encode("utf-8")).hexdigest()
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return "GUI-001", "GUI-002"


class ManifestCheckTests(unittest.TestCase):
    def test_valid_manifest_passes(self):
        tmp = copy_fixture("valid")
        try:
            proc = run_cli(tmp, "check", "--project-root", str(tmp))
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertTrue(parse(proc.stdout)["ok"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_duplicate_id_fails_with_location(self):
        tmp = copy_fixture("invalid-duplicate-id")
        try:
            proc = run_cli(tmp, "check", "--project-root", str(tmp))
            self.assertEqual(proc.returncode, 2)
            errors = parse(proc.stdout)["errors"]
            self.assertTrue(any("重复文件 ID" in e for e in errors))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_invalid_paths_rejected(self):
        tmp = copy_fixture("invalid-path")
        try:
            proc = run_cli(tmp, "check", "--project-root", str(tmp))
            self.assertEqual(proc.returncode, 2)
            errors = parse(proc.stdout)["errors"]
            self.assertTrue(any("绝对路径" in e for e in errors))
            self.assertTrue(any(".." in e for e in errors))
            self.assertTrue(any("文件不存在" in e for e in errors))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_dependency_cycle_rejected(self):
        tmp = copy_fixture("invalid-dependency")
        try:
            proc = run_cli(tmp, "check", "--project-root", str(tmp))
            self.assertEqual(proc.returncode, 2)
            errors = parse(proc.stdout)["errors"]
            self.assertTrue(any("依赖环" in e for e in errors))
            self.assertTrue(any("引用不存在的 ID" in e for e in errors))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_fingerprint_mismatch_only_reports_target(self):
        tmp = copy_fixture("invalid-fingerprint")
        try:
            proc = run_cli(tmp, "check", "--project-root", str(tmp))
            self.assertEqual(proc.returncode, 2)
            errors = parse(proc.stdout)["errors"]
            mismatch = [e for e in errors if e.startswith("文件指纹不一致")]
            self.assertEqual(len(mismatch), 1)
            self.assertIn("MOD-001", mismatch[0])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_set_sha256_deterministic(self):
        tmp = copy_fixture("valid")
        try:
            first = parse(run_cli(tmp, "check", "--project-root", str(tmp)).stdout)
            second = parse(run_cli(tmp, "check", "--project-root", str(tmp)).stdout)
            self.assertEqual(first["set_sha256"], second["set_sha256"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class ClosureTests(unittest.TestCase):
    def test_closure_respects_dependency_order(self):
        tmp = copy_fixture("valid")
        try:
            proc = run_cli(tmp, "closure", "--project-root", str(tmp), "--targets", "MOD-001")
            self.assertEqual(proc.returncode, 0, proc.stdout)
            data = parse(proc.stdout)
            self.assertEqual(data["closure_ids"], ["SYS-001", "CON-001", "MOD-001"])
            self.assertTrue(all(f["exists"] for f in data["files"]))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_closure_unknown_target_fails(self):
        tmp = copy_fixture("valid")
        try:
            proc = run_cli(tmp, "closure", "--project-root", str(tmp), "--targets", "MOD-999")
            self.assertEqual(proc.returncode, 1)
            self.assertIn("MOD-999", parse(proc.stdout)["missing"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class SingleFileTransactionTests(unittest.TestCase):
    def test_single_success_updates_manifest_only(self):
        tmp = copy_fixture("valid")
        try:
            other_before = (tmp / "output" / "design" / "模块设计" / "库存" / "库存管理.md").read_bytes()
            stage = run_cli(tmp, "stage-single", "--project-root", str(tmp), "--id", "MOD-001")
            self.assertEqual(stage.returncode, 0, stage.stdout)
            staged_path = Path(parse(stage.stdout)["staged_path"])
            new_content = "# 模块设计：订单管理 v2\n\n更新。\n"
            staged_path.write_text(new_content, encoding="utf-8", newline="\n")
            expected = hashlib.sha256(staged_path.read_bytes()).hexdigest()
            commit = run_cli(tmp, "commit-single", "--project-root", str(tmp))
            self.assertEqual(commit.returncode, 0, commit.stdout)
            manifest = parse((tmp / "output" / "design" / "设计集清单.json").read_text(encoding="utf-8"))
            mod = next(f for f in manifest["files"] if f["id"] == "MOD-001")
            self.assertEqual(mod["sha256"], expected)
            self.assertFalse((tmp / ".workflow" / "runtime" / "design-change" / "single").exists())
            # 无关文件保持原样
            other = parse((tmp / "output" / "design" / "设计集清单.json").read_text(encoding="utf-8"))
            mod2 = next(f for f in other["files"] if f["id"] == "MOD-002")
            self.assertEqual(mod2["sha256"], hashlib.sha256(other_before).hexdigest())
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_single_failed_check_keeps_formal_files(self):
        tmp = copy_fixture("valid")
        try:
            before = (tmp / "output" / "design" / "模块设计" / "订单" / "订单管理.md").read_text(encoding="utf-8")
            stage = run_cli(tmp, "stage-single", "--project-root", str(tmp), "--id", "MOD-001")
            self.assertEqual(stage.returncode, 0)
            # 不写 staged：commit 必须失败且正式文件不变
            commit = run_cli(tmp, "commit-single", "--project-root", str(tmp))
            self.assertEqual(commit.returncode, 2)
            after = (tmp / "output" / "design" / "模块设计" / "订单" / "订单管理.md").read_text(encoding="utf-8")
            self.assertEqual(before, after)
            self.assertTrue((tmp / ".workflow" / "runtime" / "design-change" / "single" / "active.json").exists())
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_single_interrupted_recover_restores(self):
        tmp = copy_fixture("interrupted-single")
        try:
            before = (tmp / "output" / "design" / "模块设计" / "订单" / "订单管理.md").read_text(encoding="utf-8")
            # 模拟替换途中被中断：正式文件已是半成品
            (tmp / "output" / "design" / "模块设计" / "订单" / "订单管理.md").write_text("# 半成品\n", encoding="utf-8")
            recover = run_cli(tmp, "recover", "--project-root", str(tmp))
            self.assertEqual(recover.returncode, 0, recover.stdout)
            after = (tmp / "output" / "design" / "模块设计" / "订单" / "订单管理.md").read_text(encoding="utf-8")
            self.assertEqual(before, after)
            self.assertFalse((tmp / ".workflow" / "runtime" / "design-change" / "single").exists())
            check = run_cli(tmp, "check", "--project-root", str(tmp))
            self.assertEqual(check.returncode, 0, check.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class MultiFileTransactionTests(unittest.TestCase):
    def test_multi_success(self):
        tmp = copy_fixture("valid")
        try:
            begin = run_cli(tmp, "begin", "--project-root", str(tmp), "--ids", "MOD-001", "MOD-002")
            self.assertEqual(begin.returncode, 0, begin.stdout)
            info = parse(begin.stdout)
            sdir = Path(info["staged_dir"])
            (sdir / "MOD-001__模块设计_订单_订单管理.md").write_text("# 模块设计：订单管理 v3\n", encoding="utf-8")
            (sdir / "MOD-002__模块设计_库存_库存管理.md").write_text("# 模块设计：库存管理 v3\n", encoding="utf-8")
            commit = run_cli(tmp, "commit", "--project-root", str(tmp))
            self.assertEqual(commit.returncode, 0, commit.stdout)
            self.assertIn("v3", (tmp / "output" / "design" / "模块设计" / "订单" / "订单管理.md").read_text(encoding="utf-8"))
            self.assertIn("v3", (tmp / "output" / "design" / "模块设计" / "库存" / "库存管理.md").read_text(encoding="utf-8"))
            self.assertFalse((tmp / ".workflow" / "runtime" / "design-change").exists())
            check = run_cli(tmp, "check", "--project-root", str(tmp))
            self.assertEqual(check.returncode, 0, check.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_multi_staging_interrupt_recover_restores_old(self):
        tmp = copy_fixture("interrupted-multi")
        try:
            before1 = (tmp / "output" / "design" / "模块设计" / "订单" / "订单管理.md").read_text(encoding="utf-8")
            before2 = (tmp / "output" / "design" / "模块设计" / "库存" / "库存管理.md").read_text(encoding="utf-8")
            recover = run_cli(tmp, "recover", "--project-root", str(tmp))
            self.assertEqual(recover.returncode, 0, recover.stdout)
            after1 = (tmp / "output" / "design" / "模块设计" / "订单" / "订单管理.md").read_text(encoding="utf-8")
            after2 = (tmp / "output" / "design" / "模块设计" / "库存" / "库存管理.md").read_text(encoding="utf-8")
            self.assertEqual(before1, after1)
            self.assertEqual(before2, after2)
            check = run_cli(tmp, "check", "--project-root", str(tmp))
            self.assertEqual(check.returncode, 0, check.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_multi_replacing_completes_new_state(self):
        tmp = copy_fixture("interrupted-multi")
        try:
            w = tmp / ".workflow" / "runtime" / "design-change"
            sdir = w / "staged"
            active_path = w / "active.json"
            active = json.loads(active_path.read_text(encoding="utf-8"))
            active["phase"] = "replacing"
            active_path.write_text(json.dumps(active, ensure_ascii=False, indent=2), encoding="utf-8")
            (sdir / "MOD-001__模块设计_订单_订单管理.md").write_text("# 模块设计：订单管理 NEW\n", encoding="utf-8")
            (sdir / "MOD-002__模块设计_库存_库存管理.md").write_text("# 模块设计：库存管理 NEW\n", encoding="utf-8")
            recover = run_cli(tmp, "recover", "--project-root", str(tmp))
            self.assertEqual(recover.returncode, 0, recover.stdout)
            self.assertIn("NEW", (tmp / "output" / "design" / "模块设计" / "订单" / "订单管理.md").read_text(encoding="utf-8"))
            check = run_cli(tmp, "check", "--project-root", str(tmp))
            self.assertEqual(check.returncode, 0, check.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = copy_fixture("valid")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_record_and_check_inputs(self):
        rec = run_cli(self.tmp, "record-inputs", "--project-root", str(self.tmp),
                      "--artifact", "prd", "--target-id", "prd:订单", "--target-name", "订单",
                      "--output-path", "output/prd/prd.md", "--output-locator", "## 4.6 订单",
                      "--inputs", "SYS-001,CON-001,MOD-001")
        self.assertEqual(rec.returncode, 0, rec.stdout)
        prov = json.loads((self.tmp / ".workflow" / "provenance" / "prd.json").read_text(encoding="utf-8"))
        self.assertEqual(prov["targets"][0]["status"], "current")
        self.assertEqual(len(prov["targets"][0]["design_inputs"]), 3)
        checked = parse(run_cli(self.tmp, "check-inputs", "--project-root", str(self.tmp), "--artifact", "prd").stdout)
        self.assertEqual(checked["targets"][0]["status"], "current")

    def test_external_change_marks_affected(self):
        run_cli(self.tmp, "record-inputs", "--project-root", str(self.tmp),
                "--artifact", "prd", "--target-id", "prd:订单", "--target-name", "订单",
                "--output-path", "output/prd/prd.md", "--output-locator", "## 4.6 订单",
                "--inputs", "SYS-001,CON-001,MOD-001")
        (self.tmp / "output" / "design" / "模块设计" / "订单" / "订单管理.md").write_text("# 外部修改\n", encoding="utf-8")
        checked = parse(run_cli(self.tmp, "check-inputs", "--project-root", str(self.tmp), "--artifact", "prd").stdout)
        self.assertEqual(checked["targets"][0]["status"], "affected")
        self.assertTrue(checked["targets"][0]["actual_mismatch"])

    def test_commit_marks_provenance_affected(self):
        run_cli(self.tmp, "record-inputs", "--project-root", str(self.tmp),
                "--artifact", "prd", "--target-id", "prd:订单", "--target-name", "订单",
                "--output-path", "output/prd/prd.md", "--output-locator", "## 4.6 订单",
                "--inputs", "SYS-001,CON-001,MOD-001")
        stage = run_cli(self.tmp, "stage-single", "--project-root", str(self.tmp), "--id", "MOD-001")
        staged_path = Path(parse(stage.stdout)["staged_path"])
        staged_path.write_text("# 模块设计：订单管理 v2\n", encoding="utf-8")
        commit = run_cli(self.tmp, "commit-single", "--project-root", str(self.tmp))
        self.assertEqual(commit.returncode, 0, commit.stdout)
        prov = json.loads((self.tmp / ".workflow" / "provenance" / "prd.json").read_text(encoding="utf-8"))
        t = prov["targets"][0]
        self.assertEqual(t["status"], "affected")
        self.assertEqual(t["affected_by"], ["MOD-001"])
        self.assertEqual(t["check_status"], "not_run")

    def test_commit_organization_keeps_provenance_current(self):
        # D-07 纯组织变化：commit --semantic organization 只更新指纹，下游保持 current
        run_cli(self.tmp, "record-inputs", "--project-root", str(self.tmp),
                "--artifact", "prd", "--target-id", "prd:订单", "--target-name", "订单",
                "--output-path", "output/prd/prd.md", "--output-locator", "## 4.6 订单",
                "--inputs", "SYS-001,CON-001,MOD-001")
        stage = run_cli(self.tmp, "stage-single", "--project-root", str(self.tmp), "--id", "MOD-001")
        staged_path = Path(parse(stage.stdout)["staged_path"])
        staged_path.write_text("# 模块设计：订单管理（组织整理）\n", encoding="utf-8")
        commit = run_cli(self.tmp, "commit-single", "--project-root", str(self.tmp), "--semantic", "organization")
        self.assertEqual(commit.returncode, 0, commit.stdout)
        prov = json.loads((self.tmp / ".workflow" / "provenance" / "prd.json").read_text(encoding="utf-8"))
        t = prov["targets"][0]
        self.assertEqual(t["status"], "current")
        self.assertEqual(t["affected_by"], [])
        self.assertEqual(t["check_status"], "passed")
        # 指纹已更新为 staged 新内容
        manifest = json.loads((self.tmp / "output" / "design" / "设计集清单.json").read_text(encoding="utf-8"))
        mod = next(f for f in manifest["files"] if f["id"] == "MOD-001")
        inp = next(i for i in t["design_inputs"] if i["id"] == "MOD-001")
        self.assertEqual(inp["sha256"], mod["sha256"])

    def test_check_inputs_reports_incomplete_when_provenance_missing(self):
        # F：下游产物存在但 provenance 缺失时，check-inputs 必须报 incomplete，不静默当无影响
        prd_dir = self.tmp / "output" / "prd"
        prd_dir.mkdir(parents=True, exist_ok=True)
        (prd_dir / "prd.md").write_text("# PRD 订单\n", encoding="utf-8")
        checked = parse(run_cli(self.tmp, "check-inputs", "--project-root", str(self.tmp), "--artifact", "prd").stdout)
        statuses = [t["status"] for t in checked["targets"]]
        self.assertIn("incomplete", statuses)
        incomplete = next(t for t in checked["targets"] if t["status"] == "incomplete")
        self.assertIn("provenance_missing", incomplete.get("reason", ""))


class GuideTypeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = copy_fixture("valid")
        self.gui_001, self.gui_002 = add_guide_fixture(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _manifest(self) -> dict:
        path = self.tmp / "output" / "design" / "设计集清单.json"
        return json.loads(path.read_text(encoding="utf-8"))

    def _write_manifest(self, manifest: dict) -> None:
        path = self.tmp / "output" / "design" / "设计集清单.json"
        parts = []
        for item in sorted(manifest["files"], key=lambda entry: entry["id"]):
            parts.append(item["id"] + item["path"] + item["sha256"])
        manifest["set_sha256"] = hashlib.sha256("".join(parts).encode("utf-8")).hexdigest()
        path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def test_guide_registration_and_map_reference(self):
        proc = run_cli(self.tmp, "check", "--project-root", str(self.tmp))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_guide_module_must_be_null(self):
        manifest = self._manifest()
        next(e for e in manifest["files"] if e["id"] == "GUI-001")["module"] = "订单"
        self._write_manifest(manifest)
        proc = run_cli(self.tmp, "check", "--project-root", str(self.tmp))
        self.assertEqual(proc.returncode, 2)
        self.assertTrue(any("module 必须为 null" in e for e in parse(proc.stdout)["errors"]))

    def test_non_guide_cannot_depend_on_guide(self):
        manifest = self._manifest()
        next(e for e in manifest["files"] if e["id"] == "MOD-001")["depends_on"].append("GUI-001")
        self._write_manifest(manifest)
        proc = run_cli(self.tmp, "check", "--project-root", str(self.tmp))
        self.assertEqual(proc.returncode, 2)
        self.assertTrue(any("不得依赖体验指南" in e for e in parse(proc.stdout)["errors"]))

    def test_experience_semantic_rejects_mixed_transaction(self):
        stage = run_cli(self.tmp, "stage-single", "--project-root", str(self.tmp), "--id", "MOD-001")
        self.assertEqual(stage.returncode, 0, stage.stdout)
        Path(parse(stage.stdout)["staged_path"]).write_text("# 订单管理（混改）\n", encoding="utf-8")
        commit = run_cli(self.tmp, "commit-single", "--project-root", str(self.tmp), "--semantic", "experience")
        self.assertEqual(commit.returncode, 2)
        self.assertTrue(any("只允许提交 guide" in e for e in parse(commit.stdout)["errors"]))

    def test_experience_commit_marks_only_prototype_affected(self):
        prd = run_cli(
            self.tmp, "record-inputs", "--project-root", str(self.tmp),
            "--artifact", "prd", "--target-id", "prd:订单", "--target-name", "订单",
            "--output-path", "output/prd/prd.md", "--output-locator", "## 4.6 订单",
            "--inputs", "SYS-001,CON-001,MOD-001",
        )
        self.assertEqual(prd.returncode, 0, prd.stdout)
        proto = run_cli(
            self.tmp, "record-inputs", "--project-root", str(self.tmp),
            "--artifact", "prototype", "--target-id", "prototype:订单", "--target-name", "订单",
            "--output-path", "output/prototype/src/pages/order.js", "--output-locator", "订单列表",
            "--inputs", "SYS-001,CON-001,MOD-001,GUI-001,GUI-002",
        )
        self.assertEqual(proto.returncode, 0, proto.stdout)
        stage = run_cli(self.tmp, "stage-single", "--project-root", str(self.tmp), "--id", "GUI-001")
        self.assertEqual(stage.returncode, 0, stage.stdout)
        Path(parse(stage.stdout)["staged_path"]).write_text(
            GUIDE_DESIGN_CONTENT + "\n## 七、局部模式覆写与禁则\n\n运行态势页使用深色。\n",
            encoding="utf-8",
        )
        commit = run_cli(self.tmp, "commit-single", "--project-root", str(self.tmp), "--semantic", "experience")
        self.assertEqual(commit.returncode, 0, commit.stdout)
        prd_prov = json.loads((self.tmp / ".workflow" / "provenance" / "prd.json").read_text(encoding="utf-8"))
        proto_prov = json.loads((self.tmp / ".workflow" / "provenance" / "prototype.json").read_text(encoding="utf-8"))
        prd_target = prd_prov["targets"][0]
        proto_target = proto_prov["targets"][0]
        self.assertEqual(prd_target["status"], "current")
        self.assertEqual(prd_target["affected_by"], [])
        self.assertEqual(proto_target["status"], "affected")
        self.assertEqual(proto_target["affected_by"], ["GUI-001"])
        self.assertEqual(proto_target["check_status"], "not_run")

    def test_prd_record_inputs_rejects_guide(self):
        proc = run_cli(
            self.tmp, "record-inputs", "--project-root", str(self.tmp),
            "--artifact", "prd", "--target-id", "prd:订单", "--target-name", "订单",
            "--output-path", "output/prd/prd.md", "--output-locator", "## 4.6 订单",
            "--inputs", "SYS-001,GUI-001",
        )
        self.assertEqual(proc.returncode, 2)
        self.assertTrue(any("PRD 不得登记体验指南" in e for e in parse(proc.stdout)["errors"]))

    def test_interrupted_experience_recover_keeps_prd_current(self):
        run_cli(
            self.tmp, "record-inputs", "--project-root", str(self.tmp),
            "--artifact", "prd", "--target-id", "prd:订单", "--target-name", "订单",
            "--output-path", "output/prd/prd.md", "--output-locator", "## 4.6 订单",
            "--inputs", "SYS-001,CON-001,MOD-001",
        )
        run_cli(
            self.tmp, "record-inputs", "--project-root", str(self.tmp),
            "--artifact", "prototype", "--target-id", "prototype:订单", "--target-name", "订单",
            "--output-path", "output/prototype/src/pages/order.js", "--output-locator", "订单列表",
            "--inputs", "SYS-001,GUI-001,GUI-002",
        )
        stage = run_cli(self.tmp, "stage-single", "--project-root", str(self.tmp), "--id", "GUI-002")
        Path(parse(stage.stdout)["staged_path"]).write_text(GUIDE_LAYOUT_CONTENT + "\n补充行。\n", encoding="utf-8")
        active_path = self.tmp / ".workflow" / "runtime" / "design-change" / "single" / "active.json"
        active = json.loads(active_path.read_text(encoding="utf-8"))
        active["phase"] = "replacing"
        active["semantic"] = "experience"
        active_path.write_text(json.dumps(active, ensure_ascii=False, indent=2), encoding="utf-8")
        recovered = run_cli(self.tmp, "recover", "--project-root", str(self.tmp))
        self.assertEqual(recovered.returncode, 0, recovered.stdout)
        prd_prov = json.loads((self.tmp / ".workflow" / "provenance" / "prd.json").read_text(encoding="utf-8"))
        proto_prov = json.loads((self.tmp / ".workflow" / "provenance" / "prototype.json").read_text(encoding="utf-8"))
        self.assertEqual(prd_prov["targets"][0]["status"], "current")
        self.assertEqual(proto_prov["targets"][0]["status"], "affected")

    def test_prototype_record_inputs_requires_all_guides(self):
        missing = run_cli(
            self.tmp, "record-inputs", "--project-root", str(self.tmp),
            "--artifact", "prototype", "--target-id", "prototype:订单", "--target-name", "订单",
            "--output-path", "output/prototype/src/pages/order.js", "--output-locator", "订单列表",
            "--inputs", "SYS-001,GUI-001",
        )
        self.assertEqual(missing.returncode, 2)
        self.assertTrue(any("全部 guide" in e for e in parse(missing.stdout)["errors"]))
        complete = run_cli(
            self.tmp, "record-inputs", "--project-root", str(self.tmp),
            "--artifact", "prototype", "--target-id", "prototype:订单", "--target-name", "订单",
            "--output-path", "output/prototype/src/pages/order.js", "--output-locator", "订单列表",
            "--inputs", "SYS-001,GUI-001,GUI-002",
        )
        self.assertEqual(complete.returncode, 0, complete.stdout)

    def test_no_guide_project_prototype_inputs_stay_compatible(self):
        tmp = copy_fixture("valid")
        try:
            proc = run_cli(
                tmp, "record-inputs", "--project-root", str(tmp),
                "--artifact", "prototype", "--target-id", "prototype:订单", "--target-name", "订单",
                "--output-path", "output/prototype/src/pages/order.js", "--output-locator", "订单列表",
                "--inputs", "SYS-001,MOD-001",
            )
            self.assertEqual(proc.returncode, 0, proc.stdout)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class RefreshTests(unittest.TestCase):
    def test_refresh_recomputes_fingerprints(self):
        # C：refresh 重算文件 sha256 与 set_sha256 并写回清单
        tmp = copy_fixture("valid")
        try:
            # 破坏一个指纹
            manifest_path = tmp / "output" / "design" / "设计集清单.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["files"][3]["sha256"] = "0" * 64
            manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
            before = parse(run_cli(tmp, "check", "--project-root", str(tmp)).stdout)
            self.assertFalse(before["ok"])
            refreshed = parse(run_cli(tmp, "refresh", "--project-root", str(tmp)).stdout)
            self.assertTrue(refreshed["ok"])
            self.assertIn("MOD-001", refreshed["updated"])
            after = parse(run_cli(tmp, "check", "--project-root", str(tmp)).stdout)
            self.assertTrue(after["ok"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
