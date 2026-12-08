#!/usr/bin/env python3
"""prototype-mark-notes.py 回归测试：用最小夹具验证零构建旁挂模式下「设计表格 -> mark/notes.md」的抽取规则。

不依赖任何真实项目：临时目录里造一份 Design（字段表/操作表/规则）和零标注属性的原型源码，
验证零属性抽取、类别映射、噪音过滤、规则归属、跨次编号保留与第 4 段区块名消歧。
"""

import re
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path("scripts/python/prototype-mark-notes.py").resolve()

DESIGN = """# 测试模块设计

#### 全局约定

- 金额保留 2 位小数并带千分位；比例带 "%"；空值显示 "-"。

### 影响业务结果的规则

#### 规则 1：账单生成

- 只为存在档案的服务区生成账单；没有档案的服务区不生成账单。
- 清运总费用记为 `T`，服务区分摊金额 `A_s = T - A_m`。
- 计算示例（仅说明公式）：
- 清运总费用 14,500.00 元，服务区分摊金额 5,800.00。

#### 规则 2：批量通过

- 区域管理员在账单列表勾选待区域审批账单，执行“批量通过”。
- 列表只允许勾选当前审批节点的账单。
- 复核通过后全部选中账单进入下一状态，每条账单追加一条审批记录。

#### 规则 3：提交审批

- 提交审批只在待确认状态、且比例合计精确等于 100.00% 时可用。
- 提交成功写入快照并进入待区域审批；失败时保留当前输入，不清空已填内容。

### 页面：测试账单

- 页面展示行为：默认按年度、季度倒序排列；每页 20 条；筛选条件在返回列表时保留。

#### 区块：筛选区

##### 字段表

| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 年度 | 账单所属年度 | 账单 | 仅服务区管理员可见 | 可选 | 默认当前年度；季度切换后年度不自动改 | 下拉选择 | — |
| 区域 | 账单所属区域 | 账单 | 始终展示 | 只读 | 为空显示“-” | 文本 | — |

#### 区块：账单列表

##### 字段表

| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 清运商户名称 | 清运商户名称 | 档案 | 始终展示 | 只读 | 为空显示“-” | 文本 | — |
| 服务区分摊金额 | 服务区公共部分金额 | 账单 | 始终展示 | 只读 | 保留 2 位小数并带千分位 | 金额 | — |
| 状态 | 账单当前状态 | 账单 | 始终展示 | 只读 | 待确认、已通过 | 标签 | — |
| 提交时间 | 账单提交时间 | 账单 | 已提交后展示 | 只读 | — | 日期时间 | — |

#### 页面操作

##### 操作表

| 操作 | 适用角色 | 入口/触发方式 | 输入（字段级） | 展示与可用条件 | 是否二次确认 | 成功结果 | 数据与状态变化 | 失败与恢复 | 后续去向 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 批量通过 | 区域管理员、服务中心管理员 | 列表上方按钮 | 无 | 已勾选账单且状态相符 | 是 | 提交成功并提示 | 状态变为下一节点 | 无勾选时按钮不可用 | 留在当前页面 |
| 查询 | 全部角色 | 筛选区按钮 | 无 | 始终可用 | 否 | 按筛选条件刷新列表 | 不改变数据 | 查询失败提示重试 | 留在当前页面 |

### 页面：测试账单详情

- 页面展示行为：审批记录按时间正序。

#### 区块：账单信息

##### 字段表

| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 清运总费用 | 本季度清运总费用 | 账单 | 待确认可编辑 | 可编辑 | 不小于 0 | 金额 | 为空时标红并提示 |

#### 页面操作

##### 操作表

| 操作 | 适用角色 | 入口/触发方式 | 输入（字段级） | 展示与可用条件 | 是否二次确认 | 成功结果 | 数据与状态变化 | 失败与恢复 | 后续去向 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 提交审批 | 服务区管理员 | 页面右下角 | 无 | 待确认且比例合计等于 100.00% | 是 | 提交成功并提示 | 写入快照，状态变为待区域审批 | 比例不等于 100.00% 时阻止提交 | 留在当前页面 |
| 导出门店账单 | 服务区管理员 | 门店分摊行 | 无 | 账单已通过 | 否 | 生成门店季度账单 | 不改变账单数据 | 导出失败时保留页面并提示重试 | 留在当前页面 |

### 导出模板

#### 通用导出规则

- 一项导出一个 .xlsx 工作表，文件名由模板名、业务范围与查询范围组成。

#### 导出模板：门店季度账单

- 适用条件：已通过账单，服务区管理员在门店分摊行导出。
- 文件名：`门店季度账单_{服务区或停车区}_{年度}年第{季度}季度.xlsx`。
- 明细表列：项目、计费周期、分摊比例、应缴金额、计费说明。
- 空值处理：租期或计费说明为空时显示「-」；门店分摊行不完整时不生成。
"""

BILL_LIST = """
export function mount(root) {
  root.innerHTML = `
    <section data-mark-scope="筛选区">
      <label>年度<input data-field="年度"></label>
      <label>区域<input data-field="区域"></label>
    </section>
    <section data-mark-scope="账单列表">
      <th data-field="清运商户名称">清运商户名称</th>
      <th data-field="服务区分摊金额">服务区分摊金额</th>
      <th data-field="状态">状态</th>
      <th data-field="提交时间">提交时间</th>
    </section>
    <button data-operation="批量通过">批量通过</button>
    <button data-operation="查询">查询</button>
  `;
}
"""

BILL_DETAIL = """
export function mount(root) {
  root.innerHTML = `
    <section data-mark-scope="账单信息">
      <dt data-field="清运总费用">清运总费用</dt>
      <dd>14,500.00</dd>
    </section>
    <button data-operation="提交审批">提交审批</button>
    <button data-operation="导出门店账单">导出门店账单</button>
  `;
}
"""

ROUTES = """
export const routes = [
  { path: '/list', title: '测试账单', page: 'bill-list', menu: true },
  { path: '/detail', title: '测试账单详情', page: 'bill-detail', menu: false },
];
"""


def make_project(root: Path) -> None:
    design = root / "output" / "design" / "模块设计" / "测试模块" / "测试模块.md"
    design.parent.mkdir(parents=True, exist_ok=True)
    design.write_text(DESIGN, encoding="utf-8")

    src = root / "output" / "prototype" / "src" / "pages"
    src.mkdir(parents=True, exist_ok=True)
    (root / "output" / "prototype" / "src" / "routes.js").write_text(ROUTES, encoding="utf-8")
    (src / "bill-list.js").write_text(BILL_LIST, encoding="utf-8")
    (src / "bill-detail.js").write_text(BILL_DETAIL, encoding="utf-8")


def run(root: Path, *extra: str) -> subprocess.CompletedProcess:
    cmd = [sys.executable, str(SCRIPT), str(root), *extra]
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")


def entry_for(notes: str, page: str, label: str, anchor: str, block: str = "") -> str:
    page_m = re.search(rf"(?m)^# {re.escape(page)}\s*$", notes)
    assert page_m, f"notes.md 里没有页面 {page}"
    next_page = re.search(r"(?m)^# ", notes[page_m.end() :])
    section = notes[page_m.end() : page_m.end() + next_page.start()] if next_page else notes[page_m.end() :]
    suffix = rf" {re.escape(block)}" if block else ""
    m = re.search(rf"(?m)^## (\d+) {re.escape(label)} {re.escape(anchor)}{suffix}\s*$", section)
    assert m, f"页面 {page} 里没有 {label} {anchor}{(' ' + block) if block else ''}:\n{section}"
    start = m.start()
    end = section.find("\n## ", start + 5)
    return section[start : end if end > 0 else None]


def header_id(entry_text: str) -> int:
    m = re.match(r"^## (\d+) ", entry_text)
    assert m, entry_text
    return int(m.group(1))


def test_writes_notes_and_todo():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_project(root)
        res = run(root, "--write")
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        notes_path = root / "output" / "prototype" / "mark" / "notes.md"
        assert notes_path.exists(), "没生成 notes.md"
        notes = notes_path.read_text(encoding="utf-8")
        todo_path = root / "output" / "prototype" / "notes.todo.md"
        assert not todo_path.exists(), "零属性正常条目不应被打进 notes.todo.md"

        # 零属性下确定性分配连续正整数编号，并产出 page/input/field/action 四类锚点
        p1 = entry_for(notes, "测试账单", "测试账单", "page")
        p2 = entry_for(notes, "测试账单详情", "测试账单详情", "page")
        y = entry_for(notes, "测试账单", "年度", "input")
        amt = entry_for(notes, "测试账单", "服务区分摊金额", "field")
        submit_time = entry_for(notes, "测试账单", "提交时间", "field")
        batch = entry_for(notes, "测试账单", "批量通过", "action")
        assert header_id(p1) == 1
        assert header_id(y) < header_id(amt) < header_id(submit_time) < header_id(batch) < header_id(p2)
    print("test_writes_notes_and_todo: PASS")

def test_category_mapping():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_project(root)
        run(root, "--write")
        notes = (root / "output" / "prototype" / "mark" / "notes.md").read_text(encoding="utf-8")

        # 展示条件/输入与编辑规则 -> 权限
        year = entry_for(notes, "测试账单", "年度", "input")
        assert "### 权限" in year and "仅服务区管理员可见" in year, year
        # 取值与默认规则 -> 口径；默认值保留（解释首屏为什么是这个值）
        assert "### 口径" in year and "季度切换后年度不自动改" in year, year
        assert "默认当前年度" in year, year
        # 校验与反馈为空 -> 不出「校验」节
        assert "### 校验" not in year, year

        # 操作表：适用角色 -> 权限，失败与恢复 -> 结果
        op = entry_for(notes, "测试账单", "批量通过", "action")
        assert "### 权限" in op and "区域管理员" in op, op
        assert "### 结果" in op and "不可用" in op, op
        # 「留在当前页面」是噪音
        assert "留在当前页面" not in op, op
    print("test_category_mapping: PASS")


def test_noise_filtered():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_project(root)
        run(root, "--write")
        notes = (root / "output" / "prototype" / "mark" / "notes.md").read_text(encoding="utf-8")

        # 只读/文本/始终展示/空值占位/全局格式约定都不进 notes。
        for noise in ("始终展示", "为空显示", "保留 2 位小数", "只读", "下拉选择", "标签"):
            assert noise not in notes, f"噪音「{noise}」没被过滤：\n{notes}"

        # 查询是列表页通用操作，整条不出。
        assert " 查询 action" not in notes
        # 区域抽取后无内容，不进 notes。
        assert " 区域 input" not in notes
    print("test_noise_filtered: PASS")


def test_rule_distribution():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_project(root)
        run(root, "--write")
        notes = (root / "output" / "prototype" / "mark" / "notes.md").read_text(encoding="utf-8")

        # 规则 1 以字段名开头的行落到该字段条目。
        amount = entry_for(notes, "测试账单", "服务区分摊金额", "field")
        assert "A_s = T - A_m" in amount, amount
        # 规则 2 有独占操作名「批量通过」，整条落到那个按钮条目上，不进页面级、也不进详情页。
        button = entry_for(notes, "测试账单", "批量通过", "action")
        assert "勾选待区域审批账单" in button, button
        list_page = entry_for(notes, "测试账单", "测试账单", "page")
        assert "勾选待区域审批账单" not in list_page, list_page
        detail_page = entry_for(notes, "测试账单详情", "测试账单详情", "page")
        assert "批量通过" not in detail_page, detail_page
        # 计算示例不写进备注。
        assert "14,500.00 元" not in notes
    print("test_rule_distribution: PASS")


def test_zero_attrs_and_warnings():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_project(root)
        res = run(root, "--write")
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        notes = (root / "output" / "prototype" / "mark" / "notes.md").read_text(encoding="utf-8")
        todo_path = root / "output" / "prototype" / "notes.todo.md"
        assert not todo_path.exists()
        # 提交时间无需源码属性即可落位 notes.md；只有画面描述的「区域」在标准输出告警。
        assert "已提交后展示" in entry_for(notes, "测试账单", "提交时间", "field")
        assert "区域" in res.stdout, res.stdout
        # 即使没有 src 目录也应稳定产出 notes.md。
        root2 = Path(tmp) / "nosrc"
        design2 = root2 / "output" / "design" / "模块设计" / "测试模块" / "测试模块.md"
        design2.parent.mkdir(parents=True, exist_ok=True)
        design2.write_text(DESIGN, encoding="utf-8")
        res2 = run(root2, "--write")
        assert res2.returncode == 0
        assert (root2 / "output" / "prototype" / "mark" / "notes.md").read_text(encoding="utf-8") == notes
    print("test_zero_attrs_and_warnings: PASS")


def test_id_preservation_across_reruns():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_project(root)
        run(root, "--write")
        notes_path = root / "output" / "prototype" / "mark" / "notes.md"
        first_notes = notes_path.read_text(encoding="utf-8")
        batch_id_1 = header_id(entry_for(first_notes, "测试账单", "批量通过", "action"))
        export_id_1 = header_id(entry_for(first_notes, "测试账单详情", "导出门店账单", "action"))

        # 在第一页中间插入新字段并删除「提交时间」后重跑：既有编号保持不变，新增编号顺延递增，不复用已删编号
        submit_id_1 = header_id(entry_for(first_notes, "测试账单", "提交时间", "field"))
        design_path = root / "output" / "design" / "模块设计" / "测试模块" / "测试模块.md"
        updated = DESIGN.replace(
            "| 提交时间 | 账单提交时间 | 账单 | 已提交后展示 | 只读 | — | 日期时间 | — |",
            "| 账单备注 | 账单附加说明 | 账单 | 始终展示 | 只读 | 默认截取前 20 字 | 文本 | 超过 200 字截断 |",
        )
        design_path.write_text(updated, encoding="utf-8")
        run(root, "--write")
        second_notes = notes_path.read_text(encoding="utf-8")
        assert header_id(entry_for(second_notes, "测试账单", "批量通过", "action")) == batch_id_1
        assert header_id(entry_for(second_notes, "测试账单详情", "导出门店账单", "action")) == export_id_1
        new_remark_id = header_id(entry_for(second_notes, "测试账单", "账单备注", "field"))
        assert new_remark_id > export_id_1 and new_remark_id != submit_id_1
    print("test_id_preservation_across_reruns: PASS")


def test_fourth_segment_disambiguation():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_project(root)
        design_path = root / "output" / "design" / "模块设计" / "测试模块" / "测试模块.md"
        extra_block = "\n".join([
            "#### 区块：新增账单弹窗",
            "",
            "##### 字段表",
            "",
            "| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |",
            "| 服务区分摊金额 | 新增弹窗中的服务区金额 | 账单 | 始终展示 | 可编辑 | 默认带出 0.00 | 金额 | 必填且大于 0 |",
            "",
            "### 页面：测试账单详情",
        ])
        collision_design = DESIGN.replace("### 页面：测试账单详情", extra_block)
        design_path.write_text(collision_design, encoding="utf-8")
        run(root, "--write")
        notes = (root / "output" / "prototype" / "mark" / "notes.md").read_text(encoding="utf-8")
        b1 = entry_for(notes, "测试账单", "服务区分摊金额", "field", "账单列表")
        b2 = entry_for(notes, "测试账单", "服务区分摊金额", "field", "新增账单弹窗")
        assert header_id(b1) != header_id(b2)
        assert "A_s = T - A_m" in b1
        assert "默认带出 0.00" in b2
        # 未碰撞条目不带多余第 4 段
        assert re.search(r"(?m)^## \d+ 状态 field\s*$", notes)
    print("test_fourth_segment_disambiguation: PASS")


def test_legacy_attr_warning():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_project(root)
        legacy = root / "output" / "prototype" / "src" / "pages" / "legacy.js"
        legacy.write_text('<Button data-operation="作废" data-pm-mark="99">作废</Button>', encoding="utf-8")
        res = run(root)
        assert res.returncode == 0
        assert "data-pm-mark" in res.stdout, res.stdout
    print("test_legacy_attr_warning: PASS")


def test_report_mode_writes_nothing():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_project(root)
        res = run(root)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        assert "落位条目" in res.stdout
        assert not (root / "output" / "prototype" / "mark" / "notes.md").exists()
    print("test_report_mode_writes_nothing: PASS")


def test_missing_design():
    with tempfile.TemporaryDirectory() as tmp:
        res = run(Path(tmp))
        assert res.returncode == 2, f"Expected 2, got {res.returncode}"
    print("test_missing_design: PASS")


def test_unassigned_todo_links_page_module():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        design = root / "output" / "design" / "模块设计" / "测试模块" / "测试模块.md"
        design.parent.mkdir(parents=True, exist_ok=True)
        design.write_text(
            "### 页面：未映射页面\n\n"
            "#### 区块：测试\n\n"
            "##### 字段表\n\n"
            "| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |\n"
            "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
            "| 未归属字段 | 无页面入口 | 测试 | 始终展示 | 只读 | 默认空 | 文本展示 | 无 |\n",
            encoding="utf-8",
        )
        src = root / "output" / "prototype" / "src"
        pages = src / "pages"
        pages.mkdir(parents=True, exist_ok=True)
        (src / "routes.js").write_text(
            "export const routes = [{ path: '/x', title: '未映射页面', page: 'unmapped' }];\n",
            encoding="utf-8",
        )
        (pages / "unmapped.js").write_text("export function mount() {}\n", encoding="utf-8")
        res = run(root, "--write")
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        todo = root / "output" / "prototype" / "notes.todo.md"
        assert todo.exists()
        text = todo.read_text(encoding="utf-8")
        assert "src/pages/unmapped.js" in text, text
        assert "src/routes.js" not in text, text
    print("test_unassigned_todo_links_page_module: PASS")


def test_display_behavior_into_page():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_project(root)
        run(root, "--write")
        notes = (root / "output" / "prototype" / "mark" / "notes.md").read_text(encoding="utf-8")

        # 「- 页面展示行为：…」按分号拆句后进页面级条目，而不是新起一条。
        page = entry_for(notes, "测试账单", "测试账单", "page")
        assert "每页 20 条" in page, page
        assert "默认按年度、季度倒序排列" in page, page
        assert "筛选条件在返回列表时保留" in page, page
        # 只有列表页写了展示行为，详情页不该有。
        assert "每页 20 条" not in entry_for(notes, "测试账单详情", "测试账单详情", "page")
    print("test_display_behavior_into_page: PASS")


def test_export_template_into_action():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_project(root)
        run(root, "--write")
        notes = (root / "output" / "prototype" / "mark" / "notes.md").read_text(encoding="utf-8")

        # 导出模板按操作名找到触发它的按钮，内容并进同一条，不另起条目。
        export = entry_for(notes, "测试账单详情", "导出门店账单", "action")
        eid = header_id(export)
        assert "门店季度账单" in export, export
        assert "通用" not in export or "xlsx" in export, export
        # 通用导出规则挂到模板按钮上。
        assert "一项导出一个 .xlsx 工作表" in export, export
        # 文件名/明细表列 -> 口径；空值处理里的「为空显示「-」」是全局约定，剥掉后只剩可断言的校验。
        assert "### 口径" in export and "计费说明" in export, export
        assert "### 校验" in export and "门店分摊行不完整时不生成" in export, export
        assert "为空时显示" not in export, export
        # 同一编号只出现一次。
        assert notes.count(f"## {eid} ") == 1, notes
    print("test_export_template_into_action: PASS")


def test_input_block_and_widget_anchor():
    extra = "\n".join([
        "",
        "### 页面：测试测算",
        "",
        "#### 区块：测算要素",
        "",
        "##### 字段表",
        "",
        "| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
        "| 首年租金 | 首年标准 | 用户录入 | 始终 | 必填，金额大于 0 | 默认空 | 金额输入 | 小于等于 0 阻止 |",
        "",
        "#### 区块：审核与到账",
        "",
        "##### 字段表",
        "",
        "| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
        "| 应收金额 | 锁定应缴 | 系统 | 已确认后 | 只读 | 确认值 | 金额展示 | 无 |",
        "| 登记到账金额 | 本次到账金额 | 管理员 | 登记表单 | 必填，金额大于 0 | 默认空 | 金额输入 | 超过提示多缴 |",
        "",
        "#### 区块：查询条件",
        "",
        "##### 字段表",
        "",
        "| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
        "| 合同编号 | 定位合同 | 合同管理 | 始终 | 可输入部分编号 | 默认空 | 文本输入 | 无匹配为空 |",
        "",
    ])
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_project(root)
        design_path = root / "output" / "design" / "模块设计" / "测试模块" / "测试模块.md"
        design_path.write_text(DESIGN + extra, encoding="utf-8")
        res = run(root, "--write")
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        notes = (root / "output" / "prototype" / "mark" / "notes.md").read_text(encoding="utf-8")
        assert "小于等于 0 阻止" in entry_for(notes, "测试测算", "首年租金", "input")
        assert "确认值" in entry_for(notes, "测试测算", "应收金额", "field")
        assert "超过提示多缴" in entry_for(notes, "测试测算", "登记到账金额", "input")
        assert "可输入部分编号" in entry_for(notes, "测试测算", "合同编号", "input")
    print("test_input_block_and_widget_anchor: PASS")


def main():
    test_writes_notes_and_todo()
    test_category_mapping()
    test_noise_filtered()
    test_rule_distribution()
    test_zero_attrs_and_warnings()
    test_id_preservation_across_reruns()
    test_fourth_segment_disambiguation()
    test_legacy_attr_warning()
    test_report_mode_writes_nothing()
    test_missing_design()
    test_unassigned_todo_links_page_module()
    test_display_behavior_into_page()
    test_export_template_into_action()
    test_input_block_and_widget_anchor()
    print("\nALL 13 prototype-mark-notes TESTS PASSED!")


if __name__ == "__main__":
    main()
