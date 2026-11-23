# Prototype 页面类型与结构判别

> 生成或评审业务页面前先判别页型，复制对应样板页改写；结构与视觉规格以官方规范及样板实现为准。

## 页面类型判别表

| # | 页面类型 | 判别条件 | 样板页 / 指引 | 核心结构要点 |
| :-- | :-- | :-- | :-- | :-- |
| 1 | 标准查询表格 | 列表页且筛选项 ≥5 | `templates/prototype/src/modules/demo/ListQueryDemo.jsx` | `QueryCard`（默认折叠、首屏 ≤3 项、查询/重置靠右且页码回 1）+ `SectionCard` + `DataTable` |
| 2 | 轻量工具栏表格 | 列表页且筛选项 ≤4 | `templates/prototype/src/modules/demo/ListToolbarDemo.jsx` | `SectionCard` + 单行 `Toolbar`（左筛选、右至多 1 个主按钮带图标）+ `DataTable` |
| 3 | 批量操作表格 | 类 1 或类 2 + 行选择与批量动作 | `templates/prototype/src/modules/demo/ListQueryDemo.jsx` | `DataTable` 配 `rowSelection` + `BatchBar`（无选中不渲染、完成清空、危险动作二次确认） |
| 4 | 多步骤长流程表单 | ≥3 步或步骤有先后依赖 | `templates/prototype/src/modules/demo/FormDemo.jsx` | 纵向 `Steps` + 单步校验与回退保留 + `FormSection` + 末步 `DetailList` 汇总 + 底部 `ActionBar` |
| 5 | 配置类 / 分组表单 | 单页多分组、无步骤依赖 | `templates/prototype/src/modules/demo/ConfigFormDemo.jsx` | 多个 `FormSection`（字段按宽分档，文本域整行）+ 底部 `ActionBar` 经 Form 实例提交 |
| 6 | 对象详情页 | 只读呈现单对象 | `templates/prototype/src/modules/demo/DetailDemo.jsx` | `PageHeader`（含 `StatusTag`）+ 分组 `DetailList`（默认双列 `pair`，长文本单列 `text`）+ 关联 `DataTable` + 底部 `FlowActions` |
| 7 | 看板页 | 一屏指标 + 图表汇总 | 参考 `templates/prototype/src/modules/home/Home.jsx` | 等宽 `MetricCard` 行 + 2 列网格 `Chart`（总图表 ≤4 个）+ 摘要表格；不下钻、无底部操作栏 |
| — | 公共页 | 登录 / 个人中心 / 结果页 / 异常页 / 拖拽任务板 | 参考 `templates/prototype/src/shared/NotFound.jsx` | 登录页居中无三栏壳层；异常/结果页使用 `Result` 并给出返回或下一步入口 |
| 横切 | 快照 / 只读态 | 展示已归档版本或不可编辑记录 | 可叠加任意只读页型 | 顶部吸顶只读提示横幅 + 正文全只读文本（不用禁用输入框），移除写操作 |

## 一级页面与内页的标题口径

本节是页面级标题的唯一权威定义；判定按进入路径，不按页面类型：

- **一级页面**（`src/routes.jsx` 中 `menu: true`，侧栏菜单/顶部页签可直达）：**禁止渲染 `PageHeader`、页面级主标题、副标题和返回按钮**（页面名已由壳层表达；`PageHeader` 在一级页面会自动抑制并告警）。卡头与分组标题正常使用。
- **内页**（`menu: false`，从列表、详情或流程下钻进入且需回到上级）：使用 `PageHeader` 渲染 `title` 与右上 `onBack`；`subtitle` 仅承载 Design 已定义的业务口径，不重述页面用途。

## 筛选与结构硬边界

- **筛选唯一形态**：一页只允许一种筛选形态；`≥5` 项必须用独立 `QueryCard`，`≤4` 项必须用单行 `Toolbar`。
- **详情只读与弹层**：详情页只读展示（`DetailList`），编辑走弹窗或抽屉；`Drawer` 确认/主按钮放 Header 右侧，不与底部 `ActionBar` 重复。
- **内置数据边界**：`DataTable` 与 `DetailList` 已承担分页总条数（`showTotal`）、空字段 `—` 与长文本省略悬浮；按页型查阅 `$BUNDLE/references/design-sources/ant-design-official/ADAPTATION.md` 索引的官方细节章节（不整包加载）。
