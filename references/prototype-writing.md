# Prototype 写作与契约参考

## 零构建工程与唯一编辑源

复制 `$BUNDLE/templates/prototype/` 到 `output/prototype/`；工程采用零构建多文件 `.jsx` 运行时方案，无 `package.json`、`node_modules` 或 `dist/`，用户唯一入口为 `原型工具.bat`（`1. 本地预览` / `2. 上传到 Cloudflare`）。

- `vendor/`（`runtime.js` + `babel.min.js`）为预打包运行时，禁止手动修改；`src/` 为唯一业务编辑源。共享组件与 `theme/` 只在模板仓库维护，维护后须重跑 `node $BUNDLE/scripts/prototype-runtime-builder/build.mjs` 重建 `runtime.js`，否则浏览器仍加载旧组件。
- **锁定壳层基建**：`index.html`、`src/App.jsx`、`src/main.jsx`、`src/styles/global.css`、`src/shared/ui/`、`src/shared/devcheck.js`、`src/shared/useHashRoute.js` 由模板统一维护，业务项目禁止修改。
- 业务页面放在 `src/modules/<模块>/*.jsx`；首次生成业务原型时清理 `src/modules/demo/` 及其样板路由。
- **配置文件契约**：
  - `src/project.config.js`：`name` 设为 Design 正式项目名称（自动同步到 `document.title` 与壳层 Brand，严禁「项目名称」「原型系统」占位）；`copyright` 保留页脚署名。
  - `src/routes.jsx`：登记全部路由 `{ path, title, component, menu, module, group, icon, roles, pinned }`；`title` 与 Design 页面名逐字一致；一级页面设 `menu: true`（菜单与分组自动从 `routes` 派生，无权限菜单与模块整项隐藏不置灰，切换角色自动清理无权限页签、直达受限路由由壳层拦截 403），下钻内页设 `menu: false`（不进入页签栏），保留 `path: '*'` 的 `NotFound` 兜底；Design 无首页时无需注册 `/` 路由，壳层自动跳至首个有权限一级页。
  - `src/workflow.js`：逐条从 Design 状态机与权限矩阵录入 `states`（`{ label, color }`）与 `actions`（`{ key, label, operation, from, roles, primary, danger, confirm, hideWhenDisallowed, disabledReason }`）；需弹出意见/表单再确认的危险动作配 `confirm: false`；页面不手写状态色映射、`if/else` 按钮显隐或以 URL `?mode=` 代替状态机与权限判断。
  - `src/shared/role.jsx`：定义 `ROLES`（来自 Design 角色，可带 `scope` / `region` / `serviceArea` 供业务取数差异），顶栏用户信息下拉提供角色切换；顶栏不再提供「数据状态」入口（已取消四态演示）。

## 共享 UI、图标与图表导出

高频结构全部从 `../../shared/ui` 导入，图标直接从 `@ant-design/icons` 按官方名导入（运行时全量提供），不重复封装局部组件或引入其他图标库：

- **上下文与反馈**：`useRole()`、`useWorkflows()`、`useShell()`、`useDirtyGuard(dirty, message)`（编辑未保存切页确认，禁止自造守卫 Provider）、`useFeedback()`（含 `message`、`modal`、`notification`、`confirmDanger`；禁止调用原生 `window.alert` / `window.confirm`）。
- **页面与表单容器**：`PageHeader`（仅内页）、`SectionCard`（`title`/`count`/`extra`/`loading`）、`MetricCard`、`Toolbar`（支持 `onSearch`/`onReset`/`primary` 渲染行内重置/查询按钮，禁止放置无提交按钮的死表单）、`QueryCard`（`items`/`defaultCollapsed`/`visibleCount`/`onSearch`/`onReset`）、`FormSection`（默认带卡框；Modal/Drawer 内传 `card={false}` 去嵌套框并保留锚点；单字段独立卡片用 `<Form.Item name="..." field="字段名">` 省去与卡头重复的 `label`）、`ActionBar`、`PageFooter`、`EmptyState`。
- **数据与状态动作**：`DataTable`（默认 `scroll={{ x: 'max-content' }}`，禁止为宽表写死更小像素 `scroll.x` 挤折中文；内置分页总条数、`—` 空值与 `scopeHint={{ [roleKey]: '...' }}`；列支持 `valueType: 'money' | 'number' | 'percent' | 'text' | 'status'`、`flow`、`field`、`fixed: 'start' | 'end'`，空值数据传 `null`/`undefined`/`''` 不传 `'-'`）、`DetailList`（`title`/`extra` 渲染在 `Card` 头上，Modal/Drawer 内传 `card={false}`，`items` 支持 `roles`/`span`/`field`，`variant: 'pair' | 'text'`，空值回退 `—`）、`StatusTag`（`flow` + `state`）、`FlowActions`（无权限不渲染、前置状态不满足 `disabled` + 悬浮 `disabledReason`）、`BatchBar`、`RowActions`（`≤3` 平铺、`>3` 自动收纳「更多」）、`IconButton`。
- **图表与 Hash 路由**：`Chart`、`chartPalette`、`chartAxis`（来自 `../../shared/ui` 或 `../../shared/charts/Chart.jsx`，色板读 `theme/vben.js`）；跳转与传参使用 `navigate('/path?k=v')` 及页面 props `query`（`URLSearchParams`），同一路径 `query` 变更须驱动页面同步更新。
- **表单校验与日期**：Form 控件须配稳定 `name` 与 `rules`；`DatePicker`/`RangePicker` 与字符串状态间须双向转换；禁止用「（必填）」「（只读）」括号文字或禁用输入框代替控件语义。

## 四类 DOM 锚点契约（唯一权威定义）

四类锚点全部由壳层与共享组件自动输出，供下游检查与旁挂标注按名匹配：

- `data-page`（及 `data-primary`）：壳层按 `route.title` 与 `Boolean(route.menu)` 自动输出在页面根节点，每页唯一且与 Design 页面名同名。
- `data-field`：`DataTable`（列头及单元格，优先级 `col.field ?? col.dataIndex ?? col.title`）、`DetailList`（`item.field ?? item.label`）、`FormSection`/`QueryCard`/`Toolbar` 内 `Form.Item`（`props.field ?? props.label`）自动输出；**当表格列 `dataIndex` 为英文键名而 Design 字段为中文时，列定义必须显式写 `field: '<Design字段名>'`**。
- `data-operation`：`FlowActions`、`BatchBar`、`RowActions`、`ActionBar`、`PageHeader`、`SectionCard`/`Toolbar` extra 按钮自动输出（优先级 `action.operation ?? action.label` 或按钮文本；装饰/折叠等非业务动作标 `data-ignore-anchor="true"`）。
- `data-state`：`StatusTag` 自动输出当前状态值。
- **硬禁止**：业务页面 JSX（`src/modules/`）**严禁手写 `data-page`、`data-field`、`data-operation`、`data-state`**（`prototype-consistency-check.py` 会按 `manual_dom_anchor` 阻断），避免与共享组件自动输出的锚点冲突或重复。

## 运行时自检与一致性核对

- `src/shared/devcheck.js` 在本地预览（`localhost`/`127.0.0.1` 或 `?devcheck=1`）自动启用 12 项 DOM 检查（一级页标题、研发解释文字、写死颜色、多主按钮、空值不统一、横向溢出、表头换行、表体短值折行、筛选形态、详情禁用框、占位标题、锚点缺失/重复）与原生弹窗拦截；线上托管默认静默。
- 交付前运行 `python $BUNDLE/scripts/python/prototype-consistency-check.py --project-root .`（比对 `routes.jsx`、`workflow.js` 与 `src/modules/` 手写锚点），并在浏览器中逐页（含 Modal/Drawer）切换角色复核覆盖与交互；脚本退出 `0` 不替代人工语义核对。
- 浏览器巡检可运行 `node $BUNDLE/scripts/prototype-inspect.mjs --project-root .` 自动托管本地只读服务并遍历全部路由、全部角色、安全弹层、`devcheck.js` 与布局探针（页脚重叠、操作栏对齐、按钮折行、区块间距、弹层嵌套框/溢出/表头折行）；破坏性状态流转、表单校验与主观视觉仍需定点交互与截图复核。
