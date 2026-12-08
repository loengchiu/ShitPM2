# 纯原生轻原型模板

这是 `spm-prototype` 的默认工程模板。它不需要 React、Babel、Tailwind、Node 构建或 `node_modules`，页面模块直接由浏览器 ES 模块加载。

## 目录

| 路径 | 作用 |
|---|---|
| `index.html` | 静态入口、`#app` 挂载点、`file://` 中文提示 |
| `tokens.css` | 颜色、表面、文字、间距、圆角、阴影与 `--chart-1..8` 变量；默认字体优先 `LXGW Neo XiHei Screen Full`，再回退思源黑体与微软雅黑；含 `[data-mode="cockpit"]` 深色覆写 |
| `src/base.css` | 重置、中文排版、4 种导航壳层、表格、表单、原生弹层与 Toast |
| `src/app.js` | 应用入口 `mountApp()`、页签状态机、角色切换、离页守卫接线 |
| `src/shell.js` | `sidebar`、`topbar-switch-sidebar`、`topbar`、`cockpit` 四种壳层与语义属性 |
| `src/router.js` | `#/path?query` 解析、同路径 query 更新、`setLeaveChecker(fn)`、404 |
| `src/role.js` | `ROLES`、菜单与路由权限、403 视图 |
| `src/workflow.js` | `{ key: { label, states, actions } }` 状态机数据与原生动作执行 |
| `src/routes.js` | 路由表与 `pages` 页面模块映射 |
| `src/project.config.js` | 项目名、页脚、首页路径与角色 |
| `src/pages/home.js` | 极简欢迎占位页，业务项目替换 |
| `src/charts.js` | 按需离线 ECharts UMD 加载、主题变量读取、内联 SVG 辅助 |
| `src/devcheck.js` | 纯原生自检，只输出控制台告警 |
| `src/ui/` | 不超过 8 个无业务锚点的轻组件文件与说明；现有 `dialog`、`layout`、`notify`、`icons` 与 README |
| `src/ui/icons.js` | 41 个统一线框内联 SVG 图标；导出 `icon(name, { size, className })` 与 `ICON_NAMES`，零 CDN、无业务锚点 |
| `mark/` | 旁挂标注运行时、样式与空 `notes.md` |
| `原型工具.bat` | 本地预览与 Cloudflare 上传入口 |
| `public/favicon.svg` | 浏览器页签图标 |
| `.gitignore` | 本地预览与上传临时目录忽略规则 |

## 页面模块写法

页面模块导出 `mount(root, ctx)`，在 `root` 中写页面 HTML 并绑定事件；需要随 query 更新时再导出 `update(root, ctx)`。业务页面只写业务内容，不写 `data-page`：

```js
export function mount(root, ctx) {
  root.innerHTML = `
    <section data-mark-scope="筛选条件">
      <label for="keyword">订单编号</label>
      <input id="keyword" class="input" data-field="订单编号">
      <button type="button" class="btn" data-tone="primary" data-operation="查询">查询</button>
    </section>
  `;
}
```

## 原生契约

- 页面根节点的 `data-page`、`data-primary`、`data-mode` 只由 `src/app.js` 输出，页面模块不得手写。
- 业务页面手写 `data-field`、`data-operation`、`data-state`、`data-mark-scope`；同一 `[data-mark-scope]` 内同类交互锚点和表头锚点不重复。
- 四种壳层通过 `[data-shell]` 输出：`sidebar`、`topbar-switch-sidebar`、`topbar`、`cockpit`。
- 页签容器输出 `[data-tabs]`，当前页签输出 `[data-tab-active]`；最多 8 个，`sessionStorage` 刷新恢复，超出时优先淘汰最早的非固定且非当前页签。
- 角色切换触发器输出 `[data-role-switch]`，每个选项输出 `[data-role-option]`；权限外菜单和按钮直接隐藏，不渲染禁用态。
- 所有业务弹层使用原生 `<dialog role="dialog">`，同时具备 `[data-dialog-title]`、`[data-dialog-close]`、`[data-dialog-footer]`。
- 操作栏输出 `[data-page-action-bar]` 或 `[data-action-bar]`；表格滚动容器输出 `[data-table-scroll]`；行内操作输出 `[data-row-actions]`。

## 默认字体与图标

- 默认字体优先 `LXGW Neo XiHei Screen Full`、`LXGW Neo XiHei Screen`、`LXGW Neo XiHei`，再回退思源黑体 `Source Han Sans SC`、`Source Han Sans CN`、`Noto Sans SC`、`Noto Sans CJK SC` 与微软雅黑 `Microsoft YaHei`；数字与中文使用同一字体族，并启用 `font-variant-numeric: tabular-nums` 保证等宽对齐。
- 导航优先读取 `route.icon`；未配置时按 `mode` 与路径回退。页面内的 KPI、查询、新建、导出按钮和区块标题可直接调用 `icon()`；图标只做视觉提示，不输出业务锚点，不引外部 CDN。

## 离线 ECharts

基础模板不包含 `assets/echarts.min.js`。只有 BI 报表或驾驶舱页面需要交互图表时，才从 `templates/prototype-addons/charts/` 复制：

```text
output/prototype/assets/echarts.min.js
output/prototype/assets/LICENSE
output/prototype/assets/NOTICE
```

`src/charts.js` 用 `new URL('../assets/echarts.min.js', import.meta.url)` 动态注入 UMD 单文件，成功后读取 `globalThis.echarts`；同一页面会话只注入一次，不使用外部 CDN，也不使用 `import * as echarts`。

## 本地预览

双击 `原型工具.bat`，选择 `1. 本地预览`。不要直接双击 `index.html`：浏览器会拦截本地 ES 模块，页面只显示中文引导。上传 Cloudflare 仍通过同一个菜单的 `2. 上传到 Cloudflare`。
