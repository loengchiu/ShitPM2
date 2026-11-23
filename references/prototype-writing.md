# Prototype 写作与契约参考

## 零构建工程与唯一编辑源

复制 `$BUNDLE/templates/prototype/` 到 `output/prototype/`；工程采用零构建多文件 `.jsx` 运行时方案，无 `package.json`、`node_modules` 或 `dist/`，用户唯一入口为 `原型工具.bat`（`1. 本地预览` / `2. 上传到 Cloudflare`）。

- `vendor/`（`runtime.js` + `babel.min.js`）为预打包运行时，禁止手动修改；`src/` 为唯一业务编辑源。
- 业务页面放在 `src/modules/<模块>/*.jsx`；首次生成业务原型时清理 `src/modules/demo/` 及其样板路由。
- **配置文件契约**：
  - `src/project.config.js`：`name` 设为 Design 正式项目名称（自动同步到 `document.title` 与壳层 Brand，严禁「项目名称」「原型系统」占位）；`copyright` 保留页脚署名。
  - `src/routes.jsx`：登记全部路由 `{ path, title, component, menu, module, group, icon, roles, pinned }`；`title` 与 Design 页面名逐字一致；一级页面设 `menu: true`（菜单与分组自动从 `routes` 派生，无权限菜单整项隐藏不置灰），下钻内页设 `menu: false`，保留 `path: '*'` 的 `NotFound` 兜底。
  - `src/workflow.js`：逐条从 Design 状态机与权限矩阵录入 `states`（`{ label, color }`）与 `actions`（`{ key, label, operation, from, roles, primary, danger, confirm, disabledReason }`）；页面不手写状态色映射或 `if/else` 按钮显隐。
  - `src/shared/role.jsx`：定义 `ROLES`（来自 Design 角色），顶栏自动提供角色切换与「数据状态」（正常/空/加载/失败）切换器。

## 共享 UI、图标与图表导出

高频结构全部从 `../../shared/ui` 导入，图标直接从 `@ant-design/icons` 按官方名导入（运行时全量提供），不重复封装局部组件或引入其他图标库：

- **上下文与反馈**：`useRole()`、`useDataState()`、`useWorkflows()`、`useShell()`、`useFeedback()`（含 `message`、`modal`、`notification`、`confirmDanger`；禁止调用原生 `window.alert` / `window.confirm`）。
- **页面与表单容器**：`PageHeader`（仅内页）、`SectionCard`（`title`/`count`/`extra`/`stateful`）、`MetricCard`、`Toolbar`、`QueryCard`（`items`/`defaultCollapsed`/`visibleCount`/`onSearch`/`onReset`）、`FormSection`（Modal/Drawer 内表单亦须包裹以继承锚点与布局）、`ActionBar`、`PageFooter`、`EmptyState`。
- **数据与状态动作**：`DataTable`（内置中文分页总条数、`—` 空值、横向滚动与 `scopeHint={{ [roleKey]: '...' }}`；列支持 `valueType: 'money' | 'number' | 'text' | 'status'`、`flow`、`field`、`fixed: 'start' | 'end'`）、`DetailList`（`items` 支持 `roles`/`span`/`field`，`variant: 'pair' | 'text'`，空值回退 `—`）、`StatusTag`（`flow` + `state`）、`FlowActions`（无权限不渲染、前置状态不满足 `disabled` + 悬浮 `disabledReason`）、`BatchBar`、`RowActions`（`≤3` 平铺、`>3` 自动收纳「更多」）、`IconButton`。
- **图表与 Hash 路由**：`Chart`、`chartPalette`、`chartAxis`（来自 `../../shared/ui` 或 `../../shared/charts/Chart.jsx`，自动响应四态）；跳转与传参使用 `navigate('/path?k=v')` 及页面 props `query`（`URLSearchParams`），同一路径 `query` 变更须驱动页面同步更新。
- **表单校验与日期**：Form 控件须配稳定 `name` 与 `rules`；`DatePicker`/`RangePicker` 与字符串状态间须双向转换；禁止用「（必填）」「（只读）」括号文字或禁用输入框代替控件语义。

## 四类 DOM 锚点契约（唯一权威定义）

四类锚点全部由壳层与共享组件自动输出，供下游检查与旁挂标注按名匹配：

- `data-page`（及 `data-primary`）：壳层按 `route.title` 与 `Boolean(route.menu)` 自动输出在页面根节点，每页唯一且与 Design 页面名同名。
- `data-field`：`DataTable`（列头及单元格，优先级 `col.field ?? col.dataIndex ?? col.title`）、`DetailList`（`item.field ?? item.label`）、`FormSection`/`QueryCard`/`Toolbar` 内 `Form.Item`（`props.field ?? props.label`）自动输出；**当表格列 `dataIndex` 为英文键名而 Design 字段为中文时，列定义必须显式写 `field: '<Design字段名>'`**。
- `data-operation`：`FlowActions`、`BatchBar`、`RowActions`、`ActionBar`、`PageHeader`、`SectionCard`/`Toolbar` extra 按钮自动输出（优先级 `action.operation ?? action.label` 或按钮文本；装饰/折叠等非业务动作标 `data-ignore-anchor="true"`）。
- `data-state`：`StatusTag` 自动输出当前状态值。
- **硬禁止**：业务页面 JSX（`src/modules/`）**严禁手写 `data-page`、`data-field`、`data-operation`、`data-state`**，避免与共享组件自动输出的锚点冲突或重复。

## 运行时自检与一致性核对

- `src/shared/devcheck.js` 在本地预览（`localhost`/`127.0.0.1` 或 `?devcheck=1`）自动启用 11 项 DOM 检查（一级页标题、研发解释文字、写死颜色、多主按钮、空值不统一、横向溢出、表头换行、筛选形态、详情禁用框、占位标题、锚点缺失/重复）与原生弹窗拦截；线上托管默认静默。
- 交付前运行 `python $BUNDLE/scripts/python/prototype-consistency-check.py --project-root .`（比对 `routes.jsx` 与 `workflow.js` 是否落在已验证 Design Index 授权集合内），并在浏览器中逐页切换角色与四种「数据状态」复核覆盖与交互；脚本退出 `0` 不替代人工语义核对。
