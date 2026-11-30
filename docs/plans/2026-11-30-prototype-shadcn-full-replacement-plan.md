# Prototype 全量替换为 Shadcn 计划

> 日期：2026-11-30
> 状态：已确认（2026-11-30，用户授权自主执行，全部按推荐）
> 决策人：产品经理（梁超）
> 执行人：AI（计划确认后执行）
> 依据：
> - 用户 2026-11-30：彻底替换 AntD，一切按 shadcn；prototype / review / fix 三个 skill 都要考虑
> - 用户 2026-11-30：把未落地的 `Dammyjay93/interface-design` 能解决的部分用上
> - 现有零构建样张：`templates/prototype-shadcn/`（42 文件，vendor 1.05 MB + 281 KB + 3.18 MB）
> - 旧模板：`templates/prototype/`（33 文件，vendor 3.82 MB + 3.18 MB，React 18 + Ant Design 6）
> - 参考原型：`D:\work\交投软件中心\智慧服务区\垃圾费管理\output\prototype`
> - 视觉参考：`satnaing/shadcn-admin`（`.tmp/ui-candidates/shadcn-admin/`）
> - interface-design：`.tmp/interface-design-ref-1129`（MIT）
> - 前置计划：`docs/plans/2026-11-29-prototype-shadcn-zero-build-plan.md`（已被本计划取代）

## 1. 目标与结论

本轮把 Prototype 体系从「AntD 零构建 + Vben 主题」整体切换为「shadcn + Radix + Tailwind 零构建」，并把视觉工艺从“靠经验”变成“有系统文件、有审查口径”。

目标是三件事同时成立：

1. **只有一套模板**：`templates/prototype/` 就是 shadcn 版本，仓库内不再有第二套 AntD 原型模板，`antd` / `@ant-design/icons` / `.ant-*` / `--vben-*` 全仓归零。
2. **契约不降级**：`spm-prototype`、`spm-prototype-review`、`spm-fix` 引用的组件名、属性、DOM 锚点和页面骨架全部在新模板上成立，不是“新模板能用但规范还是旧的”。
3. **视觉有依据**：每个原型带 `.interface-design/system.md`，写清字号、间距、圆角、深度策略和组件尺寸；生成时读它，审查时按它判，修复时随它传播。

不做的事：不迁移 9 个旧项目，不接后端，不交付生产代码，不做多套主题。

## 2. 事实基线

### 2.1 旧模板（将被替换）

- `templates/prototype/`：33 个文件，`vendor/runtime.js` 3,819,321 B（AntD 6 + echarts 6 + dayjs）+ `vendor/babel.min.js` 3,175,946 B。
- `src/shared/ui/index.jsx`：1,065 行（`Measure-Object -Line` 报 999，按 LF 计 1,065），导出 16 个业务组件 + 5 个 hook。
- 组件清单：`PageHeader`、`SectionCard`、`MetricCard`、`Toolbar`、`QueryCard`、`DataTable`、`StatusTag`、`FlowActions`、`BatchBar`、`IconButton`、`RowActions`、`FormSection`、`EmptyState`、`ActionBar`、`PageFooter`、`DetailList`；hook：`useRole`、`useShell`、`useFeedback`、`useDirtyGuard`、`useWorkflows`。
- 业务页面直接 `import ... from 'antd'` 与 `@ant-design/icons`。
- 四类 DOM 锚点由共享组件自动输出：`data-page`、`data-field`、`data-operation`、`data-state`。

### 2.2 新模板（当前样张，未接规范）

- `templates/prototype-shadcn/`：42 个文件，`vendor/runtime.js` 1,070,286 B + `tailwind-browser.js` 287,414 B + `babel.min.js` 3,175,946 B。
- 壳层已按用户要求改过：无面包屑、无折叠、侧栏只有一/二/三级菜单、页签下划线式、页面级操作进底部 `ActionBar`、菜单页不渲染标题。
- 组件层未建成：`src/components/ui/` 只有 8 个文件（badge / button / card / controls / dialog / dropdown-menu / form / table），`src/components/prototype/` 13 个业务组件命名与属性都和旧契约不同，且都不输出 `data-*` 锚点。**注意：这不是「只需要 13+8 个组件」的结论**，而是样张还没铺开的现状——见 §2.5 组件盘子。
- 没有 `Chart`（echarts）封装、没有 `useDirtyGuard`、没有 403 拦截、没有 `valueType` / `scopeHint`。

### 2.3 必须同批改的硬依赖（逐处已确认）

计数口径：`行数` 指 `Select-String` 命中行数，`次数` 指 `-AllMatches` 匹配总数；两者不可互换。

| 位置 | 现状 | 不改的后果 |
|---|---|---|
| `skills/spm-prototype/SKILL.md:3,10,12,33,34,35` | 写死 React 18 + Ant Design 6 + Vben 5；锁定 `src/theme/vben.js`；要求 `src/routes.jsx` | 生成指令与新模板不一致，AI 会照旧写 AntD |
| `references/prototype-writing.md:1,20,25` | 声明「备选模板」；图标 `@ant-design/icons`；色板读 `theme/vben.js` | 组件说明与运行时不符 |
| `references/prototype-visual-spec.md:1,5,36` | 以 `src/theme/vben.js` 为唯一数值源；字号 `11/13/16/19/22/27` | 视觉判据全部失效 |
| `skills/spm-prototype-review/SKILL.md:3,17,25,29,30` | AntD 6 规范；`routes.jsx`；六档旧字号；侧栏 224 / 顶栏 50 / 页签 38 | 审查全红 |
| `contracts/prototype-review-checklist.md` 第 18/21/29–33 项 | 写死 `theme/vben.js`、旧六档字号、`@ant-design/icons` | 专项判据与新模板冲突 |
| `references/prototype-mark-injection.md:54,116-117,186-193` | `.proto-field-control`、`.ant-form-item-label`、`.ant-modal`、`.ant-drawer`、`.ant-card`、`.ant-table-measure-row` | 标注规则不可执行 |
| `scripts/python/prototype-consistency-check.py:5,509` | 硬编码 `proto_src / "routes.jsx"` | 新模板若改 `.js` 直接致命错误 |
| `scripts/prototype-inspect.mjs:246` | `fetch('./src/routes.jsx')` | 巡检拿不到路由 |
| `scripts/prototype-inspect.mjs` | 27 行含 `.ant-*`（52 次出现，覆盖弹层、菜单、表格、分页、403、品牌） | 巡检全量误报 |
| `templates/prototype/mark/mark.js:148,161,178,184,194,207,212-222,241-245,281-299` | 依赖 `.ant-card` / `.proto-query-card` / `.proto-toolbar` / `.ant-modal` / `.ant-drawer` / `.ant-descriptions-*` | 标注浮窗全部错位 |
| `templates/prototype/src/shared/devcheck.js` | 12 项检查全部基于 `.ant-*` 与旧字号 | 自检静默失效 |
| `scripts/python/test-prototype-consistency-check.py:55` | fixture 用 `@ant-design/icons` | 测试失败 |
| `scripts/python/test-design-index.py:280,639`、`test-prototype-mark-notes.py:155` | fixture 写 `routes.jsx` | 与最终路径不一致 |
| `USAGE.md:243`、`README.md:38,39,108` | 对外宣称 AntD 6 | 文档与事实不符 |
| `templates/prototype/index.html` | 无 `tailwind-browser.js`；`VIRTUAL_PATHS` 把 `src/shared/ui`、`contexts`、`DetailList`、`PageFooter`、`charts/Chart` 映射到 runtime 内置模块；错误页写死 `#cf1322/#fff1f0/#ffa39e` | 换壳后 shared UI 改动不生效（必须重建 runtime 才生效），违反零构建可编辑；错误页残留 AntD 色 |
| `templates/prototype/src/styles/global.css` | 100 行含 `.ant-*`（140 次出现）+ 64 次 `--vben-*` | 新壳层样式会被旧 token 污染 |
| `templates/prototype/src/theme/vben.js` | 32 处 vben 命名，导出 `vbenTheme` / `cssVars` / `shell` / `fontSizes` / `chartPalette` / `chartAxis` | 删除文件会让 `Chart`、`shared/ui`、`App.jsx` 全部断链 |
| `scripts/prototype-inspect.mjs:425` | 依赖 `.proto-toolbar-actions` / `.proto-query-actions` / `.proto-row-actions` 等 `proto-*` class | 新组件不改 class 则探针静默跳过 |

结论：只换模板不改这 18 处，会出现「能跑、巡检全红、标注错位、单测失败、文档说谎、shared UI 改了不生效」；必须同批改。

### 2.4 旧项目不受影响的事实

9 个旧项目的 `output/prototype/` 各自带 `vendor/runtime.js` 与 AntD 源码，不引用 `templates/`。替换模板只影响新生成的原型；旧项目只有被明确要求迁移时才动。

### 2.5 组件盘子（按 shadcn 完整目录建齐，不按当前用量裁剪）

「13 + 8」是样张现状，不是目标。组件库的意义是**以后要用时不用临时写**，因此不能按现有 9 个项目的调用次数裁剪——今天的 0 次，明天可能就是主页面。

建齐基准取 shadcn 官方 registry（`https://ui.shadcn.com/r/index.json`，2026-11-30 实测 **65 项**）。目标：**基础 UI 65 个 + 自造业务级件 2 个 + 业务组件 16 个 + hook 5 个**，全部建，不做取舍。

65 项清单（按 registry 顺序，逐项落文件，不得跳过）。**源码来源已逐项实测**（2026-11-30）：

- `new-york`：`https://ui.shadcn.com/r/styles/new-york/<name>.json` 可取（含 `files[].content`）。
- `v4`：`new-york` 取不到，改取 `https://raw.githubusercontent.com/shadcn-ui/ui/main/apps/v4/registry/new-york-v4/ui/<name>.tsx`。
- `v4+base`：`v4` 也取不到，改取 `apps/v4/registry/bases/radix/ui/<name>.tsx`（Radix 变体，与本题技术栈一致）。
- `自建`：仅 `result` / `upload`（registry 无对应项）。

**不需要 `@base-ui/react`**：`combobox` 的 `new-york-v4` 变体用它，本计划不取官方源、按 `cmdk` + `popover` 自写。

**复制官方源后必须改写 8 类内容**（不改会在浏览器里直接报错，零构建下无法解析）。已实测 `button.tsx`、`sidebar.json`、`toast.json`、9 个 `v4`/`v4+base` 源、`form.json`：

| # | 官方写法 | 必须改成 | 出现在 |
|---|---|---|---|
| 1 | **TypeScript 语法**：`type` 修饰符、`interface`、`React.ComponentProps<"button">` 泛型 | 落盘前转成 `.jsx`。**已验证可行方案**：`index.html` 的 Babel presets 加 `['typescript', { allExtensions: true, isTSX: true }]`（`babel.min.js` 已内置该 preset，实测 `button.tsx` 转换成功）；文件仍可用 `.jsx` 后缀，`filename` 传 `.tsx` | 全部 65 项 |
| 2 | `from "@/lib/utils"`、`from "@/registry/new-york/lib/utils"` 或 **`from "cn"`** | `from "../lib/utils.js"`（`primitives/` 到 `src/shared/ui/lib/`） | 50 项 `new-york` 源 + `sidebar` + 9 项 `from "cn"`：attachment / bubble / marker / message / message-scroller / native-select / code-block / trace / questionnaire。`cn` 是官网 registry 别名，**不是** npm 包，必须改写，不得进 `VIRTUAL_BARE` |
| 3a | `from "@/registry/new-york/ui/<x>"` | `from "./<x>.jsx"`（同目录） | 11 项：alert-dialog / button-group / calendar / carousel / command / field / input-group / item / pagination / sidebar / toggle-group |
| 3b | `from "@/registry/new-york-v4/ui/<x>"` | `from "./<x>.jsx"`（同目录） | 2 项：attachment、message-scroller |
| 3c | `from "@/registry/bases/radix/ui/<x>"` | `from "./<x>.jsx"`（同目录） | 3 项：code-block、questionnaire、trace |
| 4 | `from "@/registry/new-york/hooks/<x>"` | `from "../hooks/<x>.js"` | `sidebar`（`use-mobile`）、`toaster`（`use-toast`） |
| 5 | `from "radix-ui"`（聚合包，会拉 50+ 子包） | 对应具体包，如 `@radix-ui/react-slot` | `attachment` / `bubble` / `marker` / `direction` |
| 6 | `from "@/app/(create)/components/icon-placeholder"`（官网建站私有组件，仓库内不存在） | 换成 `lucide-react` 对应图标 | `code-block` / `trace` / `questionnaire` |
| 7 | `from "next-themes"` + `useTheme()`（实测 `sonner.json` 唯一 import） | 删掉 `useTheme`，`<Sonner theme="light" />` 写死；不引 `next-themes` | `sonner` |
| 8 | `import { useToast } from "@/registry/new-york/hooks/use-toast"`（`toaster.tsx` 内的命名导出） | 按第 4 类落 `../hooks/use-toast.js`，且该文件必须导出 `useToast` | `toaster` |

**目标树必须补三处**（否则第 2、3、4 类改写无处可落）：

```text
src/shared/ui/lib/utils.js      cn = clsx + tailwind-merge（`@/lib/utils`、`cn` 两种写法的落点）
src/shared/ui/hooks/use-mobile.js
src/shared/ui/hooks/use-toast.js
src/shared/ui/primitives/toaster.jsx   官方 toast.json 的第 3 个文件（useToast 的渲染出口）
```

| # | 组件 | 源码来源 | 依赖 | 现状 |
|---|---|---|---|---|
| 1 | `accordion` | `new-york` | @radix-ui/react-accordion | 需加 |
| 2 | `alert` | `new-york` | 无 | 需写 |
| 3 | `alert-dialog` | `new-york` | @radix-ui/react-alert-dialog | 已打包 |
| 4 | `aspect-ratio` | `new-york` | @radix-ui/react-aspect-ratio | 需加 |
| 5 | `attachment` | `v4` | `@radix-ui/react-slot`（源用 `radix-ui` 聚合包，改写） | 需写 |
| 6 | `avatar` | `new-york` | @radix-ui/react-avatar | 已打包 |
| 7 | `badge` | `new-york` | @radix-ui/react-slot | 有 |
| 8 | `breadcrumb` | `new-york` | @radix-ui/react-slot | 已打包 |
| 9 | `bubble` | `v4` | `@radix-ui/react-slot`（同上改写） | 需写 |
| 10 | `button` | `new-york` | @radix-ui/react-slot | 有 |
| 11 | `button-group` | `new-york` | 无 | 需写 |
| 12 | `calendar` | `new-york` | react-day-picker + date-fns | 需加 |
| 13 | `card` | `new-york` | 无 | 有 |
| 14 | `carousel` | `new-york` | embla-carousel-react | 需加 |
| 15 | `chart` | 自建 | ECharts（见 D-7；不取 new-york 源，它依赖 recharts）。**实现落 `primitives/chart.jsx`**；`src/shared/charts/Chart.jsx` 只做 re-export 薄壳，保留旧 import 路径 | 需写 |
| 16 | `checkbox` | `new-york` | @radix-ui/react-checkbox | 有 |
| 17 | `code-block` | `v4+base` | 无（需替换 `IconPlaceholder` 为 lucide） | 需写 |
| 18 | `collapsible` | `new-york` | @radix-ui/react-collapsible | 已打包 |
| 19 | `combobox` | 自建 | `cmdk` + `popover`（不取 v4 源，其依赖 `@base-ui/react`） | 需写 |
| 20 | `command` | `new-york` | cmdk | 需加 |
| 21 | `context-menu` | `new-york` | @radix-ui/react-context-menu | 需加 |
| 22 | `dialog` | `new-york` | @radix-ui/react-dialog | 有 |
| 23 | `direction` | `v4` | `@radix-ui/react-direction`（源用 `radix-ui` 聚合包，改写） | 需写 |
| 24 | `drawer` | `new-york` | vaul | 需加 |
| 25 | `dropdown-menu` | `new-york` | @radix-ui/react-dropdown-menu | 有 |
| 26 | `empty` | `new-york` | 无 | 需写 |
| 27 | `field` | `new-york` | 无 | 需写 |
| 28 | `form` | **自建** | 自建兼容层（见 D-8）。**不取官方 `form.tsx`**：该源 import `react-hook-form`，与零构建/不加依赖冲突。**实现落 `primitives/form.jsx`**；`src/shared/ui/form.jsx` 只做 re-export 薄壳 | 需写 |
| 29 | `hover-card` | `new-york` | @radix-ui/react-hover-card | 需加 |
| 30 | `input` | `new-york` | 无 | 有 |
| 31 | `input-group` | `new-york` | 无 | 需写 |
| 32 | `input-otp` | `new-york` | input-otp | 需加 |
| 33 | `item` | `new-york` | 无 | 需写 |
| 34 | `kbd` | `new-york` | 无 | 需写 |
| 35 | `label` | `new-york` | @radix-ui/react-label | 有 |
| 36 | `marker` | `v4` | `@radix-ui/react-slot`（同上改写） | 需写 |
| 37 | `menubar` | `new-york` | @radix-ui/react-menubar | 需加 |
| 38 | `message` | `v4` | 无 | 需写 |
| 39 | `message-scroller` | `v4` | `@shadcn/react` | 需写 |
| 40 | `native-select` | `v4` | 无 | 需写 |
| 41 | `navigation-menu` | `new-york` | @radix-ui/react-navigation-menu | 需加 |
| 42 | `pagination` | `new-york` | 无 | 有（业务层） |
| 43 | `popover` | `new-york` | @radix-ui/react-popover | 已打包 |
| 44 | `progress` | `new-york` | @radix-ui/react-progress | 有 |
| 45 | `questionnaire` | `v4+base` | `@shadcn/react`（需替换 `IconPlaceholder` 为 lucide） | 需写 |
| 46 | `radio-group` | `new-york` | @radix-ui/react-radio-group | 已打包 |
| 47 | `resizable` | `new-york` | react-resizable-panels | 需加 |
| 48 | `scroll-area` | `new-york` | @radix-ui/react-scroll-area | 已打包 |
| 49 | `select` | `new-york` | @radix-ui/react-select | 有（原生壳，需换 Radix） |
| 50 | `separator` | `new-york` | @radix-ui/react-separator | 有 |
| 51 | `sheet` | `new-york` | @radix-ui/react-dialog | 需写 |
| 52 | `sidebar` | `new-york` | @radix-ui/react-slot + cva | 需写（壳层已自建） |
| 53 | `skeleton` | `new-york` | 无 | 需写 |
| 54 | `slider` | `new-york` | @radix-ui/react-slider | 需加 |
| 55 | `sonner` | `new-york` | sonner（去掉 next-themes） | 已打包 |
| 56 | `spinner` | `new-york` | class-variance-authority | 需写 |
| 57 | `switch` | `new-york` | @radix-ui/react-switch | 有 |
| 58 | `table` | `new-york` | 无 | 有 |
| 59 | `tabs` | `new-york` | @radix-ui/react-tabs | 已打包 |
| 60 | `textarea` | `new-york` | 无 | 有 |
| 61 | `toast` | `new-york` | @radix-ui/react-toast（`toast.json` 含 3 文件：`ui/toast.tsx`、`ui/toaster.tsx`、`hooks/use-toast.ts`，全部落盘） | 需加 |
| 62 | `toggle` | `new-york` | @radix-ui/react-toggle | 需加 |
| 63 | `toggle-group` | `new-york` | @radix-ui/react-toggle-group | 需加 |
| 64 | `tooltip` | `new-york` | @radix-ui/react-tooltip | 已打包 |
| 65 | `trace` | `v4+base` | 无（需替换 `IconPlaceholder` 为 lucide） | 需写 |

另加 2 个 shadcn registry 没有、本仓库原型必需的业务级件：`result`（404/403）、`upload`（文件选择 + 已选列表，不做真实上传）。

runtime 需新增 **19 个包**：11 个新 Radix（现有 17 件 → 28 件）+ 7 个非 Radix + `@shadcn/react`。已按实测的 registry 依赖逐项核对：

| 依赖 | 供哪些组件 |
|---|---|
| `@radix-ui/react-accordion` | accordion |
| `@radix-ui/react-aspect-ratio` | aspect-ratio |
| `@radix-ui/react-context-menu` | context-menu |
| `@radix-ui/react-direction` | direction（现有 runtime 无此包，实测 `entry.js` 未 import） |
| `@radix-ui/react-hover-card` | hover-card |
| `@radix-ui/react-menubar` | menubar |
| `@radix-ui/react-navigation-menu` | navigation-menu |
| `@radix-ui/react-slider` | slider |
| `@radix-ui/react-toast` | toast |
| `@radix-ui/react-toggle` | toggle |
| `@radix-ui/react-toggle-group` | toggle-group |
| `cmdk` | command |
| `vaul` | drawer |
| `react-day-picker` | calendar |
| `date-fns` | calendar |
| `react-resizable-panels` | resizable |
| `embla-carousel-react` | carousel |
| `input-otp` | input-otp |
| `@shadcn/react` | message-scroller、questionnaire（官方 v4 源的必需依赖） |

合计 19 个 = 11 个新 Radix（accordion / aspect-ratio / context-menu / direction / hover-card / menubar / navigation-menu / slider / toast / toggle / toggle-group）+ 7 个非 Radix（`cmdk` / `vaul` / `react-day-picker` / `date-fns` / `react-resizable-panels` / `embla-carousel-react` / `input-otp`）+ `@shadcn/react`。

**不加 `next-themes`**：`sonner` 官方源依赖它取主题，但本仓库原型只有浅色，`sonner.jsx` 改写为固定 `theme="light"`，不引该包。

**不加 `@base-ui/react`**：`combobox` 的 `new-york-v4` 变体用它，本计划不取官方源、按 `cmdk` + `popover` 自写；`toast` 取 `new-york`（`@radix-ui/react-toast`）。

**不加 `radix-ui` 聚合包**：`attachment` / `bubble` / `marker` / `direction` 的 v4 源 `import { Slot } from "radix-ui"`，全部改写为 `@radix-ui/react-slot` / `@radix-ui/react-direction`（已在现有或新增清单内），不引入聚合包（它会再拉 50+ 子包）。

全部 19 个一次装齐，不留空壳、不延后。体积超 3.0 MB 时按 F-1 处理：先拆 ECharts 按需引入，仍超则上调目标值并在 `system.md` 记录理由——**不通过删组件达标**。

业务组件 16 个（F-2 已定义属性）与 hook 5 个照旧。**这 16 个是旧契约的下限，不是上限**：新项目需要列表页树形展开、可编辑表格、时间轴详情、附件区、评论/日志区这类区块时，直接在本目录新增业务组件（命名 `XxxPanel` / `XxxBlock`），不要退回页面里手写；新增组件必须同时补 F-2 属性表与 `data-mark-scope` 生产者，否则标注会退化到整页。

## 3. 执行边界

### 3.1 本轮范围

- 用 shadcn 实现替换 `templates/prototype/`，旧 AntD 模板从活动目录移除（回退靠 git 历史）。
- 新模板补齐旧契约的全部组件、属性和四类锚点。
- 重写 `prototype-writing.md`、`prototype-visual-spec.md`、`prototype-visual-craft.md`、`prototype-page-types.md`、`prototype-mark-injection.md`、`contracts/prototype-review-checklist.md`。
- 重写 `spm-prototype`、`spm-prototype-review`、`spm-prototype-mark` 的原型相关段落，补 `spm-fix` 的传播口径。
- 适配 `prototype-consistency-check.py`、`prototype-mark-notes.py`、`prototype-inspect.mjs`、`mark/mark.js`、`devcheck.js` 与 3 份 pytest fixture。
- 同步 `USAGE.md`、`README.md` 的 AntD 表述。
- 引入 interface-design：`.interface-design/system.md` + 视觉工艺规则。
- 重做 7 个样板页并在浏览器验收。

### 3.2 本轮不修改

- 9 个旧项目的 `output/prototype/`（保持 AntD，冻结）。
- Design、PRD、验证包的事实内容。
- AntD 之外的其他 skill 阶段（Align / Design / PRD）。
- `references/design-sources/ant-design-official/` 文档本身（保留为历史设计资料，不再作为控件规范入口）。
- 不新增检查脚本（仓库规则 §1 #5）。

### 3.3 不可逆动作

- 删除 `templates/prototype/` 现有 AntD 实现：不可逆，但有 git 历史。
- 删除 `vendor/babel.min.js`：不做。浏览器内 JSX 转译仍需要它。
- 删除 `templates/prototype-shadcn/`：在内容并入 `templates/prototype/` 且验收通过后执行，避免中途两套并存。
- 删除 `scripts/prototype-shadcn-runtime-builder/`：并入 `scripts/prototype-runtime-builder/` 后执行。
- 旧项目迁移：本轮不做，不存在不可逆风险。

## 4. 用户决策

| ID | 决策问题 | 选项与取舍 | 结论 |
|---|---|---|---|
| D-1 | 模板路径如何处理 | A：`templates/prototype/` 直接换成 shadcn，AntD 只留 git 历史；B：保留 `prototype-shadcn/`，skill 指过去，仓库存在两套 | 已确认 A |
| D-2 | 字号档位 | A：`12 / 13 / 14 / 16 / 20 / 24`；B：沿用旧六档 `11/13/16/19/22/27` | 已确认 A |
| D-3 | 视觉系统文件位置 | A：`output/prototype/.interface-design/system.md`，随原型交付；B：只放模板，不随项目 | 已确认 A |
| D-4 | 旧 9 个项目 | A：冻结，不迁移；B：本轮批量迁移 | 已确认 A |
| D-5 | AntD 设计资料 | A：保留文档、技能不再引用；B：一并删除 | 已确认 A |
| D-6 | 工程路径 | A：保留旧路径契约（`src/routes.jsx`、`src/workflow.js`、`src/project.config.js`、`src/shared/role.jsx`、`src/shared/ui/`、`src/modules/`），只换内部实现；B：改成样张的 `src/prototype/` + `src/components/` | 推荐 A（理由见 F-1） |
| D-7 | 图表库 | A：保留 ECharts；B：换 recharts | 推荐 A（既有 `chartAxis`/`chartPalette`/看板 ≤4 图契约已在用） |
| D-8 | 表单 | A：自建 `Form` 兼容层；B：引 react-hook-form + zod | 推荐 A（零构建、无新依赖、旧写法可直接迁移） |
| D-9 | `scopeHint` | A：保留属性但不默认渲染提示条；B：照旧渲染 `Alert` | 推荐 A（用户明确原型不写研发口径解释） |
| D-10 | 侧栏层级 | A：删除 `group`/`groupIcons`，只用 `module` + `parent`；B：保留分组 | 推荐 A（用户明确「从来没有侧栏分组」） |

## 5. 方案

### F-1｜单一模板与目录契约（D-6）

- 将 `templates/prototype-shadcn/` 内容迁入 `templates/prototype/`，删除旧 AntD 源码与 `vendor/runtime.js`。
- **保留旧工程路径契约**，只换实现：`src/project.config.js`、`src/routes.jsx`、`src/workflow.js`、`src/shared/role.jsx`、`src/shared/ui/`、`src/shared/charts/Chart.jsx`、`src/modules/`。
- 理由：`prototype-consistency-check.py`、`prototype-inspect.mjs`、`mark/mark.js`、6 份规范、3 个 skill 和 9 个旧项目的心智模型都按此路径写；改路径收益为零、回归面最大。样张的 `src/prototype/` 与 `src/components/` 不保留。
- 目标目录：

```text
templates/prototype/
  index.html                 零构建入口（Tailwind browser + runtime + babel）
  原型工具.bat               1 本地预览 / 2 上传 Cloudflare
  vendor/runtime.js          React 19 + Radix + lucide + sonner + echarts
  vendor/tailwind-browser.js
  vendor/babel.min.js
  src/main.jsx
  src/App.jsx                壳层：侧栏 / 顶栏 / 页签 / 403 / KeepAlive
  src/project.config.js      name / shortName / copyright
  src/routes.jsx             路由注册表
  src/workflow.js            状态机与动作权限
  src/shared/role.jsx        ROLES + canSeeMenu + canAccessRoute
  src/shared/useHashRoute.js
  src/shared/devcheck.js
  src/shared/ui/index.jsx    业务层唯一出口：16 个业务组件 + 5 个 hook + 10 个高频基础件（分层规则见 F-1.5）
  src/shared/ui/primitives/  shadcn 65 件 + result / upload + toaster（见 §2.5），一组件一文件
  src/shared/ui/manifest.js  组件索引（68 基础件 + 16 业务组件 + 5 hook + 7 helper = 96 条，见 F-1.5）
  src/shared/ui/lib/utils.js cn = clsx + tailwind-merge（官方源 `@/lib/utils` 落点）
  src/shared/ui/hooks/       use-mobile.js、use-toast.js（官方源 hooks 落点）
  src/shared/ui/form.jsx     Form 兼容层薄壳：`export * from './primitives/form.jsx'`（唯一实现见 D-8）
  src/shared/ui/feedback.jsx useFeedback 的 sonner + AlertDialog 实现
  src/shared/charts/Chart.jsx 薄壳：`export * from '../ui/primitives/chart.jsx'`（保留旧 import 路径）
  src/styles/global.css      token + 排版 + 页签 + 表格间距
  src/modules/               7 个样板页（首次生成后按真实模块替换；临时验收页放 src/modules/demo/）
  mark/mark.js, mark/mark.css
  .interface-design/system.md
```

- 一次性打包工程并入 `scripts/prototype-runtime-builder/`，删除 `scripts/prototype-shadcn-runtime-builder/`；只有维护者执行 `npm install && npm run build`。
- vendor 三项：`runtime.js`（React 19 + Radix 28 件 + cmdk + vaul + react-day-picker + date-fns + react-resizable-panels + embla-carousel-react + input-otp + @shadcn/react + lucide + cva + clsx + tailwind-merge + sonner + echarts）、`tailwind-browser.js`、`babel.min.js`。
- 体积目标：`runtime.js` ≤3.0 MB（ECharts 计入）。超限时先按需打包 `echarts/core` + 4 类图表；仍超则上调目标并在 `system.md` 记理由，**不通过删组件达标**。

#### F-1.1｜`index.html` 必须同步改（否则零构建失效）

旧 `index.html` 用 `VIRTUAL_PATHS` 把 `src/shared/ui`、`src/shared/ui/contexts`、`src/shared/ui/DetailList`、`src/shared/ui/PageFooter`、`src/shared/charts/Chart` 直接映射到 `runtime.js` 内置模块。这意味着**改 `src/shared/ui/` 不生效，必须重建 runtime**，与「业务项目零构建可编辑」冲突。

改法：

- 删除 `VIRTUAL_PATHS` 与 `RT.sharedUi` / `RT.sharedContexts` / `RT.sharedDetailList` / `RT.sharedPageFooter` / `RT.sharedCharts` 映射；`src/shared/**` 一律走真实文件加载（`fetchCandidate` 已支持 `.jsx`/`.js`/`index.jsx`）。
- `VIRTUAL_BARE` **保留现有 5 个 React 键不动**：`react` / `react/jsx-runtime` / `react/jsx-dev-runtime` / `react-dom` / `react-dom/client`（`src/main.jsx:1` 用 `react-dom/client`，Babel `runtime: 'automatic'` 会生成 `react/jsx-runtime`，删任一即首屏失败）。在其上**追加**：`@radix-ui/*`（逐个列全，不用通配） / `lucide-react` / `class-variance-authority` / `clsx` / `tailwind-merge` / `sonner` / `echarts` / **`cmdk` / `vaul` / `react-day-picker` / `date-fns` / `react-resizable-panels` / `embla-carousel-react` / `input-otp` / `@shadcn/react/message-scroller` / `@shadcn/react/questionnaire`**。删除 `antd` / `antd/locale/zh_CN` / `@ant-design/icons` / `dayjs` / `dayjs/locale/zh-cn`。**不得添加 `cn`**（官网别名，已按 §2.5 第 2 类改写为 `../lib/utils.js`）。
  - `@shadcn/react` **没有根导出**（实测 `npm view` 只暴露 `./questionnaire`、`./message-scroller` 两个子路径），`VIRTUAL_BARE` 必须按子路径写两个 key，runtime-entry 也必须用子路径 import，写包名会解析失败。
- Babel presets 增加 `['typescript', { allExtensions: true, isTSX: true }]`（`babel.min.js` 已内置，实测可擦除 `.tsx` 类型）。
- `<head>` 增加 `<script src="./vendor/tailwind-browser.js"></script>`，并把样张里的 `@custom-variant` / `@theme inline` 块迁入。
- 错误页颜色改 `var(--destructive)` / `var(--card)` / `var(--border)`，不写 `#hex`。
- 样式链：`theme.css` 合并进 `src/styles/global.css`，只保留一个 `<link>`。
- `mark/mark.css` + `mark/mark.js` 保持在 `</body>` 前。

#### F-1.4｜runtime-entry 必须去掉模板源码

现有 `scripts/prototype-runtime-builder/src/runtime-entry.jsx:12-16` 直接 import 5 个模板文件（`shared/ui/index.jsx`、`shared/charts/Chart.jsx`、`shared/ui/DetailList.jsx`、`shared/ui/PageFooter.jsx`、`shared/ui/contexts.jsx`），并在 `:36-40` 导出 `RT.sharedUi/sharedContexts/sharedDetailList/sharedPageFooter/sharedCharts`。这与 F-1.1「删 `VIRTUAL_PATHS`、shared 走真实文件」直接冲突：不删会出现 runtime 里一份、磁盘上一份的重复模块，改 `src/shared/` 仍然不生效。

改法：并入后的 `scripts/prototype-runtime-builder/` 入口**只保留第三方包**（React 19 / Radix / lucide / cva / clsx / tailwind-merge / sonner / echarts / tailwind browser 拷贝 / babel 拷贝），删除上述 5 条 import 与 5 个 `RT.shared*` 导出。T-1 完成判据加一条：`vendor/runtime.js` 中 `Select-String 'sharedUi|sharedCharts|sharedContexts|sharedDetailList|sharedPageFooter'` 为 0。

#### F-1.5｜组件索引与导出分层（防止 68 件全进首屏）

**问题（已实测，不是推测）**：`templates/prototype/index.html:139-154` 的依赖收集插件只认 `ImportDeclaration` / `ExportNamedDeclaration` / `ExportAllDeclaration`，`preloadModule` 在 `:157` 对 `deps` 做递归 `Promise.all`，`requireModule` 在 `:177` 遇到未预加载模块直接 throw。因此**任何静态 import 都是首屏全量编译**，没有懒加载。

实测基线：Node 20 + `templates/prototype/vendor/babel.min.js`（与浏览器同一份）+ `env` / `react` / `typescript` 三个 preset，**同一进程内三组交替跑 3 轮**（排除机器差异）：

| 集合 | 文件数 | 字节 | 3 轮总耗时 | 每文件均值 |
|---|---|---|---|---|
| 候选样张 `src/components/ui/*.tsx` | 30 | 91 KB | 500 / 507 / 759 ms | 16.7–25.3 ms |
| registry 原始源：`new-york` 52 组件 + 官方 `chart` / `form` 两源 = 54 组件共 55 个 `ui_*` 文件（多出 `toaster.tsx`），加 `hooks/use-toast.ts` 共 56 文件；`v4` 7（含 `direction`）；`v4+base` 3。合计 66 文件。`combobox` 自建不采。与 §2.5 最终 68 件口径不同，仅用于量级 | 66 | 218 KB | 1199 / 1222 / 1246 ms | 18.2–18.9 ms |
| 旧模板 `templates/prototype/src` | 22 | 123 KB | 639 / 660 / 678 ms | 29.0–30.8 ms |

读法：

- **单次编译耗时与文件数近似线性**（66 件是 30 件的 1.58–2.49 倍，文件数比 2.20），但**单次运行绝对值的抖动可达 ±30%**（30 件三轮 500→759 ms），所以任何单次毫秒数都不能当验收基线。
- 量级结论只有一条：**约 218 KB / 66 文件的 UI 源码，Babel 编译在 1.2–1.25 秒量级**；低配办公机（本项目实际使用者多为这类机器）应预期接近上界甚至更高。
- 旧模板 22 文件 0.64–0.68 秒，说明「零构建首屏编译」本身可接受；**不可接受的是把 68 件全塞进一个 barrel**：按 66 件实测是旧模板的 1.77–1.95 倍（同轮次 1.84–1.88），68 件约 1.82–2.01 倍。

因此判据不引用上表任何毫秒数，只认两件事：

1. **架构上不允许 68 件全量进 barrel**（设计约束，与具体耗时无关）。
2. **T-9 在被测机器上现场测首屏**（`load` 到 `[data-page]` 出现），阈值 1.5 s 按该机器实测值判定；超阈值按本节末尾的评估路径处理。

改法（三条，全部为硬约束）：

1. **barrel 分两层，不做 `export *`**：
   - `src/shared/ui/index.jsx`（业务层唯一出口）= 旧契约 28 项 + **10 个高频基础件**（`Button` / `Input` / `Select` / `Card` / `Badge` / `Label` / `Table` / `Dialog` / `Tabs` / `Tooltip`），共 **38 个具名导出**，**禁止 `export *`**。
     - 旧契约 28 项 = 16 个业务组件（`PageHeader` / `SectionCard` / `MetricCard` / `Toolbar` / `QueryCard` / `DataTable` / `DetailList` / `StatusTag` / `FlowActions` / `BatchBar` / `RowActions` / `IconButton` / `FormSection` / `ActionBar` / `EmptyState` / `PageFooter`）+ 5 个 hook（`useRole` / `useShell` / `useFeedback` / `useDirtyGuard` / `useWorkflows`）+ 3 个 context（`RoleContext` / `WorkflowContext` / `ShellContext`）+ `Chart` / `chartPalette` / `chartAxis` + `confirmDanger`。
     - 这是 `templates/prototype/src/shared/ui/index.jsx` 现有导出面（实测 28 项），不得为了「干净」删减，否则存量页面 import 直接失败。
   - 其余 58 个基础件**不进 barrel**，需要时按 `../../shared/ui/primitives/<name>.jsx` 直接引用；`primitives/` 内部互相引用一律相对路径（`./x.jsx`、`../lib/utils.js`），不经 barrel。
   - 理由：barrel 一旦 `export *`，`preloadModule` 会把 68 个文件全部编译；分层后首屏只编译业务组件实际用到的那几个基础件。新增基础件到 barrel 必须先在 `manifest.js` 登记（见第 2 条），否则 review 判 P1。
2. **新增机器可读索引 `src/shared/ui/manifest.js`**（纯数据，无副作用，不进首屏渲染路径）：
   ```js
   export const UI_MANIFEST = [
     { name: 'Button', kind: 'primitive', path: 'primitives/button.jsx', inBarrel: true,
       用途: '触发动作', 适用页型: ['全部'], props: ['variant', 'size', 'disabled', 'loading'] },
     { name: 'DataTable', kind: 'business', path: 'index.jsx', inBarrel: true,
       用途: '标准数据表格', 适用页型: ['标准查询表格', '批量操作表格'], props: ['columns', 'dataSource', 'rowSelection'] },
     // ... 68 个基础件 + 16 个业务组件 + 5 个 hook + 7 个 helper 逐条登记
   ];
   ```
   判据：条目数 = 68 基础件 + 16 业务组件 + 5 hook + **7 helper** = **96**；helper 逐条登记，**不得合并**（`RoleContext` / `WorkflowContext` / `ShellContext` / `Chart` / `chartPalette` / `chartAxis` / `confirmDanger`）。`kind` 取值 `primitive|business|hook|helper`；每条含 `name` / `kind` / `path` / `用途` / `适用页型` / `props` 六个字段；`inBarrel: true` 的条数必须等于 `index.jsx` 的实际具名导出数 **38**（= 10 基础件 + 16 业务组件 + 5 hook + 7 helper，用脚本比对，不一致即失败）。`manifest.js` 只被 skill / review / 生成器读取，**不得被业务页面 import**。
3. **「页型 → 组件组合」常驻表**：写进 `references/prototype-writing.md` 开头约 30 行的常驻段（不放进按需加载的详表），每行 = 页型 + 必用业务组件 + 推荐基础件 + 禁止项。`skills/spm-prototype/SKILL.md` 只写一句「先查页型表，查不到再翻 65 件详表」，避免 SKILL.md 被组件清单撑爆。

**本轮不做运行时动态 import**：零构建 loader 要支持 `ImportExpression`（`import()`），还要改 `KeepAliveOutlet` 的预加载与页签预热逻辑，改动面大于收益。先按上面三条落地；T-9 实测首屏 > 1.5 s 时再评估。

#### F-1.2｜`src/theme/vben.js` 的处置

不能直接删：`Chart`、`shared/ui`、`App.jsx` 都 import 它的 `shell` / `fontSizes` / `chartPalette` / `chartAxis`。

改法：把文件改名为 `src/theme/tokens.js`，只导出 `shell`（侧栏 256 / 顶栏 56 / 页签 40）、`chartPalette`、`chartAxis`；删除 `vbenTheme` / `cssVars` / `fontSizes`（字号统一进 CSS）。所有 import 同步改路径。`global.css` 中 100 行 `.ant-*`（140 次出现）与 64 次 `--vben-*` 规则整段删除，改由 shadcn token 与 Tailwind 工具类承担。

#### F-1.3｜`proto-*` class 的处置

`scripts/prototype-inspect.mjs:425,842` 与 `mark/mark.js` 依赖 `.proto-toolbar-actions` / `.proto-query-actions` / `.proto-row-actions` / `.proto-data-table-wrap` / `.proto-field-control` / `.proto-query-card` / `.proto-toolbar`。

改法：新组件**保留这些 class 名**（同时加 Tailwind 工具类），不改巡检与标注的选择器契约；只把 `.ant-*` 换成 `[data-*]`。这样 `proto-*` 不需要批量替换，回归面最小。

**同时必须保留的非 `.ant-*` 壳层 class**（漏一个就会让巡检静默跳过，出现「0 issue 但其实没检查」）：

| class | 消费方 | 出处 |
|---|---|---|
| `.page-action-bar` | `prototype-inspect.mjs:399,411,425,464`、`devcheck.js:319` | `ActionBar` |
| `.page-footer` | `prototype-inspect.mjs:395,464` | `PageFooter` |
| `.page-head-actions` | `prototype-inspect.mjs:425`、`devcheck.js:319` | `PageHeader` actions 容器 |
| `.page-title` | `devcheck.js:106` | `PageHeader` 标题 |
| `.brand` | `prototype-inspect.mjs:343`、`devcheck.js:94` | 侧栏品牌区 |
| `.detail-list` / `.detail-list-textarea` | `devcheck.js:250` | `DetailList` |
| `.detail-list-card` / `.detail-list-bare` / `.detail-list-textarea-card` / `.detail-list-textarea-bare` | `devcheck.js:304` | `DetailList` 容器变体 |
| `.proto-form-section` / `.proto-query-card` / `.proto-flow-actions` / `.proto-batch-bar` | `devcheck.js:304,319` | 对应业务组件 |

验收方式：T-12 对 7 个样板页跑 `prototype-inspect.mjs`，输出中 `layoutIssues` 与 `devcheckWarnings` 两个数组必须存在（允许为空数组，但键不得缺失），且新增的 `visual` 段必须存在并含下面 **6** 个键；任一探针「未命中元素」按 P1 处理。

`prototype-inspect.mjs` 现在只产出 `layoutIssues`（kind 仅 `broken_image` / `missing_page_anchor` / `abnormal_block_gap`）与 `devcheckWarnings`，没有 `layout` / `checks` / `visual` 键。F-6 必须给 `auditCurrentPage` 增加 `visual` 段，键固定为：

| 键 | 取值 |
|---|---|
| `headerBorderAlpha` | 顶栏 `borderBottomColor` 的 alpha（0–1，保留 2 位） |
| `tabbarBorderAlpha` | 页签栏 `borderBottomColor` 的 alpha |
| `activeTabBorderWidth` | 激活页签 `borderBottomWidth`，单位 px |
| `tableFirstCellLeft` / `cardTitleLeft` | 表体首列与卡片标题的 `getBoundingClientRect().left` |
| `tableHeadFirstCellLeft` | 表头首列 `left` |

即 6 个键：`headerBorderAlpha`、`tabbarBorderAlpha`、`activeTabBorderWidth`、`tableFirstCellLeft`、`cardTitleLeft`、`tableHeadFirstCellLeft`。

**表格探针只在含表格的页面执行**（账单管理、出库记录、批量核销、账单详情）；工作台、出库申请、计费规则配置三个页面没有表格，三个 `table*` 键返回 `null`，7.3 的差值判定跳过而不算失败。

判定改为直接比对上述键值，不再引用不存在的 `layout` / `checks` 段名。

### F-2｜组件契约补齐（关键）

在新模板里按旧名与旧属性实现，保证 skill 与评审不用改调用方式：

| 组件 | 必须支持的属性 |
|---|---|
| `PageHeader` | `prefix` / `title` / `subtitle` / `onBack` / `actions` / `className`；`route.menu` 或 `isPrimaryPage` 时返回 `null` |
| `SectionCard` | `title` / `count` / `extra` / `loading` |
| `MetricCard` | `title` / `value` / `suffix` / `trend` / `trendLabel` / `icon` |
| `Toolbar` | `children` / `actions` / `onSearch` / `onReset` / `searchText` / `resetText` / `primary` / `className` / `title`（默认「筛选条件」，用于 `data-mark-scope`） |
| `QueryCard` | `form` / `items` / `children` / `defaultCollapsed` / `visibleCount` / `initialValues` / `onSearch` / `onReset` / `primary` / `className` / `title`（默认「查询条件」，用于 `data-mark-scope`） |
| `DataTable` | 列字段：`key` / `dataIndex` / `field` / `title` / `children`（分组表头）/ `render` / `width` / `align` / `ellipsis` / `isAction` / `valueType`（money/number/percent/text/status）/ `flow` / `fixed: 'start'|'end'`；表属性：`dataSource` / `rowKey` / `loading` / `pagination` / `rowSelection` / `scroll`（默认 `x:'max-content'`）/ `scopeHint` / `emptyTitle` / `emptyDescription` / `className` |
| `DetailList` | `title` / `extra` / `items[].field/span/roles` / `variant: 'pair'|'text'` / `column` / `card` / `loading` / `className` |
| `StatusTag` | `flow` / `state` / `status` / `text` / `color`，读 `workflow.js` |
| `FlowActions` | `flow` / `record` / `statusKey` / `onAction` / `handlers` / `size` / `className`；动作项支持 `confirm` / `disabledReason` / `hideWhenDisallowed` |
| `BatchBar` | `selectedCount` / `onClear` / `actions`（动作项支持 `clearAfter`） / `className` |
| `RowActions` | `items`（`roles` / `onClick` / `confirm`） / `maxVisible = 3` / `className`，超出收进「更多」 |
| `IconButton` | `icon` / `danger` / `loading` / `disabled` / `ariaLabel` / `title` / `operation` / `onClick` |
| `FormSection` | `title` / `extra` / `card` / `children` / `className` |
| `ActionBar` | `actions` / `children` / `footer` / 吸底 / 上边框 |
| `EmptyState` | `icon` / `title` / `description` / `action` / `compact` |
| `PageFooter` | `text`，默认 `projectConfig.copyright` |
| hook | `useRole` / `useShell` / `useFeedback` / `useDirtyGuard` / `useWorkflows` |

#### F-2.1｜Form 兼容层（D-8）

必须支持旧页面写法，避免存量业务页面在迁移时重写表单语义：

- `<Form form={form} layout="vertical" initialValues={...}>`
- `<Form.Item name label field rules>`；`rules` 支持 `required` / `message` / `pattern` / `min` / `max`
- `Form.useForm()` 返回 `getFieldsValue` / `getFieldsValue(true)` / `setFieldsValue` / `resetFields` / `validateFields`
- 校验错误渲染在控件下方，`aria-invalid` 与 `aria-describedby` 同步
- 控件：`Input` / `InputNumber` / `Textarea` / `Select` / `DatePicker` / `RangePicker` / `Radio.Group` / `Switch` / `Checkbox` / `Tabs`
- `DatePicker` / `RangePicker` 用原生 input 实现，值与字符串双向转换，不引入 dayjs：
  - 默认（日粒度）渲染 `<input type="date">`，值为 `YYYY-MM-DD`
  - `picker="month"` 渲染 `<input type="month">`，值为 `YYYY-MM`（存量 `ListQueryDemo.jsx:286,377` 用法，不能用 `type="date"` 代替）
  - `picker="year"` 渲染 `<input type="number" min="1970" max="2100">`，值为 `YYYY`
  - `RangePicker` 渲染两个同类型 input，用 `至` 分隔，值为 `[start, end]`

以下 6 条是存量 3 个样板页（`ListQueryDemo` / `FormDemo` / `ConfigFormDemo`）实际用到、缺一条就复刻不了的能力，必须一并实现：

| # | 能力 | 存量用法 |
|---|---|---|
| 1 | `Form.Item valuePropName="checked"` | `FormDemo.jsx:205`、`ConfigFormDemo.jsx:80`（`Switch` 绑定 boolean） |
| 2 | `Input.TextArea` 子组件别名 | `ListQueryDemo.jsx:382`、`FormDemo.jsx:187,192`、`ConfigFormDemo.jsx:105` |
| 3 | `Row` / `Col` 24 栅格：`gutter` / `span` / `xs` / `md` / `align` | `ListQueryDemo.jsx:354-380`、`FormDemo.jsx:92,110,162`、`ConfigFormDemo.jsx:44,78` |
| 4 | `Steps`（`current` / `items` / `direction`） | `FormDemo.jsx:95` |
| 5 | `Modal`（`open` / `title` / `onCancel` / `onOk` / `footer` / `width`） | `ListQueryDemo.jsx:343` |
| 6 | `DatePicker picker="month"`，值为 `YYYY-MM` | `ListQueryDemo.jsx:286,377` |

若最终决定不复刻某条旧写法，必须同时改 §8 风险行与 F-7 验收口径，不允许两处并存。

#### F-2.2｜`scopeHint`（D-9）

保留属性不破坏调用，但**默认不渲染提示条**：用户明确「原型上不写面向研发口径的解释文字」。数据范围差异靠角色切换实测，不靠横幅说明。

#### F-2.3｜`Chart`

保留 ECharts：`Chart` 组件 + `chartAxis` + `chartPalette` 从 `src/shared/ui` 与 `src/shared/charts/Chart.jsx` 导出；看板图表 ≤4；空态与 loading 由 `Chart` 内部处理。

#### F-2.4｜hook 返回结构（必须与旧版一致）

样张的 `useRole()` 返回 `{ role, setRole }`，旧契约是**直接返回 role 对象**（`role.key` / `role.name`）。这是最容易漏、且会让所有业务页面报错的一处：

| hook | 必须返回 |
|---|---|
| `useRole()` | role 对象本身（`{ key, name, ... }`），不是 `{ role }` |
| `useShell()` | `{ isPrimaryPage, route, projectConfig, navigate, homePath, registerLeaveGuard, setRole }`（`setRole` 用于角色切换，与 `RoleSetterContext` 二者至少提供一个） |
| `useWorkflows()` | `workflows` 对象本身 |
| `useFeedback()` | `{ message, modal, notification, confirmDanger }` |
| `useDirtyGuard(dirty, message)` | `{ requestNavigation }` |

`RoleContext.Provider` 的 value 必须是 role 对象；角色切换通过独立的 `RoleSetterContext`（或 `useShell().setRole`）暴露，不能塞进 `useRole()` 返回值。

DOM 锚点由组件自动输出，业务页面禁止手写，保持 `prototype-consistency-check.py` 现有规则：

- `data-page`：**由 `src/App.jsx` 的页面容器输出**（不是业务页面、不是 `PageHeader`），值取 `route.title`；同时输出 `data-primary={menu ? 'true' : 'false'}`。样张当前缺这一处，直接照抄会让 `devcheck.js`、`prototype-inspect.mjs`、`mark.js` 全部找不到页面根。
  - **KeepAlive 唯一性（硬约束）**：同一时刻 DOM 中只能有 **1 个** `[data-page]`。KeepAlive 缓存的非激活页签容器必须改为 `data-page-inactive="<title>"`，不带 `data-page`；切换到该页签时才换回。理由：`devcheck.js:75,280-283` 取首个并断言数量为 1，`prototype-inspect.mjs:329`、`mark/mark.js:729` 取首个；不隔离会让自检恒报规则 11、巡检与标注读到隐藏页。
  - 三个消费方同步改为可见性限定：`devcheck.js` 用 `[data-page]:not([hidden])` 且排除 `data-page-inactive` 祖先；`prototype-inspect.mjs:259,329,388,875,902` 同上；`mark/mark.js:729,857` 同上（`attributeFilter` 加 `data-page-inactive`）。
- `data-field`：表格列、详情项、表单项，值取 `field ?? label`。
- `data-operation`：所有业务按钮，值取 `operation ?? 文本`。
- `data-state`：状态标签，值取状态中文名。
- `data-role-switch`：顶栏角色切换**触发器**（替代 `.app-header .user-info`），由 `src/App.jsx` 顶栏输出，值为当前角色名。
- `data-role-option`：角色下拉的**每个选项**，值取 `role.key`；`prototype-inspect.mjs` 的 `switchRoleUi` 改读这两个属性，等待条件用 `[data-role-switch]` 的文本包含目标角色名。
- `data-mark-scope`：标注浮窗的区块范围，**值为区块标题文本**。生产者与取值：

  | 组件 | 取值来源 |
  |---|---|
  | `SectionCard` / `FormSection` | `title` |
  | `DetailList` | `title` |
  | `QueryCard` | 新增 `title` 属性，默认「查询条件」 |
  | `Toolbar` | 新增 `title` 属性，默认「筛选条件」 |
  | Dialog / Drawer 内容区 | 弹层标题 |

  `mark.js` 按属性值匹配同名区块，删除 `.ant-card-head-title` / `.ant-descriptions-title` / `.ant-modal-title` / `.ant-drawer-title` 的标题启发式（`mark.js:213-222`）；无值时回退可见 `[data-page]`。同名区块各挂各的，不允许只写布尔值。

### F-3｜视觉系统

写入 `references/prototype-visual-spec.md`，并在 `system.md` 固化：

- 字体：`system-ui / PingFang SC / Microsoft YaHei`；字重 400 正文、500 标签与按钮、600 标题，禁止 700+。
- 字号六档：`12 / 13 / 14 / 16 / 20 / 24`。
- 间距：布局档位 `4 / 8 / 12 / 16 / 24 / 32 / 48`（区块间距、卡片内边距、栅格 gutter 只用这些值）。**控件内部**的 `6`（`py-1.5`）与 `10`（`px-2.5`）允许存在，仅限按钮、输入框、下拉项、页签项这类控件自身内边距，不得用于布局。
- 圆角：`4 / 6 / 8 / 10` 四档，用途固定 —— 标签与角标 4、控件（输入框/按钮/下拉/页签）6、次级容器（查询卡内嵌块、提示条、表头分组）8、卡片与浮层（弹窗/下拉面板）10。`rounded-full` 仅允许头像、Switch、Progress、圆点指示器这 4 类；`rounded-2xl/3xl` 归零。
  - **token 必须显式改成 px**，否则类名与数值对不上：`@theme inline` 里 `--radius-sm: 4px`、`--radius-md: 6px`、`--radius-lg: 8px`、`--radius-xl: 10px`（样张当前是 6/8/10/14，必须改）。
- 深度策略：**边框为主 + 四级阴影梯**。控件 `shadow-xs`、卡片 `border + shadow-sm`、下拉与浮层 `border + shadow-md`、弹窗 `shadow-lg`。同一容器不得「边框 + `shadow-md` 以上」并存；`shadow-xl/2xl` 归零。
- 壳层尺寸：侧栏 256、顶栏 56、页签栏 40、内容宽 `max-w-7xl`、页面内边距 `16/24`。
- 页面骨架：菜单页无标题；内页有标题 + 返回；页面级操作在底部 `ActionBar`；列表页为「查询 → 列表卡 → 操作栏 → 页脚」。

#### F-3.1｜页签层级（针对「突兀 / 层级有问题」）

- 顶栏：白底，底边 `1px solid var(--border)`，不透明。
- 页签栏：白底，底边 `1px solid color-mix(in oklab, var(--border) 45%, transparent)`，比顶栏浅一档，形成两级。
- 页签项：高 32，圆角 6，左右内边距 12，字号 13；非激活 `--muted-foreground` + 400；激活 `--foreground` + 500，底部 2px `--foreground` 指示条，与页签栏底边贴合（`-mb-px`）。
- hover：文字转 `--foreground`，背景 `--accent`（60% 透明），过渡 120ms。
- 关闭按钮 16×16，仅激活或 hover 显示；固定首页签无关闭。
- 页签栏与内容区之间不画第三条线；内容区顶部留 16 间距。

#### F-3.2｜表格边距（针对「表格左边边距不对」）

- 表格卡片 `padding: 0`，表头与表体同列同 padding。
- 单元格：上下 12、左右 16；首列与末列同为 16。
- 表头：`--muted/50` 背景，13px/500，`--muted-foreground` 文字。
- 表体：14px/400，行高 ≥44，行分隔 `1px var(--border)/60`。
- 卡片标题左内边距 16，与首列左边界对齐；查询卡、表格卡、页脚左边界同为内容区 x=24。

### F-4｜interface-design 落地

不依赖外部 skill 运行时，按 MIT 收编为仓库内资料与规则：

- 新增 `references/design-sources/interface-design/`：`LICENSE`（MIT 原文）、`system-template.md`（Direction / Tokens / Patterns / Decisions 四段）、`craft-rules.md`（可判定子集）、`README.md`（来源、版本日期、与本仓库映射关系）。
- 重写 `references/prototype-visual-craft.md` 为可执行子集，只保留能判定的条目：
  1. **一屏一焦点**：每页主按钮（`variant="default"`）≤1；同级区块标题 ≤3。
  2. **声量递减**：相邻层级字号差 ≤1 档；同屏字重种类 ≤3（400/500/600）。
  3. **空间节奏**：区块间距 > 块内间距；**布局间距**落在 `4/8/12/16/24/32/48`；**控件内部**（按钮/输入框/下拉项/页签项自身的内边距）允许 `6`（`py-1.5`）与 `10`（`px-2.5`），见 F-3。
  4. **微妙分层**：同屏深度策略只允许一种；卡片不得「边框 + shadow-md 以上」并存。
  5. **克制**：同屏强调色体系 ≤1；不叠卡片（卡片内不再套带边框卡片）；无装饰性渐变。
  6. **状态齐全**：每个可交互元素具备 default / hover / focus-visible / disabled；数据具备适用的 loading / empty / error。
  7. **静态打磨**：过渡只写具体属性，时长 120–180ms；`prefers-reduced-motion` 下关闭位移。
- 每个原型生成 `.interface-design/system.md`，模板自带默认版本，字段固定为：Direction / Tokens（Spacing、Colors、Radius、Typography）/ Patterns（Button、Card、Table、Form）/ Decisions（决策表，带日期与理由）。
- `spm-prototype` 写页面前读 `system.md`；`spm-prototype-review` 以 `system.md` 为判据；`spm-fix` 改 token 时同步 `system.md` 与受影响页面。

### F-5｜Skill 与规范改写

| 文件 | 改什么 |
|---|---|
| `skills/spm-prototype/SKILL.md` | description 与正文去掉 AntD/Vben；组件清单与属性改 F-2 契约；增加「读 `system.md`」「页面骨架」「页签只收 `menu: true`」「先查 `prototype-writing.md` 页型表，查不到再翻 65 件详表，组件名以 `manifest.js` 为准」硬规则；删除 `theme/vben.js` 与 `@ant-design/icons` 入口 |
| `skills/spm-prototype-review/SKILL.md` | description 改 shadcn；第 17 行工程入口保持 `src/routes.jsx` 等路径；第 30 行五条专项全部换 shadcn 口径（字号六档、侧栏 256/顶栏 56/页签 40、lucide、`[data-result]`、`system.md` 判据） |
| `skills/spm-fix/SKILL.md` | 传播契约补 `.interface-design/system.md` 与视觉 token；原型分支检查命令保持 `prototype-consistency-check.py` |
| `skills/spm-prototype-mark/SKILL.md` | 路径保持 `routes.jsx`；补 `[data-mark-scope]` 作用域说明 |
| `references/prototype-writing.md` | 开头补约 30 行常驻「页型 → 组件组合」表（页型 + 必用业务组件 + 推荐基础件 + 禁止项，见 F-1.5 第 3 条）；按 §2.5 重写**组件目录**（65 个 shadcn 组件 + result / upload，逐条给 import 路径与用途）+ 按 F-2 重写 16 个业务组件与 5 个 hook；写明「barrel 38 项 / 其余 58 件直引 `primitives/`，先查 `manifest.js`」；图标改 lucide；图表保留 ECharts；锚点补 `data-mark-scope`；删除「备选模板」段；补一句「组件库已覆盖，不要在页面里手写基础控件」 |
| `references/prototype-visual-spec.md` | 按 F-3 全文重写，唯一出处为 `system.md` |
| `references/prototype-visual-craft.md` | 按 F-4 重写为可判定条目 |
| `references/prototype-page-types.md` | 样板路径改新模板；页型与组件组合保持；补「菜单页无标题、内页有标题+返回、操作在底部」 |
| `references/prototype-mark-injection.md` | 第 54、116–117、186–193 行 AntD 选择器改 shadcn 等价物 + `[data-mark-scope]` |
| `contracts/prototype-review-checklist.md` | 第 18/21/29–33 项改 shadcn 口径；新增「`system.md` 一致性」一项 |
| `USAGE.md` | 第 243 行改 shadcn 零构建描述 |
| `README.md` | 第 38/39/108 行改 shadcn 描述 |

### F-6｜工具链适配

| 文件 | 改什么 |
|---|---|
| `templates/prototype/index.html` | 按 F-1.1 改：删 `VIRTUAL_PATHS`、换 `VIRTUAL_BARE`、加 `tailwind-browser.js`、迁 `@theme inline`、错误页去 hex |
| `templates/prototype/src/styles/global.css` | 按 F-1.2 改：删 100 行 `.ant-*`（140 次）与 64 次 `--vben-*`，合并 `theme.css`，补 F-3.1/F-3.2 |
| `templates/prototype/src/theme/tokens.js` | 由 `vben.js` 改名，只留 `shell` / `chartPalette` / `chartAxis` |
| `scripts/python/prototype-consistency-check.py` | 第 5 行注释改「`routes.jsx` 或 `routes.js`」；第 509 行改为 `routes.jsx` 缺失时回退 `routes.js`，两者都缺才致命错误 |
| `scripts/python/prototype-mark-notes.py` | 第 455/463 行已兼容 `routes.*`，仅补 `data-mark-scope` 读取；不改判定逻辑 |
| `scripts/prototype-inspect.mjs` | 第 246 行路由探测兼容 `.js`；27 行 `.ant-*`（52 次）改 `[data-result]` / `[role=dialog]` / `[data-page]` / `[data-field]` / `table` / `thead th` / `[data-operation]`；菜单改 `aside nav a, aside nav button`；`switchRoleUi:305-311` 改读 `[data-role-switch]` 与 `[data-role-option]`（删除 `.app-header .user-info` 与 `.ant-dropdown-menu-item`）；`auditCurrentPage` 增 `visual` 段（键见 F-2 表）；所有 `[data-page]` 查询限定可见 |
| `templates/prototype/mark/mark.js` | 作用域改 `[data-mark-scope="<区块名>"]`，按属性值匹配，删除 `:213-222` 的 `.ant-card-head-title` / `.ant-descriptions-title` / `.ant-modal-title` / `.ant-drawer-title` 标题启发式，无值时回退可见 `[data-page]`；弹层改 `[role=dialog]`；字段改 `[data-field]`；删除全部 `.ant-*` |
| `templates/prototype/src/shared/devcheck.js` | 12 项检查改 shadcn 选择器与字号档位；保留「一级页标题」「研发解释文字」「写死颜色」「多主按钮」「空值统一」「横向溢出」「表头换行」「短值折行」「筛选形态」「详情禁用框」「占位标题」「锚点缺失/重复」 |
| `scripts/python/test-prototype-consistency-check.py:55` | fixture 去 `@ant-design/icons`，改 lucide |
| `scripts/python/test-design-index.py:280,639` | fixture 与最终路径一致 |
| `scripts/python/test-prototype-mark-notes.py:155` | fixture 与最终路径一致 |
| `原型工具.bat` | 不改 |

#### F-6.1｜视觉 token 全量清理（不接受「用户发现了才改」）

执行会话必须做一次全仓扫描：

```powershell
Get-ChildItem -Path skills,references,contracts,scripts/python,templates/prototype -Recurse -File |
  Where-Object { $_.Extension -in '.md','.js','.jsx','.css','.py','.mjs' -and $_.FullName -notmatch 'design-sources' } |
  Select-String -Pattern 'antd|@ant-design|\.ant-|--vben-|theme/vben|#1677ff|#1890ff'
```

期望：0 命中（`references/design-sources/ant-design-official/` 除外）。

字重不在这条里扫：`global.css` 的压字重 reset 必须保留 `font-bold` 字样，扫了永远不 0。字重走下面的独立命令。

字号与圆角同样必须全量核（否则会「用户发现了才改」）：

```powershell
# 字号：去重后必须只剩 12/13/14/16/20/24 这 6 档
# 注意：PowerShell 的 '**/*.jsx' 只匹配一层，必须用 Get-ChildItem -Recurse
Get-ChildItem 'templates/prototype/src' -Recurse -Include *.jsx,*.js,*.css |
  Select-String -Pattern 'text-\[(\d+)px\]|font-size:\s*(\d+)px' -AllMatches |
  ForEach-Object { $_.Matches } |
  ForEach-Object { $_.Groups[1].Value + $_.Groups[2].Value } |
  Sort-Object -Unique

# 命名档位同样要核（text-lg 等按 Tailwind 默认换算）
Get-ChildItem 'templates/prototype/src' -Recurse -Include *.jsx,*.js,*.css |
  Select-String -Pattern 'text-(xs|sm|base|lg|xl|2xl)\b' -AllMatches |
  ForEach-Object { $_.Matches } | ForEach-Object { $_.Value } | Sort-Object -Unique
```

命名档位换算：`xs`=12、`sm`=14、`base`=16、`lg`=18、`xl`=20、`2xl`=24。样张实测只出现 `text-lg` / `text-sm` / `text-xs` 三种。`lg`（18）不在六档内，**必须统一到 `text-xl`（20）**，`dialog.jsx:37` 改 `text-xl`；`sm`（14）与 `text-[13px]` 并存时以显式 px 为准（13 是中文正文档），不得混用；`xs`（12）与 `text-[12px]` 等价，保留。

样张实测当前去重结果为 `10,11,12,13,14,15,18,20,22,24`（10 档），必须收敛到 6 档。已知越档值（必须改）：`theme.css:125` 22px（页面标题→20）、`theme.css:130` 15px（区块标题→16）、`app-sidebar.jsx:124` 11px（副标题→12）、`app-header.jsx:105,117` 10px（快捷键提示与搜索前缀→12）、`NotFound.jsx:10` 18px（→20）。

```powershell
# 圆角：只允许 4/6/8/10 与 rounded-full
Get-ChildItem 'templates/prototype/src' -Recurse -Include *.jsx,*.js,*.css |
  Select-String -Pattern 'rounded-(sm|md|lg|xl|2xl|3xl)|border-radius:\s*[\d.]+rem|border-radius:\s*\d+px' -AllMatches
```

判定：`rounded-2xl` / `rounded-3xl` 命中数必须为 0；`rounded-full` 只允许出现在头像、Switch、Progress、圆点指示器（样张实测 6 处：`app-header.jsx:144`、`controls.jsx:32,39,61,83`、`BillDetail.jsx:134`，逐处核对用途）；`rounded-[4px]`（`controls.jsx:13`）改写为 `rounded-sm` 并确认 token 已改 4px。

阴影扫描（F-3 的深度策略同样要判）：

```powershell
Get-ChildItem 'templates/prototype/src' -Recurse -Include *.jsx,*.js,*.css |
  Select-String -Pattern 'shadow-(xs|sm|md|lg|xl|2xl)' -AllMatches
```

`shadow-xl` / `shadow-2xl` 必须为 0；`shadow-xs` 只允许控件，`shadow-sm` 只允许卡片，`shadow-md` 只允许浮层，`shadow-lg` 只允许弹窗。

字重扫描要排除中文压字重 reset，否则永远不 0：

```powershell
Get-ChildItem -Path skills,references,contracts,scripts/python,templates/prototype -Recurse -File |
  Where-Object { $_.Extension -in '.md','.js','.jsx','.css','.py','.mjs' -and $_.FullName -notmatch 'design-sources' } |
  Select-String -Pattern 'font-bold|font-extrabold|font-black' |
  Where-Object { $_.Path -notmatch 'styles[/\\]global\.css' }
```

`global.css` 里那段「中文压缩字重」reset（`body .font-bold, body .font-extrabold, body .font-black, body b, body strong { font-weight: 600 }`）是**用户要求保留的**，不属残留；T-10 判 0 时必须排除该文件。

### F-7｜样板页重做

按 `prototype-page-types.md` 的页型各出一页，全部走 F-2 组件与 F-3 视觉：

| 页 | 页型 | 必须覆盖 |
|---|---|---|
| 工作台 | 看板 | `MetricCard` ×4、`Chart` ≤4、无 `PageHeader` |
| 账单管理 | 标准查询表格 | `QueryCard` ≥5 项折叠、`valueType` money/percent/status、`fixed: 'end'` 操作列、分页 |
| 出库记录 | 轻量工具栏表格 | `Toolbar` ≤4 筛选单行 + 页内 `Tabs` |
| 批量核销 | 批量操作表格 | `rowSelection` + `BatchBar` + 确认弹窗 |
| 出库申请 | 多步骤表单 | `FormSection` ×3 + `useDirtyGuard` + 底部 `ActionBar` |
| 计费规则配置 | 配置类分组表单 | 多 `FormSection` + `Switch`/`Radio` + 底部保存 |
| 账单详情 | 内页详情 | `PageHeader` + 返回 + `DetailList` + `FlowActions` |

外加：`NotFound`（`[data-result="404"]`）与壳层 403（`[data-result="403"]`）。

**模板自带路由必须收敛为这 7 页**：样张 `src/prototype/routes.js` 实测是 **5 个业务页 + `*`**（工作台、账单管理、账单详情、计费规则配置、资产看板），相对 F-7 **缺 4 页**：出库记录、批量核销、出库申请，以及「资产看板」要改名为 F-7 里的页（对应「出库记录」或删除）。并轨时按 F-7 重排 `src/routes.jsx`，7 页 + `*` 兜底，不多不少。否则 §7.0 样例同步模板路由后会触发 `unregistered_route`。

## 6. 执行顺序

| 步骤 | 动作 | 完成判据 |
|---|---|---|
| T-0 | 冻结基线：记录旧模板文件数、vendor 体积、7 个样板页截图 | 截图存 `.tmp/baseline/` |
| T-0.5 | 造最小样例项目 `.tmp/prototype-sample/`（结构见下方 T-0.5 细则），页面名与 F-7 逐字一致，跑 `design-index.py compile` 生成索引 | 该目录下 `prototype-consistency-check.py --project-root .tmp/prototype-sample` 返回 **exit 0**（不是「只报业务差异」） |
| T-1 | 模板并轨：shadcn 内容按 F-1 迁入 `templates/prototype/`，删 AntD 源码与 runtime；按 F-1.4 去掉 runtime-entry 里的模板源码 import；**并轨后按 §7.0 刷新样例项目的 `routes.jsx` / `workflow.js`** | 目录只剩一套；`原型工具.bat` 可预览；`runtime.js` 中 `sharedUi|sharedCharts|sharedContexts` 为 0；刷新后 `--project-root .tmp/prototype-sample` 跑 consistency 仍 exit 0 |
| T-2 | 基础件按 §2.5 建齐 65 个 shadcn 组件 + result / upload + toaster（官方 toast.json 第 3 文件）；先补 19 个依赖进 runtime（清单见 §2.5）；先建 `lib/utils.js` 与 `hooks/use-mobile.js`、`hooks/use-toast.js`；按 F-1.5 建 `manifest.js` 与分层 barrel | 每个组件在临时验收页渲染一次，无 console error；`primitives/` 文件数 ≥ 68 且 `lib/utils.js`、`hooks/` 两文件存在；`runtime.js` ≤3.0 MB；`index.jsx` 无 `export *` 且具名导出 38 项 = `manifest.js` 中 `inBarrel: true` 条数 |
| T-3 | Form 兼容层（F-2.1） | `Form.useForm` + `rules` 校验可观察 |
| T-4 | 16 个业务组件 + 5 个 hook + 四类锚点 + `data-mark-scope` | 在 `src/modules/demo/` 的临时验收页逐组件渲染，DOM 中可查到对应 `data-*` 锚点；跑一次 consistency。**不依赖 T-9 的 7 个正式样板页**（那一步才做真实业务组合） |
| T-5 | `Chart` + `chartAxis` + `chartPalette` | 临时验收页渲染折线/柱/饼/环形 4 类图，无 echarts 报错；**不依赖 T-9** |
| T-6 | 壳层：侧栏三级（无分组）、顶栏、页签（F-3.1）、403、KeepAlive、`useDirtyGuard` 拦截、`data-role-switch` / `data-role-option` | 页签可开关、刷新恢复、越权拦截；开 3 个页签后 `document.querySelectorAll('[data-page]').length === 1`；三个角色切换后菜单与按钮权限一致 |
| T-7 | 视觉 token 与 F-3.2 表格间距落地 | 7 条扫描全部达标：① antd/vben（F-6.1 第 1 条，546–552 行命令）= 0；② 字号显式 px（F-6.1 第 2 条，558–565 行命令）；③ 字号命名档换算（F-6.1 第 3 条，567–571 行命令）；②③ 合并去重后必须逐字等于 `12/13/14/16/20/24`，出现 `text-lg` 即失败；④ 圆角（F-6.1 第 4 条，577–581 行命令）`rounded-2xl/3xl` = 0 且 `--radius-*` 为 4/6/8/10；⑤ 阴影（F-6.1 第 5 条，585–590 行命令）`shadow-xl/2xl` = 0；⑥ 字重（F-6.1 第 6 条，594–601 行命令）除 `styles/global.css` 压字重 reset 外 = 0；⑦ hex（7.1 节，736–740 行命令，含 `index.html`）= 0 |
| T-8 | interface-design 收编 + `system.md` + craft 改写 | 每条可判定 |
| T-9 | 7 个样板页（F-7），完成后删除 `src/modules/demo/` 临时验收页；`src/routes.jsx` 收敛为 F-7 的 7 页 + `*` | 1440×900 无横向溢出，操作栏吸底；首屏（`load` 事件到 `[data-page]` 出现）≤1.5 s，超过则按 F-1.5 评估动态 import；跑一次 consistency |
| T-10 | Skill 与规范（F-5） | F-6.1 扫描 0 残留（含字号去重与圆角档位） |
| T-11 | 脚本与测试（F-6） | 3 份 pytest 通过，巡检 0 error |
| T-12 | 全量回归：consistency + inspect + pytest + token 扫描 + 截图 | 全部通过，截图留档；样例项目的 `routes.jsx` 必须来自并轨后的 `templates/prototype/src`（用 `Select-String` 确认无 `antd`） |

## 7. 验收标准

### 7.0 T-0.5 样例项目细则（consistency 前置，必须先于 T-1）

已实测三条：

1. 仓库根跑 `prototype-consistency-check.py` 必然 exit 2（缺 `output/design/设计集清单.json`）。
2. 复制旧模板 `src/` + 任何真实项目 Design，`workflow.js` 的演示状态机（草稿/已确认/已缴清/已驳回，提交确认/确认账单/登记核销/驳回账单）全部报 `unknown_workflow_state` / `unknown_workflow_operation`，exit 1。旧模板的 workflow 是演示件，不能搬进样例。
3. 只写 `- 状态：xxx` 无效：`状态` 只在页面属性位置被识别；页面缺 `目的/角色/进入条件/数据范围/主要状态` 报 `missing_attribute`，compile 返回 1。操作块缺 `角色/确认/状态变化/失败与恢复/去向` 同样报错。

因此样例项目必须自建最小 Design + 最小 routes/workflow，不能只复制模板。

目录与文件：

```text
.tmp/prototype-sample/
  output/design/设计集清单.json
  output/design/模块设计/测试/测试.md
  output/prototype/src/routes.jsx    ← 自建，只登记 Design 里有的页面
  output/prototype/src/modules/...   ← 自建，页面组件
  .workflow/runtime/context/design/index/design-index.json   ← compile 产出
```

`设计集清单.json` 最小结构（`type` 只能是 `map/system/contract/module`）：

```json
{"schema_version":"shitpm-design-set/v1","files":[{"id":"MOD-001","path":"模块设计/测试/测试.md","type":"module","module":"测试"}],"decisions":[]}
```

`测试.md` 必须用固定实体标题（`页面：` / `区块：` / `字段：` / `操作：`），页面名与 F-7 的 7 个样板页**逐字一致**（工作台、账单管理、出库记录、批量核销、出库申请、计费规则配置、账单详情）。每页必须写全 5 个必填属性，每页至少一个 `区块：`（区块必填 `目的`）。

下面**只演示一页的写法**（已实测可编译）。7 页必须按同样结构复制 7 份，页面名换成 F-7 的名字；只写 1 页会得到「1 页 Design + 7 页 routes」，`unregistered_route` 必红。

> 下面围栏里是 `测试.md` 的**文件内容**，不是本计划的标题。

```markdown
## 页面：账单管理

- 目的：按账期汇总商户应缴费用
- 角色：收费员
- 进入条件：登录后从菜单进入
- 数据范围：本服务区
- 主要状态：草稿、已缴清

### 区块：查询条件

- 目的：按条件筛选账单

#### 字段：账单编号

- 业务含义：账单唯一编号
- 字段来源：系统生成
- 展示条件：始终显示
- 输入编辑：只读
- 取值默认：无
- 交互：无
- 校验反馈：无

#### 操作：查询

- 入口：点击查询按钮
- 角色：收费员
- 可用条件：始终可用
- 确认：无需确认
- 成功结果：列表按条件刷新
- 状态变化：无
- 失败与恢复：提示错误后保留条件
- 去向：当前页
```

`routes.jsx` 只登记上面写到的页面，一个不多一个不少，`title` 与 Design 页面名逐字一致。样例项目**不复制**旧模板的 `workflow.js` / `modules/demo/*` / `shared/*`，业务页面也**不写** `data-page`（手写锚点会被判 `manual_dom_anchor`）。

若保留 `workflow.js`，其每个 flow 的 `states[].label` 必须出现在所属页面的 `主要状态` 属性里，动作名必须登记为 Design 的 `操作：` 块（`状态：` 不是实体别名，单独写一个 `状态：` 块不会被索引收录）；做不到就删掉该文件。

已验证可跑通的顺序：

```powershell
python scripts/python/design-index.py compile --project-root .tmp/prototype-sample
python scripts/python/prototype-consistency-check.py --project-root .tmp/prototype-sample
```

实测基线（本次已验证）：`compile` 返回 `"ok": true`、exit 0；`consistency` 返回 `"ok": true`、`"exit_reason": "no_static_conflict"`、`"deterministic_conflicts": 0`、exit 0。

**T-1 之后必须刷新样例**：模板换实现后，把新 `templates/prototype/src` 的 `routes.jsx` / `workflow.js` 同步进样例（或按本细则重建），否则 T-4 / T-9 / T-12 验的还是旧 AntD 副本。

### 7.1 单一模板

- `templates/prototype/` 内 `Select-String 'antd|@ant-design|\.ant-|--vben-'` 为 0。
- 新项目复制模板后直接双击 `原型工具.bat` 可运行，无 `node_modules`、无构建。
- `vendor/` 三件齐备，`runtime.js` ≤3.0 MB。
- `src/shared/ui/primitives/` 文件数 ≥ 68，覆盖 §2.5 的 65 个 shadcn 组件 + `result` / `upload` + `toaster`；且 `src/shared/ui/lib/utils.js`、`src/shared/ui/hooks/use-mobile.js`、`src/shared/ui/hooks/use-toast.js` 三文件存在（T-2 与 7.1 同口径）。
- 导出分层按 F-1.5：`src/shared/ui/index.jsx` 只具名导出 38 项（旧契约 28 项 + 10 高频基础件），`Select-String -Pattern 'export \*'` 命中为 0；业务页面优先从 `src/shared/ui/` 取，需要其余 58 个基础件时按 `../../shared/ui/primitives/<name>.jsx` 直引，并在 `manifest.js` 有登记（`inBarrel: false`）。
- `src/shared/ui/manifest.js` 存在且可解析：条目数 = 96（68 基础件 + 16 业务组件 + 5 hook + 7 helper），`inBarrel: true` 条数 = `index.jsx` 具名导出数 = 38。
- `vendor/runtime.js` 中 `sharedUi|sharedCharts|sharedContexts|sharedDetailList|sharedPageFooter` 为 0（F-1.4）。
- `index.html` 与 `src/` 内 `#[0-9a-fA-F]{3,8}\b` 为 0（错误页与内联色不得留 hex）；例外：`public/favicon.svg`、`public/logo.png` 等图片资源不计。判定命令必须递归（PowerShell 的 `src/**` 只匹配一层，实测 0 命中是假阴性，真实有 3 处）：

```powershell
Get-ChildItem 'templates/prototype/index.html','templates/prototype/src' -Recurse -File |
  Where-Object { $_.Extension -in '.html','.jsx','.js','.css' } |
  Select-String -Pattern '#[0-9a-fA-F]{3,8}\b'
```

已知必须改：`index.html:218` 的 `#b91c1c`、`:219` 的 `#fef2f2` / `#fecaca`（样张实测）。

### 7.2 契约

- 16 个组件、5 个 hook 按 F-2 同名同属性可用。
- 四类锚点由组件输出，业务 JSX 手写数为 0（脚本可判）。
- `data-page` 由 `App.jsx` 输出。逐页导航时每页都能查到 `[data-page]` 且值等于 `route.title`；**任意时刻** `document.querySelectorAll('[data-page]').length === 1`（KeepAlive 非激活容器用 `data-page-inactive`）。两条同时成立，不矛盾：前者是「逐页切换时都能命中」，后者是「同一时刻只有一份」。
- 角色切换：顶栏存在 `[data-role-switch]`（值 = 当前角色名），下拉项带 `[data-role-option]`（值 = `role.key`）；`switchRoleUi` 不再依赖 `.app-header .user-info`。
- `prototype-consistency-check.py` 与 `prototype-mark-notes.py` 在新模板上返回通过。
- `test-prototype-consistency-check.py` / `test-design-index.py` / `test-prototype-mark-notes.py` 全部通过。

### 7.3 视觉

- 字号只出现 6 档（`12/13/14/16/20/24`），判定用 F-6.1 的两条扫描（显式 px + 命名档位）合并去重后逐字比对；字重只出现 400/500/600，`font-bold` / `font-extrabold` / `font-black` **除 `styles/global.css` 的压字重 reset 外**为 0。
- 页签：顶栏底线不透明、页签栏底线 45%、激活项 2px 指示条。判定：`prototype-inspect.mjs` 的 `visual` 段（F-2 已定义键名）满足 `headerBorderAlpha === 1`、`tabbarBorderAlpha` 在 `0.40–0.50`、`activeTabBorderWidth === 2`；截图存 `.tmp/verify/tabs-1440.png`。
- 表格：表头与表体同列同 padding，首列左边界 = 卡片标题左边界。判定：仅在含表格的 4 个页面执行，`visual` 段满足 `Math.abs(tableFirstCellLeft - cardTitleLeft) <= 1` 且 `Math.abs(tableHeadFirstCellLeft - tableFirstCellLeft) <= 1`；三个 `table*` 键为 `null` 时跳过不判失败；截图存 `.tmp/verify/table-1440.png`。
- 菜单页无标题；内页有标题 + 返回；页面级操作全部在底部操作栏。
- 一屏一个主按钮；同级标题不超过 3 个；强调色块不超过 2 处。
- 深度只有一种策略：边框 + 微阴影，无重阴影叠边框。

### 7.4 工具

- `prototype-inspect.mjs` 对 7 个样板页 0 issue、0 console error、0 failed request。
- 标注浮窗在详情页与列表页均能定位到正确区块；同名区块（如两页都有「账单列表」）各挂各的角标，不合并到页根。
- 角色切换后菜单、页签、按钮权限一致。
- 刷新后页签恢复，KeepAlive 保留筛选与表单状态。

## 8. 风险

| 风险 | 处理 |
|---|---|
| 组件属性补齐后行为与原 AntD 不一致 | 每个组件先在样板页验证再改规范；不追求像素一致，只保证语义一致 |
| Tailwind 浏览器运行时首屏变慢 | 保持本地 281 KB；实测超过 1.5s 再评估预生成 CSS |
| 锚点迁移导致标注错位 | 先在 2 个页面验证 `[data-mark-scope="<区块名>"]`，再批量改组件；T-12 必须验证「同名区块各挂各的」 |
| 规范与样板页再次脱节 | T-10 与 T-9 交叉验收：规范里写的每个组件必须在样板页出现 |
| interface-design 规则变成空话 | 每条规则必须可判定（计数或二值），否则不写入 |
| 旧项目被误改 | 本轮不触碰 `output/prototype/`；`spm-fix` 明确旧项目冻结 |
| ECharts + 全量组件让 runtime 超过 3.0 MB | 先全量打包测量；超限改 `echarts/core` + 4 类图表按需引入；仍超则上调目标值并在 `system.md` 记理由，不删组件 |
| 巡检脚本 27 行（52 次）选择器替换漏改 | T-12 用 7 个样板页全跑，任一 selector 未命中即报 issue |
| 零构建 loader 无懒加载，barrel 膨胀后首屏编译变慢 | 同机三组交替实测：66 件 UI 源码 1.20–1.25 s、旧模板 22 文件 0.64–0.68 s（约 1.8–2.0 倍），单次抖动 ±30%；按 F-1.5 分层 barrel（38 项）+ `manifest.js` 登记，T-2 与 7.1 双重判据卡住 `export *`；T-9 在被测机器现场测首屏，>1.5 s 再上动态 import |
| `proto-*` / `page-*` class 被新组件丢弃 | 按 F-1.3 表格保留 class；T-12 检查 `prototype-inspect.mjs` 输出含 `layoutIssues` / `devcheckWarnings` / `visual` 三个键 |
| KeepAlive 让 `[data-page]` 出现多份 | 非激活页签容器输出 `data-page-inactive`；三处消费方限定可见性；T-6 判据加「开 3 个页签后 `document.querySelectorAll('[data-page]').length === 1`」 |
| `manifest.js` 与真实导出脱节 | T-2 判据要求 `inBarrel: true` 条数 = `index.jsx` 具名导出数 = 38，不一致即失败；新增组件必须同时改 manifest 与 F-2 属性表 |

## 9. 不在本计划

| ID | 问题 | 原因 |
|---|---|---|
| O-1 | 9 个旧项目迁移 | 风险高、收益低，冻结即可 |
| O-2 | 多主题 / 暗色交付 | 原型只需浅色，暗色保留为演示能力 |
| O-3 | 把 AntD 文档删库 | 作为设计资料保留，不再作为控件入口 |
| O-4 | 新增检查脚本 | 现有两个脚本足够，按仓库规则不新增门禁 |

## 10. 执行协议（执行会话必须遵守）

1. 逐条对照第 7 节验收，每完成一个 T-n 记录一条证据（命令 + 输出摘要 + 截图路径）到 `.tmp/prototype-shadcn-execution-log.md`。
2. 在 T-1、T-4、T-9、T-12 各跑一次 `python scripts/python/prototype-consistency-check.py --project-root .tmp/prototype-sample`，不得留到最后一次性跑。
   - 仓库根不是原型项目，直接 `--project-root .` 必然以 exit 2 报「设计集清单不存在」；`--project-root` 必须指向 T-0.5 造的样例目录。
   - `--prototype-src` 不会 fatal（已实测），但会把样例目录里的旧 `routes.jsx` / `workflow.js` 换成模板那份，从而引入模板演示状态机与 Design 的冲突；**不要用它绕过刷新样例**，必须按 §7.0 刷新样例内容。
3. 遇到与本文冲突的仓库事实，先停下记录差异到日志并说明，不静默改方案。
4. 严禁 `git commit` / `git push`；严禁改动 9 个旧项目的 `output/prototype/`；严禁新增检查脚本。
5. 结束前必须完成 F-6.1 扫描并贴出 0 命中结果。
6. 交付输出：改动文件清单、每步证据、未解决项、7 张样板页截图路径。
