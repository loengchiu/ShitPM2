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

DEFAULT_ROUTES = """import { ListOrdered } from 'lucide-react';
import Home from './modules/home/Home.jsx';
import Orders from './modules/orders/Orders.jsx';
import NotFound from './shared/NotFound.jsx';

export const routes = [
  { path: '/', title: '首页', component: Home, menu: true, module: null, pinned: true },
  { path: '/orders', title: '订单列表', component: Orders, menu: true, module: '测试', icon: <ListOrdered /> },
  { path: '*', title: '页面不存在', component: NotFound, menu: false },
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
    (src / "routes.jsx").write_text(routes if routes is not None else DEFAULT_ROUTES, encoding="utf-8")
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
        check("/" in data["source"]["shell_home_routes"], result.stdout)


def test_unregistered_route_and_missing_title_are_conflicts() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-pcc-") as name:
        root = Path(name)
        write_fixture(root, routes="""export const routes = [
  { path: '/evil', title: '未授权页面', component: Evil, module: '测试' },
  { path: '/no-title', element: <Orders /> },
];
""")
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


def test_compact_routes_and_jsx_props_parse_cleanly() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-pcc-") as name:
        root = Path(name)
        write_fixture(
            root,
            routes="export const routes=[{path:'/orders',title:'订单列表',icon:<OrderedListOutlined style={{fontSize:16}} />,component:Orders},{path:'/evil',title:'未授权页',component:Evil}];",
        )
        result = run(CHECK, "--project-root", str(root))
        data = payload(result)
        check(result.returncode == 1, result.stdout)
        conflicts = data["classification"]["deterministic_conflicts"]
        check(len(conflicts) == 1 and conflicts[0]["path"] == "/evil", str(conflicts))


def test_demo_fixture_route_is_skipped() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-pcc-") as name:
        root = Path(name)
        write_fixture(root, routes="""export const routes = [
  { path: '/orders', title: '订单列表', component: Orders, module: '测试' },
  { path: '/demo-detail', title: '商户详情', component: DetailDemo, module: 'demo' },
  { path: '*', title: '页面不存在', component: NotFound, menu: false },
];
""")
        demo_dir = root / "output" / "prototype" / "src" / "modules" / "demo"
        demo_dir.mkdir(parents=True, exist_ok=True)
        (demo_dir / "DetailDemo.jsx").write_text("export default function DetailDemo() { return null; }\n", encoding="utf-8")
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


def test_manual_dom_anchor_is_conflict_and_allowed_attrs_pass() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-pcc-") as name:
        root = Path(name)
        write_fixture(root)
        orders_dir = root / "output" / "prototype" / "src" / "modules" / "orders"
        orders_dir.mkdir(parents=True, exist_ok=True)
        orders_file = orders_dir / "Orders.jsx"
        orders_file.write_text(
            "export default function Orders() {\n"
            "  // data-field=\"注释允许\"\n"
            "  const hint = 'string data-operation=\"x\"';\n"
            "  return <div data-ignore-anchor=\"true\" data-document=\"doc-1\">{hint}</div>;\n"
            "}\n",
            encoding="utf-8",
        )
        clean_res = run(CHECK, "--project-root", str(root))
        clean_data = payload(clean_res)
        check(clean_res.returncode == 0, clean_res.stdout)
        check(clean_data["summary"]["deterministic_conflicts"] == 0, clean_res.stdout)

        orders_file.write_text(
            "export default function Orders() {\n"
            "  return <div data-field=\"订单编号\">123</div>;\n"
            "}\n",
            encoding="utf-8",
        )
        bad_res = run(CHECK, "--project-root", str(root))
        bad_data = payload(bad_res)
        check(bad_res.returncode == 1, bad_res.stdout)
        conflicts = bad_data["classification"]["deterministic_conflicts"]
        check(
            any(c["code"] == "manual_dom_anchor" and c["name"] == "data-field" and c["line"] == 2 for c in conflicts),
            str(conflicts),
        )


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
      { key: 'submit', label: '提交', from: ['draft'], next: ['submitted'] },
      { key: 'approve', label: '审核通过', from: ['submitted'], next: ['archived'] },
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


def main() -> int:
    tests = [
        test_valid_routes_and_workflow_pass,
        test_unregistered_route_and_missing_title_are_conflicts,
        test_unknown_workflow_state_and_operation_are_conflicts,
        test_workflow_absent_is_allowed_for_simple_prototype,
        test_compact_routes_and_jsx_props_parse_cleanly,
        test_demo_fixture_route_is_skipped,
        test_fatal_inputs_and_malformed_workflow,
        test_manual_dom_anchor_is_conflict_and_allowed_attrs_pass,
        test_current_format_state_and_action_drift_are_conflicts,
        test_current_format_generic_action_label_is_whitelisted,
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
