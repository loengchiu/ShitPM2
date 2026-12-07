# Prototype 写作与契约参考

## 零构建工程与唯一编辑源

复制 `$BUNDLE/templates/prototype/` 到 `output/prototype/`；工程采用零构建多文件 `.jsx` 运行时（React 19 + shadcn/Radix + Tailwind 浏览器运行时），无 `package.json`、`node_modules` 或 `dist/`，唯一入口为 `原型工具.bat`。

- `vendor/`（`runtime.js` + `tailwind-browser.js` + `babel.min.js`）为预打包运行时，禁止手改；`src/` 为唯一业务编辑源。
- **锁定壳层基建**：`index.html`、`src/App.jsx`、`src/main.jsx`、`src/styles/global.css`、`src/shared/ui/`、`src/shared/devcheck.js`、`src/shared/useHashRoute.js`、`src/theme/tokens.js` 由模板维护，业务项目禁止修改。
- 业务页面放在 `src/modules/<模块>/*.jsx`。
- 配置文件契约：
  - `src/project.config.js`：`name` 为 Design 正式项目名（同步 `document.title` 与壳层 Brand，禁止「项目名称」「原型系统」）；`copyright` 保留页脚署名。
  - `src/routes.jsx`：登记 `{ path, title, component, menu, module, parent, icon, roles, pinned }`；`title` 与 Design 页面名逐字一致；一级页 `menu: true`，下钻内页 `menu: false`；保留 `path: '*'` 兜底；Design 无首页时不注册 `/`。
  - `src/workflow.js`：`states`（`{ label, tone }`）与 `actions`（`{ key, label, from, roles, primary, danger, confirm, disabledReason }`）逐条来自 Design；页面不写状态色映射与 `if/else` 按钮显隐。
    - 每个 flow 的 `label` 等于 Design 的 `所属对象`。同一对象在多个模块出现同名时，用可选 `module` 字段写 Design 模块名消歧；新 8+7 项目必须保证 `label` 在项目内唯一或有 `module`。
    - `states` 的键逐字复用状态清单的 `英文键`；`actions[].label` 逐字复用流转表的 `动作名`，禁止缩写、调换词序或省略括号说明。通用界面动作白名单为 `查询 / 重置 / 返回 / 取消 / 保存 / 查看 / 新建 / 编辑 / 导出`，这些动作不属于状态机动作，不参与逐字校验。
    - 同一对象的多个状态机合并成一个比较集合；一个 flow 只能映射一个对象，多个对象共用流程时拆成多个 flow。
  - `src/shared/role.jsx`：`ROLES` 来自 Design；`useRole()` 直接返回角色对象。

## 页型 → 组件组合（常驻表，先查这里）

写页面前先按 `references/prototype-visual-craft.md`「页面设计判断」填四项判断，再据 `references/prototype-page-types.md` 判页型、选组件。下表给能力组合，不是固定版式；`templates/prototype/examples/` 只作组件组合参考，禁止整页复制为输出。

| 页型 | 必用业务组件 | 推荐基础件 | 禁止 |
|---|---|---|---|
| 标准查询表格 | `QueryCard` + `SectionCard` + `DataTable`（新建/导出放卡片头部右上） | `Input`、`Select`、`Button` | 页面手写 `<table>`、页面操作压到底部横条 |
| 轻量工具栏表格 | `Toolbar` + `SectionCard` + `DataTable` | `Input`、`Tabs` | 筛选项 ≥5 仍用 Toolbar |
| 批量操作表格 | `DataTable(rowSelection)` + `BatchBar` | `Checkbox`、`AlertDialog` | 无选中仍常驻批量条 |
| 多步骤表单 | `PageHeader` + `FormSection` + `ActionBar` | `Form`、`Steps`、`useDirtyGuard` | 单页塞 3 个以上主按钮 |
| 配置分组表单 | `PageHeader` + 多个 `FormSection` + `ActionBar` | `Form`、`Switch`、`Radio`、`Tabs` | 无保存入口 |
| 对象详情 | 审核类：`PageHeader` + `SplitWorkbench`（主区证据 + 侧区审核台）+ `FlowActions`；档案类：`PageHeader` + `DetailList` | `StatusTag`、`Card` | 用禁用输入框展示只读 |
| 看板 | `MetricCard` + `SectionCard` + `Chart` | `Badge` | 图表超过 4 个、看板下钻 |

查不到时按 `primitives/<name>.jsx` 直引，组件名以 `src/shared/ui/manifest.js` 为准。

## 共享 UI 导出分层

- `src/shared/ui/index.jsx` 只具名导出 39 项：17 个业务组件、5 个 hook、7 个 helper、10 个高频基础件（`Button`/`Input`/`Select`/`Card`/`Badge`/`Label`/`Table`/`Dialog`/`Tabs`/`Tooltip`）。禁止 `export *`。
- 其余基础件按 `../../shared/ui/primitives/<name>.jsx` 直引；`primitives/` 内部互相引用只用相对路径。
- 组件库已覆盖 65 个 shadcn 组件 + `result` / `upload` + `toaster`；页面里不手写基础控件，缺件先登记 `manifest.js` 再补。

## 业务组件与 hook（同名同属性，新增件同样遵循）

`PageHeader`、`SectionCard`、`MetricCard`、`Toolbar`、`QueryCard`、`DataTable`、`DetailList`、`SplitWorkbench`、`StatusTag`、`FlowActions`、`BatchBar`、`RowActions`、`IconButton`、`FormSection`、`ActionBar`、`EmptyState`、`PageFooter`；`useRole`、`useShell`、`useFeedback`、`useDirtyGuard`、`useWorkflows`。属性表见 `skills/spm-prototype/SKILL.md` 与 `manifest.js`。

## 图标、图表与表单

- 图标只用 `lucide-react`（如 `ReceiptText`、`Plus`、`Download`），不引入其他图标库。
- 图表统一 `Chart` + `chartPalette` + `chartAxis`（来自 `../../shared/ui` 或 `../../shared/charts/Chart.jsx`），色板取 CSS 变量，页面不写 hex。
- 表单用 `src/shared/ui/form.jsx` 兼容层：`<Form form={form} layout="vertical" initialValues>`、`<Form.Item name label field rules valuePropName>`；控件 `Input`/`Input.TextArea`/`InputNumber`/`SelectControl`/`DatePicker`/`RangePicker`/`Radio`/`Switch`/`Checkbox`；`DatePicker picker="month"` 值为 `YYYY-MM`。

## DOM 锚点契约（唯一权威定义）

- `data-page` + `data-primary`：由 `src/App.jsx` 页签容器输出，值取 `route.title`；非激活页签用 `data-page-inactive`，同一时刻只有 1 个 `[data-page]`。
- `data-field`：`DataTable` 列头/单元格、`DetailList`、`Form.Item` 自动输出（`field ?? dataIndex ?? label`）；表格英文 `dataIndex` 必须显式写中文 `field`。
- `data-operation`：所有业务按钮由组件自动输出（`operation ?? label ?? 文本`）。
- `data-state`：`StatusTag` 输出状态中文名。
- `data-mark-scope`：`SectionCard` / `FormSection` / `DetailList` / `QueryCard` / `Toolbar` / 弹层按区块标题输出，供标注浮窗匹配同名区块。
- `data-role-switch` / `data-role-option`：顶栏角色切换触发器与选项。
- **硬禁止**：`src/modules/` 严禁手写上述 `data-*` 锚点，`prototype-consistency-check.py` 会以 `manual_dom_anchor` 阻断。

## 自检与一致性

- `src/shared/devcheck.js` 在本地预览启用 12 项检查与原生弹窗拦截；线上静默。
- 交付前运行 `python $BUNDLE/scripts/python/prototype-consistency-check.py --project-root .`，再运行 `node $BUNDLE/scripts/prototype-inspect.mjs --project-root .`；脚本退出 `0` 不替代人工语义核对。
