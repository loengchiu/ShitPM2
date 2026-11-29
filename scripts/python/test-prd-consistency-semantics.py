#!/usr/bin/env python3
"""PRD 一致性检查的页面结构、提取与分类语义回归测试。"""

import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/python/prd-consistency-check.py"


def _module():
    spec = importlib.util.spec_from_file_location("prd_consistency_check", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    if spec.loader is None:
        raise AssertionError("无法加载一致性脚本模块")
    spec.loader.exec_module(module)
    return module


MODULE = _module()

DESIGN = """# 订单 模块设计

## 页面清单

| 页面 | 终端 | 说明 |
|---|---|---|
| 订单列表 | PC | 查看订单 |
| 订单汇总 | PC | 订单统计 |

## 三、状态机

### 订单状态机

| 当前状态 | 含义 | 操作人 | 触发事件 | 目标状态 | 限制条件 |
| --- | --- | --- | --- | --- | --- |
| 草稿 | 初始状态 | 用户 | 提交订单 | 已完成 | 无 |
| 已完成 | 最终状态 | 系统 | 处理完成 | 无 | 无 |

## 四、页面、区块、字段与操作设计

### 页面：订单列表
- 页面目的：查看订单
- 适用角色：运营人员
- 进入条件：已登录
- 数据范围：本组织
- 主要状态：草稿、已完成

#### 区块：订单筛选
- 区块目的：按条件筛选订单

##### 字段表

| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 订单编号 | 订单唯一编号 | 订单服务 | 始终 | 必填 | 系统生成 | 字符串 | 无 |
| 状态 | 订单处理状态 | 订单服务 | 始终 | 下拉 | 草稿、已完成 | 枚举 | 无 |

### 页面：订单汇总
- 页面目的：查看订单统计
- 适用角色：运营人员
- 进入条件：已登录
- 数据范围：本组织
- 主要状态：无状态机

#### 区块：汇总指标
- 区块目的：展示订单汇总

##### 字段表

| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 订单总数 | 订单数量合计 | 订单服务 | 始终 | 只读 | 系统统计 | 数值 | 无 |
"""

DESIGN_EXTRA = """# 退款 模块设计

## 四、页面、区块、字段与操作设计

### 页面：退款列表
- 页面目的：查看退款
- 适用角色：运营人员
- 进入条件：已登录
- 数据范围：本组织
- 主要状态：无状态机

#### 区块：退款筛选
- 区块目的：筛选退款

##### 字段表

| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 退款编号 | 退款唯一编号 | 退款服务 | 始终 | 必填 | 系统生成 | 文本 | 无 |
"""


def _page(name: str, number: str, roles: str = "运营人员", fields: str = "", ops: str = "", export: str = "", acceptance: str = "") -> str:
    field_block = fields or """##### 字段规格

###### 订单列表（只读类，5 列）

| 字段名 | 类型 | 来源 | 计算口径 | 展示规则 |
|---|---|---|---|---|
| 订单编号 | 字符串 | 订单服务 | 取订单唯一编号 | 始终展示 |
"""
    return f"""#### {number} {name}

##### 页面基础规则

- **菜单路径**：订单管理 / {name}
- **适用角色**：{roles}
- **可见数据范围**：本组织
- **默认筛选**：当日
- **默认排序**：订单编号倒序
- **分页**：每页 20 条
- **空状态**：暂无数据

{field_block}
{ops}
{export}
##### 验收场景

| 场景 | 输入 | 预期输出 | 精度或判定 |
|---|---|---|---|
{acceptance or "| 查看列表 | 已创建订单 | 展示订单编号 | 字段值精确匹配 |"}
"""


def _prd(pages: str, roles_rows: str = "| 运营人员 | 查看订单 | 本组织 | 同页多账号隔离 |", role_table: str | None = None) -> str:
    role_block = role_table if role_table is not None else f"""##### 角色权限

| 角色 | 核心能力 | 可见数据范围 | 隔离规则 |
|---|---|---|---|
{roles_rows}
"""
    return f"""# 订单 PRD

## 3. 功能需求

### 3.1 订单管理

#### 3.1.1 模块公共规则

##### 业务主流程

运营人员查询订单并完成状态推进。

{role_block}
##### 核心状态流转

| 状态 | 动作 | 角色 | 条件 | 下一状态 | 失败保留 |
|---|---|---|---|---|---|
| 草稿 | 提交订单 | 运营人员 | 有订单编号 | 已完成 | 保持草稿 |

{pages}
"""


PRD_BASE = _prd(
    _page("订单列表", "3.1.2", fields="""##### 字段规格

###### 订单列表（只读类，5 列）

| 字段名 | 类型 | 来源 | 计算口径 | 展示规则 |
|---|---|---|---|---|
| 订单编号 | 字符串 | 订单服务 | 取订单唯一编号 | 始终展示 |
| 状态 | 枚举：草稿、已完成 | 订单服务 | 取当前状态 | 状态标签 |
""")
    + _page("订单汇总", "3.1.3", fields="""##### 字段规格

###### 汇总指标（只读类，5 列）

| 字段名 | 类型 | 来源 | 计算口径 | 展示规则 |
|---|---|---|---|---|
| 订单总数 | 整数 | 订单服务 | 统计订单数量 | 千分位 |
""")
)


def run_case(prd: str, design: str = DESIGN, module: str | None = None, extra_module_design: str | None = None, legacy: bool = False):
    with tempfile.TemporaryDirectory() as temp_dir:
        root = Path(temp_dir)
        (root / "output/design").mkdir(parents=True)
        (root / "output/prd").mkdir(parents=True)
        write_design_set(root, design, extra_module_design)
        (root / "output/prd/prd.md").write_text(prd, encoding="utf-8")
        command = [sys.executable, str(SCRIPT), "--project-root", str(root)]
        if module:
            command.extend(["--module", module])
        if legacy:
            command.append("--legacy")
        result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
        try:
            report = json.loads(result.stdout)
        except json.JSONDecodeError as exc:
            raise AssertionError(f"检查输出不是 JSON: {result.stdout}\n{result.stderr}") from exc
        return result.returncode, report


def write_design_set(root: Path, design_text: str, extra_module_design: str | None = None) -> None:
    design_dir = root / "output/design"
    module_dir = design_dir / "模块设计" / "订单"
    module_dir.mkdir(parents=True, exist_ok=True)
    module_path = module_dir / "订单管理.md"
    module_path.write_text(design_text, encoding="utf-8")
    extra_path = None
    if extra_module_design is not None:
        extra_dir = design_dir / "模块设计" / "退款"
        extra_dir.mkdir(parents=True, exist_ok=True)
        extra_path = extra_dir / "退款管理.md"
        extra_path.write_text(extra_module_design, encoding="utf-8")
    map_path = design_dir / "设计地图.md"
    map_lines = ["# 设计地图", "", "## 模块与职责", "", "- MOD-001 [订单](模块设计/订单/订单管理.md)：负责订单。"]
    if extra_path is not None:
        map_lines.append("- MOD-002 [退款](模块设计/退款/退款管理.md)：负责退款。")
    map_path.write_text("\n".join(map_lines) + "\n", encoding="utf-8")

    def sha(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    manifest = {
        "schema_version": "shitpm-design-set/v1",
        "set_sha256": "",
        "files": [
            {"id": "MAP-001", "path": "设计地图.md", "type": "map", "module": None, "business_chains": [], "depends_on": [], "sha256": sha(map_path)},
            {"id": "MOD-001", "path": "模块设计/订单/订单管理.md", "type": "module", "module": "订单", "business_chains": ["订单业务链"], "depends_on": [], "sha256": sha(module_path)},
        ],
        "decisions": [],
    }
    if extra_path is not None:
        manifest["files"].append({
            "id": "MOD-002",
            "path": "模块设计/退款/退款管理.md",
            "type": "module",
            "module": "退款",
            "business_chains": ["退款业务链"],
            "depends_on": [],
            "sha256": sha(extra_path),
        })
    parts = [f["id"] + f["path"] + f["sha256"] for f in sorted(manifest["files"], key=lambda x: x["id"])]
    manifest["set_sha256"] = hashlib.sha256("".join(parts).encode("utf-8")).hexdigest()
    (design_dir / "设计集清单.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")


def _expect_conflict(prd: str, label: str, needle: str) -> None:
    code, report = run_case(prd)
    assert code == 1, f"{label} 应退出 1: {code}, {report.get('exit_reason')}"
    assert report.get("exit_reason") == "deterministic_conflict", f"{label} 退出原因错误: {report.get('exit_reason')}"
    dumped = json.dumps(report["classification"]["deterministic_conflicts"], ensure_ascii=False)
    assert needle in dumped, f"{label} 未定位到 {needle}"


def _expect_blocked(prd: str, label: str, anchor_part: str) -> None:
    code, report = run_case(prd)
    assert code == 1, f"{label} 应退出 1: {code}, {report.get('exit_reason')}"
    assert report.get("evaluation_status") == "blocked", f"{label} 状态应为 blocked: {report.get('evaluation_status')}"
    assert report.get("exit_reason") == "deterministic_conflict", f"{label} 退出原因错误: {report.get('exit_reason')}"
    anchors = [item.get("anchor", "") for item in report.get("structure_evaluation", {}).get("issues", [])]
    assert any(anchor_part in anchor for anchor in anchors), f"{label} 未定位到 {anchor_part}: {anchors}"
    assert all(isinstance(item.get("line"), int) or item.get("line") is None for item in report["structure_evaluation"]["issues"])


def test_base_evaluated() -> None:
    code, report = run_case(PRD_BASE)
    assert code == 0, f"合规基线应退出 0: {code}, {report.get('exit_reason')}"
    assert report["evaluation_status"] == "evaluated"
    extracted = report["extracted"]
    assert extracted["prd_pages_count"] == 2, extracted
    assert extracted["prd_fields_count"] >= 3, extracted
    assert extracted["prd_states_count"] >= 2, extracted
    assert extracted["prd_roles_count"] == 1, extracted
    assert extracted["prd_permission_pages_count"] == 2, extracted
    assert report["permission_facts"]["prd_permission_capabilities"] == ["查看订单"], report["permission_facts"]
    assert not report["pages"]["hallucinated"], report["pages"]
    for forbidden in ("核心能力", "隔离规则", "可见数据范围"):
        assert forbidden not in report["extracted"], f"属性表头不得进入提取计数: {forbidden}"
        assert forbidden not in report["permission_facts"]["prd_permission_pages"], f"属性表头不得进入页面集合: {forbidden}"


def test_role_table_three_linkage() -> None:
    report_module = MODULE
    headings = report_module.parse_headings(PRD_BASE)
    tables = report_module.parse_tables_with_context(PRD_BASE, headings)
    assert report_module.extract_prd_roles(headings, tables, PRD_BASE) == ["运营人员"]
    assert report_module.extract_prd_permission_capabilities(headings, tables) == ["查看订单"]
    assert report_module.extract_prd_permission_pages(headings, tables, PRD_BASE) == ["订单列表", "订单汇总"]
    pairs = report_module.extract_prd_permission_role_pairs(headings, tables, PRD_BASE)
    assert {(pair["page"], pair["role"]) for pair in pairs} == {("订单列表", "运营人员"), ("订单汇总", "运营人员")}


def test_required_anchor_blocks() -> None:
    no_role_table = PRD_BASE.replace(
        "| 角色 | 核心能力 | 可见数据范围 | 隔离规则 |\n|---|---|---|---|\n| 运营人员 | 查看订单 | 本组织 | 同页多账号隔离 |",
        "",
    )
    _expect_blocked(no_role_table, "缺角色权限表", "角色权限表")
    no_key = PRD_BASE.replace("- **菜单路径**：订单管理 / 订单列表\n", "")
    _expect_blocked(no_key, "缺页面基础规则三键", "菜单路径")
    no_rows = PRD_BASE.replace("| 查看列表 | 已创建订单 | 展示订单编号 | 字段值精确匹配 |", "")
    _expect_blocked(no_rows, "缺验收场景数据行", "验收场景数据行")


def test_field_header_flexible() -> None:
    """字段表头不再要求逐列等于 5 列或 7 列；只要含“字段名”加可采集列即可。"""
    two_col = PRD_BASE.replace(
        "| 字段名 | 类型 | 来源 | 计算口径 | 展示规则 |\n|---|---|---|---|---|",
        "| 字段名 | 口径说明 | 校验规则 |\n|---|---|---|",
    ).replace("| 订单编号 | 字符串 | 订单服务 | 取订单唯一编号 | 始终展示 |", "| 订单编号 | 取订单唯一编号 | 必填 |").replace(
        "| 状态 | 枚举：草稿、已完成 | 订单服务 | 取当前状态 | 状态标签 |", "| 状态 | 取当前状态 | 必填 |"
    ).replace("| 订单总数 | 整数 | 订单服务 | 统计订单数量 | 千分位 |", "| 订单总数 | 统计订单数量 | 只读 |")
    code, report = run_case(two_col)
    assert code == 0, f"3 列关键字段表应放行: {code}, {report.get('exit_reason')}"

    four_col = PRD_BASE.replace(
        "| 字段名 | 类型 | 来源 | 计算口径 | 展示规则 |\n|---|---|---|---|---|",
        "| 字段名 | 类型 | 必填 | 说明 |\n|---|---|---|---|",
    ).replace("| 订单编号 | 字符串 | 订单服务 | 取订单唯一编号 | 始终展示 |", "| 订单编号 | 字符串 | 是 | 取订单唯一编号 |").replace(
        "| 状态 | 枚举：草稿、已完成 | 订单服务 | 取当前状态 | 状态标签 |", "| 状态 | 枚举 | 是 | 取当前状态 |"
    ).replace("| 订单总数 | 整数 | 订单服务 | 统计订单数量 | 千分位 |", "| 订单总数 | 整数 | 否 | 统计订单数量 |")
    code, report = run_case(four_col)
    assert code == 0, f"4 列弹性字段表应放行: {code}, {report.get('exit_reason')}"


def test_hallucinated_field_in_key_table_blocks() -> None:
    """精简表里的编造字段仍必须确定性冲突（正文路径不承担幻觉拦截）。"""
    prd = PRD_BASE.replace(
        "| 订单编号 | 字符串 | 订单服务 | 取订单唯一编号 | 始终展示 |",
        "| 订单编号 | 字符串 | 订单服务 | 取订单唯一编号 | 始终展示 |\n| 编造字段ABC | 字符串 | 无 | 无 | 始终展示 |",
    )
    _expect_conflict(prd, "精简表编造字段", "编造字段ABC")


def test_body_prose_field_suppresses_false_missing() -> None:
    """字段只写在正文段落里时不应报 field_missing。"""
    prd = _prd(
        _page("订单列表", "3.1.2", fields="").replace(
            "##### 验收场景",
            """##### 字段口径

订单编号取订单唯一业务编号，页面始终展示；状态取订单当前处理状态，按状态标签展示。

##### 验收场景""",
        )
    )
    code, report = run_case(prd)
    assert code == 0, f"正文承载字段应退出 0: {code}, {report.get('exit_reason')}"
    missing_fields = [
        item.get("name")
        for item in report["classification"]["possible_omissions"].get("fields", [])
    ]
    assert "订单编号" not in missing_fields, missing_fields


def test_body_prose_does_not_create_hallucination() -> None:
    """正文段落不是幻觉来源：写进正文的编造字段不进确定性冲突。"""
    prd = PRD_BASE.replace(
        "##### 页面操作",
        """##### 页面操作""",
    ).replace(
        "##### 验收场景",
        """##### 字段口径补充

编造字段XYZ 在页面不展示，也不参与计算。

##### 验收场景""",
    )
    code, report = run_case(prd)
    assert code == 0, f"正文自由文字不应产生幻觉冲突: {code}, {report.get('exit_reason')}"
    fields = [item.get("name") for item in report["classification"]["deterministic_conflicts"].get("fields", [])]
    assert "编造字段XYZ" not in fields, fields


def test_body_prose_listing_is_not_definition() -> None:
    """正文里只罗列字段名、或补一句「按需」「详见原型」，不算交代口径。"""
    known = {"订单编号", "下单时间", "状态"}
    for text, names in (
        ("字段口径：订单编号，下单时间，状态等按需填写。", ("订单编号", "下单时间", "状态")),
        ("本页提到订单编号与状态，口径详见原型。", ("订单编号", "状态")),
        ("清单见原型，具体口径详见原型说明。", ("订单编号",)),
    ):
        hits = MODULE._body_whitelist_fields(text, [], known)
        got = sorted(item["name"] for item in hits)
        for name in names:
            assert name not in got, f"{name} 只是被罗列或指向原型，不应算已交代: {text}"


def test_body_prose_definition_markers_accepted() -> None:
    """字段名后接定义性句式（取/按/是/显示…）才算交代口径。"""
    known = {"订单编号", "下单时间", "状态"}
    hits = MODULE._body_whitelist_fields(
        "订单编号取订单唯一业务编号，页面始终展示。下单时间按提交时刻记录。状态是订单当前处理状态。",
        [],
        known,
    )
    got = {item["name"] for item in hits}
    assert got == known, got


def test_body_prose_requires_definition_not_compound_word() -> None:
    """「状态」不能靠「空状态」「完成状态推进」这种复合词蒙混过关。"""
    known = {"状态"}
    hits = MODULE._body_whitelist_fields("空状态展示暂无数据，完成状态推进由系统触发。", [], known)
    assert [item["name"] for item in hits] == [], hits


def test_role_table_flexible_columns() -> None:
    """角色权限表放宽为首列含“角色”、列数 ≥ 2。"""
    flex = PRD_BASE.replace(
        "| 角色 | 核心能力 | 可见数据范围 | 隔离规则 |\n|---|---|---|---|\n| 运营人员 | 查看订单 | 本组织 | 同页多账号隔离 |",
        "| 角色 | 核心能力 | 可见数据范围 |\n|---|---|---|\n| 运营人员 | 查看订单 | 本组织 |",
    )
    code, report = run_case(flex)
    assert code == 0, f"3 列角色表应放行: {code}, {report.get('exit_reason')}"
    assert report["extracted"]["prd_roles_count"] == 1, report["extracted"]
    assert report["permission_facts"]["prd_permission_capabilities"] == ["查看订单"], report["permission_facts"]

    two_col = PRD_BASE.replace(
        "| 角色 | 核心能力 | 可见数据范围 | 隔离规则 |\n|---|---|---|---|\n| 运营人员 | 查看订单 | 本组织 | 同页多账号隔离 |",
        "| 角色 | 可见数据范围 |\n|---|---|\n| 运营人员 | 本组织 |",
    )
    headings = MODULE.parse_headings(two_col)
    tables = MODULE.parse_tables_with_context(two_col, headings)
    assert MODULE.extract_prd_roles(headings, tables, two_col) == ["运营人员"]
    # 无「核心能力」列时必须跳过，不能把数据范围当能力
    assert MODULE.extract_prd_permission_capabilities(headings, tables) == []


def test_leading_keys_without_base_rules_heading() -> None:
    """页面节不建 `页面基础规则` 子标题时，导语三键仍要被识别。"""
    flat = PRD_BASE.replace(
        "##### 页面基础规则\n\n- **菜单路径**：订单管理 / 订单列表",
        "- **菜单路径**：订单管理 / 订单列表",
    )
    code, report = run_case(flat)
    assert code == 0, f"导语式进入条件应放行: {code}, {report.get('exit_reason')}"
    assert report["extracted"]["prd_permission_pages_count"] == 2, report["extracted"]

    no_page_role = PRD_BASE.replace(
        "##### 页面基础规则\n\n- **菜单路径**：订单管理 / 订单列表\n- **适用角色**：运营人员",
        "- **菜单路径**：订单管理 / 订单列表",
    )
    _expect_blocked(no_page_role, "导语缺适用角色", "适用角色")


def test_role_decoupled_from_empty_page_roles() -> None:
    """导语 `适用角色` 为空且页面语义未提取时，`角色权限` 表编造角色仍必须拦截。"""
    empty_page_roles = PRD_BASE.replace(
        "- **适用角色**：运营人员",
        "- **适用角色**：",
    ).replace(
        "| 运营人员 | 查看订单 | 本组织 | 同页多账号隔离 |",
        "| 运营人员 | 查看订单 | 本组织 | 同页多账号隔离 |\n| 幻觉角色Z | 审批订单 | 全部 | 无 |",
    )
    code, report = run_case(empty_page_roles)
    assert code == 1, f"导语角色为空时角色权限表编造角色仍应 exit 1: {code}, {report.get('exit_reason')}"
    assert report.get("exit_reason") == "deterministic_conflict", report.get("exit_reason")
    assert report["permission_facts"]["prd_permission_pages"] == [], report["permission_facts"]
    assert "幻觉角色Z" in report["classification"]["deterministic_conflicts"].get("roles", []), report["classification"]


def test_fenced_block_no_ghost_table() -> None:
    """Mermaid 图里的 `|` 行不能被解析成表格，`#` 行不能变成标题。"""
    ghost = """
```mermaid
flowchart TD
    # 假标题
    | 角色 | 动作 |
    |---|---|
    | 管理员 | 审批 |
```
"""
    content = ghost + PRD_BASE
    headings = MODULE.parse_headings(content)
    tables = MODULE.parse_tables_with_context(content, headings)
    assert not any("假标题" == heading["title"] for heading in headings), headings
    assert not any(table["headers"] == ["角色", "动作"] for table in tables), tables
    assert any(table["headers"][:1] == ["角色"] for table in tables), tables


def test_h4_numbering_blocked() -> None:
    bad_h4 = PRD_BASE.replace("#### 3.1.3 订单汇总", "#### 订单汇总")
    _expect_blocked(bad_h4, "H4 无三段式编号", "页面节编号")


def test_field_table_outside_spec_not_blocked() -> None:
    outside = PRD_BASE.replace(
        "##### 验收场景",
        """##### 页面操作

| 操作名称 | 适用角色 | 校验 | 执行结果 |
|---|---|---|---|
| 查询 | 运营人员 | 无 | 刷新列表 |

##### 验收场景""",
    )
    code, report = run_case(outside)
    assert code == 0, f"字段规格外表格不应 blocked: {code}, {report.get('exit_reason')}"


def test_detail_page_optional_keys() -> None:
    detail = """#### 3.1.4 订单详情

##### 页面基础规则

- **菜单路径**：订单管理 / 订单详情
- **适用角色**：运营人员
- **可见数据范围**：本组织

##### 字段规格

###### 订单信息（只读类，5 列）

| 字段名 | 类型 | 来源 | 计算口径 | 展示规则 |
|---|---|---|---|---|
| 订单编号 | 字符串 | 订单服务 | 取订单唯一编号 | 始终展示 |

##### 验收场景

| 场景 | 输入 | 预期输出 | 精度或判定 |
|---|---|---|---|
| 查看详情 | 已有订单 | 展示订单编号 | 字段值精确匹配 |
"""
    detail_design = DESIGN + """

### 页面：订单详情
- 页面目的：查看订单详情
- 适用角色：运营人员
- 进入条件：已登录
- 数据范围：本组织
- 主要状态：无状态机

#### 区块：订单信息
- 区块目的：展示订单信息

##### 字段表

| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 订单编号 | 订单唯一编号 | 订单服务 | 始终 | 只读 | 系统生成 | 字符串 | 无 |
"""
    code, report = run_case(_prd(_page("订单列表", "3.1.2") + detail), design=detail_design)
    assert code == 0, f"纯详情页省略四键不应 blocked: {code}, {report.get('exit_reason')}"


def test_module_scope_error_still_not_evaluated() -> None:
    two_modules = PRD_BASE + """

### 3.2 退款管理

#### 3.2.1 模块公共规则

##### 角色权限

| 角色 | 核心能力 | 可见数据范围 | 隔离规则 |
|---|---|---|---|
| 运营人员 | 查看退款 | 本组织 | 同页多账号隔离 |

#### 3.2.2 退款列表

##### 页面基础规则

- **菜单路径**：退款管理 / 退款列表
- **适用角色**：运营人员
- **可见数据范围**：本组织
- **默认筛选**：当日
- **默认排序**：退款编号倒序
- **分页**：每页 20 条
- **空状态**：暂无数据

##### 验收场景

| 场景 | 输入 | 预期输出 | 精度或判定 |
|---|---|---|---|
| 查看退款 | 已有退款 | 展示退款编号 | 字段值精确匹配 |
"""
    code, report = run_case(two_modules)
    assert code == 0, f"多模块未指定 --module 应退出 0: {code}, {report.get('exit_reason')}"
    assert report["evaluation_status"] == "not_evaluated"
    assert report["structure_evaluation"]["status"] == "not_evaluated"


def test_legacy_no_exemption() -> None:
    legacy_prd = """# 订单 PRD

## 详细需求说明

### 业务过程

订单创建后进入处理。

### 验收场景

| 场景 | 输入 | 预期输出 | 精度或判定 |
|---|---|---|---|
| 新建 | 无 | 草稿 | 状态 |
"""
    code, report = run_case(legacy_prd, legacy=True)
    assert code == 1, f"旧结构在 --legacy 下也应 blocked: {code}, {report.get('exit_reason')}"
    assert report["evaluation_status"] == "blocked"


def test_split_design_roles_tail_period() -> None:
    assert MODULE._split_design_roles("服务中心管理员。、服务区管理员。") == ["服务中心管理员", "服务区管理员"]
    assert MODULE._split_design_roles("全部适用角色") == ["全部适用角色"]


def test_wildcard_roles_no_false_conflict() -> None:
    design = DESIGN.replace("- 适用角色：运营人员", "- 适用角色：全部适用角色")
    code, report = run_case(PRD_BASE, design=design)
    assert code == 0, f"通配角色不应产生假冲突: {code}, {report.get('exit_reason')}\n{report.get('permission_role_pairs')}"
    assert not report["permission_role_pairs"]["missing"], report["permission_role_pairs"]
    assert not report["permission_role_pairs"]["hallucinated"], report["permission_role_pairs"]


def test_required_missing_on_legacy_path() -> None:
    design = DESIGN.replace("| 订单编号 | 订单唯一编号 | 订单服务 | 始终 | 必填 | 系统生成 | 字符串 | 无 |",
                            "| 订单编号 | 订单唯一编号 | 订单服务 | 始终 | 必填 | 系统生成 | 字符串 | 无 |")
    prd = PRD_BASE.replace(
        "| 订单编号 | 字符串 | 订单服务 | 取订单唯一编号 | 始终展示 |",
        "| 订单编号 | 字符串 | 订单服务 | 取订单唯一编号 | 始终展示 |",
    )
    code, report = run_case(prd, design=design, legacy=True)
    assert code == 0, f"合法只读字段表在 --legacy 下不应报必填缺失: {code}, {report.get('exit_reason')}\n{report.get('fields')}"


def test_missing_page_possible_omission() -> None:
    prd = _prd(_page("订单列表", "3.1.2"))
    code, report = run_case(prd)
    assert code == 0, f"漏页应为可能遗漏/0: {code}, {report.get('exit_reason')}"
    missing = [item.get("name") for item in report["classification"]["possible_omissions"]["page_body"]]
    assert "订单汇总" in missing, missing


def test_hallucinated_page_conflict() -> None:
    extra_page = _page("订单审批", "3.1.4")
    code, report = run_case(_prd(_page("订单列表", "3.1.2") + _page("订单汇总", "3.1.3") + extra_page))
    assert code == 1, f"多出页面应确定性冲突: {code}, {report.get('exit_reason')}"
    pages = [item.get("name") if isinstance(item, dict) else item for item in report["classification"]["deterministic_conflicts"]["pages"]]
    assert "订单审批" in pages, pages


def test_state_change_detected() -> None:
    prd = PRD_BASE.replace("| 草稿 | 提交订单 | 运营人员 | 有订单编号 | 已完成 | 保持草稿 |",
                           "| 草稿 | 提交订单 | 运营人员 | 有订单编号 | 已归档 | 保持草稿 |").replace(
        "| 状态 | 枚举：草稿、已完成 | 订单服务 | 取当前状态 | 状态标签 |",
        "| 状态 | 枚举：草稿、已归档 | 订单服务 | 取当前状态 | 状态标签 |",
    )
    code, report = run_case(prd)
    assert code == 1, f"改状态名应确定性冲突: {code}, {report.get('exit_reason')}"
    assert "已完成" in report["states"]["missing"], report["states"]
    assert "已归档" in report["states"]["hallucinated"], report["states"]


def test_page_landing_merge_candidate() -> None:
    merged = PRD_BASE.replace(
        "##### 页面基础规则\n\n- **菜单路径**：订单管理 / 订单汇总",
        "##### 页面基础规则\n\n订单列表与订单汇总合并为订单汇总。\n\n- **菜单路径**：订单管理 / 订单汇总",
    )
    headings = MODULE.parse_headings(merged)
    landing = MODULE.find_page_body_landing_issues(merged, headings, ["订单列表", "订单汇总"])
    assert not landing["body_omissions"], landing


def test_missing_input_exit_2() -> None:
    with tempfile.TemporaryDirectory() as temp_dir:
        root = Path(temp_dir)
        (root / "output/design").mkdir(parents=True)
        (root / "output/prd").mkdir(parents=True)
        write_design_set(root, DESIGN)
        result = subprocess.run([sys.executable, str(SCRIPT), "--project-root", str(root)], capture_output=True, text=True, encoding="utf-8")
        assert result.returncode == 2, result.stdout


def main() -> int:
    test_base_evaluated()
    test_role_table_three_linkage()
    test_required_anchor_blocks()
    test_field_header_flexible()
    test_hallucinated_field_in_key_table_blocks()
    test_body_prose_field_suppresses_false_missing()
    test_body_prose_does_not_create_hallucination()
    test_body_prose_listing_is_not_definition()
    test_body_prose_definition_markers_accepted()
    test_body_prose_requires_definition_not_compound_word()
    test_role_table_flexible_columns()
    test_leading_keys_without_base_rules_heading()
    test_role_decoupled_from_empty_page_roles()
    test_fenced_block_no_ghost_table()
    test_h4_numbering_blocked()
    test_field_table_outside_spec_not_blocked()
    test_detail_page_optional_keys()
    test_module_scope_error_still_not_evaluated()
    test_legacy_no_exemption()
    test_split_design_roles_tail_period()
    test_wildcard_roles_no_false_conflict()
    test_required_missing_on_legacy_path()
    test_missing_page_possible_omission()
    test_hallucinated_page_conflict()
    test_state_change_detected()
    test_page_landing_merge_candidate()
    test_missing_input_exit_2()
    print("test-prd-consistency-semantics: PASS（页面结构锚点、字段表头弹性、关键字段表幻觉拦截、正文承载不误报、角色表弹性列、导语式进入条件、fenced 不产幽灵表格、H4 三段编号、通配角色、尾句号、--legacy 不豁免、模块范围、漏页/多页/状态冲突）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
