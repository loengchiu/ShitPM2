#!/usr/bin/env python3
"""prototype-mark-notes.py 回归测试：用最小夹具验证「设计表格 -> notes.md」的抽取规则。

不依赖任何真实项目：临时目录里造一份 Design（字段表/操作表/规则）和一份原型源码
（带 data-pm-mark 的 jsx），跑脚本，断言生成结果。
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
export default function BillList() {
  return (
    <div data-page="测试账单" data-pm-mark-page="1">
      <Form.Item name="year" label="年度" data-field="年度" data-pm-mark="2" />
      <Form.Item name="area" label="区域" data-field="区域" data-pm-mark="3" />
      <Table columns={[
        { title: <span data-field="清运商户名称" data-pm-mark="4">清运商户名称</span> },
        { title: <span data-field="服务区分摊金额" data-pm-mark="5">服务区分摊金额</span> },
        { title: <span data-field="状态" data-pm-mark="6">状态</span> },
        { title: <span data-field="操作" data-pm-mark="7">操作</span> },
      ]} />
      <Button type="primary" data-operation="批量通过" data-pm-mark="8">批量通过</Button>
      <Button data-operation="查询" data-pm-mark="9">查询</Button>
    </div>
  );
}
"""

BILL_DETAIL = """
export default function BillDetail() {
  return (
    <div data-page="测试账单详情" data-pm-mark-page="10">
      <InputNumber data-field="清运总费用" data-pm-mark="11" />
      <Button type="primary" data-operation="提交审批" data-pm-mark="12">提交审批</Button>
      <Button data-operation="导出门店账单" data-pm-mark="13">导出门店账单</Button>
    </div>
  );
}
"""


def make_project(root: Path) -> None:
    design = root / "output" / "design" / "模块设计" / "测试模块" / "测试模块.md"
    design.parent.mkdir(parents=True, exist_ok=True)
    design.write_text(DESIGN, encoding="utf-8")

    src = root / "output" / "prototypemark" / "src" / "modules" / "test"
    src.mkdir(parents=True, exist_ok=True)
    (src / "BillList.jsx").write_text(BILL_LIST, encoding="utf-8")
    (src / "BillDetail.jsx").write_text(BILL_DETAIL, encoding="utf-8")


def run(root: Path, *extra: str) -> subprocess.CompletedProcess:
    cmd = [sys.executable, str(SCRIPT), str(root), *extra]
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")


def entry(notes: str, num: str) -> str:
    m = re.search(rf"(?m)^## {num} .*$", notes)
    assert m, f"notes.md 里没有编号 {num} 的条目"
    start = m.start()
    end = notes.find("\n## ", start + 5)
    return notes[start : end if end > 0 else None]


def test_writes_notes_and_todo():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_project(root)
        res = run(root, "--write")
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        notes_path = root / "output" / "prototypemark" / "notes.md"
        assert notes_path.exists(), "没生成 notes.md"
        notes = notes_path.read_text(encoding="utf-8")

        # 页面级条目编号取自 data-pm-mark-page。
        assert "## 1 测试账单 page" in notes
        assert "## 10 测试账单详情 page" in notes
        # 控件级条目编号取自源码。
        assert "## 2 年度 input" in notes
        assert "## 5 服务区分摊金额 field" in notes
        assert "## 8 批量通过 action" in notes
    print("test_writes_notes_and_todo: PASS")

def test_category_mapping():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_project(root)
        run(root, "--write")
        notes = (root / "output" / "prototypemark" / "notes.md").read_text(encoding="utf-8")

        # 展示条件/输入与编辑规则 -> 权限
        year = entry(notes, "2")
        assert "### 权限" in year and "仅服务区管理员可见" in year, year
        # 取值与默认规则 -> 口径；默认值保留（解释首屏为什么是这个值）
        assert "### 口径" in year and "季度切换后年度不自动改" in year, year
        assert "默认当前年度" in year, year
        # 校验与反馈为空 -> 不出「校验」节
        assert "### 校验" not in year, year

        # 操作表：适用角色 -> 权限，失败与恢复 -> 结果
        op = entry(notes, "8")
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
        notes = (root / "output" / "prototypemark" / "notes.md").read_text(encoding="utf-8")

        # 只读/文本/始终展示/空值占位/全局格式约定都不进 notes。
        for noise in ("始终展示", "为空显示", "保留 2 位小数", "只读", "下拉选择", "标签"):
            assert noise not in notes, f"噪音「{noise}」没被过滤：\n{notes}"

        # 查询是列表页通用操作，整条不出。
        assert "## 9 " not in notes
        # 区域抽取后无内容，进 todo 不进 notes。
        assert "## 3 " not in notes
    print("test_noise_filtered: PASS")


def test_rule_distribution():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_project(root)
        run(root, "--write")
        notes = (root / "output" / "prototypemark" / "notes.md").read_text(encoding="utf-8")

        # 规则 1 以字段名开头的行落到该字段条目。
        amount = entry(notes, "5")
        assert "A_s = T - A_m" in amount, amount
        # 规则 2 有独占操作名「批量通过」，整条落到那个按钮条目上，不进页面级、也不进详情页。
        button = entry(notes, "8")
        assert "勾选待区域审批账单" in button, button
        list_page = entry(notes, "1")
        assert "勾选待区域审批账单" not in list_page, list_page
        detail_page = entry(notes, "10")
        assert "批量通过" not in detail_page, detail_page
        # 计算示例不写进备注。
        assert "14,500.00 元" not in notes
    print("test_rule_distribution: PASS")


def test_todo_reports_gaps():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_project(root)
        res = run(root, "--write")
        todo_path = root / "output" / "prototypemark" / "notes.todo.md"
        assert todo_path.exists(), "有缺口却没生成 notes.todo.md"
        todo = todo_path.read_text(encoding="utf-8")

        # 设计有内容、源码没挂的行（提交时间在设计里，源码没标）。
        assert "提交时间" in todo, todo
        # 源码标了、设计没写的编号，报在标准输出里。
        assert "源码标了 7" in res.stdout, res.stdout
        # 页面标题后带源码相对路径，方便直接去改。
        assert "BillList.jsx" in todo, todo
        # 抽完没内容的行，带上设计原文，方便判断要不要补挂。
        assert "设计原文" in todo or "区域" in res.stdout, todo
    print("test_todo_reports_gaps: PASS")


def test_report_mode_writes_nothing():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_project(root)
        res = run(root)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        assert "落位条目" in res.stdout
        assert not (root / "output" / "prototypemark" / "notes.md").exists()
    print("test_report_mode_writes_nothing: PASS")


def test_missing_design():
    with tempfile.TemporaryDirectory() as tmp:
        res = run(Path(tmp))
        assert res.returncode == 2, f"Expected 2, got {res.returncode}"
    print("test_missing_design: PASS")


def test_display_behavior_into_page():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_project(root)
        run(root, "--write")
        notes = (root / "output" / "prototypemark" / "notes.md").read_text(encoding="utf-8")

        # 「- 页面展示行为：…」按分号拆句后进页面级条目，而不是新起一条。
        page = entry(notes, "1")
        assert "每页 20 条" in page, page
        assert "默认按年度、季度倒序排列" in page, page
        assert "筛选条件在返回列表时保留" in page, page
        # 只有列表页写了展示行为，详情页不该有。
        assert "每页 20 条" not in entry(notes, "10")
    print("test_display_behavior_into_page: PASS")


def test_export_template_into_action():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_project(root)
        run(root, "--write")
        notes = (root / "output" / "prototypemark" / "notes.md").read_text(encoding="utf-8")

        # 导出模板按操作名找到触发它的按钮，内容并进同一条（编号 13），不另起条目。
        export = entry(notes, "13")
        assert "门店季度账单" in export, export
        assert "通用" not in export or "xlsx" in export, export
        # 通用导出规则挂到模板按钮上。
        assert "一项导出一个 .xlsx 工作表" in export, export
        # 文件名/明细表列 -> 口径；空值处理里的「为空显示「-」」是全局约定，剥掉后只剩可断言的校验。
        assert "### 口径" in export and "计费说明" in export, export
        assert "### 校验" in export and "门店分摊行不完整时不生成" in export, export
        assert "为空时显示" not in export, export
        # 同一编号只出现一次。
        assert notes.count("## 13 ") == 1, notes
    print("test_export_template_into_action: PASS")


def main():
    test_writes_notes_and_todo()
    test_category_mapping()
    test_noise_filtered()
    test_rule_distribution()
    test_todo_reports_gaps()
    test_report_mode_writes_nothing()
    test_missing_design()
    test_display_behavior_into_page()
    test_export_template_into_action()
    print("\nALL 9 prototype-mark-notes TESTS PASSED!")


if __name__ == "__main__":
    main()
