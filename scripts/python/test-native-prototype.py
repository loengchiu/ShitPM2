#!/usr/bin/env python3
"""原生三场景原型确定性测试。

全部夹具在临时目录内基于 `templates/prototype/` 与
`templates/prototype-addons/charts/` 动态构建，不依赖任何预先存在的
`D:/work/tmp/` 夹具目录。
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parents[2]
PYTHON = sys.executable
NODE = "node"
TEMPLATE = ROOT / "templates" / "prototype"
CHARTS = ROOT / "templates" / "prototype-addons" / "charts"
CONSISTENCY = ROOT / "scripts" / "python" / "prototype-consistency-check.py"
MARK_NOTES = ROOT / "scripts" / "python" / "prototype-mark-notes.py"
INSPECT = ROOT / "scripts" / "prototype-inspect.mjs"


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def run(command: list[str], *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command + list(args),
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def payload(result: subprocess.CompletedProcess[str]) -> dict:
    check(bool(result.stdout.strip()), result.stdout + result.stderr)
    return json.loads(result.stdout)


def field_table(rows: Iterable[tuple[str, str]]) -> str:
    lines = [
        "##### 字段表",
        "| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for name, meaning in rows:
        lines.append(
            f"| {name} | {meaning} | 订单 | 始终 | 可输入 | 默认空 | 文本输入 | 无 |"
        )
    return "\n".join(lines)


def operation_table(rows: Iterable[str]) -> str:
    lines = [
        "##### 操作表",
        "| 操作 | 适用角色 | 入口/触发方式 | 输入（字段级） | 展示与可用条件 | 是否二次确认 | 成功结果 | 数据与状态变化 | 失败与恢复 | 后续去向 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for name in rows:
        lines.append(
            f"| {name} | 管理员、普通操作员 | 页面按钮 | 无 | 已登录 | 否 | 刷新当前页 | 无 | 提示失败原因 | 当前页 |"
        )
    return "\n".join(lines)


def design_text() -> str:
    parts = [
        "# 原生原型测试 Design",
        "",
        "### 页面：订单审核工作台",
        "目的：查看订单并完成审核。",
        "角色：管理员、普通操作员",
        "进入条件：从导航进入。",
        "数据范围：全部订单。",
        "主要状态：待审核、已通过。",
        "",
        "#### 区块：筛选条件",
        "目的：按条件筛选订单。",
        "",
        field_table([("订单编号", "订单唯一编号"), ("客户名称", "下单客户名称"), ("订单状态", "当前订单状态")]),
        "",
        operation_table(["查询"]),
        "",
        "#### 区块：订单列表",
        "目的：展示订单。",
        "",
        field_table([("订单编号", "订单唯一编号"), ("客户名称", "下单客户名称"), ("订单状态", "当前订单状态")]),
        "",
        operation_table(["查看详情"]),
        "",
        "#### 区块：审核操作",
        "目的：执行审核。",
        "",
        operation_table(["审核通过"]),
        "",
        "### 页面：经营分析报表",
        "目的：查看经营指标。",
        "角色：管理员、普通操作员",
        "进入条件：从导航进入。",
        "数据范围：全部服务区。",
        "主要状态：运行中。",
        "",
        "#### 区块：经营分析报表",
        "目的：展示经营指标。",
        "",
        field_table([("统计周期", "统计时间范围"), ("营业收入", "营业收入金额"), ("完成率", "目标完成比例")]),
        "",
        operation_table(["查询分析"]),
        "",
        "### 页面：运营指挥驾驶舱",
        "目的：查看运行态势。",
        "角色：管理员、普通操作员",
        "进入条件：从导航进入。",
        "数据范围：全部服务区。",
        "主要状态：运行中。",
        "",
        "#### 区块：运营指挥驾驶舱",
        "目的：展示态势指标。",
        "",
        field_table([("在线服务区", "在线服务区数量"), ("今日订单量", "今日订单数量"), ("平均响应时长", "平均响应时长")]),
        "",
        operation_table(["返回后台"]),
        "",
    ]
    return "\n".join(parts)


def write_design(root: Path) -> None:
    design_dir = root / "output" / "design"
    module_dir = design_dir / "模块设计" / "工作台"
    module_dir.mkdir(parents=True, exist_ok=True)
    design_path = module_dir / "工作台.md"
    design_path.write_text(design_text(), encoding="utf-8")
    digest = hashlib.sha256(design_path.read_bytes()).hexdigest()
    manifest = {
        "schema_version": "shitpm-design-set/v1",
        "set_sha256": "",
        "files": [{
            "id": "MOD-001",
            "path": "模块设计/工作台/工作台.md",
            "type": "module",
            "module": "工作台",
            "business_chains": [],
            "depends_on": [],
            "sha256": digest,
        }],
        "decisions": [],
    }
    manifest["set_sha256"] = hashlib.sha256(
        ("MOD-001模块设计/工作台/工作台.md" + digest).encode("utf-8")
    ).hexdigest()
    (design_dir / "设计集清单.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    result = run([PYTHON, str(ROOT / "scripts/python/design-index.py"), "compile", "--project-root", str(root)])
    check(result.returncode == 0, result.stdout + result.stderr)


def write_page(path: Path, body: str, script: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "export function mount(root) {\n"
        f"  root.innerHTML = `{body}`;\n"
        f"{script}\n"
        "}\n\n"
        "export default { mount };\n",
        encoding="utf-8",
    )


def write_routes(root: Path) -> None:
    prototype = root / "output" / "prototype"
    (prototype / "src" / "routes.js").write_text(
        """import orders from "./pages/orders.js";
import bi from "./pages/bi.js";
import cockpit from "./pages/cockpit.js";

export const pages = { orders, bi, cockpit };

export const routes = [
  {
    path: "/home",
    title: "订单审核工作台",
    page: "orders",
    menu: true,
    module: "订单管理",
    parent: null,
    roles: null,
    pinned: true,
    mode: "operate",
    shell: "sidebar"
  },
  {
    path: "/bi",
    title: "经营分析报表",
    page: "bi",
    menu: true,
    module: "经营分析",
    parent: null,
    roles: null,
    pinned: false,
    mode: "bi",
    shell: "topbar"
  },
  {
    path: "/cockpit",
    title: "运营指挥驾驶舱",
    page: "cockpit",
    menu: true,
    module: "运营指挥",
    parent: null,
    roles: null,
    pinned: false,
    mode: "cockpit",
    shell: "cockpit"
  },
  {
    path: "*",
    title: "页面不存在",
    page: null,
    menu: false,
    module: null,
    parent: null,
    roles: null,
    pinned: false,
    mode: "operate",
    shell: null
  }
];

export function findRoute(path) {
  return routes.find((route) => route.path === path) || routes.find((route) => route.path === "*");
}

export function findHomeRoute(role) {
  const isVisible = (route) =>
    route.menu &&
    route.path !== "*" &&
    (!route.roles || !role || route.roles.includes(role.key));
  return routes.find((route) => route.pinned && isVisible(route)) ||
    routes.find(isVisible) ||
    null;
}

export default routes;
""",
        encoding="utf-8",
    )
    (prototype / "src" / "workflow.js").write_text(
        "export const workflows = {};\nexport default workflows;\n", encoding="utf-8"
    )


def write_pages(root: Path) -> None:
    pages = root / "output" / "prototype" / "src" / "pages"
    write_page(
        pages / "orders.js",
        """
<section class="section" data-mark-scope="筛选条件" style="margin-bottom:var(--space-4)">
  <div class="section-head"><div class="section-title">筛选条件</div></div>
  <div class="filter-bar">
    <label class="field"><span>订单编号</span><input class="input" data-field="订单编号" value="A001"></label>
    <label class="field"><span>客户名称</span><input class="input" data-field="客户名称" value="广西交投"></label>
    <label class="field"><span>订单状态</span><select class="select" data-field="订单状态"><option>待审核</option></select></label>
    <button type="button" class="btn" data-operation="查询">查询</button>
  </div>
</section>
<section class="section" data-mark-scope="订单列表" style="margin-bottom:var(--space-4)">
  <div class="section-head"><div class="section-title">订单列表</div></div>
  <div data-table-scroll>
    <table class="data-table">
      <thead><tr><th>订单编号</th><th>客户名称</th><th>订单状态</th></tr></thead>
      <tbody><tr><td data-field="订单编号">A001</td><td data-field="客户名称">广西交投</td><td data-field="订单状态">待审核</td></tr></tbody>
    </table>
  </div>
  <div data-row-actions><button type="button" class="btn" data-operation="查看详情">查看详情</button></div>
</section>
<section class="section" data-mark-scope="审核操作">
  <button type="button" class="btn" data-operation="审核通过">审核通过</button>
</section>
<dialog class="dialog" role="dialog">
  <div data-dialog-title>订单详情</div>
  <div data-dialog-body><p>订单编号 A001，当前状态待审核。</p></div>
  <button type="button" class="btn" data-dialog-close data-ignore-anchor="true">关闭</button>
  <div data-dialog-footer>
    <button type="button" class="btn" data-ignore-anchor="true">取消</button>
    <button type="button" class="btn" data-tone="primary" data-ignore-anchor="true">确定</button>
  </div>
</dialog>
""",
        """  const dialog = root.querySelector("dialog");
  const trigger = root.querySelector('[data-operation="查看详情"]');
  if (dialog && trigger) trigger.addEventListener("click", () => dialog.showModal());""",
    )
    write_page(
        pages / "bi.js",
        """
<div class="page-head"><div class="page-title" data-page-title>经营分析报表</div></div>
<section class="section" data-mark-scope="经营分析报表">
  <div class="filter-bar">
    <label class="field"><span>统计周期</span><select class="select" data-field="统计周期"><option>本月</option></select></label>
    <label class="field"><span>营业收入</span><input class="input" data-field="营业收入" value="120"></label>
    <label class="field"><span>完成率</span><input class="input" data-field="完成率" value="86%"></label>
    <button type="button" class="btn" data-operation="查询分析">查询分析</button>
  </div>
  <div class="kpi-grid">
    <div class="kpi"><div class="kpi-label">营业收入</div><div class="kpi-value">120 万</div></div>
    <div class="kpi"><div class="kpi-label">完成率</div><div class="kpi-value">86%</div></div>
    <div class="kpi"><div class="kpi-label">同比</div><div class="kpi-value">12%</div></div>
  </div>
</section>
""",
    )
    write_page(
        pages / "cockpit.js",
        """
<div class="page-head"><div class="page-title" data-page-title>运营指挥驾驶舱</div></div>
<section class="section" data-mark-scope="运营指挥驾驶舱">
  <div class="kpi-grid">
    <div class="kpi"><div class="kpi-label">在线服务区</div><div class="kpi-value" data-field="在线服务区">12</div></div>
    <div class="kpi"><div class="kpi-label">今日订单量</div><div class="kpi-value" data-field="今日订单量">3,860</div></div>
    <div class="kpi"><div class="kpi-label">平均响应时长</div><div class="kpi-value" data-field="平均响应时长">1.8 分钟</div></div>
  </div>
  <button type="button" class="btn" data-operation="返回后台">返回后台</button>
</section>
""",
    )


def prepare_project(root: Path, *, charts: bool = False) -> Path:
    prototype = root / "output" / "prototype"
    if prototype.exists():
        shutil.rmtree(prototype)
    shutil.copytree(TEMPLATE, prototype)
    if charts:
        assets = prototype / "assets"
        assets.mkdir(parents=True, exist_ok=True)
        shutil.copy2(CHARTS / "echarts.min.js", assets / "echarts.min.js")
    write_routes(root)
    write_pages(root)
    write_design(root)
    return prototype


def use_single_role(root: Path) -> None:
    prototype = root / "output" / "prototype"
    config = prototype / "src" / "project.config.js"
    config.write_text(
        re.sub(
            r"roles:\s*\[[\s\S]*?\]",
            'roles: [{ key: "admin", name: "管理员" }]',
            config.read_text(encoding="utf-8"),
            count=1,
        ),
        encoding="utf-8",
    )
    role = prototype / "src" / "role.js"
    role.write_text(
        re.sub(
            r"export const DEFAULT_ROLES = \[[\s\S]*?\];",
            'export const DEFAULT_ROLES = [{ key: "admin", name: "管理员" }];',
            role.read_text(encoding="utf-8"),
            count=1,
        ),
        encoding="utf-8",
    )


def inspect_project(root: Path) -> subprocess.CompletedProcess[str]:
    return run(
        [NODE, str(INSPECT), "--project-root", str(root), "--out-dir", str(root / "inspect"), "--screenshots", "none"]
    )


def write_layout(root: Path, body: str, script: str = "") -> None:
    write_page(root / "output" / "prototype" / "src" / "pages" / "orders.js", body, script)


def test_three_scenario_fixture() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-native-three-") as name:
        root = Path(name)
        prepare_project(root, charts=True)

        consistency = run([PYTHON, str(CONSISTENCY), "--project-root", str(root)])
        check(consistency.returncode == 0, consistency.stdout + consistency.stderr)
        check(payload(consistency)["summary"]["deterministic_conflicts"] == 0, consistency.stdout)

        notes = run([PYTHON, str(MARK_NOTES), str(root), "--write"])
        check(notes.returncode == 0, notes.stdout + notes.stderr)
        notes_path = root / "output" / "prototype" / "mark" / "notes.md"
        todo_path = root / "output" / "prototype" / "notes.todo.md"
        check(notes_path.is_file() and notes_path.stat().st_size > 0, "notes.md 未生成")
        check(not todo_path.exists(), "正常三场景夹具不应产生 notes.todo.md")

        inspect = inspect_project(root)
        check(inspect.returncode == 0, inspect.stdout + inspect.stderr)
        check("SyntaxError" not in inspect.stdout, inspect.stdout)
        source = INSPECT.read_text(encoding="utf-8")
        for function_name in ("async function auditCurrentPage", "async function auditOpenModal"):
            segment = source.split(function_name, 1)[1].split("\nasync function ", 1)[0]
            check(":visible" not in segment, f"{function_name} 中残留 :visible 选择器")
        data = payload(inspect)
        check(data["summary"]["issues_count"] == 0, json.dumps(data["issues"], ensure_ascii=False))
        check(data["summary"]["console_errors"] == 0, json.dumps(data["issues"], ensure_ascii=False))
        check(len(data["routes"]) == 3, json.dumps(data["routes"], ensure_ascii=False))
        for route in data["routes"]:
            check(route["visual"]["page_mode"] in {"operate", "bi", "cockpit"}, str(route["visual"]))


def test_static_conflicts() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-native-static-") as name:
        root = Path(name)
        prototype = prepare_project(root)
        orders = prototype / "src" / "pages" / "orders.js"
        routes = prototype / "src" / "routes.js"
        workflow = prototype / "src" / "workflow.js"
        default_routes = routes.read_text(encoding="utf-8")
        default_page = orders.read_text(encoding="utf-8")

        write_page(
            orders,
            '<section data-mark-scope="筛选条件"><input data-field="订单编号"><button type="button" data-field="订单编号" data-operation="查询">查询</button></section>',
        )
        duplicate = run([PYTHON, str(CONSISTENCY), "--project-root", str(root)])
        codes = {item["code"] for item in payload(duplicate)["classification"]["deterministic_conflicts"]}
        check("duplicate_anchor_in_scope" in codes, duplicate.stdout)

        write_page(orders, '<div data-page="手写页"></div>')
        manual = run([PYTHON, str(CONSISTENCY), "--project-root", str(root)])
        codes = {item["code"] for item in payload(manual)["classification"]["deterministic_conflicts"]}
        check("manual_data_page" in codes, manual.stdout)

        write_page(orders, '<section data-mark-scope="筛选条件"></section>')
        missing = run([PYTHON, str(CONSISTENCY), "--project-root", str(root)])
        codes = {item["code"] for item in payload(missing)["classification"]["deterministic_conflicts"]}
        check("missing_page_anchor" in codes, missing.stdout)

        ui = prototype / "src" / "ui" / "bad.js"
        ui.write_text('export function make() { return `<input data-field="业务字段">`; }\n', encoding="utf-8")
        ui_result = run([PYTHON, str(CONSISTENCY), "--project-root", str(root)])
        codes = {item["code"] for item in payload(ui_result)["classification"]["deterministic_conflicts"]}
        check("ui_dom_anchor" in codes, ui_result.stdout)
        ui.unlink()

        routes.write_text(
            default_routes.replace('title: "订单审核工作台"', 'title: "幽灵页面"').replace('page: "orders"', 'page: "ghost"', 1),
            encoding="utf-8",
        )
        ghost = run([PYTHON, str(CONSISTENCY), "--project-root", str(root)])
        codes = {item["code"] for item in payload(ghost)["classification"]["deterministic_conflicts"]}
        check("unregistered_route" in codes, ghost.stdout)
        routes.write_text(default_routes, encoding="utf-8")

        workflow.write_text(
            "export const workflows = { order: { label: '订单', states: { ghost: { label: '幽灵状态' } }, "
            "actions: [{ key: 'ghost', label: '幽灵操作', operation: '幽灵操作', from: ['missing_key'] }] } };\n",
            encoding="utf-8",
        )
        drifted = run([PYTHON, str(CONSISTENCY), "--project-root", str(root)])
        codes = {item["code"] for item in payload(drifted)["classification"]["deterministic_conflicts"]}
        check("unknown_workflow_state" in codes, drifted.stdout)
        check("unknown_workflow_operation" in codes, drifted.stdout)
        check("unknown_workflow_transition_state" in codes, drifted.stdout)
        workflow.write_text("export const workflows = {};\nexport default workflows;\n", encoding="utf-8")

        legacy_routes = prototype / "src" / "routes.jsx"
        legacy_routes.write_text("export const routes = [];\n", encoding="utf-8")
        vendor = prototype / "vendor"
        vendor.mkdir()
        (vendor / "runtime.js").write_text("// legacy\n", encoding="utf-8")
        legacy = run([PYTHON, str(CONSISTENCY), "--project-root", str(root)])
        check(legacy.returncode == 2, legacy.stdout)
        check("2.1.x" in payload(legacy)["error"], legacy.stdout)
        legacy_routes.unlink()
        shutil.rmtree(vendor)

        write_page(
            orders,
            '<section data-mark-scope="筛选条件"><input data-field="订单编号"><button type="button" data-operation="查询">查询</button></section>'
            '<section data-mark-scope="订单列表"><input data-field="订单编号"></section>',
        )
        cross = run([PYTHON, str(CONSISTENCY), "--project-root", str(root)])
        check(cross.returncode == 0, cross.stdout)
        check(payload(cross)["summary"]["deterministic_conflicts"] == 0, cross.stdout)

        orders.write_text(default_page, encoding="utf-8")
        check(run([PYTHON, str(CONSISTENCY), "--project-root", str(root)]).returncode == 0, "恢复默认页面后应通过")


def test_layout_and_visual_conflicts() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-native-layout-") as name:
        root = Path(name)
        prepare_project(root)
        use_single_role(root)

        write_layout(
            root,
            '<section style="height:100px"></section><section style="height:100px;margin-top:48px"></section>'
            '<div style="display:grid;grid-template-columns:minmax(0,2fr) minmax(0,1fr);gap:24px;margin-top:24px">'
            '<section style="height:100px"></section><section style="height:100px"></section></div>'
            '<div data-overlay style="position:absolute;top:16px;right:16px;height:20px;width:120px"></div>',
        )
        legal = inspect_project(root)
        data = payload(legal)
        check(legal.returncode == 0, json.dumps(data["issues"], ensure_ascii=False))
        check(
            not [item for item in data["issues"] if item["kind"] == "abnormal_block_gap"],
            json.dumps(data["issues"], ensure_ascii=False),
        )

        write_layout(root, '<section style="height:100px"></section><section style="height:100px;margin-top:52px"></section>')
        off_grid = inspect_project(root)
        data = payload(off_grid)
        check(off_grid.returncode == 0, json.dumps(data["issues"], ensure_ascii=False))
        check(
            not [item for item in data["issues"] if item["kind"] == "abnormal_block_gap"],
            json.dumps(data["issues"], ensure_ascii=False),
        )
        visual = data["routes"][0]["visual"]
        check(visual["block_gap"]["group_external"] == 52, json.dumps(visual, ensure_ascii=False))
        check(visual["block_gap"]["off_grid"] == [52], json.dumps(visual, ensure_ascii=False))

        write_layout(root, '<section style="height:100px"></section><section style="height:100px;margin-top:65px"></section>')
        too_wide = inspect_project(root)
        data = payload(too_wide)
        check(too_wide.returncode == 1, too_wide.stdout)
        check(
            len([item for item in data["issues"] if item["kind"] == "abnormal_block_gap"]) == 1,
            json.dumps(data["issues"], ensure_ascii=False),
        )

        write_layout(root, '<div style="width:1600px;height:20px"></div>')
        overflow = inspect_project(root)
        data = payload(overflow)
        check(overflow.returncode == 1, overflow.stdout)
        check(
            any(item["kind"] == "devcheck" and "横向" in item["detail"] for item in data["issues"]),
            json.dumps(data["issues"], ensure_ascii=False),
        )

        write_layout(
            root,
            '<section style="height:100px"></section><div data-page-footer style="height:20px;margin-top:-10px"></div>',
        )
        footer = inspect_project(root)
        data = payload(footer)
        check(footer.returncode == 1, footer.stdout)
        check(
            len([item for item in data["issues"] if item["kind"] == "footer_overlap"]) == 1,
            json.dumps(data["issues"], ensure_ascii=False),
        )

        write_layout(
            root,
            '<div data-action-bar style="display:flex;flex-direction:column;width:120px">'
            '<button type="button" class="btn" data-operation="操作一">操作一</button>'
            '<button type="button" class="btn" data-operation="操作二">操作二</button></div>',
        )
        action_bar = inspect_project(root)
        data = payload(action_bar)
        check(action_bar.returncode == 1, action_bar.stdout)
        check(
            len([item for item in data["issues"] if item["kind"] == "action_bar_misaligned"]) == 1,
            json.dumps(data["issues"], ensure_ascii=False),
        )

        write_layout(
            root,
            '<button type="button" class="btn" data-operation="查看详情">查看详情</button>'
            '<dialog class="dialog" role="dialog"><div data-dialog-title>详情</div>'
            '<div data-dialog-body><div style="width:900px;height:20px"></div></div>'
            '<button type="button" class="btn" data-dialog-close data-ignore-anchor="true">关闭</button>'
            '<div data-dialog-footer><button type="button" class="btn" data-ignore-anchor="true">取消</button>'
            '<button type="button" class="btn" data-ignore-anchor="true">确定</button></div></dialog>',
            """  const dialog = root.querySelector("dialog");
  const trigger = root.querySelector('[data-operation="查看详情"]');
  if (dialog && trigger) trigger.addEventListener("click", () => dialog.showModal());""",
        )
        modal = inspect_project(root)
        data = payload(modal)
        check(modal.returncode == 1, modal.stdout)
        check(
            len([item for item in data["issues"] if item["kind"] == "modal_horizontal_overflow"]) == 1,
            json.dumps(data["issues"], ensure_ascii=False),
        )

        prepare_project(root)
        normal = inspect_project(root)
        data = payload(normal)
        check(normal.returncode == 0, normal.stdout)
        visual = data["routes"][0]["visual"]
        for key in (
            "page_mode",
            "font_size_ratio",
            "font_weight_count",
            "block_gap",
            "bordered_area_ratio",
            "background_brightness_delta",
        ):
            check(key in visual, f"visual 缺少 {key}: {json.dumps(visual, ensure_ascii=False)}")
        check(
            isinstance(visual["background_brightness_delta"], (int, float)),
            json.dumps(visual, ensure_ascii=False),
        )


def test_role_switch_missing() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-native-role-") as name:
        root = Path(name)
        prototype = prepare_project(root)
        shell = prototype / "src" / "shell.js"
        shell.write_text(
            shell.read_text(encoding="utf-8").replace("data-role-switch", "data-role-switch-removed"),
            encoding="utf-8",
        )
        result = inspect_project(root)
        data = payload(result)
        check(result.returncode == 1, result.stdout)
        check(
            any(item["kind"] == "role_switch_missing" for item in data["issues"])
            or any("data-role-switch" in item["detail"] for item in data["issues"]),
            json.dumps(data["issues"], ensure_ascii=False),
        )


def test_devcheck_positive_injection() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-native-devcheck-") as name:
        root = Path(name)
        prepare_project(root)
        use_single_role(root)
        write_layout(
            root,
            '<section data-mark-scope="自检区域">'
            '<button type="button" class="btn" data-tone="primary" data-operation="主操作一">主操作一</button>'
            '<button type="button" class="btn" data-tone="primary" data-operation="主操作二">主操作二</button>'
            '<input class="input">'
            '<dl><dd data-field="空值字段" style="height:20px"></dd></dl>'
            '<div data-action-bar>研发解释文字（调用接口）</div>'
            "</section>",
        )
        result = inspect_project(root)
        data = payload(result)
        check(result.returncode == 1, result.stdout)
        devchecks = [item for item in data["issues"] if item["kind"] == "devcheck"]
        check(len(devchecks) == 4, json.dumps(devchecks, ensure_ascii=False))
        text = "\n".join(item["detail"] for item in devchecks)
        check("有 2 个主按钮" in text, text)
        check("1 个表单控件缺少 data-field" in text, text)
        check("1 个字段为空字符串" in text, text)
        check("1 个操作区出现研发解释文字" in text, text)


def write_tabs_helper(root: Path) -> Path:
    helper = root / "tabs-check.mjs"
    helper.write_text(
        r"""import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const prototypeDir = process.argv[2];
const mime = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.md': 'text/markdown; charset=utf-8',
};

const server = http.createServer((req, res) => {
  const raw = (req.url || '/').split('?')[0];
  const target = path.resolve(prototypeDir, '.' + (raw === '/' ? '/index.html' : raw));
  if (!target.startsWith(path.resolve(prototypeDir) + path.sep)) {
    res.writeHead(403);
    res.end('Forbidden');
    return;
  }
  fs.stat(target, (error, stat) => {
    if (error || !stat.isFile()) {
      res.writeHead(404);
      res.end('Not Found');
      return;
    }
    res.writeHead(200, {
      'Content-Type': mime[path.extname(target).toLowerCase()] || 'application/octet-stream',
      'Cache-Control': 'no-store',
    });
    fs.createReadStream(target).pipe(res);
  });
});

async function loadPlaywright() {
  const candidates = [];
  if (process.env.PLAYWRIGHT_PATH) candidates.push(process.env.PLAYWRIGHT_PATH);
  if (process.env.APPDATA) {
    candidates.push(path.join(process.env.APPDATA, 'npm', 'node_modules', 'playwright', 'index.mjs'));
  }
  for (const candidate of candidates) {
    if (candidate && fs.existsSync(candidate)) {
      return import(pathToFileURL(candidate).href);
    }
  }
  throw new Error('未找到 playwright');
}

await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
const port = server.address().port;
const playwright = await loadPlaywright();
const browser = await playwright.chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
const readState = () => page.evaluate(() => window.__PROTO_APP__.getState());
const waitActive = (target) =>
  page.waitForFunction((expected) => window.__PROTO_APP__.getState().activeKey === expected, target, { timeout: 5000 });
try {
  await page.goto(`http://127.0.0.1:${port}/`, { waitUntil: 'load' });
  await page.waitForFunction(() => Boolean(document.querySelector('#app [data-page]')));
  const initial = await readState();
  for (let index = 1; index <= 8; index += 1) {
    await page.evaluate(async (target) => {
      await window.__PROTO_APP__.navigate(target);
    }, `/tab-${index}`);
    await waitActive(`/tab-${index}`);
    await page.waitForTimeout(80);
  }
  const after = await readState();
  const stored = await page.evaluate(() =>
    JSON.parse(window.sessionStorage.getItem('prototype-workspace-tabs') || '[]')
  );
  await page.reload({ waitUntil: 'load' });
  await page.waitForFunction(() => Boolean(document.querySelector('#app [data-page]')));
  await page.waitForTimeout(120);
  const restored = await readState();
  console.log(JSON.stringify({ initial, after, stored, restored }));
} finally {
  await browser.close();
  await new Promise((resolve) => server.close(resolve));
}
""",
        encoding="utf-8",
    )
    return helper


def write_mark_click_helper(root: Path) -> Path:
    helper = root / "mark-click-check.mjs"
    helper.write_text(
        r"""import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const prototypeDir = process.argv[2];
const mime = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.md': 'text/markdown; charset=utf-8',
};

const server = http.createServer((req, res) => {
  const raw = (req.url || '/').split('?')[0];
  const target = path.resolve(prototypeDir, '.' + (raw === '/' ? '/index.html' : raw));
  if (!target.startsWith(path.resolve(prototypeDir) + path.sep)) {
    res.writeHead(403);
    res.end('Forbidden');
    return;
  }
  fs.stat(target, (error, stat) => {
    if (error || !stat.isFile()) {
      res.writeHead(404);
      res.end('Not Found');
      return;
    }
    res.writeHead(200, {
      'Content-Type': mime[path.extname(target).toLowerCase()] || 'application/octet-stream',
      'Cache-Control': 'no-store',
    });
    fs.createReadStream(target).pipe(res);
  });
});

async function loadPlaywright() {
  const candidates = [];
  if (process.env.PLAYWRIGHT_PATH) candidates.push(process.env.PLAYWRIGHT_PATH);
  if (process.env.APPDATA) {
    candidates.push(path.join(process.env.APPDATA, 'npm', 'node_modules', 'playwright', 'index.mjs'));
  }
  for (const candidate of candidates) {
    if (candidate && fs.existsSync(candidate)) {
      return import(pathToFileURL(candidate).href);
    }
  }
  throw new Error('未找到 playwright');
}

await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
const port = server.address().port;
const playwright = await loadPlaywright();
const browser = await playwright.chromium.launch({ headless: true });
const checks = [];
const pageErrors = [];

function check(name, ok, detail) {
  checks.push({ name, ok: Boolean(ok), detail: detail === undefined ? '' : String(detail) });
}

async function openOrders() {
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  page.setDefaultTimeout(8000);
  page.on('pageerror', (error) => pageErrors.push(String(error)));
  await page.goto(`http://127.0.0.1:${port}/index.html#/home`, { waitUntil: 'load' });
  await page.waitForFunction(() => Boolean(document.querySelector('[data-page="订单审核工作台"]')));
  await page.waitForFunction(() => document.querySelectorAll('.pm-badge').length > 0, null, { timeout: 8000 });
  await page.waitForTimeout(300);
  return page;
}

try {
  {
    const page = await openOrders();
    const initial = await page.locator('.pm-badge').count();
    check('场景 1 初始角标数大于 0', initial > 0, initial);
    await page.locator('.pm-badge').first().click();
    await page.waitForSelector('.pm-popup');
    await page.waitForTimeout(250);
    check(
      '场景 1 点击角标打开浮窗后角标数不变',
      (await page.locator('.pm-badge').count()) === initial,
      `${await page.locator('.pm-badge').count()}/${initial}`
    );
    await page.mouse.click(1420, 890);
    await page.waitForTimeout(300);
    check(
      '场景 1 点页面空白关闭浮窗后角标数不变',
      (await page.locator('.pm-badge').count()) === initial,
      `${await page.locator('.pm-badge').count()}/${initial}`
    );
    check('场景 1 点空白后浮窗已关闭', (await page.locator('.pm-popup').count()) === 0);
    await page.close();
  }

  {
    const page = await openOrders();
    const initial = await page.locator('.pm-badge').count();
    const badge = page.locator('.pm-badge').first();
    await badge.click();
    await page.waitForSelector('.pm-popup');
    await page.waitForTimeout(250);
    await badge.click();
    await page.waitForTimeout(300);
    check(
      '场景 2 同一角标连点两次后角标数不变',
      (await page.locator('.pm-badge').count()) === initial,
      `${await page.locator('.pm-badge').count()}/${initial}`
    );
    check('场景 2 同一角标连点两次后浮窗关闭', (await page.locator('.pm-popup').count()) === 0);
    await page.close();
  }

  {
    const page = await openOrders();
    const initial = await page.locator('.pm-badge').count();
    const first = page.locator('.pm-badge').first();
    const last = page.locator('.pm-badge').last();
    const lastId = ((await last.textContent()) || '').trim();
    await first.click();
    await page.waitForSelector('.pm-popup');
    await page.waitForTimeout(250);
    await last.click();
    await page.waitForTimeout(300);
    const popupId = ((await page.locator('.pm-popup-id').textContent()) || '').trim();
    check(
      '场景 3 点另一个角标后角标数不变',
      (await page.locator('.pm-badge').count()) === initial,
      `${await page.locator('.pm-badge').count()}/${initial}`
    );
    check('场景 3 浮窗切换到另一个角标', popupId === lastId, `${popupId}/${lastId}`);
    await page.close();
  }

  {
    const page = await openOrders();
    const initial = await page.locator('.pm-badge').count();
    await page.click('.pm-index-btn');
    await page.waitForSelector('.pm-index-panel');
    await page.waitForTimeout(250);
    check(
      '场景 4 打开备注面板后角标数不变',
      (await page.locator('.pm-badge').count()) === initial,
      `${await page.locator('.pm-badge').count()}/${initial}`
    );
    await page.locator('.pm-index-item').first().click();
    await page.waitForTimeout(300);
    check(
      '场景 4 点备注面板条目后角标数不变',
      (await page.locator('.pm-badge').count()) === initial,
      `${await page.locator('.pm-badge').count()}/${initial}`
    );
    await page.close();
  }

  {
    const page = await openOrders();
    const initial = await page.locator('.pm-badge').count();
    await page.click('.pm-index-btn');
    await page.waitForSelector('.pm-index-panel');
    await page.waitForTimeout(250);
    await page.click('.pm-badges-toggle');
    await page.waitForTimeout(250);
    check('场景 5 隐藏标签后角标为 0', (await page.locator('.pm-badge').count()) === 0);
    await page.click('.pm-badges-toggle');
    await page.waitForTimeout(300);
    check(
      '场景 5 展示标签后恢复初始角标数',
      (await page.locator('.pm-badge').count()) === initial,
      `${await page.locator('.pm-badge').count()}/${initial}`
    );
    await page.close();
  }

  {
    const page = await openOrders();
    const initial = await page.locator('.pm-badge').count();
    await page.click('[data-operation="查看详情"]');
    await page.waitForSelector('dialog[open]');
    await page.waitForFunction(() => {
      const dialog = document.querySelector('dialog[open]');
      if (!dialog) return false;
      const badges = [...document.querySelectorAll('.pm-badge')];
      if (!badges.length) return false;
      const rect = dialog.getBoundingClientRect();
      return badges.every((badge) => {
        const badgeRect = badge.getBoundingClientRect();
        return (
          badgeRect.left >= rect.left - 1 &&
          badgeRect.right <= rect.right + 1 &&
          badgeRect.top >= rect.top - 1 &&
          badgeRect.bottom <= rect.bottom + 1
        );
      });
    }, null, { timeout: 8000 });
    const dialogCount = await page.locator('.pm-badge').count();
    check(
      '场景 6 打开业务弹窗后角标收窄到弹窗内',
      dialogCount > 0 && dialogCount < initial,
      `${dialogCount}/${initial}`
    );
    await page.locator('.pm-badge').first().click();
    await page.waitForTimeout(300);
    const afterClick = await page.locator('.pm-badge').count();
    check('场景 6 点击弹窗内角标后角标数不清空', afterClick === dialogCount && afterClick > 0, `${afterClick}/${dialogCount}`);
    await page.evaluate(() => {
      const dialog = document.querySelector('dialog[open]');
      if (dialog) dialog.close();
    });
    await page.waitForTimeout(400);
    check(
      '场景 6 关闭弹窗后页面角标完整恢复',
      (await page.locator('.pm-badge').count()) === initial,
      `${await page.locator('.pm-badge').count()}/${initial}`
    );
    await page.close();
  }
} finally {
  await browser.close();
  await new Promise((resolve) => server.close(resolve));
}

check('浏览器无未捕获脚本错误', pageErrors.length === 0, pageErrors.join('；'));
const failed = checks.filter((item) => !item.ok);
console.log(JSON.stringify({
  checks,
  summary: { total: checks.length, passed: checks.length - failed.length, failed: failed.length },
  pageErrors,
}));
if (failed.length) process.exitCode = 1;
""",
        encoding="utf-8",
    )
    return helper


def test_mark_interaction_keeps_badges() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-native-mark-click-") as name:
        root = Path(name)
        prototype = prepare_project(root)
        orders = prototype / "src" / "pages" / "orders.js"
        orders.write_text(
            orders.read_text(encoding="utf-8").replace(
                '<div data-dialog-body><p>订单编号 A001，当前状态待审核。</p></div>',
                '<div data-dialog-body><p>订单编号 A001，当前状态待审核。</p>'
                '<section data-mark-scope="审核操作">'
                '<button type="button" class="btn" data-operation="审核通过">审核通过</button>'
                "</section></div>",
            ),
            encoding="utf-8",
        )
        notes = run([PYTHON, str(MARK_NOTES), str(root), "--write"])
        check(notes.returncode == 0, notes.stdout + notes.stderr)
        check((prototype / "mark" / "notes.md").is_file(), "mark/notes.md 未生成")
        helper = write_mark_click_helper(root)
        result = run([NODE, str(helper), str(prototype)])
        check(result.returncode == 0, result.stdout + result.stderr)
        data = json.loads(result.stdout)
        checks = {item["name"]: item for item in data["checks"]}
        required = [
            "场景 1 点页面空白关闭浮窗后角标数不变",
            "场景 2 同一角标连点两次后角标数不变",
            "场景 3 点另一个角标后角标数不变",
            "场景 3 浮窗切换到另一个角标",
            "场景 4 点备注面板条目后角标数不变",
            "场景 5 展示标签后恢复初始角标数",
            "场景 6 打开业务弹窗后角标收窄到弹窗内",
            "场景 6 点击弹窗内角标后角标数不清空",
            "场景 6 关闭弹窗后页面角标完整恢复",
        ]
        missing = [name for name in required if name not in checks]
        check(not missing, "缺少防回归断言：" + "、".join(missing))
        failed_checks = [item for item in data["checks"] if not item["ok"]]
        check(not failed_checks, json.dumps(failed_checks, ensure_ascii=False))
        check(data["summary"]["failed"] == 0, json.dumps(data["summary"], ensure_ascii=False))
        check(data["summary"]["passed"] == data["summary"]["total"], json.dumps(data["summary"], ensure_ascii=False))


def test_tabs_refresh_and_eviction() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-native-tabs-") as name:
        root = Path(name)
        prototype = prepare_project(root)
        routes = prototype / "src" / "routes.js"
        additions = "".join(
            '  { path: "/tab-%d", title: "测试页%d", page: "orders", menu: false, module: null, parent: null, roles: null, pinned: false, mode: "operate", shell: "sidebar" },\n'
            % (index, index)
            for index in range(1, 9)
        )
        routes.write_text(
            routes.read_text(encoding="utf-8").replace(
                '  {\n    path: "*"', additions + '  {\n    path: "*"'
            ),
            encoding="utf-8",
        )
        helper = write_tabs_helper(root)
        result = run([NODE, str(helper), str(prototype)])
        check(result.returncode == 0, result.stdout + result.stderr)
        data = json.loads(result.stdout)
        initial_paths = [tab["path"] for tab in data["initial"]["tabs"]]
        check(initial_paths == ["/home"], json.dumps(data["initial"], ensure_ascii=False))
        check(data["initial"]["tabs"][0]["pinned"] is True, json.dumps(data["initial"], ensure_ascii=False))

        after_paths = [tab["path"] for tab in data["after"]["tabs"]]
        check(len(after_paths) == 8, json.dumps(data["after"], ensure_ascii=False))
        check("/home" in after_paths and "/tab-8" in after_paths, json.dumps(after_paths))
        check("/tab-1" not in after_paths, json.dumps(after_paths))
        check(len(data["stored"]) == 8, json.dumps(data["stored"], ensure_ascii=False))
        restored_paths = [tab["path"] for tab in data["restored"]["tabs"]]
        check(restored_paths == after_paths, json.dumps(data["restored"], ensure_ascii=False))


def test_chart_addon_boundary() -> None:
    with tempfile.TemporaryDirectory(prefix="spm-native-charts-") as name:
        root = Path(name)
        prepare_project(root, charts=False)
        check(not (root / "output" / "prototype" / "assets" / "echarts.min.js").exists(), "无图表项目不应复制 ECharts")
        check((CHARTS / "echarts.min.js").is_file(), "图表插件缺失")


def main() -> int:
    tests = [
        test_three_scenario_fixture,
        test_static_conflicts,
        test_layout_and_visual_conflicts,
        test_role_switch_missing,
        test_devcheck_positive_injection,
        test_mark_interaction_keeps_badges,
        test_tabs_refresh_and_eviction,
        test_chart_addon_boundary,
    ]
    failures: list[str] = []
    for test in tests:
        try:
            test()
            print(f"{test.__name__}: PASS")
        except Exception as exc:
            failures.append(f"{test.__name__}: {exc}")
            print(f"{test.__name__}: FAIL {exc}")
    if failures:
        print(f"原生原型测试失败：{len(failures)}/{len(tests)}")
        return 1
    print(f"原生原型测试通过：{len(tests)} 组")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
