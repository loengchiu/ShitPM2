# Prototype 规则三类分级

范围：`skills/spm-prototype/SKILL.md`（137 行）+ 6 个 reference（`prototype-writing.md` 177、`prototype-page-types.md` 220、`prototype-visual-spec.md` 248、`prototype-component-behavior.md` 51、`prototype-role-permission.md` 96、`prototype-shell.md` 190），合计约 1120 行。
不含 `prototype-mark-injection.md`（属于 prototypemark，单独评估）。

分级口径：

- **1 写进代码**：模板、共享组件或壳层直接做对，AI 没有写错的入口；对应文字删除。
- **1b 样板页**：结构类规则改成模板里一张“正确样板页”，AI 复制后替换字段；文档只留判别表。
- **2 运行时检查**：开发模式下 `shared/devcheck.js` 扫 DOM，违规打 `console.warn('[规则] 页面/元素/改法')`；AI 本来就要求 console 零警告，所以不用人提醒。
- **3 靠判断**：留在 SKILL.md 常驻，上限 10 条。
- **删**：重复、模板已实现、或只是教 AI 重写模板已有代码。

## 一、现状问题（分级前先看这几条）

1. **同一规则写了 5～7 遍**：“一级页面不放标题”出现在 SKILL.md 3 处、page-types §一、writing 组件表、visual-spec 1.4、behavior §1。“项目名不用占位”出现在 SKILL.md 3 处、writing §1、page-types §一，模板里还有 2 处注释。重复越多，AI 越把它当背景噪声。
2. **规则互相打架**：
   - page-types 类 1/类 2 的标准结构第一行写“内页标题 + 右上返回”，但列表页几乎都是一级页面，按总则又不该有标题。AI 照章节写就违规，只能靠“按总则裁决”这句话兜底。这是“一级页面出标题”反复出现的直接原因。
   - shell.md 核心原则 6 写角色切换用 `Select`、角色写全称；role-permission §二 写 `Avatar + Dropdown`；模板 `App.jsx` 实际是 `Dropdown`。
3. **模板留了写错的口子**：`index.html` 和 `App.jsx` 都写死“项目名称”，靠注释提醒替换。
4. **大量篇幅在教 AI 重写模板已有代码**：shell.md 约 120 行是 `useHashRoute`、`App.jsx`、`routes.jsx` 的完整实现；visual-spec §1 是 AI 用不到的色值和间距表（主题文件已固定）。

## 二、分级总表

### 1 写进代码（共 14 项）

| # | 规则 | 来源 | 代码落点 | 现状 |
|---|---|---|---|---|
| 1 | 项目名不用占位 | SKILL×3、writing §1.5、page-types §一 | 新增 `src/project.config.js`，`<title>` 和 Brand 都从这里读；`index.html` 由 `main.jsx` 设置 `document.title` | 模板写死两处 |
| 2 | 一级页面不渲染标题、副标题、返回 | page-types §一 等 7 处 | 壳层按 `routes.jsx` 的 `menu` 判一级/内页，经 context 下发；`PageHeader` 在一级页面直接 `return null` 并 warn | 只有文字 |
| 3 | DOM 锚点由组件输出：`data-page` 每页唯一且与 Design 同名，`data-field` 取字段名 | page-types 锚点、SKILL 验收 | 壳层 `Content` 外包 `<div data-page={route.title}>`；`DataTable`/`DetailList`/`FormSection` 按列名、项名、标签自动挂 `data-field`，页面不再自己写 | 页面手写 |
| 4 | 空字段显示 `—` | page-types 让路 1、类 6 | `DataTable`、`DetailList` 已做；新增 `DetailList` 的 `roles`、`span` 支持后，详情页统一用它 | 已部分实现 |
| 5 | 分页显示总条数 | 类 1 | `DataTable` 已做 | 已实现，删文字 |
| 6 | 表头不换行、操作列 nowrap、长文本省略加悬浮、金额右对齐等宽 | writing §4、类 1、visual 1.4 | `DataTable` 按列 `valueType: 'money' \| 'number' \| 'text' \| 'status'` 自动处理 | 部分在 global.css |
| 7 | 状态用语义标签，不写裸文字；`data-state` | visual §3、锚点 | 状态的颜色档位写在 `workflow.js` 的 states 里，`StatusTag` 只收 `flow` + `state`，自动挂 `data-state` | 页面自己选颜色 |
| 8 | 状态机动作按钮组：有权限+状态满足渲染，状态不满足 `disabled`+悬浮原因，无权限不渲染；`data-operation` 与动作名逐字一致 | role-permission §三、§七，writing §3.5 | 新增 `shared/workflow.js` + `<FlowActions flow record />`，从数据生成按钮 | 全部手写 if/else |
| 9 | 字段按角色可见、只读用文本不用禁用输入框 | role-permission §三 | `DetailList` items 支持 `roles`，无权限整对不渲染；详情只输出文本 | 只有文字 |
| 10 | 数据范围用一行提示，不做部门树 | role-permission §三 | `DataTable` 加 `scopeHint={{ [roleKey]: '仅显示本人提交的记录' }}` | 只有文字 |
| 11 | 空、加载、失败可观察 | writing §3.6、visual §3 | 顶栏加“数据状态”演示开关（正常/空/加载/失败），`DataTable`、`SectionCard` 读取后自动切换；页面不用写 | 每页手写或缺失 |
| 12 | 批量提示条：无选中不渲染、“已选 N 项”、取消、完成清空、危险动作二次确认 | 类 3 | 新增 `<BatchBar>`；`confirmDanger(title, scope)` 封装 `modal.confirm` | 只有文字 |
| 13 | 弹层、提示用 `App.useApp()`，不用原生 alert/confirm | writing §3.1、§3.11 | 共享层导出 `useFeedback()`；`devcheck` 改写 `window.alert/confirm` 时 warn | 页面各自调 |
| 14 | 图表 option 必须 `useMemo` | visual 2.1、writing §2 | `TablerChart` 内部按 `JSON.stringify(option)` 比较，页面不再关心 | 靠文字 |

### 1b 样板页（共 5 项）

把 page-types 每个页型的“标准结构 / 必须 / 禁止”改成模板 `src/modules/demo/` 下一张能跑的样板页。page-types.md 只保留判别表和样板路径，约 40 行。

| 页型 | 样板页 | 样板里固化的规则 |
|---|---|---|
| 标准查询表格（筛 ≥5） | `ListQueryDemo.jsx`（新增 `QueryCard` 组件） | 独立搜索卡、默认折叠、查询/重置靠右、查询重置页码回 1、卡头标题+数量徽章+单主操作 |
| 轻量工具栏表格（筛 ≤4） | `ListToolbarDemo.jsx` | 单行工具栏、主按钮带图标、页签切换页码回 1 |
| 多步骤表单 | `FormDemo.jsx`（已有，补齐） | 纵向步骤条、单步校验、回退保留数据、草稿、末步汇总+确认项 |
| 配置/分组表单 | `ConfigFormDemo.jsx` | 分组卡标题+说明、字段宽度档位、底部 ActionBar 经 Form 实例提交 |
| 对象详情 | `DetailDemo.jsx`（已有，接 `FlowActions`） | 标题旁状态标签、概览卡、分组描述列表、底部动作按钮组 |

看板页、公共页、快照横切模式使用频率低，暂不做样板，判别表里留一句话。

### 2 运行时检查（共 11 项，`shared/devcheck.js`，只在 dev 运行）

| # | 检查 | 判定方式 | 误报风险 |
|---|---|---|---|
| 1 | 一级页面出现页面级标题 | 一级路由下出现 `.page-title`、`h1` | 低 |
| 2 | 研发解释文字 | 可见文本匹配括号说明：`（…(公式\|自动\|触发\|后台\|复核\|口径\|系统)…）`、`说明：`、`角色职责`、`（必填）`、`（只读）`、`入口：`、`去向：` | 中，词表需在真实项目上校 |
| 3 | 写死颜色 | 元素 `style` 属性含 `#hex`、`rgb(` | 低 |
| 4 | 一视图多个主按钮 | 非弹层区域可见 `.ant-btn-primary` > 1 | 低 |
| 5 | 空值占位不统一 | 单元格文本为“未填写”“无”“-”或为空 | 低 |
| 6 | 横向溢出 | 1440 宽下 `document.documentElement.scrollWidth > clientWidth`；表格内容宽于容器但没有 `scroll` | 低 |
| 7 | 表头换行 | `th` 高度超过单行 | 低 |
| 8 | 筛选形态 | 搜索卡内筛选项 ≤4，或工具栏内筛选项 ≥5 | 低 |
| 9 | 禁用输入框冒充只读 | 详情类页面出现 `disabled` 输入控件 | 中 |
| 10 | 占位标题 | `document.title` 或 Brand 是“项目名称”“原型系统” | 低（项 1 落地后基本不会触发） |
| 11 | 锚点缺失或重复 | 页面内 `[data-field]`/`[data-operation]`/`[data-state]` 出现同页同名重复；Design 字段/操作在 DOM 里找不到同名锚点 | 中，依赖 Design 字段清单 |

图标库直引、外部 CSS 属于源码层，DOM 看不到。保留 `prototype-shared-guard.py` 里这两项，其余职责删掉。

### 3 靠判断（SKILL.md 常驻，共 9 条）

1. 只表达 Design 已定义的页面、字段、状态、角色、动作；不新增。
2. 数据范围、审批链、谁能删谁、跨组织可见、金额口径属于高影响，必须问用户（原 role-permission §六）。
3. `workflow.js` 的状态、动作、角色逐条来自 Design 状态机；写完先对照 Design 再写页面。
4. 先判页型，复制对应样板页再改；判别表见 page-types。
5. 页面文案是业务用户在生产系统里看到的话；不可见规则交给 prototypemark。
6. 每个可见按钮都要有可观察结果（弹层、校验、状态变化、列表变化、跳转、提示）；做不出就删。
7. 详情页只读，编辑走弹窗或抽屉；看板不下钻、图表不超过 4 个。
8. 低影响推断（菜单、按钮、字段可见性）在交付说明里列一张表，每行写 Design 依据。
9. 交付前用浏览器打开全部路由，切每个角色、每个“数据状态”各一次，console 零 error、零 warn。

### 删（不迁移）

| 内容 | 位置 | 理由 |
|---|---|---|
| 工程目录树、执行边界 | writing §1 | 模板自带 |
| `useHashRoute`、`App.jsx`、`routes.jsx` 完整实现和反模式 | shell.md 大部分 | 模板已实现；整份文件只需保留“菜单从 routes 派生”一句，可并入 SKILL.md 后删除文件 |
| 色值、间距、圆角、字阶、尺寸表 | visual-spec §1 | 主题文件和 global.css 是唯一数值入口，AI 只需“不写死色值”，已由检查 2-3 兜底 |
| 组件状态矩阵 | visual-spec §4 | 共享组件已实现 |
| 视觉自检清单 19 条 | visual-spec §5 | 多数在核对 AI 不会写的 token 值；剩余项已进 1/2 类 |
| `fixed: start/end` 的长篇解释 | page-types 让路 2、writing §4 | 一句“新代码写 start/end”即可 |
| 组件行为文件 | behavior 全篇 | 与 writing §3 重复；Portal、Drawer 规则在原型里极少命中 |
| “390px 不测”“返回 0 不代表通过”等反复声明 | 4 处 | 噪声 |
| 推断表模板、填写规则 | role-permission §四、§五 | 合并成第 3 类第 8 条 |

## 三、改完后的规模估计

| 文件 | 现在 | 改后 |
|---|---|---|
| SKILL.md | 137 | 约 70 |
| page-types.md | 220 | 约 40（判别表 + 样板路径） |
| writing.md | 177 | 约 40（组件清单 + workflow.js 用法） |
| visual-spec.md | 248 | 约 30（只留“改颜色怎么加 token”和图表） |
| role-permission.md | 96 | 0（并入 workflow.js 注释和 SKILL 第 2、8 条） |
| shell.md、behavior.md | 241 | 0 |
| 模板新增代码 | — | 约 400 行（workflow.js、FlowActions、BatchBar、QueryCard、devcheck、数据状态开关、3 张样板页） |
| Python 检查脚本 | 767 | 约 60（shared-guard 只留源码两项）；consistency-check 瘦身为锚点确定性校验 |

## 四、执行口径

1. **`prototype-consistency-check.py`（497 行）**：不再作为逐条语义核对工具。改成 `workflow.js` + 壳层自动锚点后，只保留“锚点名不在 Design 里”这一确定性校验，删掉需要 AI 逐条判断的两类输出。
2. **构建方案**：采用去构建（方案 A，预打包运行时 + 本地 Babel 写 JSX）。本表所有代码落点在该方案下成立；`shared-guard` 的“图标库直引”检查在 A 下失去意义，随脚本精简删除。
3. **devcheck 第 2 项词表**：执行阶段用租金清分、智慧停车区的历史原型跑一遍统计误报，按结果收窄词表后定稿（T-5 校准项，不阻塞立项）。
4. **下游 `spm-prototype-mark`**：用户已决定单独重构，本表及本轮迭代计划不处理其兼容。
