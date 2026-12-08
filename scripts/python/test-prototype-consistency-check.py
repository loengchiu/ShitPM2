from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / "scripts/python/prototype-consistency-check.py"
INDEX = ROOT / "scripts/python/design-index.py"
PYTHON = sys.executable


DESIGN = """# 测试系统 Design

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

##### 操作：查询
适用角色：运营人员
可用条件：输入条件合法
确认：无需确认
成功结果：刷新订单列表
状态变化：无
失败恢复：保留当前筛选条件并提示
去向：仍停留在订单列表

#### 状态机：订单状态流转
| 状态 | 含义 | 操作人 | 触发动作 | 下一状态 | 限制条件 |
| --- | --- | --- | --- | --- | --- |
| 待处理 | 刚创建 | 运营人员 | 确认处理 | 已完成 | 无 |
| 已完成 | 已结单 | — | — | — | 终态 |
"""

DEFAULT_ROUTES = """import home from './pages/home.js';
import orders from './pages/orders.js';

export const routes = [
  { path: '/home', title: '首页', page: 'home', menu: true, module: null, pinned: true },
  { path: '/orders', title: '订单列表', page: 'orders', menu: true, module: '测试' },
  { path: '*', title: '页面不存在', page: null, menu: false },
];
"""

DEFAULT_WORKFLOW = """// 业务状态机定义
export const workflows = {
  order: {
    states: {
      pending: { label: '待处理', color: 'warning' },
      done: { label: '已完成', color: 'success' },
    },
    actions: [
      {
        key: 'confirm',
        label: '确认处理',
        operation: '确认处理',
        from: ['pending'],
        roles: ['operator'],
        confirm: { title: '确认处理订单？', scope: '状态将流转为已完成' },
      },
    ],
  },
};
export default workflows;
"""


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def run(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [PYTHON, str(script), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def write_fixture(
    root: Path,
    *,
    routes: str | None = None,
    workflow: str | None = DEFAULT_WORKFLOW,
    design_text: str = DESIGN,
) -> None:
    design_dir = root / "output" / "design"
    module_dir = design_dir / "模块设计" / "测试"
    module_dir.mkdir(parents=True, exist_ok=True)
    design_path = module_dir / "测试系统.md"
    design_path.write_text(design_text, encoding="utf-8")
    digest = hashlib.sha256(design_path.read_bytes()).hexdigest()
    manifest = {
        "schema_version": "shitpm-design-set/v1",
        "set_sha256": "",
        "files": [{
            "id": "MOD-001",
            "path": "模块设计/测试/测试系统.md",
            "type": "module",
            "module": "测试",
            "business_chains": [],
            "depends_on": [],
            "sha256": digest,
        }],
        "decisions": [],
    }
    manifest["set_sha256"] = hashlib.sha256(
        ("MOD-001模块设计/测试/测试系统.md" + digest).encode("utf-8")
    ).hexdigest()
    (design_dir / "设计集清单.json").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")

    src = root / "output" / "prototype" / "src"
    src.mkdir(parents=True, exist_ok=True)
    (src / "routes.js").write_text(routes if routes is not None else DEFAULT_ROUTES, encoding="utf-8")
    if workflow is not None:
        (src / "workflow.js").write_text(workflow, encoding="utf-8")
    result = run(INDEX, "compile", "--project-root", str(root))
    check(result.returncode == 0, "fixture Design Index 编译失败: " + result.stdout + result.stderr)


def payload(result: subprocess.CompletedProcess[str]) -> dict:
    check(bool(result.stdout.strip()), result.stdout + result.stderr)
    return json.loads(result.stdout)


def test_valid_routes_and_workflow_pass() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-pcc-") as name:
        root = Path(name)
        write_fixture(root)
        result = run(CHECK, "--project-root", str(root))
        data = payload(result)
        check(result.returncode == 0, result.stdout)
        check(data["ok"] is True, result.stdout)
        check(set(data["classification"]) == {"deterministic_conflicts"}, result.stdout)
        check(data["summary"]["deterministic_conflicts"] == 0, result.stdout)
        check(data["exit_reason"] == "no_static_conflict", result.stdout)
        check("/home" in data["source"]["shell_home_routes"], result.stdout)


def test_unregistered_route_and_missing_title_are_conflicts() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-pcc-") as name:
        root = Path(name)
        write_fixture(
            root,
            routes="""export const routes = [
  { path: '/evil', title: '未授权页面', page: 'evil', module: '测试' },
  { path: '/no-title' },
];
""",
        )
        result = run(CHECK, "--project-root", str(root))
        data = payload(result)
        check(result.returncode == 1, result.stdout)
        check(data["ok"] is False, result.stdout)
        check(data["exit_reason"] == "deterministic_conflict", result.stdout)
        conflicts = data["classification"]["deterministic_conflicts"]
        paths = {item.get("path") for item in conflicts if item.get("code") == "unregistered_route"}
        check(paths == {"/evil", "/no-title"}, str(conflicts))


def test_unknown_workflow_state_and_operation_are_conflicts() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-pcc-") as name:
        root = Path(name)
        write_fixture(root, workflow="""export const workflows = {
  order: {
    states: {
      pending: { label: '待处理', color: 'warning' },
      ghost: { label: '幽灵状态', color: 'error' },
    },
    actions: [
      { key: 'nuke', label: '删库', operation: '删库', from: ['missing_key'] },
    ],
  },
};
""")
        result = run(CHECK, "--project-root", str(root))
        data = payload(result)
        check(result.returncode == 1, result.stdout)
        codes = {item["code"] for item in data["classification"]["deterministic_conflicts"]}
        check(
            codes == {
                "unknown_workflow_state",
                "unknown_workflow_operation",
                "unknown_workflow_transition_state",
            },
            str(data),
        )


def test_workflow_absent_is_allowed_for_simple_prototype() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-pcc-") as name:
        root = Path(name)
        write_fixture(root, workflow=None)
        result = run(CHECK, "--project-root", str(root))
        data = payload(result)
        check(result.returncode == 0, result.stdout)
        check(data["source"]["workflow_present"] is False, result.stdout)
        check(data["summary"]["deterministic_conflicts"] == 0, result.stdout)


def test_compact_routes_parse_cleanly() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-pcc-") as name:
        root = Path(name)
        write_fixture(
            root,
            routes="export const routes=[{path:'/orders',title:'订单列表',page:'orders'},{path:'/evil',title:'未授权页',page:'evil'}];",
        )
        result = run(CHECK, "--project-root", str(root))
        data = payload(result)
        check(result.returncode == 1, result.stdout)
        conflicts = data["classification"]["deterministic_conflicts"]
        check(len(conflicts) == 1 and conflicts[0]["path"] == "/evil", str(conflicts))


def test_demo_fixture_route_is_skipped() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-pcc-") as name:
        root = Path(name)
        write_fixture(
            root,
            routes="""export const routes = [
  { path: '/orders', title: '订单列表', page: 'orders', module: '测试' },
  { path: '/demo-detail', title: '商户详情', page: 'detail-demo', module: 'demo' },
  { path: '*', title: '页面不存在', page: null, menu: false },
];
""",
        )
        demo_dir = root / "output" / "prototype" / "src" / "pages" / "demo"
        demo_dir.mkdir(parents=True, exist_ok=True)
        (demo_dir / "detail-demo.js").write_text("export default null;\n", encoding="utf-8")
        result = run(CHECK, "--project-root", str(root))
        data = payload(result)
        check(result.returncode == 0, result.stdout)
        check("/demo-detail" in data["source"]["fixture_routes"], str(data["source"]))
        check(data["summary"]["deterministic_conflicts"] == 0, str(data))


def test_fatal_inputs_and_malformed_workflow() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-pcc-") as name:
        root = Path(name)
        result = run(CHECK, "--project-root", str(root))
        check(result.returncode == 2, result.stdout + result.stderr)
        check(payload(result)["exit_reason"] == "fatal_input_error", result.stdout)

        write_fixture(root, workflow="export const broken = 123;")
        result = run(CHECK, "--project-root", str(root))
        check(result.returncode == 2, result.stdout + result.stderr)
        check(payload(result)["exit_reason"] == "fatal_input_error", result.stdout)

        result = run(CHECK, "--project-root", str(root), "--module", "测试")
        check(result.returncode == 2, result.stdout + result.stderr)
        check("unrecognized arguments: --module" in result.stderr, result.stderr)


def test_manual_data_page_is_conflict_and_business_anchors_pass() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-pcc-") as name:
        root = Path(name)
        write_fixture(root)
        orders_dir = root / "output" / "prototype" / "src" / "pages"
        orders_dir.mkdir(parents=True, exist_ok=True)
        orders_file = orders_dir / "orders.js"
        orders_file.write_text(
            "export function mount() {\n"
            "  // data-field=\"注释允许\"\n"
            "  const html = `\n"
            "    <section data-mark-scope=\"筛选条件\">\n"
            "      <input data-field=\"订单编号\">\n"
            "      <button data-operation=\"查询\">查询</button>\n"
            "      <span data-state=\"待处理\">待处理</span>\n"
            "      <span data-field=\"${dynamicField}\">动态字段</span>\n"
            "    </section>\n"
            "    <section data-mark-scope=\"订单列表\">\n"
            "      <th data-field=\"订单编号\">订单编号</th>\n"
            "      <td data-field=\"订单编号\">A001</td>\n"
            "      <td data-field=\"订单编号\">A002</td>\n"
            "    </section>\n"
            "  `;\n"
            "}\n",
            encoding="utf-8",
        )
        clean_res = run(CHECK, "--project-root", str(root))
        clean_data = payload(clean_res)
        check(clean_res.returncode == 0, clean_res.stdout)
        check(clean_data["summary"]["deterministic_conflicts"] == 0, clean_res.stdout)

        orders_file.write_text(
            "export function mount() {\n"
            "  const html = `<section data-mark-scope=\"筛选条件\"><input data-page=\"订单列表\"></section>`;\n"
            "}\n",
            encoding="utf-8",
        )
        bad_res = run(CHECK, "--project-root", str(root))
        bad_data = payload(bad_res)
        check(bad_res.returncode == 1, bad_res.stdout)
        conflicts = bad_data["classification"]["deterministic_conflicts"]
        check(
            any(c["code"] == "manual_data_page" and c["line"] == 2 for c in conflicts),
            str(conflicts),
        )


def test_duplicate_scope_anchor_and_ui_anchor_are_conflicts() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-pcc-") as name:
        root = Path(name)
        write_fixture(root)
        pages_dir = root / "output" / "prototype" / "src" / "pages"
        pages_dir.mkdir(parents=True, exist_ok=True)
        (pages_dir / "orders.js").write_text(
            "export function mount() {\n"
            "  const html = `<section data-mark-scope=\"筛选条件\">"
            "<input data-field=\"订单编号\"><button data-field=\"订单编号\">重复</button>"
            "</section>`;\n"
            "}\n",
            encoding="utf-8",
        )
        ui_dir = root / "output" / "prototype" / "src" / "ui"
        ui_dir.mkdir(parents=True, exist_ok=True)
        (ui_dir / "input.js").write_text(
            "export function makeInput(label) {\n"
            "  return `<input data-field=\"${label}\">`;\n"
            "}\n",
            encoding="utf-8",
        )
        result = run(CHECK, "--project-root", str(root))
        data = payload(result)
        check(result.returncode == 1, result.stdout)
        conflicts = data["classification"]["deterministic_conflicts"]
        check(any(item["code"] == "duplicate_anchor_in_scope" for item in conflicts), str(conflicts))
        check(any(item["code"] == "ui_dom_anchor" and item["name"] == "data-field" for item in conflicts), str(conflicts))


def test_legacy_react_project_is_blocked() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-pcc-") as name:
        root = Path(name)
        write_fixture(root)
        routes_path = root / "output" / "prototype" / "src" / "routes.js"
        legacy_routes_path = routes_path.with_suffix(".jsx")
        legacy_routes_path.write_text(routes_path.read_text(encoding="utf-8"), encoding="utf-8")
        routes_path.unlink()
        vendor_dir = root / "output" / "prototype" / "vendor"
        vendor_dir.mkdir(parents=True, exist_ok=True)
        (vendor_dir / "runtime.js").write_text("// legacy runtime\n", encoding="utf-8")
        result = run(CHECK, "--project-root", str(root))
        data = payload(result)
        check(result.returncode == 2, result.stdout + result.stderr)
        check(data["exit_reason"] == "fatal_input_error", result.stdout)
        check("2.1.x" in data["error"], result.stdout)


CURRENT_DESIGN = """# 测试系统 Design

### 页面：订单列表
目的：查看和处理订单
角色：运营人员
进入条件：已登录
数据范围：本人所属组织订单
主要状态：草稿、已提交、已归档

#### 区块：订单信息
目的：展示订单

##### 字段表
| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 订单编号 | 订单编号 | 订单服务 | 始终展示 | 只读 | 默认空 | 文本展示 | 无 |

#### 状态机：订单状态
| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 草稿 | draft | 订单 | 单向 | 是 | 编制中 | 可编辑 | 否 |
| 已提交 | submitted | 订单 | 单向 | 否 | 待审核 | 只读 | 否 |
| 已归档 | archived | 订单 | 单向 | 否 | 已归档 | 只读 | 是 |

| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
| 提交 | 订单 | 「草稿」 | 「已提交」 | 编制人 | 内容非空 | 失败时回到「草稿」 |
| 审核通过 | 订单 | 「已提交」 | 「已归档」 | 负责人 | 锁定最终版本 | 失败时回到「已提交」 |
"""

CURRENT_WORKFLOW = """export const workflows = {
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


def test_current_format_state_and_action_drift_are_conflicts() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-pcc-") as name:
        root = Path(name)
        write_fixture(root, design_text=CURRENT_DESIGN, workflow=CURRENT_WORKFLOW)
        ok = run(CHECK, "--project-root", str(root))
        ok_data = payload(ok)
        check(ok.returncode == 0, ok.stdout)
        check(ok_data["summary"]["deterministic_conflicts"] == 0, ok.stdout)

        (root / "output" / "prototype" / "src" / "workflow.js").write_text(
            CURRENT_WORKFLOW.replace("draft: { label: '草稿' }", "draft_v2: { label: '草稿' }").replace("from: ['draft']", "from: ['draft_v2']"),
            encoding="utf-8",
        )
        drifted = run(CHECK, "--project-root", str(root))
        drifted_data = payload(drifted)
        check(drifted.returncode == 1, drifted.stdout)
        codes = {item["code"] for item in drifted_data["classification"]["deterministic_conflicts"]}
        check("state_key_mismatch" in codes, str(drifted_data))

        (root / "output" / "prototype" / "src" / "workflow.js").write_text(
            CURRENT_WORKFLOW.replace("label: '审核通过'", "label: '审核'"),
            encoding="utf-8",
        )
        near = run(CHECK, "--project-root", str(root))
        near_data = payload(near)
        check(near.returncode == 1, near.stdout)
        codes = {item["code"] for item in near_data["classification"]["deterministic_conflicts"]}
        check("action_label_mismatch" in codes, str(near_data))


def test_current_format_generic_action_label_is_whitelisted() -> None:
    design = CURRENT_DESIGN.replace(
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
    workflow = CURRENT_WORKFLOW.replace("label: '审核通过'", "label: '查询'")
    with tempfile.TemporaryDirectory(prefix="spm-pcc-") as name:
        root = Path(name)
        write_fixture(root, design_text=design, workflow=workflow)
        result = run(CHECK, "--project-root", str(root))
        data = payload(result)
        check(result.returncode == 0, result.stdout)
        check(data["summary"]["deterministic_conflicts"] == 0, result.stdout)


def state_module_design(module_name: str, object_name: str, states_rows: str, transitions_rows: str) -> str:
    return f"""# {module_name} 模块设计

### 页面：{object_name}列表
目的：查看和处理{object_name}
角色：业务人员
进入条件：已登录
数据范围：本组织{object_name}
主要状态：{object_name}状态

#### 区块：{object_name}信息
目的：展示{object_name}

##### 字段表
| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| {object_name}编号 | {object_name}编号 | 业务服务 | 始终展示 | 只读 | 默认空 | 文本展示 | 无 |

#### 状态机：{object_name}状态
| 状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
{states_rows}

| 动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向 |
| --- | --- | --- | --- | --- | --- | --- |
{transitions_rows}
"""


WAREHOUSE_DESIGN = state_module_design(
    "仓储入库",
    "入库单",
    """| 待收货 | pending_receipt | 入库单 | 单向 | 是 | 等待收货 | 可编辑 | 否 |
| 已入库 | received | 入库单 | 单向 | 否 | 已入库 | 只读 | 是 |""",
    """| 确认收货 | 入库单 | 「待收货」 | 「已入库」 | 仓管员 | 记录入库时间 | 失败时回到「待收货」 |""",
)

LEAVE_DESIGN = state_module_design(
    "请假审批",
    "请假单",
    """| 待初审 | pending_first | 请假单 | 单向 | 是 | 待初审 | 可编辑 | 否 |
| 待复审 | pending_second | 请假单 | 单向 | 否 | 待复审 | 只读 | 否 |
| 已通过 | approved | 请假单 | 单向 | 否 | 已通过 | 只读 | 是 |""",
    """| 审批通过 | 请假单 | 「待初审」 | 「待复审」 | 初审主管 | 初审通过 | 失败时回到「待初审」 |
| 审批通过 | 请假单 | 「待复审」 | 「已通过」 | 复审主管 | 复审通过 | 失败时回到「待复审」 |""",
)

TWO_MODULE_ROUTES = """export const routes = [
  { path: '/home', title: '首页', page: 'home', menu: true, module: null, pinned: true },
  { path: '/warehouse', title: '入库单列表', page: 'warehouse', menu: true, module: '仓储入库' },
  { path: '/leave', title: '请假单列表', page: 'leave', menu: true, module: '请假审批' },
  { path: '*', title: '页面不存在', page: null, menu: false },
];
"""


def write_two_module_fixture(root: Path, workflow: str) -> None:
    designs = {
        "仓储入库": ("MOD-001", "模块设计/仓储入库/仓储入库.md", WAREHOUSE_DESIGN),
        "请假审批": ("MOD-002", "模块设计/请假审批/请假审批.md", LEAVE_DESIGN),
    }
    design_dir = root / "output" / "design"
    files = []
    for module_name, (fid, rel, content) in designs.items():
        path = design_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        files.append({
            "id": fid,
            "path": rel,
            "type": "module",
            "module": module_name,
            "business_chains": [],
            "depends_on": [],
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        })
    parts = [item["id"] + item["path"] + item["sha256"] for item in sorted(files, key=lambda item: item["id"])]
    manifest = {
        "schema_version": "shitpm-design-set/v1",
        "set_sha256": hashlib.sha256("".join(parts).encode("utf-8")).hexdigest(),
        "files": files,
        "decisions": [],
    }
    (design_dir / "设计集清单.json").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    src = root / "output" / "prototype" / "src"
    src.mkdir(parents=True, exist_ok=True)
    (src / "routes.js").write_text(TWO_MODULE_ROUTES, encoding="utf-8")
    (src / "workflow.js").write_text(workflow, encoding="utf-8")
    result = run(INDEX, "compile", "--project-root", str(root))
    check(result.returncode == 0, "双模块夹具 Design Index 编译失败: " + result.stdout + result.stderr)


def flow_conflicts(data: dict, flow: str) -> list[dict]:
    return [
        item for item in data["classification"]["deterministic_conflicts"]
        if item.get("code") == "flow_action_invalid" and item.get("flow") == flow
    ]


def test_flow_action_invalid_roles_and_next_variants() -> None:
    invalid_roles = ["__MISSING__", "[]", "['']", "['admin', '']", "'admin'", "rolesList", "{}"]
    for index, roles in enumerate(invalid_roles):
        roles_part = "" if roles == "__MISSING__" else f", roles: {roles}"
        workflow = f"""export const workflows = {{
  order: {{
    label: '订单',
    states: {{
      draft: {{ label: '草稿' }},
      submitted: {{ label: '已提交' }},
      archived: {{ label: '已归档' }},
    }},
    actions: [
      {{ key: 'submit', label: '提交', from: ['draft'], next: ['submitted']{roles_part} }},
    ],
  }},
}};
"""
        with tempfile.TemporaryDirectory(prefix="spm-pcc-") as name:
            root = Path(name)
            write_fixture(root, design_text=CURRENT_DESIGN, workflow=workflow)
            result = run(CHECK, "--project-root", str(root))
            data = payload(result)
            conflicts = flow_conflicts(data, "order")
            check(result.returncode == 1, f"非法 roles 变体 {index} 未退出 1: {result.stdout}")
            check(len(conflicts) == 1, f"非法 roles 变体 {index} 未命中单条 flow_action_invalid: {data}")
            check(any("roles" in reason for reason in conflicts[0]["reasons"]), str(conflicts))

    valid_cases = [
        "{ key: 'submit', label: '提交', from: ['draft'], next: 'submitted', roles: ['编制人'] }",
        "{ key: 'submit', label: '提交', from: ['draft'], next: ['submitted'], roles: ['编制人'] }",
        "{ key: 'submit', label: '提交', from: ['draft'], next: ['', 'submitted'], roles: ['编制人'] }",
        "{ key: 'submit', label: '提交', from: ['draft'] }",
        "{ key: 'submit', label: '提交', from: ['draft'], next: [''] }",
    ]
    for index, action in enumerate(valid_cases):
        workflow = f"""export const workflows = {{
  order: {{
    label: '订单',
    states: {{
      draft: {{ label: '草稿' }},
      submitted: {{ label: '已提交' }},
      archived: {{ label: '已归档' }},
    }},
    actions: [
      {action},
    ],
  }},
}};
"""
        with tempfile.TemporaryDirectory(prefix="spm-pcc-") as name:
            root = Path(name)
            write_fixture(root, design_text=CURRENT_DESIGN, workflow=workflow)
            result = run(CHECK, "--project-root", str(root))
            data = payload(result)
            check(result.returncode == 0, f"合法动作变体 {index} 误报: {result.stdout}")
            check(not flow_conflicts(data, "order"), data["classification"]["deterministic_conflicts"])


def test_flow_action_invalid_duplicate_key_and_label_overlap() -> None:
    workflow = """export const workflows = {
  order: {
    label: '订单',
    states: {
      draft: { label: '草稿' },
      submitted: { label: '已提交' },
      archived: { label: '已归档' },
    },
    actions: [
      { key: 'submit', label: '提交', from: ['draft'], next: ['submitted'], roles: ['编制人'] },
      { key: 'submit', label: '审核通过', from: ['submitted'], next: ['archived'], roles: ['负责人'] },
      { key: 'approve', label: '提交', from: ['draft'], next: ['archived'], roles: ['负责人'] },
      { key: 'approve2', label: '提交', next: ['archived'], roles: ['负责人'] },
    ],
  },
};
"""
    with tempfile.TemporaryDirectory(prefix="spm-pcc-") as name:
        root = Path(name)
        write_fixture(root, design_text=CURRENT_DESIGN, workflow=workflow)
        result = run(CHECK, "--project-root", str(root))
        data = payload(result)
        check(result.returncode == 1, result.stdout)
        conflicts = flow_conflicts(data, "order")
        check(len(conflicts) == 3, f"重复 key、重叠 label 与缺失 from 的同名 label 应各命中一条: {data['classification']['deterministic_conflicts']}")
        reasons = " ".join(reason for item in conflicts for reason in item["reasons"])
        check("key“submit”" in reasons, reasons)
        check("label“提交”" in reasons, reasons)


def test_cross_module_warehouse_and_leave_action_checks() -> None:
    warehouse_ok = "{ key: 'receive', label: '确认收货', from: ['pending_receipt'], next: ['received'], roles: ['仓管员'] }"
    leave_ok = (
        "{ key: 'approve_first', label: '审批通过', from: ['pending_first'], next: ['pending_second'], roles: ['初审主管'] }, "
        "{ key: 'approve_second', label: '审批通过', from: ['pending_second'], next: ['approved'], roles: ['复审主管'] }"
    )
    warehouse_bad = (
        "{ key: 'receive', label: '确认收货', from: ['pending_receipt'], next: ['received'], roles: ['仓管员'] }, "
        "{ key: 'receive', label: '确认收货', from: ['pending_receipt'], next: ['received'], roles: ['仓管员'] }"
    )
    leave_bad = "{ key: 'approve_first', label: '审批通过', from: ['pending_first'], next: ['pending_second'] }"
    common_states = {
        "warehouse": "pending_receipt: { label: '待收货' }, received: { label: '已入库' }",
        "leave": "pending_first: { label: '待初审' }, pending_second: { label: '待复审' }, approved: { label: '已通过' }",
    }

    def workflow(warehouse_actions: str, leave_actions: str) -> str:
        return f"""export const workflows = {{
  warehouse: {{
    label: '入库单',
    module: '仓储入库',
    states: {{ {common_states['warehouse']} }},
    actions: [ {warehouse_actions} ],
  }},
  leave: {{
    label: '请假单',
    module: '请假审批',
    states: {{ {common_states['leave']} }},
    actions: [ {leave_actions} ],
  }},
}};
"""

    cases = [
        ("仓储入库正例_请假审批反例", warehouse_ok, leave_bad, "leave"),
        ("仓储入库反例_请假审批正例", warehouse_bad, leave_ok, "warehouse"),
    ]
    for name, warehouse_actions, leave_actions, expected_flow in cases:
        with tempfile.TemporaryDirectory(prefix="spm-pcc-") as temp_name:
            root = Path(temp_name)
            write_two_module_fixture(root, workflow(warehouse_actions, leave_actions))
            result = run(CHECK, "--project-root", str(root))
            data = payload(result)
            check(result.returncode == 1, f"{name}: {result.stdout}")
            flagged = {
                item.get("flow")
                for item in data["classification"]["deterministic_conflicts"]
                if item.get("code") == "flow_action_invalid"
            }
            check(flagged == {expected_flow}, f"{name}: 只应命中 {expected_flow}，实际 {flagged}: {data}")


def main() -> int:
    tests = [
        test_valid_routes_and_workflow_pass,
        test_unregistered_route_and_missing_title_are_conflicts,
        test_unknown_workflow_state_and_operation_are_conflicts,
        test_workflow_absent_is_allowed_for_simple_prototype,
        test_compact_routes_parse_cleanly,
        test_demo_fixture_route_is_skipped,
        test_fatal_inputs_and_malformed_workflow,
        test_manual_data_page_is_conflict_and_business_anchors_pass,
        test_duplicate_scope_anchor_and_ui_anchor_are_conflicts,
        test_legacy_react_project_is_blocked,
        test_current_format_state_and_action_drift_are_conflicts,
        test_current_format_generic_action_label_is_whitelisted,
        test_flow_action_invalid_roles_and_next_variants,
        test_flow_action_invalid_duplicate_key_and_label_overlap,
        test_cross_module_warehouse_and_leave_action_checks,
    ]
    failures: list[str] = []
    for test in tests:
        try:
            test()
        except Exception as exc:
            failures.append(f"{test.__name__}: {exc}")
    if failures:
        print(f"Prototype 一致性检查回归测试失败：{len(failures)}/{len(tests)}")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print(f"Prototype 一致性检查回归测试通过：{len(tests)} 个用例")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
