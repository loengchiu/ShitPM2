#!/usr/bin/env python3
"""design-index.py 及其下游一致性接入的直接测试。"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = Path(__file__).with_name("design-index.py")


def load_module():
    spec = importlib.util.spec_from_file_location("design_index", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


VALID_DESIGN = """# 设计基线

### 页面：订单列表
目的：查看和处理订单
角色：运营人员
进入条件：已登录
数据范围：本人所属组织订单
主要状态：待处理、已完成

#### 区块：筛选条件
目的：按条件缩小订单范围

##### 字段：订单编号
业务含义：订单的唯一业务编号
必填：是
来源：订单服务
展示条件：始终展示
输入编辑：可输入，不可修改已有值
取值默认：默认空值
交互：文本输入
校验反馈：格式错误时提示

##### 字段：状态
业务含义：订单当前处理状态
来源：订单服务
展示条件：始终展示
输入编辑：可选择
取值默认：默认全部
交互：单选
校验反馈：无

##### 操作：查询
适用角色：运营人员
可用条件：输入条件合法
确认：无需确认
成功结果：刷新订单列表
状态变化：无
失败恢复：保留当前筛选条件并提示
去向：仍停留在订单列表
"""

VALID_PRD = """# 订单 PRD

## 3. 功能需求

### 3.1 订单管理

#### 3.1.1 模块公共规则

##### 角色权限

| 角色 | 核心能力 | 可见数据范围 | 隔离规则 |
|---|---|---|---|
| 运营人员 | 查询订单 | 本人所属组织订单 | 同页按组织隔离 |

##### 核心状态流转

| 状态 | 触发动作 | 下一状态 |
|---|---|---|
| 待处理 | 处理完成 | 已完成 |
| 已完成 | 无 | 已完成（终态） |

#### 3.1.2 订单列表

##### 页面基础规则

- **菜单路径**：订单管理 / 订单列表
- **适用角色**：运营人员
- **可见数据范围**：本人所属组织订单
- **默认筛选**：全部
- **默认排序**：订单编号倒序
- **分页**：每页 20 条
- **空状态**：暂无订单

##### 字段规格

###### 筛选条件（只读类，5 列）

| 字段名 | 类型 | 来源 | 计算口径 | 展示规则 |
|---|---|---|---|---|
| 订单编号 | 文本 | 订单服务 | 取订单唯一业务编号 | 始终展示 |
| 状态 | 枚举：待处理、已完成 | 订单服务 | 取订单当前处理状态 | 始终展示 |

##### 页面操作

| 操作名称 | 适用角色 | 校验 | 执行结果 |
|---|---|---|---|
| 查询 | 运营人员 | 输入条件合法 | 刷新订单列表 |

##### 验收场景

| 场景 | 输入 | 预期输出 | 精度或判定 |
|---|---|---|---|
| 查询订单 | 已有订单 | 展示订单编号和状态 | 字段值精确匹配 |
"""

VALID_HTML = """export function mount(root) {
  root.innerHTML = `<section data-mark-scope="筛选条件"><label data-field="订单编号">订单编号</label><label data-field="状态">状态</label><button type="button" data-operation="查询">查询</button><span data-state="待处理">待处理</span><span data-state="已完成">已完成</span></section>`;
}
"""


STANDARD_PRD = """# 订单 PRD

## 3. 功能需求

### 3.1 订单管理

#### 3.1.1 模块公共规则

##### 角色权限

| 角色 | 核心能力 | 可见数据范围 | 隔离规则 |
|---|---|---|---|
| 运营人员 | 查询订单 | 本人所属组织订单 | 同页按组织隔离 |

##### 核心状态流转

| 状态 | 触发动作 | 下一状态 |
|---|---|---|
| 待处理 | 处理完成 | 已完成 |
| 已完成 | 无 | 已完成（终态） |

#### 3.1.2 订单列表

##### 页面基础规则

- **菜单路径**：订单管理 / 订单列表
- **适用角色**：运营人员
- **可见数据范围**：本人所属组织订单
- **默认筛选**：全部
- **默认排序**：订单编号倒序
- **分页**：每页 20 条
- **空状态**：暂无订单

##### 字段规格

###### 订单列表（只读类，5 列）

| 字段名 | 类型 | 来源 | 计算口径 | 展示规则 |
|---|---|---|---|---|
| 订单编号 | 文本 | 订单服务 | 取订单唯一业务编号 | 始终展示 |
| 状态 | 枚举：待处理、已完成 | 订单服务 | 取订单当前处理状态 | 始终展示 |

##### 验收场景

| 场景 | 输入 | 预期输出 | 精度或判定 |
|---|---|---|---|
| 查看订单 | 已有订单 | 展示订单编号和状态 | 字段值精确匹配 |
"""

LEGACY_DESIGN = """# 设计基线

## 页面说明

| 页面 | 目的 | 角色 |
|---|---|---|
| 订单列表 | 查看和处理订单 | 运营人员 |

## 字段定义

| 字段 | 来源 |
|---|---|
| 订单编号 | 订单服务 |
"""

TABLE_DESIGN = """# 设计基线

## 七、页面、区块、字段与操作设计

### 页面清单（可选速览）

| 页面 | 用户任务 | 适用角色 | 主要入口/去向 |
| --- | --- | --- | --- |
| 订单列表 | 查看和处理订单 | 运营人员 | 工作台进入 |

### 页面：订单列表

- 页面目的：查看和处理订单
- 适用角色：运营人员
- 进入条件：已登录
- 数据范围：本人所属组织订单
- 主要状态：待处理、已完成

#### 区块：筛选条件

- 区块目的：按条件缩小订单范围

##### 字段表

| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 订单编号 | 订单的唯一业务编号 | 订单服务 | 始终展示 | 可输入，不可修改已有值 | 默认空值 | 文本输入 | 格式错误时提示 |
| 状态 | 订单当前处理状态 | 订单服务 | 始终展示 | 可选择 | 默认全部 | 单选 | 无 |

#### 页面操作

- 区块目的：定义本页面可执行的业务操作及其结果。

##### 操作表

| 操作 | 适用角色 | 入口/触发方式 | 输入（字段级） | 展示与可用条件 | 是否二次确认 | 成功结果 | 数据与状态变化 | 失败与恢复 | 后续去向 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 查询 | 运营人员 | 页面上“查询”按钮 | 见筛选区块字段表 | 输入条件合法 | 否 | 刷新订单列表 | 无 | 保留当前筛选条件并提示 | 仍停留在订单列表 |
"""


class DesignIndexTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        design_dir = self.root / "output" / "design"
        module_dir = design_dir / "模块设计" / "订单"
        module_dir.mkdir(parents=True)
        module_path = module_dir / "订单管理.md"
        module_path.write_text(VALID_DESIGN, encoding="utf-8")
        map_path = design_dir / "设计地图.md"
        map_path.write_text("# 设计地图\n\n## 模块与职责\n\n- MOD-001 [订单](模块设计/订单/订单管理.md)：负责订单。\n", encoding="utf-8")
        manifest = {
            "schema_version": "shitpm-design-set/v1",
            "set_sha256": "",
            "files": [
                {"id": "MAP-001", "path": "设计地图.md", "type": "map", "module": None, "business_chains": [], "depends_on": [], "sha256": hashlib.sha256(map_path.read_bytes()).hexdigest()},
                {"id": "MOD-001", "path": "模块设计/订单/订单管理.md", "type": "module", "module": "订单", "business_chains": ["订单业务链"], "depends_on": [], "sha256": hashlib.sha256(module_path.read_bytes()).hexdigest()},
            ],
            "decisions": [],
        }
        parts = []
        for f in sorted(manifest["files"], key=lambda x: x["id"]):
            parts.append(f["id"] + f["path"] + f["sha256"])
        manifest["set_sha256"] = hashlib.sha256("".join(parts).encode("utf-8")).hexdigest()
        (design_dir / "设计集清单.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        self.mod = load_module()

    def tearDown(self):
        self.temp.cleanup()

    def run_cli(self, command, *extra):
        completed = subprocess.run(
            [sys.executable, str(SCRIPT), command, "--project-root", str(self.root), *extra],
            text=True,
            capture_output=True,
            check=False,
        )
        return completed.returncode, json.loads(completed.stdout)

    def write_downstream(self, prd=None, html=None):
        if prd is not None:
            path = self.root / "output" / "prd"
            path.mkdir(parents=True, exist_ok=True)
            (path / "prd.md").write_text(prd, encoding="utf-8")
        if html is not None:
            path = self.root / "output" / "prototype" / "src"
            (path / "pages").mkdir(parents=True, exist_ok=True)
            (path / "pages" / "order.js").write_text(html, encoding="utf-8")
            (path / "routes.js").write_text(
                'export const routes = [{ path: "/orders", title: "订单列表", page: "order" }, { path: "*", title: "页面不存在", page: null }];\n',
                encoding="utf-8",
            )
            (path / "workflow.js").write_text(
                'export const workflows = { order: { states: { pending: { label: "待处理" }, done: { label: "已完成" } }, actions: [{ key: "query", label: "查询", operation: "查询", from: ["pending"] }] } };\n',
                encoding="utf-8",
            )
        code, output = self.run_cli("compile")
        self.assertEqual(code, 0, output)

    def add_guide(self, layout_pages=("订单列表",)):
        design_dir = self.root / "output" / "design"
        guide_dir = design_dir / "体验指南"
        guide_dir.mkdir(parents=True, exist_ok=True)
        design_md = guide_dir / "DESIGN.md"
        design_md.write_text("# 体验指南：风格输入\n\n七段内容。\n", encoding="utf-8")
        layout_md = guide_dir / "页面布局方案.md"
        layout_md.write_text(
            "# 体验指南：页面布局方案\n\n" + "\n\n".join(
                f"### 页面布局：{name}\n\n- 界面模式：操作型中后台" for name in layout_pages
            ) + "\n",
            encoding="utf-8",
        )
        manifest_path = design_dir / "设计集清单.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["files"].extend([
            {"id": "GUI-001", "path": "体验指南/DESIGN.md", "type": "guide", "module": None,
             "business_chains": [], "depends_on": [],
             "sha256": hashlib.sha256(design_md.read_bytes()).hexdigest()},
            {"id": "GUI-002", "path": "体验指南/页面布局方案.md", "type": "guide", "module": None,
             "business_chains": [], "depends_on": ["GUI-001"],
             "sha256": hashlib.sha256(layout_md.read_bytes()).hexdigest()},
        ])
        parts = []
        for item in sorted(manifest["files"], key=lambda entry: entry["id"]):
            parts.append(item["id"] + item["path"] + item["sha256"])
        manifest["set_sha256"] = hashlib.sha256("".join(parts).encode("utf-8")).hexdigest()
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    def run_downstream(self, script_name):
        return subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "python" / script_name), "--project-root", str(self.root)],
            text=True,
            capture_output=True,
            check=False,
        )

    def test_compile_and_check_are_deterministic(self):
        first = self.mod.compile_index(self.root)
        second = self.mod.compile_index(self.root)
        self.assertEqual(first, second)
        self.assertEqual(first["file_sha256"]["MOD-001"], hashlib.sha256((self.root / "output" / "design" / "模块设计" / "订单" / "订单管理.md").read_bytes()).hexdigest())
        self.assertEqual(first["summary"], {"files": 2, "pages": 1, "blocks": 1, "fields": 2, "operations": 1, "errors": 0})
        self.assertEqual(first["pages"][0]["blocks"][0]["fields"][0]["name"], "订单编号")
        self.assertEqual(first["pages"][0]["blocks"][0]["operations"][0]["attributes"]["success_result"], "刷新订单列表")
        self.assertEqual({item["name"] for item in first["states"]}, {"待处理", "已完成"})

        code, output = self.run_cli("compile")
        self.assertEqual(code, 0, output)
        self.assertTrue((self.root / self.mod.INDEX_RELATIVE_PATH).is_file())
        code, output = self.run_cli("check")
        self.assertEqual(code, 0, output)
        self.assertTrue(output["ok"])

    def test_guide_experience_is_non_blocking_and_keeps_summary(self):
        self.add_guide(layout_pages=("订单列表", "库存看板"))
        data = self.mod.compile_index(self.root)
        self.assertIn("experience", data)
        experience = data["experience"]
        self.assertTrue(experience["has_design_md"])
        self.assertEqual(experience["layout_pages"], ["订单列表", "库存看板"])
        self.assertEqual(experience["missing_pages"], [])
        self.assertEqual(experience["orphan_pages"], ["库存看板"])
        self.assertEqual(set(data["summary"]), {"files", "pages", "blocks", "fields", "operations", "errors"})
        self.assertEqual(data["errors"], [])
        code, output = self.run_cli("compile")
        self.assertEqual(code, 0, output)

    def test_prd_only_project_has_no_experience_key(self):
        data = self.mod.compile_index(self.root)
        self.assertNotIn("experience", data)
        self.assertEqual(data["summary"], {"files": 2, "pages": 1, "blocks": 1, "fields": 2, "operations": 1, "errors": 0})

    def test_stale_index_with_new_guide_needs_recompile(self):
        code, output = self.run_cli("compile")
        self.assertEqual(code, 0, output)
        self.add_guide()
        stale = self.run_cli("check")
        self.assertNotEqual(stale[0], 0, stale[1])
        recompiled = self.run_cli("compile")
        self.assertEqual(recompiled[0], 0, recompiled[1])
        checked = self.run_cli("check")
        self.assertEqual(checked[0], 0, checked[1])
        index = json.loads((self.root / self.mod.INDEX_RELATIVE_PATH).read_text(encoding="utf-8"))
        self.assertIn("experience", index)

    def test_missing_attribute_and_invalid_level_fail(self):
        bad = VALID_DESIGN.replace("校验反馈：格式错误时提示\n", "").replace("#### 区块：筛选条件", "### 区块：筛选条件")
        (self.root / "output" / "design" / "模块设计" / "订单" / "订单管理.md").write_text(bad, encoding="utf-8")
        data = self.mod.compile_index(self.root)
        codes = {item["code"] for item in data["errors"]}
        self.assertIn("missing_attribute", codes)
        self.assertIn("block_without_page", codes)
        code, output = self.run_cli("compile")
        self.assertEqual(code, 1, output)
        self.assertFalse(output["ok"])

    def test_duplicate_and_semantic_conflict_fail(self):
        duplicate = VALID_DESIGN.replace(
            "##### 字段：状态\n业务含义：订单当前处理状态",
            "##### 字段：状态\n业务含义：另一个含义\n来源：其他服务\n展示条件：始终展示\n输入编辑：可选择\n取值默认：默认全部\n交互：单选\n校验反馈：无\n\n##### 字段：状态\n业务含义：订单当前处理状态",
        )
        (self.root / "output" / "design" / "模块设计" / "订单" / "订单管理.md").write_text(duplicate, encoding="utf-8")
        data = self.mod.compile_index(self.root)
        codes = {item["code"] for item in data["errors"]}
        self.assertIn("duplicate_entity", codes)
        self.assertIn("semantic_conflict", codes)

    def test_check_rejects_hash_or_index_tampering(self):
        code, output = self.run_cli("compile")
        self.assertEqual(code, 0, output)
        design_path = self.root / "output" / "design" / "模块设计" / "订单" / "订单管理.md"
        design_path.write_text(VALID_DESIGN.replace("订单列表", "我的订单列表", 1), encoding="utf-8")
        code, output = self.run_cli("check")
        self.assertEqual(code, 1, output)
        self.assertFalse(output["ok"])
        self.assertIn("指纹", output.get("error", ""))

        design_path.write_text(VALID_DESIGN, encoding="utf-8")
        index_path = self.root / self.mod.INDEX_RELATIVE_PATH
        data = json.loads(index_path.read_text(encoding="utf-8"))
        data["pages"][0]["name"] = "不存在的页面"
        index_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        code, output = self.run_cli("check")
        self.assertEqual(code, 1, output)
        self.assertIn("索引内容", output.get("error", ""))

    def test_standard_prd_format_accepts_indexed_design(self):
        self.write_downstream(STANDARD_PRD)
        run = self.run_downstream("prd-consistency-check.py")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual(result["design_index"]["structure"]["missing"], [])
        self.assertEqual(result["design_index"]["structure"]["hallucinated"], [])

    def test_standard_prd_missing_field_is_rejected(self):
        self.write_downstream(STANDARD_PRD.replace("| 状态 | 枚举：待处理、已完成 | 订单服务 | 取订单当前处理状态 | 始终展示 |\n", ""))
        run = self.run_downstream("prd-consistency-check.py")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        missing = json.loads(run.stdout)["design_index"]["structure"]["missing"]
        self.assertTrue(any(item.get("name") == "状态" for item in missing))

    def test_table_preamble_does_not_discard_valid_table(self):
        with_preamble = TABLE_DESIGN.replace(
            "##### 字段表\n\n|",
            "##### 字段表\n\n以下字段用于描述订单筛选条件。\n\n<!-- 表格说明 -->\n\n|",
        ).replace(
            "##### 操作表\n\n|",
            "##### 操作表\n\n以下操作用于完成订单查询。\n\n<!-- 操作说明 -->\n\n|",
        )
        (self.root / "output" / "design" / "模块设计" / "订单" / "订单管理.md").write_text(with_preamble, encoding="utf-8")
        code, output = self.run_cli("compile", "--require-current-format")
        self.assertEqual(code, 0, output)
        self.assertTrue(output["ok"])

    def test_table_format_compiles_with_complete_field_and_operation_index(self):
        (self.root / "output" / "design" / "模块设计" / "订单" / "订单管理.md").write_text(TABLE_DESIGN, encoding="utf-8")
        code, output = self.run_cli("compile", "--require-current-format")
        self.assertEqual(code, 0, output)
        self.assertEqual(output["summary"], {"files": 2, "pages": 1, "blocks": 2, "fields": 2, "operations": 1, "errors": 0})
        index = json.loads((self.root / self.mod.INDEX_RELATIVE_PATH).read_text(encoding="utf-8"))
        self.assertEqual([item["name"] for item in index["fields"]], ["订单编号", "状态"])
        self.assertEqual(index["operations"][0]["name"], "查询")
        self.assertEqual(index["operations"][0]["attributes"]["state_change"], "无")

    def test_current_format_rejects_legacy_field_and_operation_headings(self):
        code, output = self.run_cli("compile", "--require-current-format")
        self.assertEqual(code, 1, output)
        codes = {item["code"] for item in output["errors"]}
        self.assertIn("outdated_field_format", codes)
        self.assertIn("outdated_operation_format", codes)

    def test_table_headers_and_page_summary_are_gated(self):
        invalid = TABLE_DESIGN.replace("| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |", "| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 交互方式 | 校验与反馈 |")
        (self.root / "output" / "design" / "模块设计" / "订单" / "订单管理.md").write_text(invalid, encoding="utf-8")
        code, output = self.run_cli("compile", "--require-current-format")
        self.assertEqual(code, 1, output)
        self.assertTrue(any(item["code"] == "invalid_field_table_headers" for item in output["errors"]))

        mismatch = TABLE_DESIGN.replace("| 订单列表 | 查看和处理订单 | 运营人员 | 工作台进入 |", "| 其他页面 | 其他任务 | 运营人员 | 工作台进入 |")
        (self.root / "output" / "design" / "模块设计" / "订单" / "订单管理.md").write_text(mismatch, encoding="utf-8")
        code, output = self.run_cli("compile", "--require-current-format")
        self.assertEqual(code, 1, output)
        codes = {item["code"] for item in output["errors"]}
        self.assertIn("page_summary_missing_detail", codes)
        self.assertIn("page_detail_missing_summary", codes)

    def test_combined_field_and_empty_blocks_are_gated(self):
        combined = TABLE_DESIGN.replace("| 状态 | 订单当前处理状态 |", "| 状态 / 订单状态 | 订单当前处理状态 |")
        (self.root / "output" / "design" / "模块设计" / "订单" / "订单管理.md").write_text(combined, encoding="utf-8")
        code, output = self.run_cli("compile", "--require-current-format")
        self.assertEqual(code, 1, output)
        self.assertTrue(any(item["code"] == "combined_field_name" for item in output["errors"]))

        empty = TABLE_DESIGN.replace("#### 区块：筛选条件", "#### 区块：空区块\n\n- 区块目的：暂未定义\n\n#### 区块：筛选条件")
        (self.root / "output" / "design" / "模块设计" / "订单" / "订单管理.md").write_text(empty, encoding="utf-8")
        code, output = self.run_cli("compile", "--require-current-format")
        self.assertEqual(code, 1, output)
        self.assertTrue(any(item["code"] == "block_without_items" for item in output["errors"]))

    def test_prd_and_prototype_accept_complete_structure(self):
        self.write_downstream(VALID_PRD, VALID_HTML)
        prd_run = self.run_downstream("prd-consistency-check.py")
        self.assertEqual(prd_run.returncode, 0, prd_run.stdout + prd_run.stderr)
        prd_result = json.loads(prd_run.stdout)
        self.assertTrue(prd_result["design_index"]["used"])
        self.assertEqual(prd_result["design_index"]["structure"]["missing"], [])
        prototype_run = self.run_downstream("prototype-consistency-check.py")
        self.assertEqual(prototype_run.returncode, 0, prototype_run.stdout + prototype_run.stderr)
        prototype_result = json.loads(prototype_run.stdout)
        self.assertFalse(prototype_result["classification"]["deterministic_conflicts"])

    def test_prd_detects_missing_added_and_changed_indexed_items(self):
        # 新格式（design-index 激活）下：页面/字段按名称级确定比较；
        # 缺失字段只输出 possible_omission 候选（退出码 0）；新增字段为确定性幻觉（退出码 1）；
        # 新格式正文属性（必填/来源/成功结果）不再逐字比较，差异归语义判断，不产生 attribute_mismatch。
        self.write_downstream(STANDARD_PRD)
        missing = STANDARD_PRD.replace("| 状态 | 枚举：待处理、已完成 | 订单服务 | 取订单当前处理状态 | 始终展示 |\n", "")
        (self.root / "output" / "prd" / "prd.md").write_text(missing, encoding="utf-8")
        run = self.run_downstream("prd-consistency-check.py")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        report = json.loads(run.stdout)
        self.assertTrue(any(item.get("name") == "状态" for item in report["design_index"]["structure"]["missing"]))
        self.assertEqual(report.get("exit_reason"), "possible_omission")

        added = STANDARD_PRD.replace(
            "| 状态 | 枚举：待处理、已完成 | 订单服务 | 取订单当前处理状态 | 始终展示 |\n",
            "| 状态 | 枚举：待处理、已完成 | 订单服务 | 取订单当前处理状态 | 始终展示 |\n"
            "| 额外字段 | 文本 | 订单服务 | 取幻觉值 | 始终展示 |\n",
        )
        (self.root / "output" / "prd" / "prd.md").write_text(added, encoding="utf-8")
        run = self.run_downstream("prd-consistency-check.py")
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        report = json.loads(run.stdout)
        self.assertTrue(any(item.get("name") == "额外字段" for item in report["design_index"]["structure"]["hallucinated"]))
        self.assertEqual(report.get("exit_reason"), "deterministic_conflict")

        changed = STANDARD_PRD.replace("| 订单编号 | 文本 | 订单服务 |", "| 订单编号 | 整数 | 订单服务 |", 1)
        (self.root / "output" / "prd" / "prd.md").write_text(changed, encoding="utf-8")
        run = self.run_downstream("prd-consistency-check.py")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        report = json.loads(run.stdout)
        self.assertEqual(report["design_index"]["structure"]["attribute_mismatch"], [])
        self.assertTrue(any(
            item.get("issue") == "operations_semantic"
            for item in report["classification"]["needs_semantic_judgment"]["attribute_mismatches"]
        ))

    def test_prototype_detects_missing_state_and_added_operation(self):
        self.write_downstream(html=VALID_HTML)
        wf_path = self.root / "output" / "prototype" / "src" / "workflow.js"
        wf_path.write_text(
            'export const workflows = { order: { states: { pending: { label: "待处理" }, ghost: { label: "幽灵状态" } }, actions: [{ key: "delete", label: "删除", operation: "删除", from: ["pending"] }] } };\n',
            encoding="utf-8",
        )
        run = self.run_downstream("prototype-consistency-check.py")
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        report = json.loads(run.stdout)
        conflict_names = {item.get("name") for item in report["classification"]["deterministic_conflicts"]}
        self.assertIn("幽灵状态", conflict_names)
        self.assertIn("删除", conflict_names)


    def test_invalid_manifest_type_is_reported_not_silently_empty(self):
        """非法 type 不得被静默解析成「索引为空」。"""
        manifest_path = self.root / "output" / "design" / "设计集清单.json"
        for bad in ("MOD", "Module", "模块"):
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            for entry in manifest["files"]:
                if entry["id"] == "MOD-001":
                    entry["type"] = bad
            manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
            code, output = self.run_cli("compile")
            self.assertEqual(code, 1, f"{bad} 应编译失败: {output}")
            self.assertFalse(output["ok"], f"{bad} 应返回 ok:false")
            self.assertTrue(
                any(e.get("code") == "invalid_type" for e in output["errors"]),
                f"{bad} 应报 invalid_type: {output['errors']}",
            )
            self.assertEqual(output["summary"]["pages"], 0)

    def test_invalid_type_yields_explicit_downgrade_not_empty_index(self):
        """非法 type 时下游必须拿到显式错误，而不是一个空索引。"""
        manifest_path = self.root / "output" / "design" / "设计集清单.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for entry in manifest["files"]:
            if entry["id"] == "MOD-001":
                entry["type"] = "MOD"
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        index, error, _ = self.mod.load_verified_index(self.root)
        self.assertIsNone(index, "非法 type 不得返回可用索引")
        self.assertIn("非法 type", error or "")

    def test_empty_extraction_is_diagnosed(self):
        """存在非 map 正式文件却零实体时，CLI 必须给出诊断（输入非空 ≠ 可以静默为空）。"""
        module_path = self.root / "output" / "design" / "模块设计" / "订单" / "订单管理.md"
        module_path.write_text("# 设计基线\n\n这里没有任何页面、区块、字段或操作结构。\n", encoding="utf-8")
        manifest_path = self.root / "output" / "design" / "设计集清单.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for entry in manifest["files"]:
            if entry["id"] == "MOD-001":
                entry["sha256"] = hashlib.sha256(module_path.read_bytes()).hexdigest()
        parts = [f["id"] + f["path"] + f["sha256"] for f in sorted(manifest["files"], key=lambda x: x["id"])]
        manifest["set_sha256"] = hashlib.sha256("".join(parts).encode("utf-8")).hexdigest()
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        code, output = self.run_cli("compile")
        self.assertTrue(
            any(d.get("code") == "no_entities_extracted" for d in output.get("diagnostics", [])),
            f"零实体必须给出诊断: {output}",
        )

    def test_multilevel_numbered_page_heading_is_extracted(self):
        """“### 4.2 页面：名称”这类多级编号标题必须被识别为页面。"""
        self._replace_module(MULTILEVEL_PAGE_DESIGN)
        data = self.mod.compile_index(self.root)
        self.assertEqual(data["summary"]["pages"], 1, f"多级编号页面未提取: {data['summary']}")
        self.assertIn("订单列表", [p["name"] for p in data["pages"]])

    def test_numeric_prefix_without_separator_is_not_stripped(self):
        """“3D 模型”“5G 台账”“2024 年度汇总”不是编号，不得被剥成“D 模型”“G 台账”“年度汇总”。

        剥错是静默的：页面清单与正式标题用同一个 _normalize_label，两侧对称剥离后
        配对检查不报错，但 page["name"] 已被改坏，下游对账会同时报 missing 与 hallucinated。
        """
        for raw in ("3D 模型展示", "5G 设备台账", "2C 端页面", "2024 年度汇总", "4A 景区导览"):
            self.assertEqual(self.mod._normalize_label(raw), raw, f"非编号数字前缀被误剥: {raw}")
        # 单级编号仍要求显式分隔符，不得借“支持多级编号”放宽成可选
        self.assertEqual(self.mod._normalize_label("三、页面：X"), "页面：X")
        self.assertEqual(self.mod._normalize_label("1. 页面：X"), "页面：X")
        self.assertEqual(self.mod._normalize_label("十、页面：X"), "页面：X")

    def test_page_name_with_numeric_prefix_survives_compile(self):
        """端到端：以数字开头但无分隔符的页面名，提取后必须保持原样。"""
        self._replace_module(NUMERIC_PREFIX_PAGE_DESIGN)
        data = self.mod.compile_index(self.root)
        names = [p["name"] for p in data["pages"]]
        self.assertEqual(names, ["3D 模型展示"], f"页面名被改坏: {names}")
        codes = {e["code"] for e in data["errors"]}
        self.assertNotIn("page_summary_missing_detail", codes, f"清单配对被前缀剥离破坏: {data['errors']}")
        self.assertNotIn("page_detail_missing_summary", codes, f"清单配对被前缀剥离破坏: {data['errors']}")

    def test_page_compare_key_strips_trailing_parenthetical(self):
        """清单行写短名、正式标题带尾括注时，同一实体不得双向各报一次配对错误。"""
        self._replace_module(PARENTHETICAL_PAGE_DESIGN)
        data = self.mod.compile_index(self.root)
        self.assertEqual(data["summary"]["pages"], 2, data["summary"])
        codes = {e["code"] for e in data["errors"]}
        self.assertNotIn("page_summary_missing_detail", codes, f"括注导致假配对错误: {data['errors']}")
        self.assertNotIn("page_detail_missing_summary", codes, f"括注导致假配对错误: {data['errors']}")
        # 比对键不得改变实体名本身：page["name"] 被下游页面级事实消费。
        names = {p["name"] for p in data["pages"]}
        self.assertTrue(any("（非定向方案 B 专用" in n for n in names), f"实体名被误改: {names}")

    def test_block_only_design_without_page_yields_page_extraction_empty(self):
        """有区块/字段/操作但 pages=0 时必须显式报 page_extraction_empty。"""
        self._replace_module(BLOCK_ONLY_NO_PAGE_DESIGN)
        data = self.mod.compile_index(self.root)
        summary = data["summary"]
        self.assertTrue(
            summary["blocks"] + summary["fields"] + summary["operations"] > 0,
            f"夹具必须有实体: {summary}",
        )
        self.assertEqual(summary["pages"], 0)
        self.assertTrue(
            any(e.get("code") == "page_extraction_empty" for e in data["errors"]),
            f"关键空集未识别: {data['errors']}",
        )
        self.assertFalse(
            any(e.get("code") == "unsupported_format" for e in data["errors"]),
            "有实体时不得同时判为旧格式",
        )

    def test_legacy_flat_design_still_downgrades(self):
        """旧格式（全 0 实体）必须继续 legacy 降级，不得被 page_extraction_empty 打成硬失败。"""
        self._replace_module(LEGACY_FLAT_DESIGN)
        data = self.mod.compile_index(self.root)
        self.assertEqual(
            (data["summary"]["pages"], data["summary"]["blocks"], data["summary"]["fields"], data["summary"]["operations"]),
            (0, 0, 0, 0),
            data["summary"],
        )
        self.assertTrue(
            any(e.get("code") == "unsupported_format" for e in data["errors"]),
            f"旧格式应判 unsupported_format: {data['errors']}",
        )
        self.assertFalse(
            any(e.get("code") == "page_extraction_empty" for e in data["errors"]),
            "旧格式不得同时报 page_extraction_empty",
        )
        index, error, _ = self.mod.load_verified_index(self.root)
        self.assertIsNone(error, f"旧格式必须继续降级可用: {error}")

    def test_load_verified_index_rejects_page_extraction_empty(self):
        """关键空集必须让下游拿到显式错误，而不是一个缺页但可用的索引。"""
        self._replace_module(BLOCK_ONLY_NO_PAGE_DESIGN)
        index, error, _ = self.mod.load_verified_index(self.root)
        self.assertIsNone(index, "缺页索引不得返回给下游")
        self.assertIn("page_extraction_empty", error or "")

    def test_both_consumers_reject_page_extraction_empty(self):
        """PRD 与 Prototype 两个真实消费者都必须拒绝关键空集。"""
        self._replace_module(BLOCK_ONLY_NO_PAGE_DESIGN)
        # 直接落下游文件：本夹具的 compile 注定失败，不能走会断言 compile 成功的 write_downstream。
        prd_dir = self.root / "output" / "prd"
        prd_dir.mkdir(parents=True, exist_ok=True)
        (prd_dir / "prd.md").write_text(VALID_PRD, encoding="utf-8")
        proto_dir = self.root / "output" / "prototype" / "src"
        (proto_dir / "pages").mkdir(parents=True, exist_ok=True)
        (proto_dir / "pages" / "order.js").write_text(VALID_HTML, encoding="utf-8")
        (proto_dir / "routes.js").write_text(
            'export const routes = [{ path: "/orders", title: "订单列表", page: "order" }, { path: "*", title: "页面不存在", page: null }];\n',
            encoding="utf-8",
        )
        # compile 即使有错误也会落盘索引；prototype 侧要求索引文件存在，必须先落盘。
        self.run_cli("compile")
        for script in ("prd-consistency-check.py", "prototype-consistency-check.py"):
            completed = self.run_downstream(script)
            self.assertNotEqual(completed.returncode, 0, f"{script} 应拒绝关键空集: {completed.stdout[:400]}")
            self.assertIn("page_extraction_empty", completed.stdout, f"{script} 未给出原因: {completed.stdout[:400]}")

    def test_stored_index_page_extraction_empty_reports_real_reason(self):
        """已有旧落盘索引时，validate_index 会因新增错误码判“内容不一致”。

        真实原因（页面提取为空）必须仍被报出，不得被泛化原因掩盖——否则调用方
        会按“索引过期/内容漂移”排查，方向完全错。
        """
        original_load, original_validate = self.mod.load_index, self.mod.validate_index
        try:
            self.mod.load_index = lambda root: {"stored_placeholder": True}
            self.mod.validate_index = lambda root, stored=None, require_current_format=False: (
                False,
                {"errors": [{"code": "page_extraction_empty"}], "pages": []},
                "索引内容与 Design 文件的确定性编译结果不一致",
            )
            index, error, _ = self.mod.load_verified_index(self.root)
        finally:
            self.mod.load_index, self.mod.validate_index = original_load, original_validate
        self.assertIsNone(index, "页面提取为空的索引不得返回给下游")
        self.assertIn("page_extraction_empty", error or "", f"真实原因被泛化原因掩盖: {error}")

    def test_stored_index_unsupported_format_still_downgrades(self):
        """同一入口下，旧格式必须继续降级可用，不得被关键空集判断误伤。"""
        original_load, original_validate = self.mod.load_index, self.mod.validate_index
        try:
            self.mod.load_index = lambda root: {"stored_placeholder": True}
            self.mod.validate_index = lambda root, stored=None, require_current_format=False: (
                False,
                {"errors": [{"code": "unsupported_format"}], "pages": []},
                "Design 索引无法编译（不支持的格式）",
            )
            index, error, _ = self.mod.load_verified_index(self.root)
        finally:
            self.mod.load_index, self.mod.validate_index = original_load, original_validate
        self.assertIsNone(error, f"旧格式必须继续降级可用: {error}")
        self.assertIsNotNone(index, "旧格式降级应返回索引")

    def test_eight_plus_seven_state_tables_compile_with_full_fields(self):
        design = VALID_DESIGN + """
#### 状态机：订单状态
| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 待处理 | pending | 订单 | 单向 | 是 | 待处理 | 可编辑 | 否 |
| 已完成 | done | 订单 | 单向 | 否 | 已完成 | 只读 | 是 |

| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 处理完成 | 订单 | 「待处理」 | 「已完成」 | 运营人员 | 记录完成时间 | 失败时回到「待处理」 |
"""
        self._replace_module(design)
        code, output = self.run_cli("compile")
        self.assertEqual(code, 0, output)
        index = json.loads((self.root / ".workflow" / "runtime" / "context" / "design" / "index" / "design-index.json").read_text(encoding="utf-8"))
        machine = next(m for m in index["state_machines"] if m["entity"] == "订单")
        self.assertFalse(machine["legacy_state_table"])
        states = {state["name"]: state for state in machine["states"]}
        self.assertEqual(states["待处理"]["key"], "pending")
        self.assertEqual(states["待处理"]["object"], "订单")
        self.assertEqual(states["待处理"]["lifecycle"], "单向")
        self.assertTrue(states["待处理"]["initial"])
        self.assertFalse(states["待处理"]["terminal"])
        self.assertEqual(states["待处理"]["editable"], "可编辑")

    def test_cycle_without_terminal_compiles_without_new_errors(self):
        design = """# 停车 模块设计

### 页面：停车位列表
目的：查看停车位
角色：管理员
进入条件：已登录
数据范围：本场停车位
主要状态：空闲、占用

#### 区块：停车位信息
目的：展示停车位

##### 字段表
| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 车位编号 | 车位编号 | 停车服务 | 始终展示 | 只读 | 默认空 | 文本展示 | 无 |

#### 状态机：停车位状态
| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 空闲 | idle | 停车位 | 循环 | 是 | 空闲 | 可编辑 | 否 |
| 占用 | occupied | 停车位 | 循环 | 否 | 已占用 | 只读 | 否 |

| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 入场 | 停车位 | 「空闲」 | 「占用」 | 系统 | 记录入场时间 | 失败时保持「空闲」 |
| 离场 | 停车位 | 「占用」 | 「空闲」 | 系统 | 结算停车费 | 失败时保持「占用」 |
"""
        self._replace_module(design)
        code, output = self.run_cli("compile")
        self.assertEqual(code, 0, output)
        self.assertEqual(output["errors"], [])

    def test_missing_transition_role_blocks_compile_but_check_keeps_consistency(self):
        design = VALID_DESIGN + """
#### 状态机：订单状态
| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 草稿 | draft | 订单 | 单向 | 是 | 编制中 | 可编辑 | 否 |
| 已提交 | submitted | 订单 | 单向 | 否 | 已提交 | 只读 | 是 |

| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 提交 | 订单 | 「草稿」 | 「已提交」 |  | 内容非空 | 失败时回到「草稿」 |
"""
        self._replace_module(design)
        code, output = self.run_cli("compile")
        self.assertEqual(code, 1, output)
        self.assertIn("missing_transition_role", {item["code"] for item in output["errors"]})

        code, output = self.run_cli("check")
        self.assertEqual(code, 0, output)
        self.assertTrue(output["ok"])
        self.assertIn("missing_transition_role", {item["code"] for item in output["errors"]})

    def test_state_machine_diagnostics_are_non_blocking_and_deterministic(self):
        design = VALID_DESIGN + """
#### 状态机：订单状态
| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 草稿 | draft | 订单 | 单向 | 是 | 编制中 | 可编辑 | 否 |
| 已提交 | submitted | 订单 | 单向 | 否 | 已提交 | 只读 | 否 |
| 待补充 | need_more | 订单 | 单向 | 否 | 待补充 | 可编辑 | 否 |
| 已归档 | archived | 订单 | 单向 | 否 | 已归档 | 只读 | 是 |

| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 提交 | 订单 | 「草稿」 | 「已提交」 | 编制人 | 内容非空 | 失败时回到「待补充」 |
| 提交 | 订单 | 「草稿」 | 「已提交」 | 编制人 | 内容非空 | 失败时回到「待补充」 |
| 退回补充 | 订单 | 「草稿」 | 「待补充」 | 审核人 | 资料不全 | 失败时保持「草稿」 |
| 关闭补充 | 订单 | 「待补充」 | 「已归档」 | 申请人 | 放弃申请 | 失败时保持「待补充」 |
| 审核通过 | 订单 | 「已提交」 | 「已归档」 | 负责人 | 锁定版本 | 失败时回到「已提交」 |
"""
        self._replace_module(design)
        first = self.run_cli("compile")
        second = self.run_cli("compile")
        self.assertEqual(first, second)
        code, output = first
        self.assertEqual(code, 0, output)
        self.assertEqual(output["errors"], [])
        codes = {item["code"] for item in output["diagnostics"]}
        self.assertIn("state_dup_transition", codes)
        self.assertIn("reverse_edge_no_forward_path", codes)
        self.assertEqual(
            set(output["summary"]),
            {"files", "pages", "blocks", "fields", "operations", "errors"},
        )
        duplicate = next(item for item in output["diagnostics"] if item["code"] == "state_dup_transition")
        self.assertEqual(duplicate["severity"], "warning")
        reverse = next(item for item in output["diagnostics"] if item["code"] == "reverse_edge_no_forward_path")
        self.assertEqual(reverse["severity"], "warning")

    def test_terminal_failure_target_is_skipped(self):
        design = VALID_DESIGN + """
#### 状态机：订单状态
| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 草稿 | draft | 订单 | 单向 | 是 | 编制中 | 可编辑 | 否 |
| 已提交 | submitted | 订单 | 单向 | 否 | 已提交 | 只读 | 是 |

| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 提交 | 订单 | 「草稿」 | 「已提交」 | 编制人 | 内容非空 | 失败时回到「已提交」 |
"""
        self._replace_module(design)
        code, output = self.run_cli("compile")
        self.assertEqual(code, 0, output)
        self.assertEqual(output["errors"], [])
        self.assertNotIn(
            "reverse_edge_no_forward_path",
            {item["code"] for item in output["diagnostics"]},
        )

    def _replace_module(self, content: str) -> None:
        module_path = self.root / "output" / "design" / "模块设计" / "订单" / "订单管理.md"
        module_path.write_text(content, encoding="utf-8")
        manifest_path = self.root / "output" / "design" / "设计集清单.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for entry in manifest["files"]:
            if entry["id"] == "MOD-001":
                entry["sha256"] = hashlib.sha256(module_path.read_bytes()).hexdigest()
        parts = [f["id"] + f["path"] + f["sha256"] for f in sorted(manifest["files"], key=lambda x: x["id"])]
        manifest["set_sha256"] = hashlib.sha256("".join(parts).encode("utf-8")).hexdigest()
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    def test_two_module_fixture_parses_compact_fields_and_checks_contract(self):
        warehouse = """# 仓储入库 模块设计

### 页面：入库管理
目的：查看入库单
角色：仓管员
进入条件：已登录
数据范围：本仓库
主要状态：无

#### 区块：入库信息
目的：展示入库字段

##### 字段表
| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 入库单号 | 入库唯一编号 | 仓储服务 | 始终展示 | 只读 | 默认空 | 文本展示 | 无 |
| 请假天数 | 与请假审批共享的演示字段 | 仓储服务 | 始终展示 | 只读 | 默认空 | 文本展示 | 无 |

##### 操作：查询
适用角色：仓管员
可用条件：输入合法
确认：无需确认
成功结果：刷新列表
状态变化：无
失败恢复：保留条件
去向：仍停留在当前页面
"""
        leave = """# 请假审批 模块设计

### 页面：请假申请
目的：提交请假申请
角色：员工
进入条件：已登录
数据范围：本人
主要状态：无

#### 区块：申请信息
目的：展示申请字段

##### 字段清单
- 入库单号：与仓储入库共享的演示字段
- 请假天数：本次请假天数

##### 操作：提交
适用角色：员工
可用条件：字段填写完整
确认：无需确认
成功结果：生成申请单
状态变化：无
失败恢复：保留输入
去向：仍停留在当前页面
"""
        contract = """# 仓储与请假 跨模块契约

| 跨模块约定名称 | 上游模块 | 上游触发动作 | 下游模块 | 下游状态变化 | 传递字段清单 | 失败与人工保底处理 |
| --- | --- | --- | --- | --- | --- | --- |
| 字段交接 | 仓储入库 | 查询 | 请假审批 | 无 | 入库单号、请假天数 | 人工补录 |
"""
        with tempfile.TemporaryDirectory(prefix="spm-design-index-") as temp:
            root = Path(temp)
            design_dir = root / "output" / "design"
            warehouse_path = design_dir / "模块设计" / "仓储入库" / "入库管理.md"
            leave_path = design_dir / "模块设计" / "请假审批" / "请假申请.md"
            contract_path = design_dir / "跨模块契约" / "仓储与请假.md"
            for path, text in ((warehouse_path, warehouse), (leave_path, leave), (contract_path, contract)):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            manifest = {
                "schema_version": "shitpm-design-set/v1",
                "set_sha256": "",
                "files": [
                    {"id": "MOD-001", "path": "模块设计/仓储入库/入库管理.md", "type": "module", "module": "仓储入库", "business_chains": [], "depends_on": [], "sha256": hashlib.sha256(warehouse_path.read_bytes()).hexdigest()},
                    {"id": "MOD-002", "path": "模块设计/请假审批/请假申请.md", "type": "module", "module": "请假审批", "business_chains": [], "depends_on": [], "sha256": hashlib.sha256(leave_path.read_bytes()).hexdigest()},
                    {"id": "CON-001", "path": "跨模块契约/仓储与请假.md", "type": "contract", "module": None, "business_chains": [], "depends_on": [], "sha256": hashlib.sha256(contract_path.read_bytes()).hexdigest()},
                ],
                "decisions": [],
            }
            parts = [f["id"] + f["path"] + f["sha256"] for f in sorted(manifest["files"], key=lambda x: x["id"])]
            manifest["set_sha256"] = hashlib.sha256("".join(parts).encode("utf-8")).hexdigest()
            (design_dir / "设计集清单.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

            compiled = self.mod.compile_index(root)
            self.assertEqual(compiled["errors"], [], compiled["errors"])
            self.assertEqual(set(compiled["file_sha256"]), {"MOD-001", "MOD-002", "CON-001"})
            self.assertEqual({item["name"] for item in compiled["fields"]}, {"入库单号", "请假天数"})

            code, output = self.run_cli_for_root(root, "compile")
            self.assertEqual(code, 0, output)
            code, output = self.run_cli_for_root(root, "check")
            self.assertEqual(code, 0, output)

            broken = contract.replace("入库单号、请假天数", "入库单号、请假天数、不存在字段")
            contract_path.write_text(broken, encoding="utf-8")
            manifest["files"][2]["sha256"] = hashlib.sha256(contract_path.read_bytes()).hexdigest()
            parts = [f["id"] + f["path"] + f["sha256"] for f in sorted(manifest["files"], key=lambda x: x["id"])]
            manifest["set_sha256"] = hashlib.sha256("".join(parts).encode("utf-8")).hexdigest()
            (design_dir / "设计集清单.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
            code, output = self.run_cli_for_root(root, "compile")
            self.assertEqual(code, 1, output)
            missing = [item for item in output["errors"] if item.get("code") == "contract_field_missing"]
            self.assertTrue(missing and missing[0].get("field") == "不存在字段", output["errors"])

    def run_cli_for_root(self, root: Path, command: str):
        completed = subprocess.run(
            [sys.executable, str(SCRIPT), command, "--project-root", str(root)],
            text=True,
            capture_output=True,
            check=False,
        )
        return completed.returncode, json.loads(completed.stdout)


MULTILEVEL_PAGE_DESIGN = """# 设计基线

## 4. 页面设计

### 4.2 页面：订单列表
目的：查看和处理订单
角色：运营人员
进入条件：已登录
数据范围：本人所属组织订单
主要状态：待处理、已完成

#### 4.2.1 区块：筛选条件
目的：按条件缩小订单范围

##### 字段：订单编号
业务含义：订单的唯一业务编号
必填：是
来源：订单服务
展示条件：始终展示
输入编辑：可输入，不可修改已有值
取值默认：默认空值
交互：文本输入
校验反馈：格式错误时提示

##### 操作：查询
适用角色：运营人员
可用条件：输入条件合法
确认：无需确认
成功结果：刷新订单列表
状态变化：无
失败恢复：保留当前筛选条件并提示
去向：仍停留在订单列表
"""

# 页面名以数字开头但无分隔符：不是编号，清单与标题两侧都必须原样保留。
NUMERIC_PREFIX_PAGE_DESIGN = """# 设计基线

## 页面清单

| 页面 | 说明 |
| --- | --- |
| 3D 模型展示 | 主视图 |

### 页面：3D 模型展示
目的：查看三维模型
角色：设计人员
进入条件：已登录
数据范围：本组织模型
主要状态：草稿、已发布

#### 区块：主体
目的：展示模型

| 字段 | 业务含义 | 必填 | 来源 | 展示条件 | 输入编辑 | 取值默认 | 交互 | 校验反馈 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 模型编号 | 模型唯一编号 | 是 | 模型服务 | 始终 | 可输入 | 空 | 文本 | 无 |
"""

# 页面清单行用短名、正式标题带尾括注：同一实体两处都在，不得双向各报一次配对错误。
PARENTHETICAL_PAGE_DESIGN = """# 设计基线

## 页面清单

| 页面 | 说明 |
| --- | --- |
| P-SET-01 订单列表 | 主列表 |
| P-SET-02 订单详情 | 详情 |

### 页面：P-SET-01 订单列表
目的：查看和处理订单
角色：运营人员
进入条件：已登录
数据范围：本人所属组织订单
主要状态：待处理、已完成

#### 区块：筛选条件
目的：按条件缩小订单范围

##### 字段：订单编号
业务含义：订单的唯一业务编号
必填：是
来源：订单服务
展示条件：始终展示
输入编辑：可输入，不可修改已有值
取值默认：默认空值
交互：文本输入
校验反馈：格式错误时提示

##### 操作：查询
适用角色：运营人员
可用条件：输入条件合法
确认：无需确认
成功结果：刷新订单列表
状态变化：无
失败恢复：保留当前筛选条件并提示
去向：仍停留在订单列表

### 页面：P-SET-02 订单详情（非定向方案 B 专用；仅财务可见）
目的：查看订单详情
角色：财务人员
进入条件：已登录
数据范围：本人所属组织订单
主要状态：待处理、已完成

#### 区块：明细
目的：展示明细

##### 字段：订单金额
业务含义：订单金额
必填：是
来源：订单服务
展示条件：始终展示
输入编辑：不可输入
取值默认：默认空值
交互：文本
校验反馈：无
"""

# 有区块、字段、操作，但全文没有页面标题：命中关键空集判据（blocks+fields+operations>0 且 pages==0）。
BLOCK_ONLY_NO_PAGE_DESIGN = """# 设计基线

### 区块：筛选条件
目的：按条件缩小订单范围

##### 字段：订单编号
业务含义：订单的唯一业务编号
必填：是
来源：订单服务
展示条件：始终展示
输入编辑：可输入，不可修改已有值
取值默认：默认空值
交互：文本输入
校验反馈：格式错误时提示

##### 操作：查询
适用角色：运营人员
可用条件：输入条件合法
确认：无需确认
成功结果：刷新订单列表
状态变化：无
失败恢复：保留当前筛选条件并提示
去向：仍停留在订单列表
"""

# 旧格式：只有普通标题和字段表，无页面/区块结构 → 全 0 + unsupported_format，必须继续降级。
LEGACY_FLAT_DESIGN = """# 订单模块设计

## 页面说明
订单列表页用于查看和处理订单，运营人员可进入。

## 字段清单

| 名称 | 说明 |
| --- | --- |
| 订单编号 | 订单唯一业务编号 |

## 操作说明
查询：按条件刷新列表。
"""

if __name__ == "__main__":
    unittest.main(verbosity=2)
