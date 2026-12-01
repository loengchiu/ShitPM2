# Prototype 页面类型判别与组件组合

> 判别页型是为了选对「组件能力」，不是为了套固定版式。先读 Design 事实与本页要讲的内容，完成页面设计判断（见 `prototype-visual-craft.md`「页面设计判断」），再从下表挑选组件组合。`templates/prototype/examples/` 下的示例页只作「组件怎么组合」的参考，禁止整页复制作为输出；实际结构由内容与设计判断决定，示例页不进入默认生成路径。

## 页面类型判别表

表中「可选组合」只是能力清单，不是唯一结构。同一页型在不同内容下允许不同的区块顺序、密度与层级。

| # | 页面类型 | 判别条件 | 可选组合（按需取用，不要求全用） |
|---|---|---|---|
| 1 | 标准查询表格 | 列表页且筛选项 ≥5 | `QueryCard`（默认折叠、首屏 4 项）+ `SectionCard` + `DataTable`；新建/导出等页面操作放卡片头部右上 |
| 2 | 轻量工具栏表格 | 列表页且筛选项 ≤4 | `Toolbar` + `SectionCard` + `DataTable` + 页内 `Tabs`（按需） |
| 3 | 批量操作表格 | 类 1/2 + 行选择与批量动作 | `DataTable(rowSelection)` + `BatchBar`（无选中不渲染、危险动作二次确认） |
| 4 | 多步骤长流程表单 | ≥3 步或步骤有先后依赖 | `Steps` + `FormSection` + `useDirtyGuard` + 底部 `ActionBar` |
| 5 | 配置类分组表单 | 单页多分组、无步骤依赖 | 多个 `FormSection` + `Tabs`/`Switch`/`Radio` + 底部保存 |
| 6 | 对象详情页 | 只读呈现单对象 | 审核类：`PageHeader` + 返回 + `SplitWorkbench`（主区证据 + 侧区审核台）+ `FlowActions`；档案类：`PageHeader` + 返回 + `DetailList`；两类均只读展示，不新增字段 |
| 7 | 看板页 | 一屏指标 + 图表汇总 | `MetricCard` + `Chart`（≤4）+ 摘要区块 |
| — | 公共页 | 结果页 / 异常页 | `Result`（`[data-result]`）+ 返回入口 |

## 一级页面与内页标题口径

- **一级页面**（`menu: true`）：禁止渲染 `PageHeader`、页面级主标题、副标题与返回按钮；页面名由侧栏与页签表达。
- **内页**（`menu: false`）：使用 `PageHeader` 渲染 `title` 与 `onBack`；`subtitle` 只承载 Design 已定义口径。

## 组件边界（能力，不锁定结构）

- 筛选形态按数量判别：≥5 项用 `QueryCard`，≤4 项用单行 `Toolbar`；这是唯一可硬判的形态规则。
- 详情页的“审核类（当前状态有推进动作）”用 `SplitWorkbench` 分主区、侧区，档案类（无推进动作）用单列 `DetailList`；区块内只读字段一律用 `DetailList card={false}`；编辑走弹窗或抽屉；弹层内 `FormSection` 用 `card={false}`。
- 区块「本阶段不出现」的判定只看 Design 的区块级展示条件，不看某个字段的展示条件；字段级条件不构成区块准入。
- 页面级操作位置按页型放置：列表页放卡片头部右上（shadcn `CardAction`），多步骤长流程表单用底部 `ActionBar`；不把列表页操作统一压到底部。表格分页、空值与长文本省略由 `DataTable` 承担。
- 上述以外的区块顺序、卡片数量、密度、图表位置，由本页设计判断决定，不要求对齐示例页。
