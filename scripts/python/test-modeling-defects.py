#!/usr/bin/env python3
"""0.2.1.1 建模增强缺陷注入测试。

每个用例只注入一处缺陷，断言对应脚本命中预期错误码，并覆盖合法夹具。
测试只使用本地静态夹具，不调用模型，不写产品文件。
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PYTHON = sys.executable
DESIGN_INDEX = ROOT / "scripts/python/design-index.py"
PROTOTYPE_CHECK = ROOT / "scripts/python/prototype-consistency-check.py"
PRD_STYLE = ROOT / "scripts/python/prd-style-lint.py"
PRD_CONSISTENCY = ROOT / "scripts/python/prd-consistency-check.py"
STAGE_PREP = ROOT / "scripts/python/stage-prep.py"


def run(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [PYTHON, str(script), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def json_out(result: subprocess.CompletedProcess[str]) -> dict:
    if not result.stdout.strip():
        raise AssertionError(f"脚本没有输出: {result.stderr}")
    return json.loads(result.stdout)


def write_manifest(root: Path, entries: list[dict]) -> None:
    design_dir = root / "output" / "design"
    design_dir.mkdir(parents=True, exist_ok=True)
    files = []
    for entry in entries:
        path = design_dir / entry["path"]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(entry["content"], encoding="utf-8")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        files.append({
            "id": entry["id"],
            "path": entry["path"],
            "type": entry["type"],
            "module": entry.get("module"),
            "business_chains": [],
            "depends_on": [],
            "sha256": digest,
        })
    parts = [f["id"] + f["path"] + f["sha256"] for f in sorted(files, key=lambda x: x["id"])]
    manifest = {
        "schema_version": "shitpm-design-set/v1",
        "set_sha256": hashlib.sha256("".join(parts).encode("utf-8")).hexdigest(),
        "files": files,
        "decisions": [],
    }
    (design_dir / "设计集清单.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def module_design(
    *,
    states: str | None = None,
    transitions: str | None = None,
    fields: tuple[str, ...] = ("订单编号",),
    object_name: str = "订单",
) -> str:
    if states is None:
        states = f"""| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 草稿 | draft | {object_name} | 单向 | 是 | 编制中 | 可编辑 | 否 |
| 已提交 | submitted | {object_name} | 单向 | 否 | 待审核 | 只读 | 否 |
| 已归档 | archived | {object_name} | 单向 | 否 | 已归档 | 只读 | 是 |
"""
    if transitions is None:
        transitions = f"""| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 提交 | {object_name} | 「草稿」 | 「已提交」 | 编制人 | 内容非空 | 失败时回到「草稿」 |
| 审核通过 | {object_name} | 「已提交」 | 「已归档」 | 负责人 | 锁定最终版本 | 失败时回到「已提交」 |
"""
    field_rows = "\n".join(
        f"| {name} | 业务含义 | 订单服务 | 始终展示 | 可编辑 | 默认空 | 文本输入 | 无 |" for name in fields
    )
    return f"""# {object_name} 模块设计

### 页面：{object_name}列表
目的：查看和处理{object_name}
角色：运营人员
进入条件：已登录
数据范围：本组织{object_name}
主要状态：草稿、已提交、已归档

#### 区块：{object_name}信息
目的：展示{object_name}

##### 字段表
| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |
| --- | --- | --- | --- | --- | --- | --- | --- |
{field_rows}

#### 状态机：{object_name}状态
{states}
{transitions}
"""


def compact_module_design(*, object_name: str = "订单", field_body: str = "- 订单编号：订单唯一业务编号\n- 金额：订单应付金额") -> str:
    return f"""# {object_name} 模块设计

### 页面：{object_name}列表
目的：查看和处理{object_name}
角色：运营人员
进入条件：已登录
数据范围：本组织{object_name}
主要状态：无

#### 区块：{object_name}信息
目的：展示{object_name}

##### 字段清单
{field_body}

##### 操作：查询
适用角色：运营人员
可用条件：输入条件合法
确认：无需确认
成功结果：刷新列表
状态变化：无
失败恢复：保留筛选条件并提示
去向：仍停留在当前页面
"""


def compile_design(root: Path) -> subprocess.CompletedProcess[str]:
    return run(DESIGN_INDEX, "compile", "--project-root", str(root))


def codes(result: subprocess.CompletedProcess[str]) -> set[str]:
    data = json_out(result)
    return {item.get("code") for item in data.get("errors", []) if isinstance(item, dict)}


def expect_compile_code(name: str, design: str, expected: str) -> None:
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        write_manifest(root, [{"id": "MOD-001", "path": "模块设计/订单/订单.md", "type": "module", "module": "订单", "content": design}])
        result = compile_design(root)
        found = codes(result)
        assert result.returncode == 1, f"{name}: 应退出 1，实际 {result.returncode}\n{result.stdout}"
        assert expected in found, f"{name}: 未命中 {expected}，实际 {sorted(found)}"


def test_inconsistent_object_lifecycle() -> None:
    design = module_design().replace("| 已提交 | submitted | 订单 | 单向 |", "| 已提交 | submitted | 订单 | 循环 |")
    expect_compile_code("生命周期不一致", design, "inconsistent_object_lifecycle")


def test_invalid_lifecycle_type() -> None:
    design = module_design().replace("| 草稿 | draft | 订单 | 单向 |", "| 草稿 | draft | 订单 | 双向 |")
    expect_compile_code("生命周期非法", design, "invalid_lifecycle_type")


def test_invalid_initial_flag() -> None:
    design = module_design().replace("| 已归档 | archived | 订单 | 单向 | 否 |", "| 已归档 | archived | 订单 | 单向 | 待定 |")
    expect_compile_code("初始状态非法", design, "invalid_initial_flag")


def test_invalid_editable_value() -> None:
    design = module_design().replace("| 编制中 | 可编辑 |", "| 编制中 | 可随便改 |")
    expect_compile_code("可编辑性非法", design, "invalid_editable_value")


def test_invalid_state_key() -> None:
    design = module_design().replace("| 草稿 | draft |", "| 草稿 | Draft-Key |")
    expect_compile_code("英文键非法", design, "invalid_state_key")


def test_missing_state_object_column() -> None:
    design = module_design().replace("| 状态名 | 英文键 | 所属对象 |", "| 状态名 | 英文键 | 归属 |")
    expect_compile_code("缺所属对象列", design, "missing_state_object_column")


def test_enum_object_in_transition() -> None:
    states = """| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 待支付 | pending | 支付方式 | 仅枚举 | 否 | 枚举值 | 只读 | 否 |
| 已支付 | paid | 支付方式 | 仅枚举 | 否 | 枚举值 | 只读 | 否 |
"""
    transitions = """| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 支付 | 支付方式 | 「待支付」 | 「已支付」 | 系统 | 无 | 失败时保持「待支付」 |
"""
    expect_compile_code("仅枚举进入流转", module_design(states=states, transitions=transitions), "enum_object_in_transition")


def test_same_state_name_in_other_object_is_not_enum_conflict() -> None:
    states = """| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 草稿 | draft | 订单 | 单向 | 是 | 编制中 | 可编辑 | 否 |
| 已提交 | submitted | 订单 | 单向 | 否 | 待审核 | 只读 | 否 |
| 已归档 | archived | 订单 | 单向 | 否 | 已归档 | 只读 | 是 |
| 草稿 | draft | 支付方式 | 仅枚举 | 否 | 枚举值 | 只读 | 否 |
| 已支付 | paid | 支付方式 | 仅枚举 | 否 | 枚举值 | 只读 | 否 |
"""
    transitions = """| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 提交 | 订单 | 「草稿」 | 「已提交」 | 编制人 | 内容非空 | 失败时回到「草稿」 |
| 审核通过 | 订单 | 「已提交」 | 「已归档」 | 负责人 | 锁定版本 | 失败时回到「已提交」 |
"""
    design = module_design(states=states, transitions=transitions)
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        write_manifest(root, [{"id": "MOD-001", "path": "模块设计/订单/订单.md", "type": "module", "module": "订单", "content": design}])
        result = compile_design(root)
        found = codes(result)
        assert result.returncode == 0, f"同名状态不应跨对象误报: {sorted(found)}\n{result.stdout}"
        assert "enum_object_in_transition" not in found, found


def test_missing_terminal_for_oneway() -> None:
    states = """| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 草稿 | draft | 订单 | 单向 | 是 | 编制中 | 可编辑 | 否 |
| 已提交 | submitted | 订单 | 单向 | 否 | 待审核 | 只读 | 否 |
"""
    transitions = """| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 提交 | 订单 | 「草稿」 | 「已提交」 | 编制人 | 内容非空 | 失败时回到「草稿」 |
| 退回 | 订单 | 「已提交」 | 「草稿」 | 编制人 | 允许退回 | 失败时保持「已提交」 |
"""
    expect_compile_code("单向无终态", module_design(states=states, transitions=transitions), "missing_terminal_for_oneway")


def test_terminal_with_outgoing() -> None:
    transitions = """| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 提交 | 订单 | 「草稿」 | 「已提交」 | 编制人 | 内容非空 | 失败时回到「草稿」 |
| 审核通过 | 订单 | 「已提交」 | 「已归档」 | 负责人 | 锁定版本 | 失败时回到「已提交」 |
| 重新打开 | 订单 | 「已归档」 | 「草稿」 | 负责人 | 允许重开 | 失败时保持「已归档」 |
"""
    expect_compile_code("终态有出边", module_design(transitions=transitions), "terminal_with_outgoing")


def test_non_terminal_without_outgoing() -> None:
    states = """| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 草稿 | draft | 订单 | 循环 | 是 | 编制中 | 可编辑 | 否 |
| 已提交 | submitted | 订单 | 循环 | 否 | 待审核 | 只读 | 否 |
"""
    transitions = """| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 提交 | 订单 | 「草稿」 | 「已提交」 | 编制人 | 内容非空 | 失败时回到「草稿」 |
"""
    expect_compile_code("非终态无出边", module_design(states=states, transitions=transitions), "non_terminal_without_outgoing")


def test_cycle_without_terminal_is_legal() -> None:
    states = """| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 空闲 | idle | 停车位 | 循环 | 是 | 空闲 | 可编辑 | 否 |
| 占用 | occupied | 停车位 | 循环 | 否 | 已占用 | 只读 | 否 |
"""
    transitions = """| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 入场 | 停车位 | 「空闲」 | 「占用」 | 系统 | 记录入场时间 | 失败时保持「空闲」 |
| 离场 | 停车位 | 「占用」 | 「空闲」 | 系统 | 结算停车费 | 失败时保持「占用」 |
"""
    design = module_design(states=states, transitions=transitions, object_name="停车位")
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        write_manifest(root, [{"id": "MOD-001", "path": "模块设计/停车/停车.md", "type": "module", "module": "停车", "content": design}])
        result = compile_design(root)
        found = codes(result)
        assert result.returncode == 0, f"循环型零终态应通过: {sorted(found)}\n{result.stdout}"
        assert not found, f"循环型零终态不应报错: {sorted(found)}"


def test_multiple_initial_entries_are_legal_and_unreachable_is_reported() -> None:
    legal_states = """| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 系统生成 | system_created | 订单 | 单向 | 是 | 系统生成 | 只读 | 否 |
| 手工新建 | manual_created | 订单 | 单向 | 是 | 手工新建 | 可编辑 | 否 |
| 已归档 | archived | 订单 | 单向 | 否 | 已归档 | 只读 | 是 |
"""
    legal_transitions = """| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 归档 | 订单 | 「系统生成」、「手工新建」 | 「已归档」 | 负责人 | 锁定版本 | 失败时回到「系统生成」 |
"""
    legal = module_design(states=legal_states, transitions=legal_transitions)
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        write_manifest(root, [{"id": "MOD-001", "path": "模块设计/订单/订单.md", "type": "module", "module": "订单", "content": legal}])
        result = compile_design(root)
        assert result.returncode == 0, f"多初始入口应合法: {result.stdout}"

    unreachable_states = legal_states + "| 已作废 | voided | 订单 | 单向 | 否 | 已作废 | 只读 | 是 |\n"
    unreachable_transitions = legal_transitions
    unreachable = module_design(states=unreachable_states, transitions=unreachable_transitions)
    expect_compile_code("非初始态不可达", unreachable, "non_initial_state_unreachable")


def test_invalid_failure_reference() -> None:
    design = module_design().replace("失败时回到「草稿」", "失败时回到「已作废」")
    expect_compile_code("失败引用非法状态", design, "invalid_failure_reference")


def compile_payload(design: str, rel: str = "模块设计/订单/订单.md", module: str = "订单") -> tuple[int, dict]:
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        write_manifest(root, [{"id": "MOD-001", "path": rel, "type": "module", "module": module, "content": design}])
        result = compile_design(root)
        return result.returncode, json_out(result)


def diagnostic_codes(data: dict) -> set[str]:
    return {item.get("code") for item in data.get("diagnostics", []) if isinstance(item, dict)}


def test_missing_transition_role_variants() -> None:
    base = module_design()
    row = "| 提交 | 订单 | 「草稿」 | 「已提交」 | 编制人 | 内容非空 | 失败时回到「草稿」 |"
    for value in ("", "—", "-", "无"):
        replaced = f"| 提交 | 订单 | 「草稿」 | 「已提交」 | {value} | 内容非空 | 失败时回到「草稿」 |"
        expect_compile_code(f"空执行角色 {value!r}", base.replace(row, replaced), "missing_transition_role")

    missing_column = """| 动作名 | 所属对象 | 前置状态 | 目标状态 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- |
| 提交 | 订单 | 「草稿」 | 「已提交」 | 内容非空 | 失败时回到「草稿」 |
| 审核通过 | 订单 | 「已提交」 | 「已归档」 | 锁定最终版本 | 失败时回到「已提交」 |
"""
    expect_compile_code("缺执行角色列", module_design(transitions=missing_column), "missing_transition_role")

    system_design = base.replace(
        "| 提交 | 订单 | 「草稿」 | 「已提交」 | 编制人 |",
        "| 提交 | 订单 | 「草稿」 | 「已提交」 | 系统 |",
    )
    returncode, data = compile_payload(system_design)
    assert returncode == 0, data
    assert data["errors"] == [], data["errors"]


def test_state_dup_transition_warning_info_and_no_overlap() -> None:
    transitions_warning = """| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 提交 | 订单 | 「草稿」 | 「已提交」 | 编制人 | 内容非空 | 失败时回到「草稿」 |
| 提交 | 订单 | 「草稿」 | 「已提交」 | 编制人 | 内容非空 | 失败时回到「草稿」 |
| 审核通过 | 订单 | 「已提交」 | 「已归档」 | 负责人 | 锁定最终版本 | 失败时回到「已提交」 |
"""
    returncode, data = compile_payload(module_design(transitions=transitions_warning))
    assert returncode == 0, data
    duplicate = [item for item in data["diagnostics"] if item.get("code") == "state_dup_transition"]
    assert duplicate and duplicate[0]["severity"] == "warning", data["diagnostics"]

    transitions_info = transitions_warning.replace("| 编制人 |", "| 系统 |")
    returncode, data = compile_payload(module_design(transitions=transitions_info))
    assert returncode == 0, data
    duplicate = [item for item in data["diagnostics"] if item.get("code") == "state_dup_transition"]
    assert duplicate and duplicate[0]["severity"] == "info", data["diagnostics"]

    transitions_no_overlap = transitions_warning.replace(
        "| 提交 | 订单 | 「草稿」 | 「已提交」 | 编制人 |",
        "| 提交 | 订单 | 「草稿」 | 「已提交」 | 负责人 |",
        1,
    )
    returncode, data = compile_payload(module_design(transitions=transitions_no_overlap))
    assert returncode == 0, data
    assert "state_dup_transition" not in diagnostic_codes(data), data["diagnostics"]

    transitions_empty_from = """| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 系统初始化 | 订单 | — | 「草稿」 | 系统 | 初始化 | 失败时保持「草稿」 |
| 系统初始化 | 订单 | — | 「草稿」 | 系统 | 初始化 | 失败时保持「草稿」 |
| 提交 | 订单 | 「草稿」 | 「已提交」 | 编制人 | 内容非空 | 失败时回到「草稿」 |
| 审核通过 | 订单 | 「已提交」 | 「已归档」 | 负责人 | 锁定最终版本 | 失败时回到「已提交」 |
"""
    returncode, data = compile_payload(module_design(transitions=transitions_empty_from))
    assert returncode == 0, data
    assert "state_dup_transition" not in diagnostic_codes(data), data["diagnostics"]


def test_reverse_edge_no_forward_path_and_terminal_skip() -> None:
    states = """| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 待提交 | pending_submit | 请假单 | 单向 | 是 | 待提交 | 可编辑 | 否 |
| 审核中 | reviewing | 请假单 | 单向 | 否 | 审核中 | 只读 | 否 |
| 待补充 | need_more | 请假单 | 单向 | 否 | 待补充 | 可编辑 | 否 |
| 已归档 | archived | 请假单 | 单向 | 否 | 已归档 | 只读 | 是 |
"""
    transitions_warning = """| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 提交 | 请假单 | 「待提交」 | 「审核中」 | 申请人 | 提交申请 | 失败时回到「待补充」 |
| 退回补充 | 请假单 | 「待提交」 | 「待补充」 | 审核人 | 资料不全 | 失败时保持「待提交」 |
| 关闭 | 请假单 | 「待补充」 | 「已归档」 | 申请人 | 放弃申请 | 失败时保持「待补充」 |
| 通过 | 请假单 | 「审核中」 | 「已归档」 | 审核人 | 审批通过 | 失败时回到「审核中」 |
"""
    design = module_design(states=states, transitions=transitions_warning, object_name="请假单")
    returncode, data = compile_payload(design, rel="模块设计/请假审批/请假审批.md", module="请假审批")
    assert returncode == 0, data
    reverse = [item for item in data["diagnostics"] if item.get("code") == "reverse_edge_no_forward_path"]
    assert reverse and reverse[0]["severity"] == "warning", data["diagnostics"]
    assert reverse[0]["state"] == "待补充", reverse

    terminal_design = design.replace("失败时回到「待补充」", "失败时回到「已归档」")
    returncode, data = compile_payload(terminal_design, rel="模块设计/请假审批/请假审批.md", module="请假审批")
    assert returncode == 0, data
    assert "reverse_edge_no_forward_path" not in diagnostic_codes(data), data["diagnostics"]

    transitions_reachable = transitions_warning.replace(
        "| 关闭 | 请假单 | 「待补充」 | 「已归档」 | 申请人 | 放弃申请 | 失败时保持「待补充」 |",
        "| 关闭 | 请假单 | 「待补充」 | 「待提交」 | 申请人 | 放弃申请 | 失败时保持「待补充」 |",
    )
    reachable_design = module_design(states=states, transitions=transitions_reachable, object_name="请假单")
    returncode, data = compile_payload(reachable_design, rel="模块设计/请假审批/请假审批.md", module="请假审批")
    assert returncode == 0, data
    assert "reverse_edge_no_forward_path" not in diagnostic_codes(data), data["diagnostics"]

    undefined_design = design.replace("失败时回到「待补充」", "失败时回到「已作废」")
    returncode, data = compile_payload(undefined_design, rel="模块设计/请假审批/请假审批.md", module="请假审批")
    assert returncode == 1, data
    assert "invalid_failure_reference" in {item.get("code") for item in data["errors"]}, data["errors"]
    assert "reverse_edge_no_forward_path" not in diagnostic_codes(data), data["diagnostics"]


WAREHOUSE_STATES = """| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 待收货 | pending_receipt | 入库单 | 单向 | 是 | 等待收货 | 可编辑 | 否 |
| 已入库 | received | 入库单 | 单向 | 否 | 已入库 | 只读 | 是 |
"""

WAREHOUSE_TRANSITIONS = """| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 确认收货 | 入库单 | 「待收货」 | 「已入库」 | 仓管员 | 记录入库时间 | 失败时回到「待收货」 |
"""

LEAVE_STATES = """| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 待审批 | pending_approval | 请假单 | 单向 | 是 | 等待审批 | 可编辑 | 否 |
| 已通过 | approved | 请假单 | 单向 | 否 | 审批通过 | 只读 | 是 |
"""

LEAVE_TRANSITIONS = """| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 审批通过 | 请假单 | 「待审批」 | 「已通过」 | 主管 | 审批通过 | 失败时回到「待审批」 |
"""


def test_cross_module_warehouse_positive_and_leave_negative() -> None:
    warehouse = module_design(
        states=WAREHOUSE_STATES, transitions=WAREHOUSE_TRANSITIONS, object_name="入库单",
    )
    leave_states = """| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 待提交 | pending_submit | 请假单 | 单向 | 是 | 待提交 | 可编辑 | 否 |
| 审核中 | reviewing | 请假单 | 单向 | 否 | 审核中 | 只读 | 否 |
| 待补充 | need_more | 请假单 | 单向 | 否 | 待补充 | 可编辑 | 否 |
| 已归档 | archived | 请假单 | 单向 | 否 | 已归档 | 只读 | 是 |
"""
    leave_transitions = """| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 提交 | 请假单 | 「待提交」 | 「审核中」 | 申请人 | 提交申请 | 失败时回到「待补充」 |
| 退回补充 | 请假单 | 「待提交」 | 「待补充」 | 审核人 | 资料不全 | 失败时保持「待提交」 |
| 关闭 | 请假单 | 「待补充」 | 「已归档」 | 申请人 | 放弃申请 | 失败时保持「待补充」 |
| 通过 | 请假单 | 「审核中」 | 「已归档」 | 审核人 | 审批通过 | 失败时回到「审核中」 |
"""
    leave = module_design(states=leave_states, transitions=leave_transitions, object_name="请假单")
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        write_manifest(root, [
            {"id": "MOD-001", "path": "模块设计/仓储入库/仓储入库.md", "type": "module", "module": "仓储入库", "content": warehouse},
            {"id": "MOD-002", "path": "模块设计/请假审批/请假审批.md", "type": "module", "module": "请假审批", "content": leave},
        ])
        result = compile_design(root)
        data = json_out(result)
        assert result.returncode == 0, result.stdout
        assert data["errors"] == [], data["errors"]
        diagnostics = [item for item in data["diagnostics"] if item.get("code") in {"state_dup_transition", "reverse_edge_no_forward_path"}]
        assert len(diagnostics) == 1, data["diagnostics"]
        assert diagnostics[0]["code"] == "reverse_edge_no_forward_path", diagnostics
        assert diagnostics[0]["object"] == "请假单", diagnostics


def test_cross_module_warehouse_negative_and_leave_positive() -> None:
    warehouse_transitions = WAREHOUSE_TRANSITIONS + "| 确认收货 | 入库单 | 「待收货」 | 「已入库」 | 仓管员 | 重复登记 | 失败时回到「待收货」 |\n"
    warehouse = module_design(
        states=WAREHOUSE_STATES, transitions=warehouse_transitions, object_name="入库单",
    )
    leave = module_design(states=LEAVE_STATES, transitions=LEAVE_TRANSITIONS, object_name="请假单")
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        write_manifest(root, [
            {"id": "MOD-001", "path": "模块设计/仓储入库/仓储入库.md", "type": "module", "module": "仓储入库", "content": warehouse},
            {"id": "MOD-002", "path": "模块设计/请假审批/请假审批.md", "type": "module", "module": "请假审批", "content": leave},
        ])
        result = compile_design(root)
        data = json_out(result)
        assert result.returncode == 0, result.stdout
        assert data["errors"] == [], data["errors"]
        diagnostics = [item for item in data["diagnostics"] if item.get("code") in {"state_dup_transition", "reverse_edge_no_forward_path"}]
        assert len(diagnostics) == 1, data["diagnostics"]
        assert diagnostics[0]["code"] == "state_dup_transition", diagnostics
        assert diagnostics[0]["object"] == "入库单", diagnostics


def test_state_machine_isolation_across_modules_with_same_object_name() -> None:
    states = """| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 草稿 | draft | 单据 | 单向 | 是 | 编制中 | 可编辑 | 否 |
| 已提交 | submitted | 单据 | 单向 | 否 | 已提交 | 只读 | 是 |
"""
    transitions = """| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 提交 | 单据 | 「草稿」 | 「已提交」 | 审核人 | 提交单据 | 失败时回到「草稿」 |
"""
    warehouse = module_design(states=states, transitions=transitions, object_name="单据")
    leave = module_design(states=states, transitions=transitions, object_name="单据")
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        write_manifest(root, [
            {"id": "MOD-001", "path": "模块设计/仓储入库/仓储入库.md", "type": "module", "module": "仓储入库", "content": warehouse},
            {"id": "MOD-002", "path": "模块设计/请假审批/请假审批.md", "type": "module", "module": "请假审批", "content": leave},
        ])
        result = compile_design(root)
        data = json_out(result)
        assert result.returncode == 0, result.stdout
        index = json.loads((root / ".workflow" / "runtime" / "context" / "design" / "index" / "design-index.json").read_text(encoding="utf-8"))
        machines = [item for item in index["state_machines"] if item.get("entity") == "单据"]
        assert len(machines) == 2, machines
        assert {item.get("source_file_id") for item in machines} == {"MOD-001", "MOD-002"}, machines
        assert "state_dup_transition" not in diagnostic_codes(data), data["diagnostics"]


def write_prototype(root: Path, workflow: str, design: str) -> None:
    src = root / "output" / "prototype" / "src"
    src.mkdir(parents=True, exist_ok=True)
    (src / "routes.js").write_text(
        "export const routes = [{ path: '/', title: '首页', component: Home, pinned: true }];\n",
        encoding="utf-8",
    )
    (src / "workflow.js").write_text(workflow, encoding="utf-8")
    write_manifest(root, [{"id": "MOD-001", "path": "模块设计/订单/订单.md", "type": "module", "module": "订单", "content": design}])
    compiled = compile_design(root)
    assert compiled.returncode == 0, compiled.stdout


WORKFLOW_OK = """export const workflows = {
  order: {
    label: '订单',
    states: {
      draft: { label: '草稿' },
      submitted: { label: '已提交' },
      archived: { label: '已归档' },
    },
    actions: [
      { key: 'submit', label: '提交', from: ['draft'], next: ['submitted'], roles: ['编制人'] },
      { key: 'approve', label: '审核通过', from: ['submitted'], next: ['archived'], roles: ['负责人'] },
    ],
  },
};
"""


def prototype_codes(workflow: str) -> tuple[int, set[str], dict]:
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        write_prototype(root, workflow, module_design())
        result = run(PROTOTYPE_CHECK, "--project-root", str(root))
        data = json_out(result)
        found = {item["code"] for item in data["classification"]["deterministic_conflicts"]}
        return result.returncode, found, data


def test_state_key_mismatch() -> None:
    workflow = WORKFLOW_OK.replace("draft: { label: '草稿' }", "draft_v2: { label: '草稿' }").replace("from: ['draft']", "from: ['draft_v2']")
    returncode, found, data = prototype_codes(workflow)
    assert returncode == 1, data
    assert "state_key_mismatch" in found, found


def test_action_label_mismatch() -> None:
    workflow = WORKFLOW_OK.replace("label: '审核通过'", "label: '审核'")
    returncode, found, data = prototype_codes(workflow)
    assert returncode == 1, data
    assert "action_label_mismatch" in found, found


def test_generic_action_label_is_whitelisted() -> None:
    workflow = WORKFLOW_OK.replace("label: '审核通过'", "label: '查询'")
    design = module_design().replace(
        "#### 状态机：订单状态",
        """##### 操作：查询
适用角色：运营人员
可用条件：已登录
确认：无需确认
成功结果：刷新列表
状态变化：无
失败恢复：保留条件
去向：留在当前页

#### 状态机：订单状态""",
    )
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        write_prototype(root, workflow, design)
        result = run(PROTOTYPE_CHECK, "--project-root", str(root))
        data = json_out(result)
        found = {item["code"] for item in data["classification"]["deterministic_conflicts"]}
        assert result.returncode == 0, data
        assert not found, found


def test_workflow_object_unmapped() -> None:
    workflow = WORKFLOW_OK.replace("label: '订单'", "label: '不存在的对象'")
    returncode, found, data = prototype_codes(workflow)
    assert returncode == 1, data
    assert "workflow_object_unmapped" in found, found


def test_workflow_object_ambiguous() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        src = root / "output" / "prototype" / "src"
        src.mkdir(parents=True, exist_ok=True)
        (src / "routes.js").write_text(
            "export const routes = [{ path: '/', title: '首页', component: Home, pinned: true }];\n",
            encoding="utf-8",
        )
        (src / "workflow.js").write_text(WORKFLOW_OK, encoding="utf-8")
        write_manifest(root, [
            {"id": "MOD-001", "path": "模块设计/订单/订单.md", "type": "module", "module": "订单", "content": module_design()},
            {"id": "MOD-002", "path": "模块设计/订单二/订单二.md", "type": "module", "module": "订单二", "content": module_design()},
        ])
        compiled = compile_design(root)
        assert compiled.returncode == 0, compiled.stdout
        result = run(PROTOTYPE_CHECK, "--project-root", str(root))
        data = json_out(result)
        found = {item["code"] for item in data["classification"]["deterministic_conflicts"]}
        assert result.returncode == 1, data
        assert "workflow_object_ambiguous" in found, found


PRD_BASE = """# 订单 PRD

## 2. 总体说明

### 2.5 术语定义

| 术语 | 定义 |
|---|---|
| 服务区 | 高速公路服务区 |

## 3. 功能需求

### 3.1 订单管理
"""


GLOSSARY = """| 规范词 | 一句话定义 | 禁用别名 |
| --- | --- | --- |
| 服务区 | 高速公路服务区 | 片区、区域 |
"""


def write_glossary_project(root: Path, glossary: str) -> None:
    design = f"""# 订单 模块设计

### 模块术语表

{glossary}

### 页面：订单列表
目的：查看订单
角色：运营人员
进入条件：已登录
数据范围：本组织订单
主要状态：无状态机
"""
    write_manifest(root, [{"id": "MOD-001", "path": "模块设计/订单/订单.md", "type": "module", "module": "订单", "content": design}])


def test_style017_alias_hit_and_exclusions() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        write_glossary_project(root, GLOSSARY)
        prd = root / "prd.md"
        prd.write_text(PRD_BASE + "\n片区管理员负责维护。\n", encoding="utf-8")
        result = run(PRD_STYLE, str(prd), "--format", "json", "--project-root", str(root))
        assert result.returncode == 1, result.stdout
        data = json.loads(result.stdout)
        assert any(item["code"] == "STYLE017" and item["severity"] == "error" for item in data["issues"]), data

        clean = PRD_BASE + """
### 2.6 术语说明

| 术语 | 定义 |
|---|---|
| 片区 | 仅用于历史文档 |

```text
片区管理员
```

> 原文：片区管理员负责维护。
"""
        prd.write_text(clean, encoding="utf-8")
        result = run(PRD_STYLE, str(prd), "--format", "json", "--project-root", str(root))
        assert result.returncode == 0, result.stdout
        data = json.loads(result.stdout)
        assert not [item for item in data["issues"] if item["code"] == "STYLE017"], data


def test_avoid_alias_conflict() -> None:
    conflict_glossary = """| 规范词 | 一句话定义 | 禁用别名 |
| --- | --- | --- |
| 服务区 | 高速公路服务区 | 片区 |
| 停车区 | 服务区内的停车区域 | 片区 |
"""
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        write_glossary_project(root, conflict_glossary)
        prd = root / "prd.md"
        prd.write_text(PRD_BASE + "\n正文。\n", encoding="utf-8")
        result = run(PRD_STYLE, str(prd), "--format", "json", "--project-root", str(root))
        assert result.returncode == 1, result.stdout
        data = json.loads(result.stdout)
        assert any(item["code"] == "avoid_alias_conflict" for item in data["issues"]), data


def test_single_module_glossary_works() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        write_glossary_project(root, GLOSSARY)
        prd = root / "prd.md"
        prd.write_text(PRD_BASE + "\n区域划分按片区执行。\n", encoding="utf-8")
        result = run(PRD_STYLE, str(prd), "--format", "json", "--project-root", str(root))
        assert result.returncode == 1, result.stdout
        data = json.loads(result.stdout)
        assert any(item["code"] == "STYLE017" for item in data["issues"]), data


def test_contract_field_missing_and_unknown_module() -> None:
    upstream = module_design(fields=("订单编号", "金额"))
    downstream = module_design(fields=("订单编号",))
    contract = """# 订单交接 跨模块契约

## 二、交接内容（输入输出）

| 跨模块约定名称 | 上游模块 | 上游触发动作 | 下游模块 | 下游状态变化 | 传递字段清单 | 失败与人工保底处理 |
| --- | --- | --- | --- | --- | --- | --- |
| 订单交接 | 订单 | 提交 | 履约 | 待处理 | 订单编号、金额 | 人工补录 |
"""
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        write_manifest(root, [
            {"id": "MOD-001", "path": "模块设计/订单/订单.md", "type": "module", "module": "订单", "content": upstream},
            {"id": "MOD-002", "path": "模块设计/履约/履约.md", "type": "module", "module": "履约", "content": downstream},
            {"id": "CON-001", "path": "跨模块契约/订单交接.md", "type": "contract", "content": contract},
        ])
        result = compile_design(root)
        data = json_out(result)
        found = {item.get("code") for item in data.get("errors", []) if isinstance(item, dict)}
        assert result.returncode == 1, result.stdout
        assert "contract_field_missing" in found, found
        missing = next(item for item in data["errors"] if item.get("code") == "contract_field_missing")
        assert missing.get("field") == "金额" and missing.get("missing_side") == "下游", missing

        unknown = contract.replace("| 订单交接 | 订单 | 提交 | 履约 |", "| 订单交接 | 订单 | 提交 | 不存在模块 |")
        write_manifest(root, [
            {"id": "MOD-001", "path": "模块设计/订单/订单.md", "type": "module", "module": "订单", "content": upstream},
            {"id": "MOD-002", "path": "模块设计/履约/履约.md", "type": "module", "module": "履约", "content": downstream},
            {"id": "CON-001", "path": "跨模块契约/订单交接.md", "type": "contract", "content": unknown},
        ])
        result = compile_design(root)
        data = json_out(result)
        found = {item.get("code") for item in data.get("errors", []) if isinstance(item, dict)}
        assert "contract_module_unknown" in found, found
        unknown_entry = next(item for item in data["errors"] if item.get("code") == "contract_module_unknown")
        assert unknown_entry.get("module") == "不存在模块" and unknown_entry.get("side") == "下游", unknown_entry


def test_single_module_without_contract_passes() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        write_manifest(root, [{"id": "MOD-001", "path": "模块设计/订单/订单.md", "type": "module", "module": "订单", "content": module_design()}])
        result = compile_design(root)
        assert result.returncode == 0, result.stdout


CONTRACT = """# 订单交接 跨模块契约

| 跨模块约定名称 | 上游模块 | 上游触发动作 | 下游模块 | 下游状态变化 | 传递字段清单 | 失败与人工保底处理 |
| --- | --- | --- | --- | --- | --- | --- |
| 订单交接 | 订单 | 提交 | 履约 | 待处理 | 订单编号、金额 | 人工补录 |
"""


def _contract_project(root: Path, upstream: str, downstream: str, contract: str = CONTRACT) -> subprocess.CompletedProcess[str]:
    write_manifest(root, [
        {"id": "MOD-001", "path": "模块设计/订单/订单.md", "type": "module", "module": "订单", "content": upstream},
        {"id": "MOD-002", "path": "模块设计/履约/履约.md", "type": "module", "module": "履约", "content": downstream},
        {"id": "CON-001", "path": "跨模块契约/订单交接.md", "type": "contract", "content": contract},
    ])
    return compile_design(root)


def test_compact_parsed_fields_exist_passes() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        result = _contract_project(
            Path(tmp),
            compact_module_design(),
            compact_module_design(object_name="履约", field_body="- 订单编号：订单唯一业务编号\n- 金额：订单应付金额"),
        )
        data = json_out(result)
        assert result.returncode == 0, data
        assert not [e for e in data["errors"] if e.get("code") == "module_fields_unparsed"], data["errors"]
        assert not [e for e in data["errors"] if e.get("code") == "contract_field_missing"], data["errors"]


def test_compact_parsed_downstream_missing_fails() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        downstream = compact_module_design(object_name="履约", field_body="- 订单编号：订单唯一业务编号")
        result = _contract_project(Path(tmp), compact_module_design(), downstream)
        data = json_out(result)
        assert result.returncode == 1, data
        assert "contract_field_missing" in {e.get("code") for e in data["errors"]}, data["errors"]
        missing = next(e for e in data["errors"] if e.get("code") == "contract_field_missing")
        assert missing.get("field") == "金额" and missing.get("missing_side") == "下游", missing


def test_empty_field_table_or_header_only_is_module_fields_unparsed() -> None:
    cases = [
        "##### 字段表\n| 字段名称 | 业务含义 |\n| --- | --- |\n",
        "##### 字段\n",
    ]
    for body in cases:
        with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
            upstream = compact_module_design(field_body=body)
            result = _contract_project(Path(tmp), upstream, compact_module_design(object_name="履约"))
            data = json_out(result)
            assert result.returncode == 1, (body, data)
            assert "module_fields_unparsed" in {e.get("code") for e in data["errors"]}, data["errors"]


def test_compact_unparsed_warns_and_skips_field_comparison() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        upstream = compact_module_design(field_body="- 订单编号、金额")
        result = _contract_project(Path(tmp), upstream, compact_module_design(object_name="履约"))
        data = json_out(result)
        assert result.returncode == 0, data
        assert "module_fields_unparsed" not in {e.get("code") for e in data["errors"]}, data["errors"]
        assert "contract_field_unverifiable" in {d.get("code") for d in data.get("diagnostics", [])}, data.get("diagnostics")


def test_legacy_state_table_still_compatible() -> None:
    legacy = """# 订单 模块设计

### 页面：订单列表
目的：查看订单
角色：运营人员
进入条件：已登录
数据范围：本组织订单
主要状态：草稿、已归档

#### 区块：订单信息
目的：展示订单

##### 字段表
| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 订单编号 | 订单编号 | 订单服务 | 始终展示 | 只读 | 默认空 | 文本展示 | 无 |

#### 状态机：订单状态
| 状态 | 含义 | 操作人 | 触发动作 | 下一状态 | 限制条件 |
| --- | --- | --- | --- | --- | --- |
| 草稿 | 编制中 | 编制人 | 提交 | 已归档 | 无 |
| 已归档 | 已归档 | — | — | — | 终态 |
"""
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        write_manifest(root, [{"id": "MOD-001", "path": "模块设计/订单/订单.md", "type": "module", "module": "订单", "content": legacy}])
        result = compile_design(root)
        assert result.returncode == 0, result.stdout
        data = json_out(result)
        blocked = {
            "missing_state_object_column", "invalid_lifecycle_type", "invalid_initial_flag",
            "invalid_editable_value", "invalid_state_key", "non_terminal_without_outgoing",
            "missing_transition_role", "state_dup_transition", "reverse_edge_no_forward_path",
        }
        assert not [e for e in data.get("errors", []) if e.get("code") in blocked], data["errors"]
        assert any(d.get("code") == "legacy_state_table" for d in data.get("diagnostics", [])), data.get("diagnostics")
        assert not [d for d in data.get("diagnostics", []) if d.get("code") in blocked], data.get("diagnostics")


def test_legacy_only_project_with_label_keeps_set_matching() -> None:
    legacy = """# 订单 模块设计

### 页面：订单列表
目的：查看订单
角色：运营人员
进入条件：已登录
数据范围：本组织订单
主要状态：草稿、已归档

#### 区块：订单信息
目的：展示订单

##### 字段表
| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 订单编号 | 订单编号 | 订单服务 | 始终展示 | 只读 | 默认空 | 文本展示 | 无 |

#### 状态机：订单状态流转
| 状态 | 含义 | 操作人 | 触发动作 | 下一状态 | 限制条件 |
| --- | --- | --- | --- | --- | --- |
| 草稿 | 编制中 | 编制人 | 提交 | 已归档 | 无 |
| 已归档 | 已归档 | — | — | — | 终态 |
"""
    workflow = """export const workflows = {
  order: {
    label: '订单',
    states: {
      draft: { label: '草稿' },
      archived: { label: '已归档' },
    },
    actions: [
      { key: 'submit', label: '提交', from: ['draft'], next: ['archived'], roles: ['编制人'] },
    ],
  },
};
"""
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        write_prototype(root, workflow, legacy)
        result = run(PROTOTYPE_CHECK, "--project-root", str(root))
        data = json_out(result)
        found = {item["code"] for item in data["classification"]["deterministic_conflicts"]}
        assert result.returncode == 0, f"旧六列只应保留集合匹配: {sorted(found)}\n{result.stdout}"
        assert not found, found


def test_stage_prep_rejects_legacy_8_7() -> None:
    design = module_design()
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        design_dir = root / "output" / "design"
        design_dir.mkdir(parents=True, exist_ok=True)
        (design_dir / "设计地图.md").write_text(design, encoding="utf-8")
        result = run(STAGE_PREP, "--stage", "design", "--project-root", str(root), "--dry-run")
        assert result.returncode != 0, result.stdout
        assert "unsupported_legacy_state_format" in result.stderr, result.stderr

        legacy_design = design.replace(
            """| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 草稿 | draft | 订单 | 单向 | 是 | 编制中 | 可编辑 | 否 |
| 已提交 | submitted | 订单 | 单向 | 否 | 待审核 | 只读 | 否 |
| 已归档 | archived | 订单 | 单向 | 否 | 已归档 | 只读 | 是 |""",
            """| 状态 | 含义 | 操作人 | 触发动作 | 下一状态 | 限制条件 |
| --- | --- | --- | --- | --- | --- |
| 草稿 | 编制中 | 编制人 | 提交 | 已提交 | 无 |
| 已提交 | 待审核 | 负责人 | 审核通过 | 已归档 | 无 |
| 已归档 | 已归档 | — | — | — | 终态 |""",
        ).replace(
            """| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 提交 | 订单 | 「草稿」 | 「已提交」 | 编制人 | 内容非空 | 失败时回到「草稿」 |
| 审核通过 | 订单 | 「已提交」 | 「已归档」 | 负责人 | 锁定最终版本 | 失败时回到「已提交」 |""",
            "",
        )
        (design_dir / "设计地图.md").write_text(legacy_design, encoding="utf-8")
        result = run(STAGE_PREP, "--stage", "design", "--project-root", str(root), "--dry-run")
        assert result.returncode == 0, result.stdout
        assert "unsupported_legacy_state_format" not in result.stderr


def test_prd_consistency_legacy_rejects_8_7() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        write_manifest(root, [{"id": "MOD-001", "path": "模块设计/订单/订单.md", "type": "module", "module": "订单", "content": module_design()}])
        prd_dir = root / "output" / "prd"
        prd_dir.mkdir(parents=True, exist_ok=True)
        (prd_dir / "prd.md").write_text(PRD_BASE + "\n订单状态包括草稿和已归档。\n", encoding="utf-8")
        result = run(PRD_CONSISTENCY, "--project-root", str(root), "--legacy")
        assert result.returncode != 0, result.stdout
        assert "unsupported_legacy_state_format" in result.stdout, result.stdout


def test_old_six_column_and_simple_project_no_new_errors() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-md-") as tmp:
        root = Path(tmp)
        simple = """# 查询模块 模块设计

### 页面：数据查看
目的：只读查询
角色：查阅员
进入条件：已登录
数据范围：个人数据
主要状态：无状态机

#### 区块：数据表
目的：展示数据

##### 字段表
| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 姓名 | 用户姓名 | 系统自带 | 始终展示 | 只读 | 默认空 | 文本展示 | 无 |
"""
        write_manifest(root, [{"id": "MOD-001", "path": "模块设计/查询/查询.md", "type": "module", "module": "查询", "content": simple}])
        result = compile_design(root)
        assert result.returncode == 0, result.stdout


def main() -> int:
    tests = [
        test_inconsistent_object_lifecycle,
        test_invalid_lifecycle_type,
        test_invalid_initial_flag,
        test_invalid_editable_value,
        test_invalid_state_key,
        test_missing_state_object_column,
        test_enum_object_in_transition,
        test_same_state_name_in_other_object_is_not_enum_conflict,
        test_missing_terminal_for_oneway,
        test_terminal_with_outgoing,
        test_non_terminal_without_outgoing,
        test_cycle_without_terminal_is_legal,
        test_multiple_initial_entries_are_legal_and_unreachable_is_reported,
        test_invalid_failure_reference,
        test_missing_transition_role_variants,
        test_state_dup_transition_warning_info_and_no_overlap,
        test_reverse_edge_no_forward_path_and_terminal_skip,
        test_cross_module_warehouse_positive_and_leave_negative,
        test_cross_module_warehouse_negative_and_leave_positive,
        test_state_machine_isolation_across_modules_with_same_object_name,
        test_state_key_mismatch,
        test_action_label_mismatch,
        test_generic_action_label_is_whitelisted,
        test_workflow_object_unmapped,
        test_workflow_object_ambiguous,
        test_style017_alias_hit_and_exclusions,
        test_avoid_alias_conflict,
        test_single_module_glossary_works,
        test_contract_field_missing_and_unknown_module,
        test_compact_parsed_fields_exist_passes,
        test_compact_parsed_downstream_missing_fails,
        test_empty_field_table_or_header_only_is_module_fields_unparsed,
        test_compact_unparsed_warns_and_skips_field_comparison,
        test_single_module_without_contract_passes,
        test_legacy_state_table_still_compatible,
        test_legacy_only_project_with_label_keeps_set_matching,
        test_stage_prep_rejects_legacy_8_7,
        test_prd_consistency_legacy_rejects_8_7,
        test_old_six_column_and_simple_project_no_new_errors,
    ]
    failures = []
    for test in tests:
        try:
            test()
        except Exception as exc:  # noqa: BLE001
            failures.append(f"{test.__name__}: {exc}")
    if failures:
        print(f"建模缺陷注入测试失败：{len(failures)}/{len(tests)}")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print(f"建模缺陷注入测试通过：{len(tests)} 个用例")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
