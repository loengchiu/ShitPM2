---
name: spm-prototype
description: "Prototype 生成与修改：根据 Design 事实闭包创建或更新零构建 React 19 + shadcn/Radix 交互原型。触发于生成原型或修改原型；不用于独立审查原型（使用 spm-prototype-review）。"
---

## 运行前提

从系统 prompt 读取 `ShitPM bundle root:`，记为 `$BUNDLE`。项目文件使用当前项目根目录；规则、模板和脚本使用 `$BUNDLE/`。

Prototype 是 Design 的直接下游，采用零构建 React 19 + shadcn/Radix + Tailwind 浏览器运行时模板（视觉数值与规则见 `$BUNDLE/references/prototype-visual-spec.md` 与 `output/prototype/.interface-design/system.md`）：
- 设计地图、设计集清单和模块 Design 事实闭包是唯一输入（PRD 仅辅助对照，冲突以 Design 为准）。
- `output/prototype/src/` 是唯一业务编辑源，无需 `node_modules` 或构建步骤；业务原型仅允许编辑 `src/project.config.js`、`src/shared/role.jsx`、`src/workflow.js`、`src/routes.jsx`、`src/modules/` 与 `.interface-design/system.md`，**严禁修改 `vendor/`、`index.html`、`src/App.jsx`、`src/main.jsx`、`src/styles/global.css`、`src/shared/ui/`、`src/shared/devcheck.js`、`src/shared/useHashRoute.js`、`src/theme/tokens.js` 模板壳层基建**。
- 用户入口只有 `output/prototype/原型工具.bat`（1. 本地预览 / 2. 上传 Cloudflare）。

## 9 条核心判断规则

1. 只表达 Design 已定义的页面、字段、状态、角色、动作；不新增未定义事实。
2. 数据范围、审批链、谁能删谁、跨组织可见、金额口径属于高影响，必须问用户，不得静默拍板；数据范围差异默认不额外渲染区域提示条，以角色切换实测数据差异为准。
3. `src/workflow.js` 的状态、动作、角色逐条来自 Design 状态机；流转动作走 `FlowActions`（需先录入驳回原因或审核意见再执行的危险动作在 `workflow.js` 配 `confirm: false`），禁止用 URL `?mode=` 决定状态机或权限。流程键映射按 `$BUNDLE/references/prototype-writing.md` 执行：`label` 等于 Design `所属对象`，同名对象跨模块用可选 `module` 消歧；`states` 键逐字复用英文键，`actions[].label` 逐字复用流转表动作名；通用界面动作白名单为 `查询 / 重置 / 返回 / 取消 / 保存 / 查看 / 新建 / 编辑 / 导出`，不参与逐字校验。
4. 写页面前先按 `$BUNDLE/references/prototype-visual-craft.md`「页面设计判断」填四项（场景、骨架、区块分配、动作），再按 `$BUNDLE/references/prototype-page-types.md` 判断页型、挑选组件组合；`templates/prototype/examples/` 下的示例页只作组件组合参考，禁止整页复制为输出。查不到组件才翻 68 件基础件详表，组件名以 `src/shared/ui/manifest.js` 为准。详情页只读用 `DetailList`；审核类详情页用 `SplitWorkbench` 分主区、侧区，档案类详情页保持单列 `DetailList`；Modal/Drawer 内用 `DetailList card={false}` 与 `FormSection card={false}`；看板不下钻、图表不超过 4 个。
5. 表格列声明 `valueType`（`money`/`number`/`percent`/`text`/`status`）并保留默认横向滚动防中文折行；空值传 `null`/`undefined`/`''`（不传 `'-'`）；单字段独立卡片用 `Form.Item field="..."` 省略重复 `label`；编辑未保存离页守卫用 `useDirtyGuard()`。
6. 页面文案是业务用户在生产系统里看到的话（禁止公式、触发时机、后台说明、解释性括号或未定义 CSS 变量）；不可见规则交给 `spm-prototype-mark`。
7. 每个可见按钮都要有可观察结果（弹层、校验、状态变化、列表变化、跳转、提示）；做不出就删；`src/modules/` JSX 严禁手写 `data-page`/`data-field`/`data-operation`/`data-state`。
8. 低影响推断（菜单归组、按钮位置、字段可见性）在交付说明里列一张表，每行写 Design 依据。
9. 交付前用浏览器打开全部路由、关键弹窗/抽屉并切换每个角色（含无 `/` 路由时的默认首跳）；空数据与加载态由数据本身与组件 `loading` 表达；console 零 error、本地预览无 `devcheck.js` 告警。

## 组件契约（旧名同属性，不得改名）

| 组件 | 关键属性 |
|---|---|
| `PageHeader` | `prefix` / `title` / `subtitle` / `onBack` / `actions`；`menu: true` 页面返回 null |
| `SectionCard` | `title` / `count` / `extra` / `loading` |
| `MetricCard` | `title` / `value` / `suffix` / `trend` / `trendLabel` / `icon` |
| `Toolbar` | `children` / `actions` / `onSearch` / `onReset` / `searchText` / `resetText` / `primary` / `title` |
| `QueryCard` | `form` / `items` / `children` / `defaultCollapsed` / `visibleCount` / `initialValues` / `onSearch` / `onReset` / `title` |
| `DataTable` | 列：`key`/`dataIndex`/`field`/`title`/`children`/`render`/`width`/`align`/`ellipsis`/`isAction`/`valueType`/`flow`/`fixed`；表：`dataSource`/`rowKey`/`loading`/`pagination`/`rowSelection`/`scroll` |
| `DetailList` | `title`/`extra`/`items[].field/span/roles`/`variant`/`column`/`card`/`loading`/`emptyDisplay`/`emptyText` |
| `StatusTag` | `flow`/`state`/`status`/`text`/`color`，读 `workflow.js` |
| `FlowActions` | `flow`/`record`/`statusKey`/`onAction`/`handlers`/`size`/`showWhenDisallowed`（默认隐藏当前状态不可执行的动作） |
| `SplitWorkbench` | `main`/`side`/`mainSize`/`minMainSize`/`minSideSize`/`stackAt`/`gap`/`className`；审核类详情页主区 + 侧区 |
| `BatchBar` | `selectedCount`/`onClear`/`actions`（`clearAfter`） |
| `RowActions` | `items`（`roles`/`onClick`/`confirm`）/`maxVisible=3` |
| `IconButton` | `icon`/`danger`/`loading`/`disabled`/`ariaLabel`/`operation` |
| `FormSection` | `title`/`extra`/`card`/`children` |
| `ActionBar` | `actions`/`children`/`footer`，吸底上边框 |
| `EmptyState` | `icon`/`title`/`description`/`action`/`compact` |
| `PageFooter` | `text`，默认 `projectConfig.copyright` |

hook：`useRole()` 直接返回角色对象；`useShell()` 返回 `{ isPrimaryPage, route, projectConfig, navigate, homePath, registerLeaveGuard, setRole }`；`useWorkflows()` 返回 workflows 对象；`useFeedback()` 返回 `{ message, modal, notification, confirmDanger }`；`useDirtyGuard(dirty, message)` 返回 `{ requestNavigation }`。

## 页面骨架与视觉入口

- 菜单页不渲染标题；内页有标题 + 返回。页面不强制固定骨架，区块顺序与操作位置由本页主任务与内容决定；页面级操作按页型放置：列表页放卡片头部右上（shadcn `CardAction`），多步骤长流程表单才用底部 `ActionBar`；页签栏与页脚是公司壳层，不是每页必带版式。
- 字号只出现 `12/13/14/16/18/20/24`（`18` 仅官方 `dialog` / `alert-dialog` / `empty` 标题）；圆角走 `--radius` 推导的 `6/8/10/14`，不写硬编码；页面不写死 hex。
- 写页面前读 `output/prototype/.interface-design/system.md`；数值与 `$BUNDLE/references/prototype-visual-spec.md` 一致。

## 执行流程

1. 运行 `python $BUNDLE/scripts/python/stage-context.py --project-root .`，确认 `design_change.active` 不为 `true`；并发读取设计地图、设计集清单与目标模块 Design 事实闭包（修改原型时同时读取现有 `output/prototype/` 与 `prototype-feedback.md`）。
2. 读取 `$BUNDLE/references/prototype-page-types.md`、`$BUNDLE/references/prototype-writing.md`、`$BUNDLE/references/prototype-visual-spec.md` 与 `output/prototype/.interface-design/system.md`；生成或重排页面前读 `$BUNDLE/references/prototype-visual-craft.md`。
3. **首次生成**：复制 `$BUNDLE/templates/prototype/` 到 `output/prototype/`（复制后删除 `examples/`，模板只交付壳层与共享 UI，示例页不进入项目；非空且缺 `index.html` 与 `src/` 时停止确认）；按 F-7 样式写真实项目名到 `src/project.config.js`；配置 `src/shared/role.jsx`、`src/workflow.js`、`src/routes.jsx`、`.interface-design/system.md`；每页先填页面设计判断卡，再据页型挑选组件组合创建 `src/modules/<模块>/*.jsx`，不复制示例页整页结构；需上传 Cloudflare 时在用户确认项目名后生成 `wrangler.toml`。
4. **修改已有原型**：确认 `index.html`、`vendor/runtime.js`、`src/` 存在，只改业务源码（不修改模板壳层基建）；表现问题只改原型，语义问题转 Design/Fix。
5. **验收**：先运行 `python $BUNDLE/scripts/python/prototype-consistency-check.py --project-root .`（1 修冲突，2 停止），再运行 `node $BUNDLE/scripts/prototype-inspect.mjs --project-root .`（含 `visual` 段）；`issues` 为空时按页型最多抽看 3 张图，非空时只看报错图；破坏性动作、表单校验与离页守卫定点验证；更新 `.workflow/status.json` 的 `current_stage=prototype`，运行 `design-set.py record-inputs`。

## 边界与下游

- 发现活动 Design 事务、清单不可读、运行包缺失或无法消除的运行时错误时立即停止报告；不把静态检查或巡检脚本返回 `0` 写成业务语义或主观视觉通过。
- 独立审查使用 `spm-prototype-review`；不可见规则标注按需使用 `spm-prototype-mark`。
