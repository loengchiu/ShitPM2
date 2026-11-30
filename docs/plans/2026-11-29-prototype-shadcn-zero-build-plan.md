# Prototype 迁移 Shadcn Admin 零构建模板迭代计划

> 日期：2026-11-29
> 状态：已执行，已被 `2026-11-30-prototype-shadcn-full-replacement-plan.md` 取代
> 决策人：产品经理（梁超）
> 执行人：AI（计划确认后执行）
> 依据：
> - 用户 2026-11-29 确认候选 2 的视觉、页签、分割线和中文方向
> - 用户 2026-11-29 反馈：字重太粗
> - 用户 2026-11-29 明确要求：不能每个项目都进入 Vite 构建，继续零构建
> - 候选源码：`.tmp/ui-candidates/shadcn-admin/`
> - 上游仓库：`https://github.com/satnaing/shadcn-admin`
> - 页签包：`@live-tabs/tanstack-router@0.3.0`
> - 现有零构建模板：`templates/prototype/`
> - 回退基线：`5c6e2e8 chore(checkpoint): 保存 Vben 壳层改造前现状`
> - 已取消的构建型方案：`docs/plans/2026-11-29-prototype-shadcn-admin-template-adoption-plan.md`

## 1. 目标与结论

本轮目标是保留现有“零构建”使用方式：

- 新项目和后续页面修改不运行 `npm install`。
- 不启动 Vite，不执行 `npm run build`。
- 页面源码仍是浏览器可直接加载的 JSX/JS/CSS。
- React、Radix、shadcn 组件、图标和 Tailwind 运行时只做一次性的 vendor 打包。
- 项目生成、预览、巡检和 Cloudflare 上传保持现有操作习惯。

需要明确：

- “零构建”不等于候选 2 原样复制。
- 候选 2 使用 Vite、TypeScript、Tailwind 和 npm 依赖，原样运行必须构建。
- 要零构建，必须新增一层一次性底座：
  - 将 React 19、ReactDOM、Radix 原语和 Lucide 图标预打包为 `vendor/runtime.js`。
  - 将 Tailwind 浏览器运行时和基础样式放入 `vendor/`。
  - 将候选的 shadcn 组件转换为浏览器可加载的 JSX/JS。
  - 页面只保留业务 JSX、配置和 CSS。

## 2. 当前状态

### 2.1 已确认事实

- 候选 2 已在 `.tmp/ui-candidates/shadcn-admin/` 跑通，`npm run build` 通过。
- 候选 2 的布局、页签位置、分割线和中文方向已获用户接受。
- 多页签已通过 `@live-tabs/tanstack-router` 接入。
- 中文已覆盖导航、工作台、应用、任务、用户、消息和设置主界面。
- 当前主要视觉问题是中文标题和标签字重偏粗。
- 现有 `templates/prototype/` 是零构建 React + Ant Design 6：
  - `index.html` 直接加载 `vendor/runtime.js`；
  - `vendor/babel.min.js` 在浏览器中转译 JSX；
  - 业务项目无 `node_modules`、无构建步骤。
- 现有 9 个旧项目和 225 个模块文件继续使用旧模板，不在本轮迁移。

### 2.2 零构建差距

- 候选 2 的源码是 TypeScript/TSX，不能由现有浏览器加载器直接执行。
- 候选 2 依赖 `@radix-ui/*`、`lucide-react`、`cmdk`、`sonner` 等 npm 包。
- 候选 2 使用 Tailwind CSS 4 工具类，缺少运行时样式生成。
- 候选 2 的 `@live-tabs/tanstack-router` 依赖 TanStack Router 和 Zustand。
- 候选 2 没有 ShitPM 的规格浮窗、巡检、角色和状态机适配层。

## 3. 执行边界

### 3.1 本轮范围

- 新增 `templates/prototype-shadcn/`，旧模板保持不动。
- 新增一次性打包脚本，生成：
  - `vendor/runtime.js`；
  - `vendor/tailwind-browser.js`；
  - 必要的字体和图标资源。
- 将候选 2 的壳层、shadcn 组件和页面改为零构建源码。
- 完成中文和字重收敛。
- 页签固定在 Header 下方。
- 为主要页面启用 KeepAlive。
- 接入 ShitPM 原型配置、角色、状态和工具链。
- 用 5 个样板页验证。

### 3.2 本轮不修改

- `templates/prototype/` 旧零构建模板。
- 9 个旧项目的 `output/prototype/`。
- 139 个直接引用 antd 的模块。
- 真实后端、Clerk、数据库和线上认证。
- Design、PRD 和既有业务事实。

### 3.3 允许修改的层

- 实现层：`templates/prototype-shadcn/`、一次性打包脚本、巡检适配。
- 规范层：`skills/spm-prototype/SKILL.md`、`references/prototype-writing.md`、`references/prototype-visual-spec.md` 中的模板入口和零构建说明。
- 产物层：5 个样板页、截图、巡检报告。

### 3.4 不可逆动作

- 无。
- 新模板独立目录；失败时删除该目录即可回退。

## 4. 用户决策

| ID | 决策问题 | 为什么阻塞 | 选项及取舍 | 当前状态 |
|---|---|---|---|---|
| D-1 | 是否接受一次性 vendor 打包，换取后续项目零构建 | 决定是否能在保留零构建的同时使用 shadcn | A：接受，一次性生成 `vendor`，项目零构建；B：不接受，只能继续 AntD 模板 | 已确认 A（2026-11-30） |
| D-2 | Tailwind 采用本地浏览器运行时还是预生成 CSS | 前者支持新页面任意工具类，后者体积小但新类需重新生成 | A：本地 Tailwind 浏览器运行时，页面可动态写工具类；B：预生成 CSS，需维护 safelist | 已确认 A（2026-11-30） |
| D-3 | 首轮是否补齐角色、状态机、规格浮窗和巡检 | 不补则只能看视觉，不能进入原型流程 | A：首轮补齐；B：先做视觉样张 | 已确认 A（2026-11-30） |

## 5. 方案

### F-1｜一次性 vendor 底座

新增 `scripts/prototype-shadcn-runtime-builder/`：

- 使用 esbuild 一次性打包：
  - React 19；
  - ReactDOM；
  - `@radix-ui/*`；
  - `@live-tabs/tanstack-router`；
  - `@tanstack/react-router`；
  - Zustand；
  - Lucide 图标；
  - 其他 shadcn 依赖。
- 输出为 `templates/prototype-shadcn/vendor/runtime.js`。
- 业务项目通过模块别名从 runtime 读取，不访问 npm。
- 新增 `vendor/tailwind-browser.js`，本地加载，不走 CDN。

构建脚本只在维护模板时运行，不在新项目生成时运行。

### F-2｜源码形态

- 业务源码统一为 JSX/JS，不使用 TypeScript 类型语法。
- 保留 ESM import 语义，由浏览器加载器映射到 vendor 模块。
- 候选 2 的 `.ts/.tsx` 在模板化时转为 `.js/.jsx`。
- 只保留原型需要的组件和页面，删除 Clerk、组织、计费、营销页和无关 Demo。

### F-3｜中文与字重

- 中文字体栈：
  - `system-ui`；
  - `PingFang SC`；
  - `Microsoft YaHei`；
  - `Noto Sans SC` 兜底。
- 字重四档：
  - 正文 400；
  - 标签和按钮 500；
  - 区块标题 600；
  - 页面标题最多 600，不使用 700/800。
- 表格头、卡片标题、状态标签、指标数字统一走这四档。
- 认证页、异常页、弹窗、表单校验一起中文化。

### F-4｜页签与 KeepAlive

- 页签放在 Header 搜索/用户栏下方。
- 固定首页为“工作台”。
- 页签标题从路由注册表读取。
- 为主要业务页启用 KeepAlive。
- 首轮不做拖拽和页签分组。

### F-5｜ShitPM 原型契约

新增：

- `src/prototype/config.js`：项目名、首页、版权和主题。
- `src/prototype/routes.js`：页面名、路径、分组、图标、角色和页签标题。
- `src/prototype/roles.js`：角色与页面权限。
- `src/prototype/workflow.js`：状态、动作和角色条件。
- `src/components/prototype/`：
  - `DataTable`；
  - `DetailList`；
  - `StatusTag`；
  - `FlowActions`；
  - `PageHeader`。

继续使用本地模拟数据和本地角色切换。

### F-6｜工具链

- `原型工具.bat` 保持三个入口：
  1. 本地预览；
  2. 上传 Cloudflare；
  3. 打开模板目录。
- 不提供“安装依赖”和“构建”入口。
- 规格浮窗沿用旁挂式 `mark/mark.js`。
- 巡检新增 `scripts/prototype-inspect-shadcn.mjs`，或适配现有脚本：
  - 识别新侧栏和 Header；
  - 识别页签；
  - 检查 console、page error、网络错误；
  - 检查布局、弹窗和锚点。

### F-7｜5 个样板页

- 工作台；
- 列表与查询；
- 详情；
- 表单；
- 看板或图表页。

样板页使用中文业务数据和现有视觉 token，不复用候选的 SaaS 文案。

## 6. 执行顺序

| 步骤 | 前置条件 | 动作 | 修改范围 | 交付物 | 完成判据 | 失败后的动作 |
|---|---|---|---|---|---|---|
| T-0 | D-1～D-3 已确认 | 记录候选、旧模板和回退点 | 只读 | 基线记录 | 旧模板可运行 | 停止 |
| T-1 | T-0 | 建立一次性 vendor 打包脚本 | `scripts/prototype-shadcn-runtime-builder/` | `runtime.js` | 浏览器能加载 React、Radix、图标 | 回到依赖映射 |
| T-2 | T-1 | 建立新模板目录和浏览器加载入口 | `templates/prototype-shadcn/` | 零构建模板 | 直接静态服务可打开 | 停止 |
| T-3 | T-2 | 转换候选 shadcn 组件和页面为 JSX/JS | 新模板 `src/` | 可运行页面 | 无 TypeScript 语法依赖 | 逐组件回退 |
| T-4 | T-3 | 中文、字重、页签和 KeepAlive | 新模板页面、样式、路由 | 中文模板 | 中文主路径完整，字重分层正确 | 停止 |
| T-5 | T-4 | 接入角色、状态、规格浮窗和巡检 | `src/prototype/`、`mark/`、脚本 | 原型工具链 | 5 个样板页白屏检查和巡检通过 | 停止 |
| T-6 | T-5 | 截图和浏览器回归 | 新模板 | 对照图和报告 | 0 console error、0 巡检问题 | 停止 |

## 7. 验收标准

### 7.1 零构建

- 新模板目录没有 `node_modules`。
- 打开 `index.html` 或启动只读静态服务即可运行。
- 新增页面不需要 `npm install` 或 `npm run build`。
- 只有一个维护模板时运行的一次性 vendor 构建脚本。

### 7.2 视觉

- 页签在搜索/用户栏下方。
- 中文主路径、弹窗、认证页和异常页无可见英文残留。
- 正文 400，标签/按钮 500，标题不超过 600。
- 5 个样板页在 1440×900 和 1600×900 无溢出。

### 7.3 功能

- 多页签可打开、切换、关闭、固定首页。
- 刷新后页签列表恢复。
- 主要业务页切回后保留筛选、表单和滚动状态。
- 角色切换和受限路由正常。

### 7.4 工具链

- 本地预览可用。
- Cloudflare 上传可用。
- 规格浮窗可用。
- 巡检覆盖全部路由、角色和关键弹窗。
- console error、page error、failed request 为 0。

### 7.5 回退

- 旧模板和旧项目不受影响。
- 删除 `templates/prototype-shadcn/` 和新增脚本即可回退。
- 已提交实现使用 `git revert`，不改写历史。

## 8. 风险

| 风险 | 说明 | 处理 |
|---|---|---|
| Runtime 过大 | React、Radix、Tailwind 打包后体积增加 | 只打包实际使用的 Radix 原语和组件 |
| 首次加载变慢 | 浏览器转译和 Tailwind 运行时 | 本地缓存、按需加载页面模块 |
| Tailwind 动态类扫描不稳定 | 新页面运行时生成样式 | 首轮用本地浏览器运行时；后续可转预生成 safelist |
| 组件转换遗漏类型依赖 | TSX 转 JSX 时可能漏包 | 逐组件构建和浏览器验证 |
| 页签 KeepAlive 内存增长 | 多页签常驻 | 首轮只开主要页面，后续加闲置释放 |

## 9. 不在本计划中的问题

| ID | 问题 | 为什么不纳入本轮 | 后续建议 |
|---|---|---|---|
| O-1 | 9 个旧项目迁移 | 风险和工作量过大 | 新模板稳定后逐个项目迁移 |
| O-2 | 真实后端、登录和权限服务 | 原型只需要本地模拟 | 不接入 |
| O-3 | 多页签拖拽和分组 | 当前未要求 | 后续按需开启 |
| O-4 | Ant Design 组件统一替换 | 新模板独立采用 shadcn | 旧项目保留 AntD |

## 10. 执行结果（2026-11-30）

| 交付物 | 实际结果 |
|---|---|
| 一次性打包工程 | `scripts/prototype-shadcn-runtime-builder/`，`npm install && npm run build` 生成 vendor |
| `vendor/runtime.js` | 1045 KB，React 19.3.1 + Radix 原语 + lucide + sonner + cva/clsx/tailwind-merge |
| `vendor/tailwind-browser.js` | 281 KB，本地加载，不走 CDN |
| `vendor/babel.min.js` | 3102 KB，沿用旧模板同版本 |
| 零构建模板 | `templates/prototype-shadcn/`，无 `node_modules`、无 Vite、无构建步骤 |
| 契约层 | `src/prototype/{config,routes,roles,workflow}.js` + `src/components/prototype/` |
| 页签 | Header 搜索/用户栏下方，固定工作台，刷新后从 localStorage 恢复，关闭后回到相邻页签 |
| KeepAlive | 已打开页签全部保持挂载，切回保留筛选与表单状态（实测商户名筛选 "蜜雪" 保留） |
| 字重 | 正文 400 / 标签与按钮 500 / 区块与页面标题 600，`body .font-bold` 兜底收敛到 600 |
| 样板页 | 工作台、账单管理、账单详情、计费规则配置、资产看板 |
| 角色 | 管理员 / 主管 / 一线操作员；操作员看不到计费规则配置，直达受限路由回落首页；无权限动作置灰 |
| 工具链 | `原型工具.bat`（预览/上传）、`mark/`、`src/shared/devcheck.js` |

验证：5 条路由在 1432×896 下无横向溢出；console 无 error；角色切换、页签关闭、弹窗确认、表单校验与保存提示均实测通过。
待办：默认模板仍是 `templates/prototype/`（AntD），切换默认与旧项目迁移需单独批准。

### 10.1 视觉 token 全量复核（2026-11-30）

按候选 `satnaing/shadcn-admin` 源码逐项对齐，清除旧模板残留：

| 项 | 修复前 | 修复后（对齐候选） |
|---|---|---|
| 主色 | `#2563eb` 旧模板蓝 | `oklch(0.208 0.042 265.755)` 近黑；深色反转为近白 |
| 侧栏选中 | 灰底 + 蓝色图标 | `bg-sidebar-accent` + `text-sidebar-accent-foreground`，图标不染色 |
| 侧栏宽度 | 240px / 收起 64px | 256px / 收起 48px |
| 侧栏底色 | `#fafafa` 灰 | 跟随 `--background` |
| 卡片 | `rounded-lg`、无阴影、`p-5` | `rounded-xl` + `shadow-sm` + `py-6/px-6` + `gap-6` |
| 表头 | `bg-muted` 底 + 灰色文字（`theme.css` 覆盖） | 无底色、`text-foreground font-medium`、`px-2` |
| 表格行 | 分割线 + 自定义 hover | `border-b` + `hover:bg-muted/50` + `p-2` |
| 按钮 | `shadow-sm`、`hover:opacity` | `shadow-xs`、`hover:bg-primary/90`、focus ring |
| 输入框 | 实底 `bg-background` | `bg-transparent` + `shadow-xs` + 3px focus ring |
| 下拉 | 原生箭头 | `appearance-none` + 统一 chevron |
| 复选框 | 4px 圆角旧值 | `shadow-xs` + 深色底适配（16px 上用 4px 圆角避免看成单选） |
| 开关 | 20×36 `bg-muted` | `1.15rem × 2rem`、`bg-input`、阴影与位移对齐 |
| 弹窗 | `bg-popover`、`black/40`、无动画 | `bg-background`、`black/50`、`shadow-lg`、150ms 缩放淡入 |
| 图表 | 主色蓝柱 | `--chart-1` 候选色板 |
| 状态标签 | 浅色实底，深色模式发白 | 半透明底 + `dark:` 文字色 |
| 页签 | 按路径+参数建签，会重复 | 按路径去重，同页不同参数复用一签 |

复核结果：5 条路由 0 横向溢出，console 无 error，浅色/深色均实测。

### 10.2 壳层精简（2026-11-30）

- 删除顶栏面包屑与侧栏折叠按钮，侧栏固定 256px，不再提供收起。
- 删除侧栏底部角色展示块；角色切换移入右上角头像菜单，切换后权限与页签同步收敛。
- 页签栏先按浅底方案调整，后在 10.3 被下划线方案取代。

### 10.3 页签与表格二次修正（2026-11-30）

- 页签栏去掉灰底，改为白底下划线式（企业 AntD 使用习惯）：选中项 `border-b-2` 实线 + 文字加深，未选中仅文字弱化；分割线降到 45% 透明度，与顶栏实线区分层级。
- 表格单元格内边距 `px-2/p-2` → `px-4/py-3`，首列不再贴边；资产看板表格由 1/3+2/3 并排改为整行铺开，类型分布改为横向五列。
- 侧栏分组标题先降级为弱化文字，后在 10.4 被整体取消。

### 10.4 侧栏改为三级菜单（2026-11-30）

- 取消“分组”概念：`routes` 删除 `group` 与 `groupIcons`。
- 一级菜单取 `module`（或顶层无模块页面），二级菜单为 `menu: true` 且无 `parent`，三级菜单为 `menu: true` 且 `parent` 指向所属二级路径。
- 侧栏按层级缩进渲染（每级 +14px），当前页自动展开全部父级；无可见子项的一级菜单不渲染。
- 现状：工作台（一级）/ 收费管理 → 账单管理、计费规则配置（二）/ 资产管理 → 资产看板（二）。

### 10.5 页面骨架对齐垃圾费管理原型（2026-11-30）

参照 `D:\work\交投软件中心\智慧服务区\垃圾费管理\output\prototype`：

- 菜单页（`route.menu === true`）不渲染标题与副标题；`PageHeader` 内置与旧模板一致的守卫：检测到菜单页直接返回 `null` 并输出告警，避免后续误用。
- 只有内页（`menu: false`）渲染 `PageHeader`：主标题 + 右上「返回列表」。
- 页面级操作全部下沉到底部 `ActionBar`（粘底、顶部细分割）：账单列表为「批量提交 / 导出 / 新建账单」，规则表单为「重置 / 保存」，账单详情为状态流转按钮。
- 列表页结构改为「查询卡 → 列表卡（标题 + 数量）→ ActionBar → PageFooter」，与垃圾费 `QueryCard + SectionCard + PageFooter` 同构。
- 新增 `PageFooter`，统一输出 `projectConfig.copyright`。

