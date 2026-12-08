# 原型写作与契约参考

## 目录

- 输入与顺序
- 工程与文件边界
- 页面模块契约
- 路由与壳层
- 页签、路由与离页守卫
- 角色、状态机与动作
- 图表双轨
- DOM 锚点契约
- 自检与交付
- D-5 边界

## 输入与顺序

原型是 Design 的直接下游。开始写页面前，按以下顺序读取：

1. `output/design/设计地图.md`、`output/design/设计集清单.json` 与目标模块的 `模块设计/*.md`，确认页面、字段、状态、角色、动作与数据范围。
2. `output/design/体验指南/DESIGN.md`，它是生成前唯一风格输入：颜色、表面阶梯、字体字号、行高、间距圆角、组件外观、图表色板与局部模式覆写都以它为准。
3. `output/design/体验指南/页面布局方案.md`，它给每页的界面模式、壳层、唯一焦点、动线、非对称配比、表面阶梯、图表策略与信息合并方式。
4. 按任务用 `context-pack.py --stage prototype` 装载短卡。通常先装 `layout` 与 `hierarchy`，再按页面模式补 `surfaces`、`navigation`、`actions-and-forms`、`data-and-charts` 或 `polish-and-review`。

PRD 只作冲突参考，冲突时以 Design 为准。High-impact 未决事实不能被原型静默拍板。

## 工程与文件边界

首次生成时把 `$BUNDLE/templates/prototype/` 复制到 `output/prototype/`。工程是零构建、零 React、零 Babel、零 Tailwind、零 `vendor/`、零 `.jsx`、零外部 CDN 的纯原生 ES 模块工程。

| 文件 | 职责 |
|---|---|
| `index.html` | 静态入口、`#app` 挂载点、`file://` 中文提示、外部 CSS/脚本引用 |
| `tokens.css` | 原型唯一视觉变量源；落实 `DESIGN.md`，含 `[data-mode="cockpit"]` 深色覆写与 `--chart-1..8` |
| `src/base.css` | 重置、中文排版、四种导航壳层、表格、表单、原生 `<dialog>`、Toast 与基础版面 |
| `src/app.js` | `mountApp()`、页签状态机、角色切换、403/404、`data-page`/`data-primary`/`data-mode` 唯一输出 |
| `src/shell.js` | 四种导航壳层与语义属性 |
| `src/router.js` | `#/path?query`、同路径 query 更新、`setLeaveChecker(fn)`、`beforeunload` 互补、404 |
| `src/role.js` | 角色、菜单可见性、路由访问与 403 视图 |
| `src/workflow.js` | `{ key: { label, states, actions } }` 状态机数据与原生动作执行 |
| `src/routes.js` | 路由表与 `pages` 页面模块映射 |
| `src/project.config.js` | 项目名、短名、页脚、首页路径、默认壳层与角色 |
| `src/pages/home.js` | 极简欢迎占位页，业务项目替换 |
| `src/charts.js` | 离线 ECharts UMD 按需加载、主题读取、内联 SVG 辅助 |
| `src/devcheck.js` | 浏览器本地自检；只输出控制台告警，不阻断渲染 |
| `src/ui/` | 不超过 8 个无业务锚点的轻组件文件与 `README.md`；含 `icons.js` 内联 SVG 图标库 |
| `mark/` | 旁挂标注运行时、样式和 `notes.md` |
| `原型工具.bat` | 本地预览与 Cloudflare 上传入口 |
| `public/favicon.svg`、`.gitignore` | 页签图标与忽略规则 |

不得把 ECharts 默认放进基础模板；只有 BI 或驾驶舱页面需要交互图表时才复制 `templates/prototype-addons/charts/` 中的 `echarts.min.js`、`LICENSE`、`NOTICE` 到 `output/prototype/assets/`。

`src/ui/icons.js` 提供 35～45 个统一线框内联 SVG 图标，导出 `icon(name, { size, className })` 与 `ICON_NAMES`。图标统一 `viewBox="0 0 20 20"`、`currentColor`、`1.75` 描边，零 CDN，且不输出任何业务锚点。导航优先读取 `route.icon`；页面 KPI、查询、新建、导出按钮和区块标题可直接调用 `icon()`。默认字体优先 `LXGW Neo XiHei Screen Full`，再回退思源黑体与微软雅黑，数字使用同一字体族并启用 `font-variant-numeric: tabular-nums`。

## 页面模块契约

页面模块位于 `src/pages/`，默认导出或具名导出 `mount(root, ctx)`：

```js
export function mount(root, ctx) {
  root.innerHTML = `
    <section class="section" data-mark-scope="筛选条件">
      <label for="orderNo">订单编号</label>
      <input id="orderNo" class="input" data-field="订单编号">
      <button class="btn" data-tone="primary" data-operation="查询">查询</button>
    </section>
  `;
  root.querySelector('[data-operation="查询"]').addEventListener('click', () => {
    ctx.refresh();
  });
}
```

- `root` 是页面正文容器，不是页面根节点。页面根节点的 `data-page`、`data-primary`、`data-mode` 只由 `src/app.js` 输出，页面模块禁止手写。
- `ctx` 提供 `route`、`search`、`role`、`roles`、`navigate(path)`、`setLeaveChecker(fn)`、`notify`、`confirmDialog`、`openModal`、`workflows`、`isActive()`、`getSearch()`、`getRole()` 与 `refresh()`。
- 需要随 query 变化更新时导出 `update(root, ctx)`；需要重新显示后调整图表尺寸时导出 `activate(root, ctx)`。
- 页面模块只写业务内容与业务事件，不在 `src/ui/` 中藏业务锚点，也不把整页封装成可复用组件。

## 路由与壳层

`src/routes.js` 的路由条目：

```js
{
  path: '/orders',
  title: '订单审核',
  page: 'orders',
  menu: true,
  module: '订单管理',
  parent: null,
  roles: ['admin'],
  pinned: true,
  mode: 'operate',
  icon: 'orders',
  shell: 'sidebar'
}
```

- `page` 是 `pages` 映射中的模块名，不使用 JSX 组件。
- `mode` 取 `operate`、`bi`、`cockpit`；`shell` 取 `sidebar`、`topbar-switch-sidebar`、`topbar`、`cockpit`。
- `icon` 可选，取 `src/ui/icons.js` 的 `ICON_NAMES`；未配置时壳层按 `mode` 与路径回退。
- `menu: true` 的条目出现在导航；`pinned: true` 的条目作为固定首页页签；`path: '*'` 只用于 404 兜底。

四种壳层：

| `data-shell` | 使用场景 | 一级页标题 |
|---|---|---|
| `sidebar` | 默认操作型中后台 | 禁止主标题、副标题和返回按钮 |
| `topbar-switch-sidebar` | 多系统入口 | 禁止主标题、副标题和返回按钮 |
| `topbar` | 菜单少、层级浅 | 允许并应提供标题头 |
| `cockpit` | 无侧栏全屏态势驾驶舱 | 允许并应提供标题头 |

一级页标题按 D-4 = A 执行：有侧栏加页签形态一级页不渲染主标题，页面名由侧栏和页签表达；纯顶部导航与无侧栏驾驶舱应渲染标题头；内页一律有标题和返回。

## 页签、路由与离页守卫

- 页签最多 8 个，使用 `sessionStorage` 刷新恢复。
- 打开第 9 个页签时，淘汰最早的非固定且非当前页签；固定页签与当前页不淘汰。
- 非激活页签用 `[hidden]` 保留页面状态，不销毁页面实例。
- 同路径 query 变更必须触发页面重渲染或 `update()`；`data-page` 仍只出现一次。
- 关闭当前页签后回到相邻页签；没有相邻页签时回首页。
- `setLeaveChecker(fn)` 覆盖 Hash 切换、页签切换/关闭、角色切换，并与 `beforeunload` 互补。脏表单存在时，任何离开动作先弹出原生确认 `<dialog>`。
- 原生 `alert`/`confirm` 禁用；确认框使用 `confirmDialog`，短表单或自定义意见使用 `openModal`。
- 所有打开的业务弹层必须是 `<dialog role="dialog">`，并同时具备 `[data-dialog-title]`、`[data-dialog-close]`、`[data-dialog-footer]`。

## 角色、状态机与动作

- `src/role.js` 的 `ROLES` 来自 Design。无权限菜单和按钮直接隐藏，不渲染禁用态。
- 直达受限路由显示 `[data-result="403"]`；未知路由显示 `[data-result="404"]`。
- `src/workflow.js` 的数据形状固定为 `{ key: { label, states, actions } }`。`states` 的键复用 Design 英文状态键，`actions[].label` 复用 Design 动作名。
- 流转动作通过 `runAction()` 执行：`confirm !== false` 时调用原生确认 `<dialog>`；`confirm: false` 表示自定义弹窗接管确认，避免双确认；成功后调用 `notify(action.successMessage, 'success')`。
- 通用界面动作（查询、重置、返回、取消、保存、查看、新建、编辑、导出）不属于状态机动作。

## 图表双轨

- 迷你趋势、进度、徽标与轻量指示使用 `src/charts.js` 的零依赖内联 SVG 辅助，如 `sparkline()`、`progressBar()`、`progressRing()`。
- BI 与驾驶舱交互图使用本地离线 ECharts UMD 单文件：

```text
templates/prototype-addons/charts/echarts.min.js
  -> output/prototype/assets/echarts.min.js
```

- `src/charts.js` 用 `new URL('../assets/echarts.min.js', import.meta.url)` 创建 `<script>`，返回同一个幂等 Promise 缓存，`onload` 后读 `globalThis.echarts`。
- 禁止 `import * as echarts from './assets/echarts.min.js'`、重复注入脚本、外部 CDN 或 `echarts.esm.min.mjs` 路线。
- 图表主题必须读取页面根节点的 `getComputedStyle`：`--chart-1..8`、`--text-*`、`--surface-*`、`--border-*`。`[data-mode="cockpit"]` 自动读深色覆写值。
- 无图表项目不复制 ECharts；基础模板不默认携带图表运行库。

## DOM 锚点契约（唯一权威定义）

- `data-page` + `data-primary` + `data-mode`：由 `src/app.js` 的页面容器唯一输出；同一时刻只有一个可见 `[data-page]`；非激活页使用 `data-page-inactive`。
- `data-field`：页面 HTML 手写在字段展示元素或表单控件上；表单控件必须带 `data-field`，原生 `<label for>` 与控件用 `id` 关联。
- `data-operation`：所有业务按钮手写；值为 Design 操作名。UI 级按钮（页签、导航、角色切换、弹层关闭、确认框按钮）用 `data-ignore-anchor="true"`，不参与 Mark 匹配。
- `data-state`：状态标记元素手写，仅供本地自检与审查，不作为 Mark 匹配键。
- `data-mark-scope`：页面区块或弹层容器手写，值为区块标题或弹窗标题。
- **唯一性**：同一 `[data-mark-scope]` 内同类交互锚点及 `<th>`/`<dt>` 表头锚点不重复；允许跨 `[data-mark-scope]` 重名，由 Mark 第 4 段消歧；表格体 `<td>` 与行内操作允许循环重复。
- **禁止**：页面模块手写 `data-page`；`src/ui/` 输出 `data-page`、`data-field`、`data-operation`、`data-state`；为追求角标数量合并多个控件的规则。

## 自检与交付

1. 双击 `output/prototype/原型工具.bat`，选择 `1. 本地预览`。不能直接双击 `index.html`，浏览器会拦截本地 ES 模块；模板会显示中文引导。
2. 遍历全部路由、全部角色、关键弹层与折叠态；console 零 error，`devcheck.js` 零告警，1440×900 无横向溢出。
3. 运行 `python $BUNDLE/scripts/python/prototype-consistency-check.py --project-root .`，冲突时先修业务页面或 Design。
4. 运行 `node $BUNDLE/scripts/prototype-inspect.mjs --project-root .`，把 `issues` 与 `visual` 只读测量分开看；脚本退出 `0` 不等于业务语义或审美通过。
5. 更新 `.workflow/status.json` 的 `current_stage=prototype`，并用 `design-set.py record-inputs --artifact prototype` 登记全部 `GUI-*` 与业务输入；漏登任一 `type == "guide"` 的 `GUI-*` 会被拒绝。

## D-5 边界

`2.2.0` 只面向新建原生原型。检测到旧 `routes.jsx` 与 `vendor/runtime.js` 时，按 2.1.x 旧模板项目处理，提示人工决定迁移或沿用旧版本分支；不在新工程内同时维护 React 与原生双栈。
