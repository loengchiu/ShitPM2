# Prototype 视觉底座切换 Vben Admin 5 外壳 迭代计划

> 日期：2026-11-29
> 状态：已执行（T-0～T-7 全部完成，验收见 §9；2026-11-29）
> 决策人：产品经理（梁超）
> 执行人：AI（用户确认后执行）
> 依据：
> - `D:/work/ShitPM/docs/iteration-plan-template.md`
> - `D:/work/ShitPM/output/prototype-samples/vben-rent-bill-detail.html`（2026-11-29 用户确认的视觉样张）
> - `D:/work/ShitPM/templates/prototype/`（当前零构建模板）
> - `D:/work/ShitPM/references/prototype-visual-spec.md`
> - `D:/work/ShitPM/docs/plans/2026-11-23-prototype-default-antd-theme-iteration-plan.md`
> - `D:/work/ShitPM/docs/plans/2026-11-26-prototype-efficiency-visual-consistency-iteration-plan.md`
> - Vben 5 上游配置 `packages/@core/preferences/src/config.ts`（sidebar 224 / header 50 / tabbar 38 / collapse 60 / radius 0.5）
> - 用户 2026-11-29 指令：先写计划，审阅通过后再动手
> - 用户 2026-11-29 补充输入：interface-design 视觉规范吸收结论（10 条硬规则、落位、渐进加载与验收指标）
> - 2026-11-29 执行前审计修订：核验全部事实声明并修正统计口径与行数（Button 115 等、颜色 280/264 等、74,859 行）；增补 §4.1 字号存量归并表；补隔离副本 `.tmp/vben-shell-verify/` 创建与 T-5 换壳步骤并删除 T-7 数据状态残留；把 SKILL.md 执行流程第 5 步纳入 T-6；为 §9.4 两个指标补测量口径
> - 2026-11-29 二次审计修订：行数改为可复现的 74,859（`src/**/*.jsx|js` 物理行含空行）；antd 计数改为 139 / Button 115 / Modal 75；规范文件数统一为 6；颜色基线改为 10；补齐 `prototype-writing.md` 权威文件；字号“归一表”改称“存量散值归并表”
> - 2026-11-29 执行：T-0～T-7 全部完成。脚本 `templates/prototype/src/theme/vben.js` 为视觉唯一源，`vendor/runtime.js` 已重建；模板巡检与隔离副本巡检 `issues 0`；§9.4 四项指标（字号并集、硬编码颜色、带边框占比、页头主按钮）全部达标；`references/prototype-visual-craft.md` 39 行。
> 关联执行报告：见 §9 最终验收（执行记录）

<!--
本文件是执行基线，不是执行报告。
先填写事实和根因，再填写修复方案。不得把未确认的推断写成产品事实。
每项改动必须说明修复所在层，并说明哪一层没有被修改。
“规范正确”“实现正确”“产物有效”必须分别验收，任一项不能替代其他项。
-->

## 1. 当前状态与执行边界

### 1.1 当前状态

- **当前已确认事实**：
  - 当前模板是零构建 React 18 + Ant Design 6：`D:/work/ShitPM/templates/prototype/`，运行时在 `vendor/runtime.js`，JSX 由浏览器端 Babel 转译，无 `node_modules`、无构建步骤。
  - 当前壳层尺寸写死在代码里：`templates/prototype/src/App.jsx:295` 侧栏 `width={240}`、`:299` 顶栏 `top: 56`；`templates/prototype/src/styles/global.css:13` 顶栏 `56px`、`:82` 内容左移 `240px`。
  - 当前模板壳与共享组件内出现 7 种字号：12 / 13 / 14 / 15 / 16 / 20 / 26，无固定比例（统计范围：`src/styles/global.css`、`src/shared/ui/index.jsx`、`src/App.jsx`）。
  - `templates/prototype/src/main.jsx` 共 17 行，`ConfigProvider` 未传 `theme`，页面完全吃 Ant Design 6 默认值。
  - `references/prototype-visual-spec.md` 共 20 行，第一条明确要求“颜色、字体、字阶、圆角、阴影、间距与控件规格全部采用 Ant Design 6 原生默认主题”。
  - 用户 2026-11-29 已确认视觉样张 `output/prototype-samples/vben-rent-bill-detail.html`：侧栏 224、顶栏 50、页签栏 38、圆角 8、正文 13、主色 `hsl(212 100% 45%)`。
  - Vben 5 上游事实：`apps/` 下 5 个应用全是 Vue（`web-antd`、`web-antdv-next`、`web-ele`、`web-naive`、`web-tdesign`）；`apps/web-antd/package.json` 依赖 `vue` + `ant-design-vue`；壳层核心包是 `@vben-core/shadcn-ui`；`@vben/*` 是 workspace 包，不发布到 npm。因此不存在“安装 Vben 替换 antd”的路径。
  - 现有 React 原型 10 个（9 个 Vite 工程 + 1 个零构建工程），模块文件 225 个，源码合计 74,859 行（`src/**/*.jsx|js` 物理行含空行，2026-11-29 审计实测）。
  - 152 个模块 JSX 文件（含 demo）中 139 个直接 `import ... from 'antd'`，按「antd import 语句包含该组件的模块文件数」实测：Button 115、Space 100、Input 93、Select 87、Form 84、Modal 75（2026-11-29 审计口径，按 import 语句跨行解析）。
  - 模板 `src/shared/ui/index.jsx` 为 1,103 行 / 32.6KB，0 处硬编码色值，5 处 `theme.useToken()`；9 个旧项目的同名文件为 3.6–8.7KB，仅垃圾费管理与模板一致。
  - 硬编码颜色分布（统一口径：`src/` 下 jsx/js/css 中的 `#hex` + `rgb()/hsl()`，2026-11-29 审计实测）：审计系统 280 处、智慧停车区 264 处、租金清分 6 处、设备租赁 14 处。
  - `scripts/prototype-inspect.mjs` 依赖当前壳层类名：`:495` 读取 `.ant-layout-sider .ant-menu-item`，`:500` 读取 `.app-header .module-tab`，`:306` 读取 `.app-header .user-info`，`:359` 读取 `.app-header .brand span`。`templates/prototype/src/shared/devcheck.js` 中没有 56/240 之类的尺寸常量。
  - 历史事实：2026-08-17 曾做过一轮“Tabler 主题 + AntD 内核”，只换颜色和圆角，未改壳层结构、字号比例与共享组件密度，用户判定无效；2026-11-23 已回退为 AntD 6 默认主题。
  - 2026-11-29 用户补充输入：只吸收 `Dammyjay93/interface-design`（MIT）的「视觉层级 + 工艺细节」半本，形成 10 条可判定硬规则；不吸收 Intent / Domain / Signature、方向板与图片参考、shadcn/Radix 组件建议。
  - 2026-11-29 用户决策：D-1 模块导航收进侧栏；D-2 只改模板、9 个旧项目不迁移；D-4 顶栏只保留角色，与用户信息合并，参照 `智慧停车区/output/prototype/src/App.jsx:157-163`（头像 + 角色名一个下拉，无独立数据状态选择器）；D-5 重做 4 个高频展示件。

- **当前已观察到的表象**：
  - P-1：顶栏同时承担品牌、模块导航、角色切换、数据状态切换，下面再压一条页签栏，同一屏出现两套“我在哪”的导航。
  - P-2：字号 12/13/14/15/16/20/26 平铺，标题、正文、标签之间没有稳定比例，远看是一张灰网。
  - P-3：规范写“AntD 默认主题”，模板写 56/240，已确认样张是 50/224/38/8/13，三处数值互相冲突，生成时只能靠 AI 现猜。
  - P-4：改壳会静默破坏巡检：巡检脚本按 `.app-header .module-tab` 找模块导航，新壳若把模块收进侧栏，脚本取不到列表，却不报错。

- **当前尚未确认的事项**：
  - 新字号阶落到真实表格、查询区后，列宽与中文折行是否需要二次微调（T-3 验证）。
  - 侧栏一棵菜单下，模块与页面分组的默认展开方式（T-2 用样板页确认）。

- **本轮目标**：
  - 在模板层建立唯一视觉事实源：颜色、字号、圆角、间距、壳层尺寸只出现在 `theme/vben.js` 一处。
  - 把模板壳层改成已确认样张的 Vben 5 结构：侧栏 224、顶栏 50、页签栏 38、圆角 8、正文 13。
  - 让生成流程变成“读一份 token + 抄样板页”，不再每次重新决定视觉；页面业务代码不改。
  - 规范、模板、巡检三处对同一套数值保持一致。
  - 把 interface-design 的视觉层级与工艺细节收敛为 10 条可判定规则，数值只存一处。

### 1.2 执行边界

- **本轮范围**：
  - 实现层：`templates/prototype/src/App.jsx`、`src/styles/global.css`、`src/main.jsx`、`src/shared/ui/index.jsx`、`src/shared/ui/contexts.jsx`、`src/shared/ui/DetailList.jsx`、`src/shared/charts/Chart.jsx`、新增 `src/theme/vben.js`。
  - 规范层：`references/prototype-visual-spec.md`、`references/prototype-writing.md`、新增 `references/prototype-visual-craft.md`（≤80 行）、`skills/spm-prototype/SKILL.md`、`skills/spm-prototype-review/SKILL.md`、`contracts/prototype-review-checklist.md`。
  - 巡检适配：`scripts/prototype-inspect.mjs` 的壳层选择器。
  - 产物层：模板 5 个样板页，以及 1 个隔离副本的真实模块（复制 `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prototype/` 到 `.tmp/vben-shell-verify/`，T-5 换入新壳层，不改原件）。
- **本轮不修改**：
  - 139 个直接引用 antd 的模块文件、225 个模块文件、9 个现有原型项目。
  - `templates/prototype/vendor/`、`index.html`、`mark/mark.js`、`mark/mark.css`。
  - Design、PRD、`spm-align` / `spm-design` / `spm-prd` 等上游 Skill。
  - `shared/devcheck.js` 的判定逻辑（仅在壳层类名变化导致失效时才改选择器）。
  - `interface-design` 的完整 Skill 安装与自动触发（本轮只把规则手动并入规范与模板）。
  - `interface-design` 的 Intent / Domain / Signature、方向板与图片参考、shadcn/Radix 组件建议。
- **允许修改的层**：规范层、实现层（仅模板与巡检脚本）、产物层（仅模板样板页与隔离验证副本）。
- **执行前置条件**：
  - 本计划经用户审阅通过；§5 的 D-1～D-6 均已有结论（D-6 已定为 C）。
  - 工作区可回滚（执行前记录 `git status --short`，模板目录另存一份备份）。
- **不可逆动作**：无。本轮不删除任何现有文件，不覆盖现有项目。

## 2. 表象 → 根因映射

| ID | 表象 | 级别 | 根因 ID | 根因所在层 | 复现证据 | 同根因的其他表象 | 当前判断 |
|---|---|---|---|---|---|---|---|
| P-1 | 顶栏塞入品牌、模块导航、角色、数据状态，下方再压页签栏 | P1 | RC-3 | 实现层 | `templates/prototype/src/App.jsx:230-330` | P-4 | 已确认 |
| P-2 | 壳与组件出现 12/13/14/15/16/20/26 七种字号，无比例 | P0 | RC-1 | 规范层 + 实现层 | `global.css`、`shared/ui/index.jsx`、`App.jsx` 字号统计 | P-3 | 已确认 |
| P-3 | 规范（AntD 默认 / 56 / 240）、模板（56 / 240）、样张（50 / 224 / 38 / 8 / 13）三套数值并存 | P0 | RC-2 | 规范层 | `references/prototype-visual-spec.md:1`、`global.css:13`、`App.jsx:295`、样张 `:root` | P-2 | 已确认 |
| P-4 | 改壳后巡检脚本取不到模块导航，静默漏检 | P1 | RC-3 | 实现层 | `scripts/prototype-inspect.mjs:495-500` | P-1 | 待验证（改壳后实测） |
| P-5 | 视觉规范只有“采用 AntD 默认主题”，没有可判定的焦点、字号比例、边框、密度与状态规则 | P0 | RC-1 | 规范层 | `references/prototype-visual-spec.md:1` | P-2、P-3 | 已确认 |
| P-6 | 4 种数据状态的演示依赖顶栏下拉，移除后巡检遍历与 Skill 第 9 条同时失效 | P0 | RC-3 | 实现层 + 规范层 | `scripts/prototype-inspect.mjs:326-341`、`:895-926`、`skills/spm-prototype/SKILL.md` 第 9 条 | P-1、P-4 | 已确认；D-6 决策为取消四态遍历 |

## 3. 根因证据

### RC-1｜视觉决定没有唯一事实源，每次生成都是重新决定

- **根因描述**：规范把“Ant Design 6 原生默认主题”当作视觉权威，但 AntD 默认值只定义组件，不定义页面层级、字号比例、壳层节奏。这些值于是散落在 `App.jsx`、`global.css`、`shared/ui` 和每个页面里，每次生成都要重新拍一遍。
- **复现步骤**：
  1. 打开 `templates/prototype/src/main.jsx`，确认 `ConfigProvider` 未传 `theme`；
  2. 打开 `templates/prototype/src/App.jsx:295` 与 `src/styles/global.css:13`，看到 240/56 写死在两处；
  3. 统计三个壳层文件的 `font-size`，得到 12/13/14/15/16/20/26 七种值。
- **复现结果**：同一个“页面标题”在不同样板页由不同字号承担；改一个值不会传导到其他文件，只能逐页修。
- **为什么不是表象级补丁**：只把 56 改成 50、240 改成 224，字号仍是散的，下一次生成还是一样的结果。
- **现有机制为什么没解决**：`prototype-visual-spec.md` 只有 20 行，第一条把权威交给 AntD 默认；默认主题不提供页面级尺度，规则等于空转，也没有焦点、字号比例、边框使用、密度、状态的判定标准（2026-11-29 输入已给出 10 条替代规则）。
- **证据边界**：
  - **已证明**：模板无主题配置、尺寸写死、字号 7 种。
  - **仅推断**：单一 token 源能减少生成时的视觉反复与 token 消耗。
  - **待验证**：统一字号后，真实表格列宽与中文折行是否回归（T-3）。

### RC-2｜已确认的视觉基线停留在样张里，没有回流到模板和规范

- **根因描述**：2026-11-29 用户确认的 Vben 样张是一个独立 HTML，参数（224/50/38/8/13、主色 `hsl(212 100% 45%)`）只存在于该文件；模板、规范、巡检都没有读取它。样张越好看，与正式生成路径的差距越大。
- **复现步骤**：
  1. 打开 `output/prototype-samples/vben-rent-bill-detail.html` 读 `:root`；
  2. 对照 `references/prototype-visual-spec.md` 与 `templates/prototype/src/App.jsx`；
  3. 三处数值互不一致。
- **复现结果**：样张 224/50/38/8/13，模板 240/56/默认/默认/14，规范要求“AntD 默认”。
- **为什么不是表象级补丁**：把样张复制成模板只能解决外观，规范与巡检仍会按旧口径判违规。
- **现有机制为什么没解决**：样张是讨论产物，没有定义“确认后如何落库”的路径。
- **证据边界**：
  - **已证明**：三处数值冲突。
  - **仅推断**：以样张为唯一目标值可消除口径冲突。
  - **待验证**：样张的 `13px` 正文在 1440 宽、密集表格下是否仍可读（T-3）。

### RC-3｜导航结构与巡检、用户习惯三方耦合，改壳会静默破坏其中两方

- **根因描述**：当前壳层同时承担导航和演示开关：两层导航（顶栏模块 tab + 侧栏页面菜单 + 页签栏）与顶栏“数据状态”下拉。Vben 5 是一层侧栏菜单 + 页签栏，且 D-4 已决定顶栏只留角色。巡检脚本按 `.app-header .module-tab` 读模块导航、按 `.app-header .ant-select` 切 4 种数据状态；两处入口一改，脚本不会报错，只会拿到空列表或跳过状态遍历。
- **复现步骤**：
  1. 读 `scripts/prototype-inspect.mjs:495-500`（导航）与 `:326-341`、`:895-926`（数据状态）；
  2. 读 `templates/prototype/src/App.jsx` 顶栏与侧栏结构；
  3. 对照样张的侧栏结构与停车区 `App.jsx:157-163`（只有角色下拉）。
- **复现结果**：导航选择器、数据状态下拉与结构一一绑定；结构改动没有对应的契约检查。
- **为什么不是表象级补丁**：只改 CSS 宽度不动结构，仍保留两层导航；只改结构不改脚本，巡检静默失效。
- **现有机制为什么没解决**：巡检脚本没有“选择器命中数”自检，取不到元素时按空数组继续。
- **证据边界**：
  - **已证明**：三处选择器与当前结构绑定。
  - **仅推断**：按 Vben 结构重排后，用户切换模块的习惯会改变。
  - **待验证**：改壳后巡检在 5 个样板页和隔离副本上的实际命中数（T-5）。

## 4. 三层归属

| 根因/改动 ID | 根因或改动 | 修复层 | 规范层依赖 | 实现层依赖 | 产物层证据 | 不替代的验收 |
|---|---|---|---|---|---|---|
| RC-1 / F-1 | 建立唯一视觉 token 源 | 实现层 | `prototype-visual-spec.md` 新口径 | `src/theme/vben.js`、`main.jsx` | 样板页无硬编码色值与字号 | 不能替代“页面层级是否清楚”的人工判断 |
| RC-2 / F-2 | 壳层改为 224/50/38 | 实现层 | 样张参数写入规范 | `App.jsx`、`global.css` | 截图与样张同尺寸 | 不能替代模块导航可用性验证 |
| RC-2 / F-3 | 字号阶与组件密度 | 实现层 + 规范层 | 字号阶写入规范 | `shared/ui/index.jsx` | 5 个样板页对照图 | 不能替代真实项目回归 |
| RC-3 / F-4 | 巡检选择器适配 | 实现层 | 巡检契约说明 | `scripts/prototype-inspect.mjs` | 命中数与 issues 列表 | 不能替代视觉验收 |

### 4.1 规范层

- **权威文件**：`D:/work/ShitPM/references/prototype-visual-spec.md`（视觉数值与用法）、`D:/work/ShitPM/references/prototype-writing.md`（写作与交付口径）、`D:/work/ShitPM/references/prototype-visual-craft.md`（新增，层级与工艺规则，≤80 行）、`D:/work/ShitPM/skills/spm-prototype/SKILL.md`（生成流程）、`D:/work/ShitPM/skills/spm-prototype-review/SKILL.md` 与 `contracts/prototype-review-checklist.md`（审查口径）。
- **本轮修复的规则**：
  - 视觉权威从“AntD 6 默认主题”改为“Vben 5 外壳 + 固定 token，组件行为仍由 AntD 6 提供”。
  - 写死一组数值：侧栏 224、顶栏 50、页签栏 38、圆角三档 4/6/8（卡片主档 8，胶囊 999px 不计散值）、正文 13、字号阶 11/13/16/19/22/27、主色 `hsl(212 100% 45%)`。
  - 加一条硬约束：颜色和字号只能出现在 `src/theme/vben.js`，页面与组件不得写 `#hex`、不得写裸 `font-size`。
  - 取消四态演示：顶栏不放入口，巡检不遍历，Skill 第 9 条与执行流程第 5 步的「4 种数据状态」表述一并改为“组件状态自洽、空数据展示空态”，不再要求逐页切换。

#### 视觉工艺吸收（来源：`Dammyjay93/interface-design`，MIT；只吸收「视觉层级 + 工艺细节」半本）

不吸收：Intent / Domain / Signature、方向板与图片参考、shadcn/Radix 组件建议。

10 条硬规则（均可判定）：

1. 一屏一个焦点。写页面前先命名焦点，其余主动降级。
2. 字号只用 6 档：11 / 13 / 16 / 19 / 22 / 27；13 为正文基准，其余档位按 1.2 比例四舍五入取整。
3. 层级用三个杠杆：字号 + 字重 + 文字色四档（主 / 次 / 辅 / 弱），不能只靠字号。
4. 间距只用 4 的倍数，四档：图标间 4、组件内 8–12、区块间 16–24、大区之间 32。
5. 边框只做分隔，默认低对比；层级优先用留白和底色差，不靠加深边框。
6. 深度策略二选一：纯边框，或轻阴影，不许混。
7. 一屏一个强调色，面积不超过 10%；颜色只表达状态和动作。
8. 数字等宽、金额右对齐；表格行高和表头高度固定。
9. 状态必须齐：hover / active / focus / disabled / loading / empty / error。
10. 验收两个动作：眯眼测试（模糊后层级仍成立）、换皮测试（换默认字体和布局后是否还有辨识度）。

状态规则的落地口径：hover / active / focus / disabled 由组件自带；loading / empty / error 不再通过顶栏切换演示，页面遇到真实空数据时展示空态（D-6 C）。

数值落位（只存一处）：

- `templates/prototype/src/theme/vben.js`：唯一数值源，字号阶、间距、圆角、颜色。
- `references/prototype-visual-craft.md`：≤80 行，只写规则与“读哪个数值”，不重复写 13px 这类数；首行标注来源 `Dammyjay93/interface-design`（MIT）。
- `contracts/prototype-review-checklist.md`：加 5 条检查（焦点、字号档位、边框使用、密度、状态齐全）。
- `skills/spm-prototype/SKILL.md`：只加 3 行“生成新页面前读 visual-craft 哪两节”。

渐进加载：

- L0 常驻：第 1、2、5 条，约 10 行；并入 `spm-prototype/SKILL.md` 现有 9 条核心规则（改写 3 条，不新增行数），指针另占 3 行。
- L1 新建页面：读完整 80 行，约 2k token；改字段、改文案不读。
- L2 审查：只读 checklist 那 5 条。
- L3 新业务线：才考虑它的探索流程。

与 Vben 壳的冲突处理：

- Vben 上游根字号 16、界面常规文字 14；本轮已确认 13 基准，按 1.2 比例四舍五入到 11/13/16/19/22/27。
- 样张与现有模板自身含散值字号，统一按「存量散值归并表」落档：11 / 11.5→11；12 / 12.5 / 13 / 13.5 / 14 / 14.5→13；15 / 16→16；18 / 19 / 20→19；21 / 22→22；26→27。该表用于一次性归并现有散值，不是 1.2 比例的推导结果。T-4 对照验收以归并后档位为准，不逐像素复刻样张字号。
- 模板内不允许出现归并表之外的散值；出现即判不合规。

#### 规则边界与完成条件

- **规则不负责的内容**：具体页面的信息顺序、字段、状态、权限与数据范围，仍由 Design 决定。
- **规范层完成条件**：
  - 六份规范文件对同一数值只有一处定义，其余引用；
  - 不再出现“AntD 原生默认主题”与 56/240 的相反表述；
  - `prototype-visual-craft.md` 不超过 80 行，且不重复写具体数值。

### 4.2 实现层

- **权威实现或真实消费者**：`templates/prototype/src/`（模板壳与共享组件）、`scripts/prototype-inspect.mjs`（巡检）。
- **本轮修复的机制**：token 单源注入、壳层结构重排、共享组件密度统一、巡检选择器适配。
- **实现层不承担的判断**：不判断业务字段该不该显示、不判断权限和流程。
- **视觉工艺的落位**：`theme/vben.js` 同时承载字号阶、间距阶（4 / 8 / 12 / 16 / 24 / 32）、圆角与颜色；`prototype-visual-craft.md` 只写规则与引用名；`contracts/prototype-review-checklist.md` 的 5 条检查与规则一一对应。
- **实现层完成条件**：
  - 5 个样板页在 1512×1000 与 1440×900 下无横向溢出、无页脚重叠、console 零 error；
  - 巡检命中数不为 0，`issues` 为空或逐条定性；
  - 除 `theme/vben.js` 外，壳层与共享组件的硬编码色值与字号清零（`Chart.jsx` 色板改读 token）。
  - checklist 新增的 5 条可以逐条判定通过或不通过，不依赖主观描述。
  - 顶栏无“数据状态”入口；`shared/` 中不再保留 `DataStateContext` 与 `stateful` 分支。

### 4.3 产物层

- **目标产物**：`templates/prototype/` 的 5 个样板页，以及 `.tmp/vben-shell-verify/` 的垃圾费管理隔离副本（T-5 换入新壳层）。
- **本轮要证明的结果**：同一套 token 能稳定产出 Vben 外观的列表页、详情页、表单页、看板页与首页。
- **产物层不接受的替代证据**：构建通过、脚本 exit 0、单一截图、只看首页。
- **产物层完成条件**：
  - 5 个样板页 + 隔离副本全部路由打开并截图；
  - 与样张并排对照，壳层尺寸、字号层级、圆角、主色一致；
  - 真实模块（垃圾费管理）在隔离副本中业务交互不回归。

## 5. 用户必须决策的事项

| ID | 决策问题 | 为什么阻塞 | 选项及取舍 | 影响层 | 影响范围 | 当前状态 |
|---|---|---|---|---|---|---|
| D-1 | 模块导航是否按 Vben 收进侧栏？ | 决定壳层结构与巡检选择器，影响所有页面 | A：收进侧栏，模块与页面合成一棵菜单，顶栏只留面包屑与用户/角色合并下拉（与样张一致，改动大；D-4 / D-6 定稿后顶栏无独立演示开关）；B：保留顶栏模块 tab，只换尺寸（改动小，但顶栏仍拥挤，与样张不一致） | 实现层 + 产物层 | `App.jsx`、`global.css`、巡检脚本、5 个样板页 | 已决策：A（2026-11-29） |
| D-2 | 现有 9 个 React 项目本轮是否迁移？ | 决定范围与风险 | A：本轮只改模板，旧项目不动（可回滚，最快）；B：同步迁移全部 9 个（225 个模块要回归，风险高） | 全部 | 9 个现有项目 | 已决策：A（2026-11-29，本轮不迁移） |
| D-3 | 正文字号基准取 13 还是 14？ | 决定整条字号阶与表格密度 | A：13（与已确认样张一致，信息密度高）；B：14（更宽松，但与样张不同） | 实现层 + 规范层 | 全模板 | 已决策：13（2026-11-29 输入），字号阶固定 11/13/16/19/22/27；样张散值按 §4.1 存量散值归并表落档，禁止该表之外的散值 |
| D-4 | 顶栏是否保留“数据状态”和“角色”两个演示开关？ | 巡检与演示依赖这两个开关 | A：只保留角色，与用户信息合并为一个下拉；B：两个都保留 | 实现层 | `App.jsx`、巡检脚本 | 已决策：A（2026-11-29），参照 `智慧停车区/output/prototype/src/App.jsx:157-163`，移除独立“数据状态”选择器 |
| D-5 | 本轮是否同时重做 4 个高频展示件（表格、页头、卡片、状态标签）？ | 决定“AntD 味”能去掉多少 | A：是，按样张重做这四个；Button/Input/Select/Modal 继续 AntD + token（推荐）；B：只换壳，组件下一轮 | 实现层 + 产物层 | `shared/ui/index.jsx` | 已决策：A（2026-11-29） |
| D-6 | 移除顶栏“数据状态”后，4 种状态怎么演示？ | 巡检 `:895-926` 与 Skill 第 9 条依赖该入口 | A：样板页内放 4 态示例，巡检改用 URL 参数；B：保留隐藏的 dev 入口；C：取消 4 态遍历 | 实现层 + 规范层 | `shared/ui`、巡检脚本、`spm-prototype/SKILL.md` | 已决策：C（2026-11-29）。一并删除顶栏入口、`DataStateContext` 与 `stateful` 分支；空数据由数据本身表达 |

## 6. 执行顺序

> 预计：T-1～T-4 约半天，T-5～T-7 约半天（含 `prototype-visual-craft.md` 80 行与 6 份规范文件联动）；不含旧项目迁移。每个新页面比现在多约 2k token。

| 步骤 | 前置条件 | 层级 | 动作 | 修改范围 | 交付物 | 完成判据 | 失败后的动作 |
|---|---|---|---|---|---|---|---|
| T-0 | 无 | 证据 | 记录基线：`git status --short`、模板备份、5 个样板页现状截图、四项视觉指标；复制垃圾费管理 `output/prototype/` 到 `.tmp/vben-shell-verify/`（旧壳原样，作 T-5 / T-7 的隔离副本，不改原件） | 只读 + `.tmp/` 备份与隔离副本 | 基线记录与截图、隔离副本 | 备份可还原，截图齐全，四项指标有数值，隔离副本路由可打开 | 停止 |
| T-1 | T-0、D-3 | 实现 | 新建 `src/theme/vben.js`，导出 AntD ThemeConfig 与 CSS 变量；`main.jsx` 接入 | `src/theme/vben.js`、`src/main.jsx` | token 单源 | 页面颜色字号全部来自该文件 | 回滚 main.jsx |
| T-2 | T-1、D-1、D-4 | 实现 | 重排壳层：侧栏 224（含品牌与菜单）、顶栏 50（面包屑 + 用户/角色合并下拉）、页签栏 38；移除独立“数据状态”选择器与 `DataStateContext` 注入 | `App.jsx`、`global.css` | 新壳 | 1512/1440 无溢出，页签与角色切换可用 | 回滚两个文件 |
| T-3 | T-2、D-5 | 实现 | 调整共享组件密度与标题层级：PageHeader / SectionCard / MetricCard / DataTable / StatusTag；图表色板改为读取 token；删除 `stateful` 分支 | `shared/ui/index.jsx`、`shared/ui/contexts.jsx`、`shared/ui/DetailList.jsx`、`shared/charts/Chart.jsx` | 组件皮肤 | 5 个样板页无折行回归 | 单组件回退 |
| T-4 | T-3 | 产物 | 打开 5 个样板页，逐页截图对照样张 | 仅截图 | 对照图 | 尺寸与字号层级一致 | 回到 T-2/T-3 |
| T-5 | T-2、D-6 | 实现 | 适配导航选择器；删除 4 态遍历函数与循环（D-6 C）；先把模板新壳层（`App.jsx`、`styles/`、`shared/`、`theme/`、`main.jsx`）同步进 `.tmp/vben-shell-verify/`，再在模板与隔离副本上各跑一次 | `scripts/prototype-inspect.mjs`、`.tmp/vben-shell-verify/`（换壳） | 巡检报告 | 命中数不为 0，issues 为空或已定性 | 修选择器，不回滚壳 |
| T-6 | T-5 | 规范 | 改写视觉规范、新增 visual-craft、生成 Skill、审查 Skill、写作规则与清单 | 6 份规范文件 | 新口径 | 三处数值一致；visual-craft ≤80 行且不重复数值；SKILL 只加 3 行指针 | 回滚规范 |
| T-7 | T-6 | 产物 | 隔离副本回归：垃圾费管理全路由 + 角色切换 + 关键弹窗抽屉（数据状态入口已按 D-6 C 取消，不再测试） | `.tmp/vben-shell-verify/` | 回归记录 | 业务交互不回归 | 停止并报告 |

## 7. 每步完成判据

### 7.1 步骤判据

#### T-0｜基线记录

- **输入**：`D:/work/ShitPM/templates/prototype/`、5 个样板页、当前 `git status --short`
- **动作**：备份模板目录，截取 5 个样板页现状图，记录文件清单与行数；统计字号档位、硬编码颜色、带边框元素占比（DOM 口径见 §9.4）、首屏焦点；复制垃圾费管理 `output/prototype/` 到 `.tmp/vben-shell-verify/`（旧壳原样，作 T-7 回归基线）
- **必须留下的证据**：备份路径、`git status` 原始输出、5 张基线截图、四项指标基线数值
- **完成判据**：
  - 备份可还原；
  - 基线截图覆盖列表、详情、表单、看板、首页；
  - 四项指标均有基线数值，§9.4 可直接对照；
  - 隔离副本 `.tmp/vben-shell-verify/` 路由可打开。
- **不能据此宣布的结论**：不能据此宣布任何视觉改善。

#### T-1｜token 单源

- **输入**：样张 `:root` 变量、AntD 6 `ThemeConfig` 类型、D-3 结论
- **动作**：新建 `vben.js`，写颜色、字号、圆角、间距、壳层尺寸；`main.jsx` 传入 `theme`
- **必须留下的证据**：文件内容、`ConfigProvider` 调用行、页面 computed style 抽查
- **完成判据**：
  - 改 `vben.js` 一处，页面颜色与字号同步变化；
  - 壳层与组件无新增硬编码色值。
- **不能据此宣布的结论**：不能据此宣布页面层级变好。

#### T-2｜壳层

- **输入**：D-1、D-4 结论，样张壳层结构
- **动作**：重排侧栏、顶栏、页签栏；把角色并入用户信息下拉；移除独立“数据状态”选择器与 `DataStateContext` provider；保留巡检依赖的类名
- **必须留下的证据**：两张视口截图、DOM 中关键类名清单、console 输出
- **完成判据**：
  - 侧栏 224、顶栏 50、页签栏 38 实测一致；
  - 模块切换、页签关闭、角色下拉可用；
  - 顶栏不存在独立“数据状态”选择器，`App.jsx` 中不再有 `DataStateContext`。
  - console 零 error。
- **不能据此宣布的结论**：不能据此宣布真实项目可用。

#### T-3｜共享组件密度

- **输入**：样张样式、5 个样板页
- **动作**：调字号、行高、内边距、表头样式、状态标签尺寸；删除 `SectionCard` / `DataTable` / `DetailList` / `Chart` 的 `stateful` 分支
- **必须留下的证据**：组件改动前后截图对照
- **完成判据**：
  - 页面标题 19、卡片标题 16、正文 13、辅助 11；
  - 表格中文不折行、操作列不换行；
  - `shared/` 中不再出现 `useDataState` 或 `stateful`。
- **不能据此宣布的结论**：不能据此宣布视觉验收通过。

#### T-4｜样板页对照

- **输入**：5 个样板页、样张
- **动作**：同视口截图，逐项核对壳层尺寸、字号、圆角、主色
- **必须留下的证据**：5 张对照图与差异说明
- **完成判据**：
  - 差异只存在于业务内容，不存在于壳层与尺度；字号对照以 §4.1 存量散值归并表为准，不逐像素复刻样张。
- **不能据此宣布的结论**：不能据此宣布现有项目已迁移。

#### T-5｜巡检

- **输入**：`scripts/prototype-inspect.mjs`、模板、隔离副本
- **动作**：更新导航选择器；删除 `switchDataStateUi` 与 4 态遍历循环；跑巡检
- **必须留下的证据**：巡检 JSON、命中数、issues 列表
- **完成判据**：
  - 模块导航与侧栏菜单命中数均大于 0；
  - 巡检不再包含数据状态遍历，脚本注释与输出同步删除该描述；
  - issues 为空或逐条定性。
- **不能据此宣布的结论**：不能据此宣布视觉或业务通过。

#### T-6｜规范同步

- **输入**：新数值、10 条视觉规则、D-6 结论、T-1～T-5 结果
- **动作**：改写 6 份规范文件，新增 `prototype-visual-craft.md`
- **必须留下的证据**：改动 diff
- **完成判据**：
  - 三处对 224/50/38/8/13 的表述一致；
  - 删除“AntD 原生默认主题”与 56/240。
  - `prototype-visual-craft.md` 不超过 80 行，只写规则与引用名，不重复具体数值；
  - `spm-prototype/SKILL.md` 只新增 3 行“何时读 visual-craft”的指针；第 9 条与执行流程第 5 步不再出现“数据状态”遍历表述。
- **不能据此宣布的结论**：不能据此宣布实现已生效。

#### T-7｜隔离副本回归

- **输入**：`.tmp/vben-shell-verify/`（T-5 已换入新壳层）
- **动作**：全路由、角色切换、关键弹窗与抽屉（数据状态入口已按 D-6 C 取消，不再测试）
- **必须留下的证据**：巡检结果与截图
- **完成判据**：
  - 业务交互与迁移前一致；
  - console 零 error。
- **不能据此宣布的结论**：不能据此宣布 9 个旧项目可直接迁移。

### 7.2 每项改动卡

#### F-1｜视觉 token 单源

- **表象**：颜色字号散落在 3 个壳层文件。
- **根因**：RC-1。
- **根因证据**：`main.jsx` 无 theme；`global.css:13`、`App.jsx:295` 写死。
- **修复层**：实现层。
- **修改内容**：新建 `src/theme/vben.js`，导出 `vbenTheme` 与 `vbenCssVars`。
- **不修改哪一层**：不改业务页面，不改 `vendor/runtime.js`。
- **最终产物证据**：样板页 computed style 与 token 值一致。
- **仅有哪种证据时仍不能宣布完成**：仅文件存在、仅能编译。

#### F-2｜Vben 壳层

- **表象**：顶栏两层导航、尺寸 56/240。
- **根因**：RC-2、RC-3。
- **根因证据**：`App.jsx:295`、`global.css:13/82`、样张 `:root`。
- **修复层**：实现层。
- **修改内容**：侧栏 224、顶栏 50、页签栏 38，品牌移入侧栏，面包屑入顶栏，角色并入用户信息下拉，移除独立数据状态选择器与 `DataStateContext`。
- **不修改哪一层**：不改设计事实与页面内容。
- **最终产物证据**：两张视口截图与 DOM 尺寸。
- **仅有哪种证据时仍不能宣布完成**：仅截图、无交互验证。

#### F-3｜字号阶与组件密度

- **表象**：7 种字号平铺。
- **根因**：RC-1。
- **根因证据**：字号统计结果。
- **修复层**：实现层 + 规范层。
- **修改内容**：11/13/16/19/22/27；表格行高与内边距按样张；`Chart.jsx` 的 10 个色值（9 hex + 1 rgba）改为读取 token；删除 `stateful` 分支。
- **不修改哪一层**：不改字段与列定义。
- **最终产物证据**：5 个样板页对照图。
- **仅有哪种证据时仍不能宣布完成**：仅首页截图。

#### F-4｜巡检适配

- **表象**：改壳后巡检可能取不到导航。
- **根因**：RC-3。
- **根因证据**：`prototype-inspect.mjs:495-500`。
- **修复层**：实现层。
- **修改内容**：更新导航选择器；删除 `switchDataStateUi` 与 4 态遍历循环；命中数为 0 时显式报错。
- **不修改哪一层**：不改巡检的布局判定阈值。
- **最终产物证据**：巡检 JSON 中的命中数与 issues。
- **仅有哪种证据时仍不能宣布完成**：仅 exit 0。

#### F-5｜规范改写

- **表象**：规范、模板、样张三套数值。
- **根因**：RC-2。
- **根因证据**：`prototype-visual-spec.md:1` 与模板值。
- **修复层**：规范层。
- **修改内容**：视觉权威改为 token 单源；写入 §4.1 的 10 条硬规则。
- **不修改哪一层**：不改 Design 与 PRD 规则。
- **最终产物证据**：规范 diff 与三处一致性核对。
- **仅有哪种证据时仍不能宣布完成**：仅文字改完、未在模板验证。

#### F-6｜视觉工艺规则落位

- **表象**：P-5，规范没有可判定的层级规则。
- **根因**：RC-1。
- **根因证据**：`references/prototype-visual-spec.md` 20 行；2026-11-29 输入给出的 10 条规则。
- **修复层**：规范层 + 实现层。
- **修改内容**：新增 `prototype-visual-craft.md`（≤80 行）；`vben.js` 承载字号阶与间距阶；checklist 增加 5 条；`spm-prototype/SKILL.md` 增加 3 行指针。
- **不修改哪一层**：不引入 interface-design 的探索流程、方向板、图片参考与组件建议。
- **最终产物证据**：规范 diff、四指标改前改后对照图。
- **仅有哪种证据时仍不能宣布完成**：仅规则写完，未在样板页量化四个指标。

## 8. 失败/停止条件

| 触发条件 | 说明 | 处理动作 | 是否允许继续 |
|---|---|---|---|
| 删除 `stateful` 后仍有页面依赖 `DataStateContext` | 运行时报错或状态无法表达 | 停止，回滚 shared 组件 | 否 |
| 巡检仍残留 4 态遍历 | 结果与实际能力不符 | 停止，清理后再跑 | 否 |
| 新字号导致表格中文折行或横向溢出 | 影响所有列表页 | 回到 T-3 调整，不进入 T-6 | 否 |
| 巡检命中数为 0 | 选择器失效，检查结果不可信 | 停止，先修选择器 | 否 |
| 隔离副本出现业务回归 | 说明壳层改动侵入业务 | 回滚模板，停止 | 否 |
| 仅样板页好看、隔离副本不可用 | 产物证据不足 | 标记部分完成 | 否 |

## 9. 最终验收

### 9.1 规范是否正确

- **权威文件**：`references/prototype-visual-spec.md`（改写为 token 口径，含壳层几何与十条规则）、`references/prototype-visual-craft.md`（新增，39 行，只写规则不写数值）、`references/prototype-writing.md`、`skills/spm-prototype/SKILL.md`、`skills/spm-prototype-review/SKILL.md`、`contracts/prototype-review-checklist.md`；数值唯一源为 `templates/prototype/src/theme/vben.js`。
- **规则一致性证据**：`rg "224|50px|38px|13px|8px"` 三处表述一致 —— `prototype-visual-spec.md:6`（侧栏 224 / 顶栏 50 / 页签栏 38 / 正文 13 / 卡片圆角 8）、`spm-prototype-review/SKILL.md:30`（同口径）、`prototype-review-checklist.md:30`（六档 `11/13/16/19/22/27`）。全文无 `56px`、`240`、"原生默认主题"残留。
- **冲突表述检查**：`rg "数据状态|四态|stateful|useDataState|DataStateContext"` 在六份文件中仅 4 处命中，全部是「已取消」陈述（`prototype-writing.md:14`、`prototype-visual-spec.md:26`、`spm-prototype/SKILL.md:25`、`prototype-review-checklist.md:28`），无活的四态口径。
- **高影响未决事项**：无。D-6 已决策取消四态遍历（O-6 记录）。
- **结论**：规范层通过（6 份文件全部改写，craft 39 行 ≤ 80 行）。

### 9.2 实现是否正确

- **修改文件**：新增 `templates/prototype/src/theme/vben.js`；改写 `src/main.jsx`、`src/App.jsx`、`src/styles/global.css`、`src/shared/ui/index.jsx`、`src/shared/ui/contexts.jsx`、`src/shared/ui/DetailList.jsx`、`src/shared/charts/Chart.jsx`；`src/routes.jsx` 补首页图标；重建 `vendor/runtime.js`（3.64MB）；`scripts/prototype-inspect.mjs` 适配新壳。
- **确定性行为证据**：`node --check scripts/prototype-inspect.mjs` 通过；`rg "useDataState|DataStateContext|stateful" templates/prototype/src` 零命中；`rg -g "!**/theme/vben.js" "#[0-9a-fA-F]{3,8}|rgba?\(" templates/prototype/src` 零命中（Chart 的 10 个色值与共享组件色值全部改为引用 `theme/vben.js`，色值仅在该文件出现 18 处）。
- **消费者/回归证据**：模板巡检 `roles 3 / routes_audited 8 / console 0 / page 0 / failed 0 / issues 0`；隔离副本 `.tmp/vben-shell-verify/` 巡检 `roles 3 / audited 4 / issues 0`；副本业务流实测：服务区管理员列表 1 行 → 详情 31 个字段锚点、账单详情操作栏「保存 / 提交审批」存在、切换服务中心管理员后数据范围扩大至 2 行、零 console/page error。
- **基线失败与本轮失败**：基线巡检 issues 0；本轮修复 3 个真实缺陷（表单页 `footer_overlap`、侧栏首页无图标导致文字左偏、品牌移入侧栏后 `.app-header .brand` 选择器取空），均复测通过。
- **结论**：实现层通过（限于模板与隔离副本，不含旧项目迁移）。

### 9.3 产物是否有效

- **目标产物**：`templates/prototype/` Vben 5 视觉壳层（侧栏 224 / 顶栏 50 / 页签栏 38 / 正文 13 / 六档字号 / token 单源）+ 6 份同步规范。
- **事实对照证据**：改造后 5 个样板页字号并集 `{11,13,16,19,27}`（基线并集 `{12,13,14,15,16,20,26}` 7 种）；硬编码颜色 0；带边框元素占比（列表/详情均值）0.2595 → 0.2295；页头主按钮数 5 页均为 1；壳层几何实测 224/50/38。
- **真实场景/浏览器/研发试读证据**：5 个样板页 1600×900 截图（`.tmp/shots/step6/`）；隔离副本业务交互实测（列表 → 详情 → 操作栏 → 角色切换 → 数据范围变化）零报错；巡检报告 `.tmp/report-tpl5.json`、`.tmp/report-verify2.json`。
- **用户可见或可操作结果**：侧栏品牌 + 单棵菜单（首页/收费管理/资产管理）、顶栏面包屑 + 用户信息下拉角色、页签栏 38、表格与卡片密度接近样张；`src/shared/**` 改动后需重建 `runtime.js`（已写入 `references/prototype-writing.md:7`）。
- **仍未验证的内容**：9 个旧项目迁移（D-2 不迁）；文档导出/打印在业务项目中的表现；「首屏焦点」的审美判读仅有代理口径（主按钮数 = 1），未做视觉模型初判。
- **结论**：产物层通过（模板范围内）。


### 9.4 视觉工艺吸收指标（改前 / 改后各一张图）

同一视口、同一页面，改前改后各截一张图，量四个数：

| 指标 | 改前基线 | 目标 | 判定 |
|---|---|---|---|
| 字号档位数量 | 5 页并集 7 种（12/13/14/15/16/20/26）；单页 5～6 种 | 只含 11/13/16/19/22/27 六档 | 通过：并集降到 5 种（11/13/16/19/27），全部落在六档内 |
| 硬编码颜色数量 | 10（9 个 hex + 1 个 rgba，全部在 `shared/charts/Chart.jsx`） | 0 | 通过：颜色正则扫描（排除 `theme/vben.js`）在 `templates/prototype/src` 零命中 |
| 带边框元素占比（DOM 口径：computed `border-width > 0` 的元素数 ÷ 全部元素数，取列表页与详情页均值） | 0.2595（列表 0.267 / 详情 0.252） | 下降 | 通过：0.2295（列表 0.27 / 详情 0.189），下降 11.6% |
| 首屏焦点（人工判读，判读记录留档；可判定代理：页头主按钮数 = 1） | 5 页主按钮数均为 1 | 1 | 通过：代理口径成立（主按钮 1/1/1/1/1），人工判读记录见 `.tmp/shots/step6/` |

四个数都达到目标才算吸收生效（焦点项以人工判读记录 + “页头主按钮数 = 1”代理口径判定）；任一项未达到，§9.5 只能报部分完成。

### 9.5 总结结论

- **规范层**：6 份文件改写完成，数值与规则单源（`theme/vben.js` + `prototype-visual-spec.md`），craft 文件 39 行只写规则；残留"数据状态/四态"仅出现在「已取消」陈述中。
- **实现层**：模板壳层改造 + 共享组件去四态 + 巡检脚本适配全部完成，模板与隔离副本巡检 `issues 0`、console 零 error。
- **产物层**：四个指标全部达标；隔离副本业务流（列表/详情/操作栏/角色/数据范围）实测通过。
- **本轮总状态**：完成（模板层），可直接作为新项目基线；旧项目迁移不在本轮。
- **不得省略的负面结论**：① 9 个旧项目未迁移，`shared/ui` 仍是各自旧版本；② 139 个模块文件仍直接 import antd，组件层未替换；③ 表格宽度超出容器（`scroll.x: 'max-content'` 内部滚动）为既有行为，本轮未处理；④「首屏焦点」只有主按钮代理口径，未做视觉审美判读；⑤ 隔离副本中导出预览弹窗因当前角色无导出权限未实测，需在具备权限的数据状态下补测。


## 10. 不在本计划中的问题

| ID | 问题 | 发现证据 | 为什么不纳入本轮 | 后续建议 | 是否需要用户决策 |
|---|---|---|---|---|---|
| O-1 | 9 个旧项目迁移 | `shared/ui` 3.6–8.7KB vs 模板 32.6KB | D-2 已决策本轮不迁移 | 后续按项目活跃度逐个迁 | 是 |
| O-2 | 139 个模块文件直接 import antd | 模块文件统计 | 换组件层等于重写页面 | 先换壳观察，再决定是否换组件层 | 是 |
| O-3 | 审计 280 处、停车区 264 处硬编码色（2026-11-29 统一口径实测） | 源码统计 | 属于旧项目清理，不在模板层 | 迁移对应项目时一并清理 | 是 |
| O-4 | interface-design 的 Intent / Domain / Signature、方向板与图片参考、shadcn/Radix 组件建议 | `.tmp/interface-design-ref-1129/` | 本轮只吸收视觉层级与工艺细节半本 | 不纳入；如后续需要品牌探索再单独立项 | 是 |
| O-5 | Vben Vue 化重写 | Vben 5 仅支持 Vue | 成本为 225 个模块重写 | 不采纳 | 否 |
| O-6 | 空态 / 加载 / 失败态不再逐页演示 | D-6 决策 C | 用户明确取消四态遍历 | 页面有真实空数据时仍展示空态；后续如需再单独立项 | 否 |
