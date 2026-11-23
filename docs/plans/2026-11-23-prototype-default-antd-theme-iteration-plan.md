# Prototype 架构去构建与回归 Ant Design 6 默认主题 迭代计划

> 日期：2026-11-23
> 状态：方案已定稿（是否启动执行由用户最终决定）
> 决策人：产品经理（用户）
> 执行人：AI（用户决定启动后执行）
> 依据：`D:/work/ShitPM/docs/plans/2026-11-22-prototype-rule-classification.md`、`D:/work/ShitPM/docs/iteration-plan-template.md`、用户于 2026-11-22 的明确指示（不需要交付研发代码、采用去构建方案、去掉 Tabler 主题直接采用 Ant Design 6 原生默认主题）、用户于 2026-11-23 的决定（下游 `spm-prototype-mark` 单独重构，本轮不处理其兼容）
> 关联执行报告：暂无（本文件为定稿执行基线，用户决定启动后立项实施）

<!--
本文件是执行基线，不是执行报告。
先填写事实和根因，再填写修复方案。不得把未确认的推断写成产品事实。
每项改动必须说明修复所在层，并说明哪一层没有被修改。
“规范正确”“实现正确”“产物有效”必须分别验收，任一项不能替代其他项。
-->

## 1. 当前状态与执行边界

### 1.1 当前状态

- **当前已确认事实**：
  - 用户角色与目标边界已明确（来源：2026-11-22 用户会话确认）：产品经理不懂代码且无需向研发交付前端源码；核心诉求是生成少出错、设计语言与组件一致、业务/结构规则落实到位、便于本地预览与上传 Cloudflare、便于 AI 局部修改并节省 token。
  - 用户已拍板技术方向（来源：2026-11-22 用户会话确认）：去掉 Tabler 主题，直接使用 Ant Design 6 原生默认主题；先完成迭代计划供与其他 AI 讨论后再决定是否执行。
  - 运行环境前提已确认（来源：2026-11-23 用户会话确认）：本机已具备 Node.js 环境，方案设计与批处理工具无需考虑“本机无 Node.js”限制。
  - 当前原型模板为标准 Vite 工程 `D:/work/ShitPM/templates/prototype-vite/`，依赖 `react ^18.3.1`、`react-dom ^18.3.1`、`antd ^6.6.0`、`@ant-design/icons ^6.3.2`、`dayjs ^1.11.13`、`echarts ^6.1.0`、`vite ^8.2.1`、`@vitejs/plugin-react ^6.0.5`（来源：`D:/work/ShitPM/templates/prototype-vite/package.json`）。
  - 当前模板视觉层仍深度绑定 Tabler 命名与主题注入：`src/main.jsx` 注入 `tablerTheme` 与 `tablerCssVars`；`src/theme/tablerTheme.ts`（117 行）覆盖颜色 token 与部分组件颜色；`src/theme/tablerTokens.ts`（12 行）仅存图表色板；`src/shared/charts/TablerChart.jsx`（36 行）与 `src/shared/ui/index.jsx`（254 行）导出 `Tabler*` 命名及品牌无关别名；`src/styles/global.css`（293 行）依赖 `--layout-bg`、`--surface-elevated` 等自定义 CSS 变量（来源：上述文件实读）。
  - 当前原型批处理入口 `D:/work/ShitPM/templates/prototype-vite/原型工具.bat`（193 行）包含 5 个构建相关菜单项（启动本地即时预览、构建并预览发布版本、重新构建部署包、上传到 Cloudflare、修复依赖并重新构建），强依赖每个原型工程各自执行 `npm ci` / `vite build` 并维护 `node_modules/` 与 `dist/`（来源：`原型工具.bat`）。
  - 当前 Prototype 相关规则文本与检查脚本体量庞大：
    - 规范文本：`skills/spm-prototype/SKILL.md`（137 行）+ 6 份参考文档（`prototype-writing.md` 177、`prototype-page-types.md` 220、`prototype-visual-spec.md` 248、`prototype-component-behavior.md` 51、`prototype-role-permission.md` 96、`prototype-shell.md` 190），合计 1119 行（来源：`pwsh` 行数统计及 `2026-11-22-prototype-rule-classification.md`）。
    - 检查脚本：`prototype-consistency-check.py`（554 行）、`prototype-source-check.py`（150 行）、`prototype-shared-guard.py`（172 行），合计 876 行（来源：`pwsh` 行数统计）。
  - `D:/work/ShitPM/docs/plans/2026-11-22-prototype-rule-classification.md` 已完成约 1120 行规则的 5 类分级（1 写进代码 14 项、1b 样板页 5 项、2 devcheck 运行时检查 11 项、3 SKILL 常驻判断 9 条、删除重复/过时规则）。
  - 下游 `skills/spm-prototype-mark/SKILL.md`（89 行）当前强依赖 Vite 构建体系：要求校验 `prototype-source-check.py`、执行 `npm ci && npm run build`、通过 Vite `?raw` 加载 `notes.md`（来源：`skills/spm-prototype-mark/SKILL.md:25-27,84`）；用户已决定单独重构该 Skill，本轮不处理兼容，也不把它列入决策项。

- **当前已观察到的表象**：
  - **P-1（构建工程与交付目标错配）**：原型项目只是供预览、交互演示和 Cloudflare 静态托管的中间沟通物，却携带完整 Vite 8 + npm 锁文件 + 2 万余文件 `node_modules/`；每个原型项目都要独立安装依赖、等待 `npm ci`/`vite build` 并维护 `dist/` 构建产物，与“不交付源码、轻量化预览与快捷局部修改”目标背离。
  - **P-2（规则重复且相互打架，Token 消耗高、反复返工）**：相同规则在 SKILL、6 份 reference 与模板注释里出现 5～7 次；局部章节相互冲突（如 `prototype-page-types.md` 类 1/2 要求内页标题+返回，与“一级页面不放标题”总则冲突；`prototype-shell.md` 写角色切换用 `Select`，`prototype-role-permission.md` 与 `App.jsx` 实际为 `Dropdown`）；模板在 `index.html`、`App.jsx` 等多处留出写错入口。
  - **P-3（Tabler 主题失去存在意义且增加双套系统心智负担）**：前期已把尺寸/字号/阴影/圆角/图标全部撤回 Ant Design 6 默认，仅剩颜色覆盖，但仍保留 `tablerTheme.ts`、`tablerTokens.ts`、`tablerCssVars`、`Tabler*` 组件前缀与 CSS 变量映射，每次改动都要同时维护 antd token 与 `--*` CSS 变量两套体系。
  - **P-4（确定性脚手架靠 AI 手写 + 长文提醒，错误高发）**：状态机动作按钮组、权限显隐、空/加载/失败演示切换、一级/内页标题抑制、项目名替换、表格列格式化等本可由框架/组件吸收的行为，目前全部靠 AI 每次生成大量业务代码并人工复查修复。
  - **P-5（检查脚本把大量语义判断丢回 AI，放大 Token 成本）**：`prototype-consistency-check.py` 产出 `possible_omissions` 与 `needs_semantic_judgment` 供 AI 逐条人工核对；`prototype-source-check.py` 与 `prototype-shared-guard.py` 中的 Vite/`node_modules`/`dist` 契约规则在去构建后全部失效或冗余。

  - **已锁定的技术决策**（详见 §5）：预打包运行时 + 多文件 JSX 运行时加载（D-1）；删除 `prototype-source-check.py` 与 `prototype-shared-guard.py`，并将 `prototype-consistency-check.py` 瘦身为确定性锚点校验（D-3）；本地静态 HTTP 预览 + BAT 封装 `robocopy` 暂存镜像与 `npx wrangler` 上传 Cloudflare（D-4）；直接新建 `templates/prototype/`，验收后删旧模板 `templates/prototype-vite/`（D-5）。下游 `spm-prototype-mark` 由用户单独重构，不在本轮范围（过渡期 `skills/spm-prototype-mark/SKILL.md:25` 调用 `prototype-source-check.py` 的旧入口会暂不可用）。
- **当前尚未确认的事项**：
  - **执行阶段校准项**（不阻塞立项）：`devcheck.js` 第 2 项“研发解释文字”词表需用仓库内既有历史原型 `D:/work/ShitPM/.tmp/prd-narrative-sequence-20261026/租金清分/output/prototype/src/` 实测误报率并按结果收窄（T-5）；零构建多文件加载、Antd 6 默认主题与 `cssVar` 作用域表现需在 T-1 探针验证。

- **本轮目标**：
  - 形成一份可直接评审与拍板的改造计划：将 Prototype 从“Vite + Tabler 主题 + 1119 行文字约束 + 876 行 Vite/锚点脚本”收敛为“**零构建预打包运行时 + Ant Design 6 原生默认主题 + 代码化壳层/共享组件/样板页 + `devcheck.js` 控制台即时告警 + 精简 SKILL（≤80 行）与极简 2 项批处理工具**”。

### 1.2 执行边界

- **本轮范围**（用户决定启动后进入执行阶段）：
  - 规范层：`skills/spm-prototype/SKILL.md`、`skills/spm-prototype-review/SKILL.md`、`skills/spm-fix/SKILL.md`、`references/prototype-*.md`、`references/design-sources/ant-design-official/ADAPTATION.md` 及同目录 6 篇组件规范的顶部阅读须知、`contracts/prototype-review-checklist.md`、`contracts/fix-propagation-rules.md`、`contracts/start-action-matrix.md`、`USAGE.md`、`README.md`、`UPGRADE-V2.md`。
  - 实现层：新零构建原型模板 `D:/work/ShitPM/templates/prototype/`（T-5 验收后删除 `templates/prototype-vite/`）、仓库维护侧预打包工具及独立依赖清单（用户项目运行时无需 Vite/npm 构建）、`scripts/python/stage-context.py`、`prototype-consistency-check.py`，以及受影响的测试脚本 `test-shitpm-regression.py`、`test-design-index.py`、`test-prototype-*.py`。
  - 产物层（验证用）：以仓库内示范样板页 + 至少 1 个真实 Design 输入生成的新原型产物进行构建/运行/浏览器自验（不修改既有历史项目正式交付物）。
- **本轮不修改**：
  - `spm-align`、`spm-design`、`spm-design-review`、`spm-prd`、`spm-prd-review`、`spm-fix` 的核心业务建模与 PRD 规则（`spm-fix` 与 `contracts/fix-propagation-rules.md` 仅同步被删除或改版的原型检查命令）；`spm-prototype-mark` 规范与脚本由用户另行重构，本轮不修改。
  - 历史真实业务项目目录（如 `.tmp/` 下的历史测试项目）。
  - `docs/plans/` 和 `docs/reports/` 下已归档的历史文档。
- **允许修改的层**：
  - 规范层、实现层、产物层（仅限模板及隔离验证产物）。
- **执行前置条件**：
  - 用户决定是否启动执行；§5 技术决策已全部锁定，执行阶段不再要求用户逐项拍板。
- **不可逆动作**：
  - 删除 `templates/prototype-vite/`、`references/prototype-shell.md`、`references/prototype-component-behavior.md`、`references/prototype-role-permission.md`、`scripts/python/prototype-source-check.py`、`scripts/python/prototype-shared-guard.py` 及对应测试 `test-prototype-source-check.py`、`test-prototype-shared-guard.py`（执行前需确认 Git 状态可回滚，且 `templates/prototype-vite/` 延后至 T-5 验收通过后再删除）。

## 2. 表象 → 根因映射

| ID | 表象 | 级别 | 根因 ID | 根因所在层 | 复现证据 | 同根因的其他表象 | 当前判断 |
|---|---|---|---|---|---|---|---|
| P-1 | 原型工程携带 Vite 8 + npm 锁文件 + 2 万余文件 `node_modules/`，批处理有 5 个构建选项 | P0 | RC-1 | 实现层 | `templates/prototype-vite/package.json`、`原型工具.bat`、`prototype-source-check.py` | P-5 | 已确认 |
| P-2 | 规则在多份文档重复 5～7 遍且章节间打架，AI 生成易漏且修复消耗大量 token | P0 | RC-2 | 规范层 | `docs/plans/2026-11-22-prototype-rule-classification.md` §一 | P-4 | 已确认 |
| P-3 | 实际只剩颜色覆盖却仍保留整套 Tabler 主题文件、CSS 变量与 `Tabler*` 命名包袱 | P1 | RC-3 | 实现层 + 规范层 | `src/theme/tablerTheme.ts`、`src/styles/global.css`、`src/shared/ui/index.jsx`、`SKILL.md:17` | — | 已确认 |
| P-4 | 状态机动作、角色权限显隐、空/加载/失败态、一级标题抑制、项目名替换全靠 AI 手写业务代码 | P0 | RC-4 | 实现层 | `src/App.jsx:98`、`src/shared/ui/index.jsx`、`2026-11-22-prototype-rule-classification.md` §二.1 | P-2 | 已确认 |
| P-5 | 检查脚本绑死 Vite 结构且输出大量非确定性结果，迫使 AI 逐条人工消耗 token | P1 | RC-5 | 实现层 + 规范层 | `prototype-source-check.py`、`prototype-consistency-check.py`、`spm-prototype/SKILL.md:102-110` | P-1 | 已确认 |

## 3. 根因证据

### RC-1｜以“前端工程交付”思路承接“零交付原型预览”

- **根因描述**：当前技术栈按标准前端工程设计（Vite + ESM + `npm ci` + `dist/` 产物分离），但原型既不交付研发源码，也不需要 tree-shaking 和代码分割。每次 AI 修改或新建原型都要处理构建链、Vite 契约检查、端口与 `dist/` 重建问题，导致用户与 AI 承担了全部前端工程复杂度。
- **复现步骤**：
  1. 查看 `D:/work/ShitPM/templates/prototype-vite/package.json` 与目录文件清单；
  2. 查看 `D:/work/ShitPM/templates/prototype-vite/原型工具.bat`；
  3. 查看 `D:/work/ShitPM/scripts/python/prototype-source-check.py`。
- **复现结果**：`node_modules/` 含 21,000+ 文件；`原型工具.bat` 需 5 个菜单项管理依赖与构建；`prototype-source-check.py` 强制要求 `package.json`、`package-lock.json`、`vite.config.*`、`dev/build/preview` scripts。
- **为什么不是表象级补丁**：仅删减 BAT 菜单项或简化 `vite.config.js` 仍无法免除 `node_modules` 安装、构建等待和 Vite 打包错误；只有把依赖下沉为一份预打包的静态运行时，业务原型才能真正变成打开即可预览、无需编译步骤的轻量文件集。
- **现有机制为什么没解决**：历史上（2026-08-11）曾为了消除单 HTML 补丁链而从早期无构建方案切向 Vite 源码工程，当时优先解决了“可维护源码结构”问题，但引入了完整前端构建链代价。
- **证据边界**：
  - **已证明**：当前工程确为 Vite 8 构建体系，且用户无需交付前端源码。
  - **仅推断**：去掉构建后用户端感知错误和 AI 构建修复 token 会显著下降。
  - **待验证**：无构建模式下浏览器端 JSX 转译或原生 JS 模块加载的性能与跨浏览器兼容性（需在隔离样板上实测）。

### RC-2｜用长篇自然语言文档代替代码契约与运行时约束

- **根因描述**：大量确定性结构与规范（如“一级页面不放标题”“空字段显示 `—`”“筛选 ≥5 用搜索卡、≤4 用工具栏”“项目名不占位”）分散写入 7 份规范文档（1119 行），既造成重复与局部打架，也让 AI 在每次任务中同时背负超长上下文约束。
- **复现步骤**：
  1. 统计 `skills/spm-prototype/SKILL.md` 及 6 份 `references/prototype-*.md` 行数；
  2. 对照 `D:/work/ShitPM/docs/plans/2026-11-22-prototype-rule-classification.md` §一的逐条定位。
- **复现结果**：规则重复 5～7 遍；`prototype-page-types.md` 局部模板与总则冲突；`prototype-shell.md` 与 `prototype-role-permission.md` 对角色切换控件描述不一。
- **为什么不是表象级补丁**：继续微调某几段话术或增加“按总则裁决”的兜底声明，无法减少 AI 遗忘或错漏概率；必须将可确定表达的规则移出文档、写进代码或样板页。
- **现有机制为什么没解决**：`AGENTS.md` §1/§2 虽主张“精简”和“按需加载”，但既往每次修 bug 都倾向往 `references/` 打补丁或追加自检条，导致规范层不断膨胀。
- **证据边界**：
  - **已证明**：7 份文档合计 1119 行，且存在确认的重复与冲突项（`2026-11-22-prototype-rule-classification.md`）。
  - **仅推断**：将 6 份参考文档压缩至 3 份短文 + 样板页（连同精简后的 `SKILL.md` 共 4 份约 180 行）后 AI 遵守率更高。
  - **待验证**：精简后在复杂多状态真实 Design 上是否发生关键语义漏表达。

### RC-3｜历史主题遗留造成“Tabler 壳 + Antd 内核”的双层割裂

- **根因描述**：2026-09-11 已决定尺寸、字体、圆角、阴影、图标全部回归 Ant Design 6 官方默认，仅颜色沿用 Tabler。结果却在代码和规范中保留了 `tablerTheme.ts`、`tablerTokens.ts`、`tablerCssVars`、`Tabler*` 组件和 16 个自定义 CSS 变量，迫使 `global.css`、`App.jsx`、`shared/ui/` 与 `SKILL.md` 持续跨两套视觉词汇协调。
- **复现步骤**：
  1. 读取 `D:/work/ShitPM/templates/prototype-vite/src/theme/tablerTheme.ts`；
  2. 读取 `D:/work/ShitPM/templates/prototype-vite/src/styles/global.css`；
  3. 读取 `D:/work/ShitPM/templates/prototype-vite/src/shared/ui/index.jsx`。
- **复现结果**：`tablerTheme.ts` 仅覆写颜色，却需要通过 `tablerCssVars` 向 `documentElement` 注入 16 个 `--*` 变量供 `global.css` 使用；`shared/ui/index.jsx` 导出 `TablerPageHeader` 等 11 个前缀组件再另导出中立别名。
- **为什么不是表象级补丁**：仅改名不去除自定义主题覆盖，仍需维护变量注入与两套颜色事实源；直接删除 Tabler 主题并采用 Ant Design 6 原生默认主题（使用 Antd 6 内置 `theme.useToken()` 或标准 antd 语义色），可彻底消除主题配置层与 CSS 变量同步负担。
- **现有机制为什么没解决**：此前因保留“Tabler 配色印象”的假设而保留了 `tablerTheme.ts`，现用户已明确放弃 Tabler 主题。
- **证据边界**：
  - **已证明**：用户已拍板去掉 Tabler 主题；现有文件确有两层主题映射与命名残留。
  - **仅推断**：直接使用 Ant Design 6 原生默认主题（Antd 蓝 `#1677ff` 体系 + 原生 `Layout/Menu/Table/Card` 视觉）在视觉一致性和美观度上满足需求。
  - **待验证**：壳层少量布局样式（`app-header`、`page-action-bar`、`detail-list`）改用 Antd 原生 token / CSS 变量（如 `antd` `cssVar` 模式或组件化封装）后的实际渲染效果。

### RC-4｜高重复、强约束交互缺乏统一数据驱动与自动守卫

- **根因描述**：列表筛选形态、状态机按钮生成、角色权限裁剪、全局数据状态演示（正常/空/加载/失败）、页面标题自动隐现、`data-page`/`data-state`/`data-operation`/`data-field` 锚点注入等高度规律化的机制，在当前模板中仍依赖页面级手写 JSX 实现，导致 AI 极易在 `if/else`、TDZ 变量顺序、空值占位或硬编码样式上犯错。
- **复现步骤**：
  1. 检查 `D:/work/ShitPM/templates/prototype-vite/src/App.jsx`（壳层不注入 `data-page`，页内需自写；无数据状态演示开关）；
  2. 检查 `D:/work/ShitPM/templates/prototype-vite/src/shared/ui/index.jsx`（无 `FlowActions`、`BatchBar`、`QueryCard`；`StatusTag` 不绑定 `workflow` 数据）；
  3. 对照 `2026-11-22-prototype-rule-classification.md` §二.1 与 §二.2。
- **复现结果**：模板共享层缺少关键数据驱动组件（`workflow.js`、`FlowActions`、`BatchBar`、`QueryCard`、`project.config.js`、`devcheck.js`），AI 被迫手写大量状态与权限判断代码。
- **为什么不是表象级补丁**：在文档里加再多“必须禁用并写原因”“严禁写死色值”，都不如让共享组件直接从 `workflow.js` 渲染按钮、让壳层直接挂 `data-page`、让 `devcheck.js` 在运行时直接打出明确 `console.warn` 来得稳定。
- **现有机制为什么没解决**：此前规则只停留在文字和外部 Python 静态正则扫描，未在模板运行时提供声明式能力与 DOM 自检。
- **证据边界**：
  - **已证明**：模板中当前确实不存在 `project.config.js`、`workflow.js`、`FlowActions`、`BatchBar`、`QueryCard`、`devcheck.js`。
  - **仅推断**：将这 14 项能力写进模板 + 11 项写进 `devcheck.js` 后，AI 手写代码量与低级错误率会大幅降低。
  - **待验证**：`devcheck.js` 11 项检查（尤其是第 2 项“研发解释文字”正则）在真实项目页面上的准确率与误报率。

### RC-5｜静态 Python 脚本职责过重且绑定了 Vite 工程形态

- **根因描述**：`prototype-source-check.py`（150 行）检验 Vite 专属目录结构；`prototype-shared-guard.py`（172 行）校验 JSX import 路径与 template sha256；`prototype-consistency-check.py`（554 行）提取 JSX/columns 锚点并与 Design Index 对账，同时输出海量 `possible_omissions` 与 `needs_semantic_judgment`。这既捆绑了构建方案，也让 AI 在交付前消耗大量 token 去消化脚本的模糊告警。
- **复现步骤**：
  1. 读取 `D:/work/ShitPM/scripts/python/prototype-source-check.py`；
  2. 读取 `D:/work/ShitPM/scripts/python/prototype-shared-guard.py`；
  3. 查看 `skills/spm-prototype/SKILL.md:102-110` 与 `skills/spm-prototype-review/SKILL.md:21-33`。
- **复现结果**：SKILL 强制串联执行 3 个 Python 脚本并要求 AI 逐条处理三类检查输出。
- **为什么不是表象级补丁**：若切换到去构建形态，现行 `prototype-source-check.py` 与 `prototype-shared-guard.py` 的导入路径/Vite 校验会直接报错，必须按新工程结构重写或精简职责。
- **现有机制为什么没解决**：这些脚本是为“Vite + 散落手写 JSX”时期的防呆需求而累积生长的。
- **证据边界**：
  - **已证明**：3 个脚本合计 876 行，深度耦合 Vite 目录、`npm` scripts、`@ant-design/icons` import 语法及 `data-*` 字符串正则扫描。
  - **仅推断**：当运行时采用统一入口且页面数据/状态集中到 `workflow.js`、`routes.jsx` 时，外部脚本只需极薄的存在性/确定性比对（基础守卫脚本随 Vite 体系一同删除，按 D-3 锁定口径执行）。
  - **待验证**：删除或缩编 `prototype-consistency-check.py` 后，`spm-prototype-review` 仅靠结构核对是否会导致页面/字段漏表达风险上升。

## 4. 三层归属

| 根因/改动 ID | 根因或改动 | 修复层 | 规范层依赖 | 实现层依赖 | 产物层证据 | 不替代的验收 |
|---|---|---|---|---|---|---|
| RC-1 / F-1 | 去构建：预打包单一运行时 + 轻量页面文件 + 2 项 `原型工具.bat` | 实现层 | `SKILL.md` / `USAGE.md` 同步删除 Vite/npm 构建说明 | 新模板目录、仓库侧预打包构建脚本、`原型工具.bat` | 新模板本地打开可运行、无 `node_modules` 与构建步骤 | 仅运行成功不替代业务表达与浏览器交互验证 |
| RC-3 / F-2 | 去掉 Tabler 主题，全面采用 Ant Design 6 原生默认主题 | 实现层 + 规范层 | `SKILL.md`、`prototype-visual-spec.md`、`prototype-writing.md` 删除 Tabler 约束 | 移除 `tablerTheme.ts`/`tablerTokens.ts`，改用 Antd 6 默认主题、`cssVar` 与原生 `Chart` / `ui` 命名 | 浏览器渲染确认符合 Antd 6 默认视觉、无缺失 CSS 变量 | 仅无 Tabler 字符串残留不代表页面布局无溢出或对齐问题 |
| RC-4 / F-3 | 将 14 项高频规则写进共享层与壳层 + 5 张样板页 + `devcheck.js` + 四类 DOM 锚点由组件输出 | 实现层 | `prototype-page-types.md`、`prototype-writing.md` 只留判别与用法 | `project.config.js`、`workflow.js`、壳层、`shared/ui/`、`devcheck.js`、5 张样板页 | 浏览器访问 5 张样板页与状态/角色切换，console 零 error/warn | 样板页通过不代表真实业务项目生成不出错 |
| RC-2 / F-4 | 精简 Prototype Skill 与 References（7 份 1119 行 → 4 份约 180 行） | 规范层 | `SKILL.md`、`prototype-page-types.md`、`prototype-writing.md`、`prototype-visual-spec.md` 等 | 与 F-1/F-2/F-3 的文件与 API 一一对应 | 交叉引用全合法、无冲突表述 | 规范精简完成不替代实际生成效果验收 |
| RC-5 / F-5 | 删除失效 Vite/Guard 脚本、瘦身一致性检查并同步 `stage-context.py` 与测试 | 实现层 + 规范层 | `spm-prototype-review/SKILL.md`、`contracts/prototype-review-checklist.md`、`contracts/fix-propagation-rules.md`、`spm-fix/SKILL.md` | 删除 `prototype-source-check.py` 与 `prototype-shared-guard.py`；瘦身 `prototype-consistency-check.py`；更新 `stage-context.py`、`test-shitpm-regression.py`、`test-design-index.py` | 测试套件适应新结构并全部通过 | 脚本通过不替代真实浏览器与语义审查 |

### 4.1 规范层

- **权威文件**：
  - `D:/work/ShitPM/skills/spm-prototype/SKILL.md`
  - `D:/work/ShitPM/skills/spm-prototype-review/SKILL.md`
  - `D:/work/ShitPM/skills/spm-fix/SKILL.md`（仅同步删除/改版的原型检查命令引用）
  - `D:/work/ShitPM/references/prototype-writing.md`
  - `D:/work/ShitPM/references/prototype-page-types.md`
  - `D:/work/ShitPM/references/prototype-visual-spec.md`
  - `D:/work/ShitPM/references/prototype-shell.md`（拟并入 SKILL 后删除）
  - `D:/work/ShitPM/references/prototype-component-behavior.md`（拟删除）
  - `D:/work/ShitPM/references/prototype-role-permission.md`（拟精简合并至 `SKILL.md` 与 `workflow.js` 注释后删除）
  - `D:/work/ShitPM/references/design-sources/ant-design-official/ADAPTATION.md` 及同目录 `components_Chart.md`、`components_Form.md`、`components_DescriptionList.md`、`components_List.md`、`components_Table.md`、`layout.md`（清理顶部“改用 Tabler 主题 / `tablerTheme.ts`”阅读须知，仅保留 Antd 6 原生默认主题口径）
  - `D:/work/ShitPM/contracts/prototype-review-checklist.md`
  - `D:/work/ShitPM/contracts/fix-propagation-rules.md`
  - `D:/work/ShitPM/contracts/start-action-matrix.md`
  - `D:/work/ShitPM/USAGE.md`
  - `D:/work/ShitPM/README.md`、`D:/work/ShitPM/UPGRADE-V2.md`（同步去构建后的 `原型工具.bat` 描述）
- **本轮修复的规则**：
  - 删除所有 Vite / `npm ci` / `npm run build` / `package.json` / `dist/` 编辑边界表述，改写为去构建轻量工程规范。
  - 删除 Tabler 主题、颜色约束与 `Tabler*` 组件前缀说明，明确使用 Ant Design 6 原生默认主题与中性语义组件名。
  - 落实 `2026-11-22-prototype-rule-classification.md` 分级：将可代码化/样板化/运行时自检的规则从文字移除，`SKILL.md` 保留 ≤10 条核心判断规则；`prototype-page-types.md` 收敛为页型判别表 + 样板页路径；`prototype-writing.md` 收敛为文件组织、`workflow.js` 与共享组件用法。
- **规则不负责的内容**：
  - 共享 UI 的具体实现细节与默认 props（由模板源码权威定义）。
  - 业务项目自身的字段、状态、权限事实（由 Design 事实闭包定义）。
- **规范层完成条件**：
  - 规则唯一、无相反表述（一级标题、角色切换器、筛选形态、默认主题口径跨文件 100% 一致）。
  - 规范中引用的全部模板路径、组件名、脚本参数真实存在且已与实现层一致，`test-resource-integrity.py` 全通过。

### 4.2 实现层

- **权威实现或真实消费者**：
  - 模板工程目录：`D:/work/ShitPM/templates/prototype/`（`D-5` 已定：直接建为最终路径，T-5 验收后删除 `templates/prototype-vite/`）
  - 仓库维护侧预打包工具：`D:/work/ShitPM/scripts/prototype-runtime-builder/`（含独立的 `package.json` 与打包脚本，隔离于仓库根被 `.gitignore` 忽略的 `/package.json`，仅仓库维护者重建运行包时运行，不进入用户原型目录；产出的 `vendor/runtime.js` 与 `vendor/babel.min.js` 直接随 `templates/prototype/` 入库）
  - Python 导航与检查脚本：更新 `D:/work/ShitPM/scripts/python/stage-context.py`、瘦身 `prototype-consistency-check.py`、同步更新 `test-shitpm-regression.py`、`test-design-index.py`、`test-prototype-consistency-check.py`、`test-resource-integrity.py`；删除 `prototype-source-check.py`、`prototype-shared-guard.py`、`test-prototype-source-check.py`、`test-prototype-shared-guard.py`
- **本轮修复的逻辑**：
  - **预打包运行时与多文件 JSX 加载**：`vendor/runtime.js` 只打包并全量暴露稳定第三方底座（`react 18`、`react-dom 18`、`antd 6` + `zh_CN` locale、**全量 `@ant-design/icons`**、`dayjs` + `zh-cn`、`echarts`）及 `shared/ui` 稳定基础组件（不把写死项目路由与角色列表的壳层锁死进不可改二进制，壳层 `App.jsx` 保留源码可读文件并通过 `project.config.js`/`routes.jsx`/`workflow.js` 驱动，或由纯数据参数注入）。页面继续按模块分多文件 `.jsx` 编写；`index.html` 内置轻量浏览器模块加载器（`fetch` + 本地 `vendor/babel.min.js` CommonJS 转译 + 虚拟模块表映射 `'react'`、`'antd'`、`'@ant-design/icons'`、`'echarts'`、`'../../shared/ui'` 等），无需构建步骤即可解析多文件 `import`/`export`。
  - **去掉 Tabler 主题**：移除 `tablerTheme.ts`、`tablerTokens.ts`、`tablerCssVars`，使用 Antd 6 原生默认 `ConfigProvider`。注意 Antd 6 开启 `cssVar` 时 `--ant-*` 变量默认挂载在局部 `.css-var-*` 类名下，不会注入 `:root` 或 `body`；因此顶层底色与壳层背景通过 Antd `<Layout>` / `theme.useToken()` 控制，不在 `global.css` 假定 `body` 可直接读取 `--ant-*`。移除 `Tabler*` 命名改为语义名（`PageHeader`、`SectionCard`、`MetricCard`、`Toolbar`、`DataTable`、`StatusTag`、`IconButton`、`RowActions`、`FormSection`、`EmptyState`、`ActionBar`、`Chart`、`BatchBar`、`QueryCard`、`FlowActions`、`DetailList`、`PageFooter`）。
  - **14 项规则写进代码 + 5 张样板页 + `devcheck.js`**：按 `2026-11-22-prototype-rule-classification.md` 落位 `project.config.js`、`workflow.js`、壳层自动 `data-page` 与一级页面 `PageHeader` 抑制、全局“数据状态”演示开关、以及 11 项 `devcheck.js` 控制台警告。`devcheck.js` 默认仅在本地预览（`location.hostname === 'localhost' || location.hostname === '127.0.0.1'`）或显式带 `?devcheck=1` 时激活，保证线上 Cloudflare Pages 演示页面静默无干扰；第 5 项空值检查只拦截整格纯 `"未填写"` / `"-"`（排除日期范围、负数或合法业务枚举 `"无"`）。
  - **DOM 锚点由共享组件统一输出（四类，页面不再手写）**：`data-page` 由壳层按 `route.title` 自动挂到页面根节点；`data-field` 由 `DataTable`（列头 `title` 与单元格 `render` 均取 `column.dataIndex` 或显式 `column.field`）、`DetailList`（取 `item.label`）、`FormSection`（取 `Form.Item` 的 `label`）自动输出；`data-operation` 由 `FlowActions`、`BatchBar`、`RowActions`、`ActionBar`、`PageHeader` 按动作名自动输出；`data-state` 由 `StatusTag` 按 `flow`+`state` 自动输出。四类锚点必须与 Design 中的页面名、字段名、操作名逐字一致，且由组件契约保证，不由页面 JSX 手写。这一项是下游 `spm-prototype-mark` 旁挂式标注的硬前提（`2026-11-23-prototype-mark-sidecar-plan.md` T-0 实测：有 `data-field` 命中率 92.3%，无则降到 69.2%），且 `shared/ui` 会被预打包进 `vendor/runtime.js`，错过 T-2 再改需重打运行包。
  - **锚点组件接口契约（T-1 前定稿，T-2 照此实现，不得再改形状）**：
    | 组件 | 锚点 | 取值来源（按优先级） | 落地位置 |
    |---|---|---|---|
    | 壳层 `App.jsx` | `data-page` | `route.title`（来自 `routes.jsx`） | 页面内容区根 `<div>`，每页唯一 |
    | `DataTable` | `data-field` | `column.field` → `column.dataIndex` → `column.title`（字符串时） | 列头 `<th>` 内 `<span>` 与单元格 `<td>` 内 `<span>` 各一份；`column.children` 分组列递归到叶子 |
    | `DetailList` | `data-field` | `item.field` → `item.label` | `Descriptions.Item` 的 label 与 children 各一份 |
    | `FormSection` | `data-field` | `Form.Item` 的 `label`（字符串时） | `Form.Item` 的 label 与控件包裹层各一份；由 `FormSection` 遍历 `children` 注入，页面不传 |
    | `FlowActions` / `BatchBar` / `RowActions` / `ActionBar` / `PageHeader` | `data-operation` | `action.operation` → 按钮文案 | 真实 `<button>` 元素（`RowActions` 下拉项落到菜单项） |
    | `StatusTag` | `data-state` | `state` 参数原值 | `<Tag>` 根元素 |
    - 契约约束：①四类锚点一律输出**字符串原值**，不做 trim 之外的正规化，保证与 Design 逐字可比；②同页同控件名允许出现在不同锚点（如筛选「季度」是 `data-field` 在表单、列头「季度」也是 `data-field`），但同一锚点内同页同名必须唯一，由 `devcheck.js` 第 11 项在本地预览时检测并 warn；③`field` 是显式逃生口，只在 `dataIndex` 与 Design 字段名不一致时使用（如 `dataIndex: 'amount'` 但 Design 叫「服务区分摊金额」）；④组件内部只读不写，不因缺 `dataIndex`/`label` 就跳过——缺失时输出空并 `console.warn`，避免静默丢锚点。
  - **极简 `原型工具.bat`**：保留 `index.html` 在原型根目录（兼容 `stage-context.py` 与 `test-context-loading.py` 对 `output/prototype/index.html` 的探测）。`wrangler pages deploy` 只认内置的 9 条忽略规则、不读 `.cfignore`，为避免 `原型工具.bat`、`README.md`、`wrangler.toml`、`.gitignore` 等工具文件被原样上传，上传项先在原型根目录内用 Windows 自带 `robocopy /MIR` 把网页文件镜像到暂存目录 `.pages-upload/`（`/XF` 排除上述工具文件、`/XD` 排除暂存目录自身），再执行 `npx --yes wrangler pages deploy ".pages-upload"`，上传成功后删除暂存目录（失败时保留供排查，下次 `/MIR` 全量重建覆盖）。两次交付共用一个 Cloudflare Pages 项目与同一个 URL，交付版覆盖评审版。本机已具备 Node.js 环境，无需为无 Node 场景做兼容兜底；菜单仅保留 2 项：`1. 本地预览`（轻量本地静态 HTTP 服务——如 Node.js 或 Python `http.server`——直接托管根目录并打开浏览器）与 `2. 上传到 Cloudflare`（校验 `wrangler.toml` 并确认后执行上述“镜像 + 部署”两步），外加 `0. 退出`。
- **实现层不承担的判断**：
  - 不由模板或脚本自行推断/补全 Design 未定义的字段、状态流转或角色权限。
- **实现层完成条件**：
  - 模板工程无需 `npm install` 或构建步骤，直接启动本地预览即可完整加载 5 张样板页、多文件模块导入、角色切换、数据状态切换与图表渲染。
  - Antd 6 默认主题下，各组件、表格、详情页、贴底 `ActionBar`、`Modal`/`Dropdown` 样式无错位、无背景断层。
  - `devcheck.js` 11 项检查可准确命中刻意构造的违规用例，在正常样板页下保持零 `console.warn` / 零 `console.error`，且在非 `localhost` 且无 `?devcheck=1` 时静默不触发。
  - 四类 DOM 锚点由共享组件输出：5 张样板页的列头与详情项带 `data-field`、按钮带 `data-operation`、状态标签带 `data-state`、页面根节点带 `data-page`，样板页 JSX 源码里 grep 这四类属性零命中。
  - 仓库回归测试集（更新后）全部通过。

### 4.3 产物层

- **目标产物**：
  - 新模板工程内 5 张标准样板页实际浏览器渲染结果。
  - 选定 1 份真实/代表性 Design 输入按新 `spm-prototype` 流程新生成的隔离测试原型（如放在 `.tmp/acceptance-no-build/`，不污染真实项目）。
- **本轮要证明的结果**：
  - 新生成的业务原型目录无 `node_modules`、无打包构建步骤、结构轻量；AI 仅修改少量配置与轻量页面文件即可表达完整业务、状态机流转和角色差异。
  - 产品经理双击 `原型工具.bat` 即可完成本地预览与（可选）Cloudflare 上传；浏览器打开所有路由、切换所有角色与数据状态时控制台零报错零告警。
  - 对比原 Vite + Tabler + 长文档方案，显著减少生成与修复所需的源码行数与返工轮次。
- **产物层不接受的替代证据**：
  - 不接受仅静态文件存在、仅 Python 单元测试通过、仅“模板目录有这些文件”作为产物有效结论。
- **产物层完成条件**：
  - 真实浏览器（Playwright 或手动 Chromium）逐页访问并截图/日志验证通过；
  - 隔离生成的真实业务原型对照 Design 完成页面/字段/状态/角色无损核对；
  - `devcheck.js` 在仓库历史原型样本（`D:/work/ShitPM/.tmp/prd-narrative-sequence-20261026/租金清分/output/prototype/src/`）上的词表误报情况已实测并记录。

## 5. 已锁定的技术决策

本节记录已锁定的技术决策及取舍依据，供其他 AI 复核。产品经理不关心具体技术栈与架构，因此 D-1 / D-3 / D-4 / D-5 按推荐方案直接定稿，不再作为决策项抛回用户。用户已明确下游 `spm-prototype-mark` 单独重构，原 D-2（Mark 兼容）整项删除，编号保留不重排以免全文引用失配。

<!--
涉及产品事实、核心流程、角色权限、状态、数据范围、系统边界或不可逆范围时必须停下来询问。
没有用户决策时，不得用“看起来合理”的默认值代替。
-->

| ID | 决策事项 | 决策影响 | 已评估选项及取舍 | 影响层 | 影响范围 | 决策结论 |
|---|---|---|---|---|---|---|
| D-1 | **零构建方案的浏览器 JSX / 运行时形态** | 决定 AI 写页面代码的语法、多文件模块加载、依赖打包边界以及壳层/图标可扩展性 | **A（推荐）**：仓库侧用独立工具目录 `scripts/prototype-runtime-builder/` 预打包 `vendor/runtime.js`（含 `react 18`、`antd 6` + `zh_CN`、**全量 `@ant-design/icons`**、`dayjs`、`echarts` 与 `shared/ui` 底座，壳层 `App.jsx` 保留可读源码并由配置驱动）+ 本地化 `vendor/babel.min.js`，内置轻量 `fetch + Babel CJS` 模块加载器解析多文件 `.jsx` 的 `import/export` 与虚拟包名，静态产物随 `templates/prototype/` 入库。取舍：AI 继续用熟悉的 JSX + 多文件 `import` 写法、图标不受限、壳层仍可按需微调；缺点是运行时需带 `runtime.js` 与 `babel.min.js`（约 5～6 MB，仅影响首屏加载，CF Pages 可缓存）。<br>**B**：彻底不用 JSX 和 Babel，AI 直接写纯 JS（`h(...)` 或预封装 DSL/schema）。取舍：体积最小、无需转译；缺点是 Antd 复杂表单/列 `render` 用 `h()` 写法反人类，AI 写错括号嵌套概率反而上升。<br>**C**：保留极简构建（只打包用户页面，依赖预置）。取舍：仍需在每个原型工程保留构建配置、执行编译并维护源码与产物分离，违背“彻底去构建、改完即预览”初衷。 | 实现层 + 规范层 | `templates/prototype/`、`scripts/prototype-runtime-builder/`、所有业务页面写法、`SKILL.md` | **已决策：A（预打包 `runtime.js` + 本地 Babel + 多文件模块加载器）** |
| D-3 | **原型 Python 检查脚本（876 行）的去留** | 决定去构建后检查脚本架构以及 `spm-prototype-review` / `spm-fix` / 回归测试的调用契约 | **A（推荐）**：直接删除已随 Vite 失效的 `prototype-source-check.py`（150 行）和已无实质消费者的 `prototype-shared-guard.py`（172 行，G1/G2/G5 在零构建下失效、G3/G4 归 `devcheck.js`）；大幅瘦身 `prototype-consistency-check.py`（554 行），砍掉旧 JSX 字符串/HTML 词法扫描与 `possible_omissions`/`needs_semantic_judgment` 长列表，仅保留确定性比对（`workflow.js`/`routes.jsx` 与 `设计集清单.json` 比对）。同步更新 `test-shitpm-regression.py`、`test-design-index.py`。取舍：贯彻 `AGENTS.md` §1 删除无意义检查壳，消除假告警 token 浪费，同时守住“不瞎编页面/状态”底线。<br>**B**：保留 3 个脚本做空壳存在性检查或全部删光。取舍：留空壳违背精简红线，全删则失去机器拦截幻觉页面/状态名的硬保障。 | 实现层 + 规范层 | `scripts/python/prototype-*.py`、`test-shitpm-regression.py`、`test-design-index.py`、`spm-prototype/SKILL.md`、`spm-prototype-review/SKILL.md`、`spm-fix/SKILL.md`、`contracts/fix-propagation-rules.md` | **已决策：A（删 Vite/Guard 脚本，一致性脚本仅留确定性比对）** |
| D-4 | **去构建后的“本地预览”与“Cloudflare 上传”实现方式** | 原 `原型工具.bat` 的 `dev/preview` 靠 Vite，`upload` 靠 `npx wrangler`；去构建后需明确零构建目录的预览服务与部署方式 | **A（轻量静态 HTTP 预览 + robocopy 暂存镜像 + `npx wrangler`）**：本机已具备 Node.js 环境，无需考虑无 Node 兜底。`本地预览` 用轻量本地 HTTP 服务（Node.js 或 Python `http.server`）直接在根目录打开预览（保持 `output/prototype/index.html` 兼容 `stage-context.py`）；`上传到 Cloudflare` 先用 `robocopy /MIR` 把网页文件镜像到暂存目录 `.pages-upload/`（`/XF 原型工具.bat README.md wrangler.toml .gitignore`、`/XD .pages-upload`，`/MIR` 保证删除已移除页面），再执行 `npx --yes wrangler pages deploy ".pages-upload"`，成功后删除暂存目录、失败时保留排查。理由：`wrangler pages deploy` 不读 `.cfignore`（忽略清单硬编码在 wrangler 源码，Cloudflare 无此机制，issue #14500 未实现），直接 deploy 根目录会把工具脚本一并上传。取舍：零 `node_modules` 即可预览，沿用现有 `npx wrangler` 部署链路，仅多一步本地镜像（秒级完成），换来线上目录干净、无工具脚本混杂。<br>**B**：只保留本地预览，Cloudflare 上传改为引导网页拖拽。取舍：无法从 BAT 一键直传。 | 实现层 | `原型工具.bat`、`README.md` | **已决策：A（本地静态 HTTP 预览 + robocopy 暂存镜像 + `npx wrangler` 上传）** |
| D-5 | **模板目录命名与迁移方式** | `stage-context.py` 与旧文档多处硬编码 `templates/prototype-vite`；直接改造原目录还是新建目录切换 | **A（推荐）**：从 T-1 起直接新建 `D:/work/ShitPM/templates/prototype/`（与旧目录 `templates/prototype-vite/` 本身不重名），待 T-5 验收通过后直接删除 `templates/prototype-vite/`。取舍：切换期间旧工程可对照参考，且全程路径一次到位不产生二次改名与断链风险。<br>**B**：先建临时名 `prototype-nobuild/`、验收后再改名为 `prototype/` 或原地覆盖 `prototype-vite/`。取舍：前者触发全仓文档与 `stage-context.py` 两轮改路径，后者改造中途模板不可用。 | 实现层 + 规范层 | `templates/prototype/`、`scripts/python/stage-context.py`、`SKILL.md` | **已决策：A（从 T-1 直建 `templates/prototype/`，验收后删旧）** |

## 6. 执行顺序

<!--
先执行证据和决策，再执行规范层，随后执行实现层，最后验证产物层。
如果某一步的前置条件不成立，停止并报告，不跳过或自行降级。
-->

| 步骤 | 前置条件 | 层级 | 动作 | 修改范围 | 交付物 | 完成判据 | 失败后的动作 |
|---|---|---|---|---|---|---|---|
| T-0 | 用户决定启动执行 | 决策与基线 | 确认 §5 已锁定决策，记录当前测试基线，确认 `devcheck` 词表校验用历史样本 `D:/work/ShitPM/.tmp/prd-narrative-sequence-20261026/租金清分/output/prototype/src/` | 本计划文件（§5 已锁定） | 已决策基线与测试基线日志 | §5 决策项均已锁定；现存测试套件基线跑通并记录 | 用户未决定启动前不进入 T-1 |
| T-1 | T-0 完成 | 实现层（前置探针） | 搭建独立打包目录 `scripts/prototype-runtime-builder/` 产出 `vendor/runtime.js` + `vendor/babel.min.js`，实现内置浏览器模块加载器并实测**跨多文件 `.jsx` 导入**、Antd 6 默认主题与 `<Layout>` 背景、`dayjs` 中文、ECharts、全量 Icons；同时按 §4.2 锚点契约定下 `shared/ui` 的导出形状（含 `column.field`/`item.field`/`action.operation` 逃生口）并在测试页验证四类锚点真实输出 | `D:/work/ShitPM/scripts/prototype-runtime-builder/`、`D:/work/ShitPM/templates/prototype/` | 打包脚本 + 预打包运行包 + 多文件最小可预览探针 + 锚点契约验证清单 | 浏览器打开无 404、无控制台报错、多文件 `.jsx` 互引成功、antd 6 默认蓝色主题与表格/表单/图标/图表全部正常渲染；测试页 DOM 中四类锚点按契约输出，此后 `shared/ui` 签名冻结 | 若多文件加载或运行包存在浏览器兼容硬伤，停止并带实测日志重新评审 D-1 |
| T-2 | T-1 完成 | 实现层（核心模板与组件） | 实现去掉 Tabler 后的 Antd 6 默认主题壳层、`project.config.js`、`workflow.js`、`shared/ui/`（14 项规则写进代码 + 四类 DOM 锚点 `data-page`/`data-field`/`data-operation`/`data-state` 由组件统一输出）、`devcheck.js`（11 项自检 + 仅 `localhost`/`127.0.0.1` 或 `?devcheck=1` 激活）、5 张样板页、极简 2 项 `原型工具.bat` | `D:/work/ShitPM/templates/prototype/**` | 完整零构建模板工程（含 5 张样板页 + 自检器 + BAT） | 5 张样板页在本地预览下全通过；刻意制造 10 类违规能触发对应 `console.warn`；正常样板页及模拟非本地域名下零 error/zero warn；5 张样板页的列头、详情项、按钮、状态标签在 DOM 中分别带 `data-field`/`data-operation`/`data-state`，且页面 JSX 内无一处手写这四类锚点 | 定位具体组件/CSS/运行时缺陷并修复；若影响 D-1～D-5 前提则停止上报 |
| T-3 | T-2 完成 | 实现层（脚本与导航同步） | 按 D-3/D-5 删除 `prototype-source-check.py`、`prototype-shared-guard.py` 及两者的 `test-prototype-*.py`；砍掉 `prototype-consistency-check.py` 旧 JSX/HTML 扫锚点逻辑并瘦身为确定性比对；更新 `stage-context.py`、`test-prototype-consistency-check.py`、`test-shitpm-regression.py`、`test-design-index.py` | `D:/work/ShitPM/scripts/python/` | 更新/精简后的脚本与全部通过的 `test-*.py` | 删除的脚本已彻底清理；保留和修改的 Python 脚本 `--help` 与全量 `test-*.py`（含回归测试与资源完整性测试）全部通过 | 检查失败原因，若发现契约冲突则返回修正 |
| T-4 | T-2、T-3 完成 | 规范层 | 精简并重写 `spm-prototype/SKILL.md`、`spm-prototype-review/SKILL.md`、保留的 `references/prototype-*.md`、`contracts/`、`USAGE.md`；同步清理 `references/design-sources/ant-design-official/` 7 篇文件里的 Tabler 阅读须知及 `spm-fix/SKILL.md`、`README.md`、`UPGRADE-V2.md` 旧引用 | `skills/`、`references/`、`contracts/`、`USAGE.md`、`README.md`、`UPGRADE-V2.md` | 精简后的一致性规范文件（`SKILL.md` ≤80 行，总规范体量大幅下降） | 全仓库 grep 无残留无效引用（已删文件、Tabler 主题要求、Vite 强制构建契约）；`test-resource-integrity.py` 全通过；交叉检查无自相矛盾 | 补全遗漏引用或消解冲突表述 |
| T-5 | T-4 完成 | 产物层验证 | ① 用 `D:/work/ShitPM/.tmp/prd-narrative-sequence-20261026/租金清分/output/prototype/src/` 历史页面文本跑 `devcheck.js` 第 2 项词表校准误报率；② 在隔离目录用一份真实 Design 依据按新 Skill 跑通一次端到端生成 + 浏览器全路由/全角色/全数据状态/非本地静默模式验收 + Review；③ 清理旧模板 `templates/prototype-vite/` | `.tmp/` 隔离验收工程（用完评估清理）；`templates/prototype-vite/`（确认迁移完后删除） | 端到端原型产物 + 词表校准记录 + 浏览器验收记录 + 执行报告 | 真实 Design 生成的原型页面结构完整、交互真实可点、Antd 6 默认视觉正常、控制台 0 error / 0 warn | 记录具体质量缺口并按根因回到规范层或实现层修正，不带病结项 |

## 7. 每步完成判据

### 7.1 步骤判据

#### T-0｜决策锁定与基线采集

- **输入**：本计划文件、用户与其他 AI 讨论结论、仓库现有 `scripts/python/test-*.py`、词表校验历史样本 `D:/work/ShitPM/.tmp/prd-narrative-sequence-20261026/租金清分/output/prototype/src/`。
- **动作**：确认本计划 §5 已锁定决策；运行现有原型相关测试记录改造前基线。
- **必须留下的证据**：§5 状态更新记录 + 基线测试命令原始输出。
- **完成判据**：
  - §5 决策项均已锁定，无遗留阻塞项；
  - 已记录现有测试通过/失败基线（区分存量问题）。
- **不能据此宣布的结论**：不能据此宣布技术方案已在浏览器端验证可行。

#### T-1｜零构建运行时 + Antd 6 默认主题探针验证

- **输入**：`D:/work/ShitPM/templates/prototype-vite/package.json` 中的依赖版本（React 18.3.1、Antd 6.6.0、@ant-design/icons 6.3.2、dayjs 1.11.13、echarts 6.1.0）。
- **动作**：在 `D:/work/ShitPM/scripts/prototype-runtime-builder/` 建立独立打包配置与构建脚本，产出 `vendor/runtime.js`（含全量 `@ant-design/icons`）与本地 `vendor/babel.min.js`；在 `D:/work/ShitPM/templates/prototype/` 编写轻量多文件模块加载器与**至少 2 个相互 `import` 的 `.jsx` 测试页**，验证组件、中文分页、任意 Antd 图标、ECharts、Antd `<Layout>`/`useToken()` 底色渲染与 D-1 多文件加载；**同时按 §4.2「锚点组件接口契约」把 `shared/ui` 打进运行包的形状定下来**（`DataTable` 接受 `column.field`、`DetailList` 接受 `item.field`、`FormSection` 能遍历注入、`StatusTag` 收 `state`、`FlowActions` 等收 `action.operation`），并在测试页里各放一个样本元素验证四类锚点真实输出，确认契约无误后再冻结运行包。
- **必须留下的证据**：打包配置与脚本源码、生成的运行时文件清单及大小、真实浏览器打开多文件测试页的 console 日志与截图、测试页 DOM 里 `[data-page]`/`[data-field]`/`[data-operation]`/`[data-state]` 四类元素的实测清单。
- **完成判据**：
  - 本地 HTTP 预览可独立运行（不依赖目标目录存在 `node_modules`）；
  - 跨文件 `.jsx` `import/export` 解析正常；Antd 6 默认蓝色主题（主色 `#1677ff`）、中文语言包、全量 `@ant-design/icons`、`echarts` 及顶层布局底色均正常渲染；
  - 浏览器 console 零报错；
  - 测试页 DOM 中四类锚点按契约真实输出，`column.field` / `item.field` / `action.operation` 逃生口均生效；此后 `shared/ui` 的导出形状冻结，T-2 只能实现不能改签名。
- **不能据此宣布的结论**：不能据此宣布全部共享组件、状态机和样板页已具备业务生成能力。

#### T-2｜模板全量实现（14 项规则写进代码 + 5 样板页 + `devcheck.js` + 2 项 BAT）

- **输入**：T-1 产出的运行时、经确认的 `2026-11-22-prototype-rule-classification.md` 规则表。
- **动作**：
  - 去掉 `tablerTheme.ts`/`tablerTokens.ts`/`tablerCssVars`，壳层与样式全面切换至 Antd 6 原生默认主题（由 `<Layout>` / `theme.useToken()` 控制顶层底色，不假定 `body` 可读取 `--ant-*`）；
  - 新建 `project.config.js`、`workflow.js`、`devcheck.js`（仅 `localhost`/`127.0.0.1` 或 `?devcheck=1` 时激活；空值检查只认整格纯 `"未填写"` / `"-"`，放行合法日期范围与业务枚举 `"无"`）；
  - 升级壳层（`App.jsx` 自动包裹 `data-page`、自动下发一级/内页上下文、顶栏增加“数据状态：正常/空/加载/失败”演示开关与角色切换）；
  - 升级 `shared/ui/`（移除 `Tabler*` 命名，统一语义命名；加入 `FlowActions`、`BatchBar`、`QueryCard`、`Chart`、`DetailList` 支持 `roles`/`span`、`DataTable` 支持 `valueType`/`scopeHint`、`PageHeader` 一级页面自动 `return null` 并 warn、`useFeedback()` 封装 `App.useApp()`）；
  - **四类 DOM 锚点由组件统一输出，页面 JSX 一律不手写**：`data-page` 由壳层按 `route.title` 挂到页面根节点；`data-field` 由 `DataTable`（列头 `title` 与单元格都带，取 `column.dataIndex` 或显式 `column.field`）、`DetailList`（取 `item.label`）、`FormSection`（取 `Form.Item` 的 `label`）输出；`data-operation` 由 `FlowActions`、`BatchBar`、`RowActions`、`ActionBar`、`PageHeader` 按动作名输出；`data-state` 由 `StatusTag` 按 `flow`+`state` 输出。下游 `spm-prototype-mark` 的旁挂式标注完全依赖这四类锚点按名匹配（`2026-11-23-prototype-mark-sidecar-plan.md` T-0 实测：有 `data-field` 命中率 92.3%，无则 69.2%）；`shared/ui` 会被预打包进 `vendor/runtime.js`，因此必须在本次 T-2 一次写进组件契约，不能留到后续再补；
  - 编写 5 张标准样板页（`ListQueryDemo`、`ListToolbarDemo`、`FormDemo`、`ConfigFormDemo`、`DetailDemo`），样板页内**不出现任何手写的 `data-page` / `data-field` / `data-operation` / `data-state`**；
  - 新增极简 2 项 `原型工具.bat`（1. 本地预览 / 2. 上传到 Cloudflare / 0. 退出）。
- **必须留下的证据**：模板目录文件树、5 张样板页浏览器全路由遍历日志、刻意注入 11 项违规触发 `devcheck.js` 警告的控制台截图/文本输出、5 张样板页 DOM 里四类锚点的实测清单（`document.querySelectorAll('[data-field]')` 等的数量与取值）。
- **完成判据**：
  - 5 张样板页及首页全部正常打开，切换角色与 4 种数据状态均可观察变化，console 零 error、零 warn；在非 `localhost` 且无 `?devcheck=1` 条件下 `devcheck.js` 不打控制台告警；
  - `devcheck.js` 11 项规则逐项有触发证据；
  - 5 张样板页的列头、详情项、表单标签、按钮、状态标签在 DOM 中分别带 `data-field`/`data-operation`/`data-state`，且样板页 JSX 源码里 `grep data-field\|data-operation\|data-state\|data-page` 零命中；
  - `原型工具.bat` 菜单项与实际功能 100% 一致，本地预览可顺利拉起浏览器。
- **不能据此宣布的结论**：不能据此宣布真实复杂业务项目下 AI 一次生成即无误，或规范层已完成同步。

#### T-3｜脚本与导航适配

- **输入**：T-2 最终确立的模板目录结构与文件契约、`D-3` / `D-5` 决策结论。
- **动作**：删除 `prototype-source-check.py`、`prototype-shared-guard.py` 及配套测试 `test-prototype-source-check.py`、`test-prototype-shared-guard.py`；瘦身 `prototype-consistency-check.py`（移除 `_strip_js_strings_and_comments`、`AnchorParser`、按钮扫描器及启发式长列表，仅留 `workflow`/`routes` 与 `设计集清单.json` 的确定性比对）；更新 `stage-context.py` 的 `MINIMAL_READ_SET`（指向 `templates/prototype` 并移除已删脚本）；同步改写 `test-prototype-consistency-check.py`、`test-shitpm-regression.py`、`test-design-index.py`。
- **必须留下的证据**：删除/改动清单、全量 `scripts/python/test-*.py`（含 `test-shitpm-regression.py`、`test-resource-integrity.py`）运行原始输出。
- **完成判据**：
  - 脚本仅保留确定性且符合新零构建结构的检查，不残留 Vite/`node_modules`/`tabler` 废弃检查项；
  - 测试套件全部通过。
- **不能据此宣布的结论**：不能据此宣布规范文档或真实生成产物已达标。

#### T-4｜规范层精简与跨文档同步

- **输入**：T-2 真实组件/文件清单、T-3 最终脚本接口、`2026-11-22-prototype-rule-classification.md` §三。
- **动作**：
  - 精简 `skills/spm-prototype/SKILL.md`（目标 ≤80 行，保留 ≤10 条核心判断规则与精简工作流）；
  - 精简 `references/prototype-page-types.md`（仅留页型判别表与 5 张样板页路径）、`references/prototype-writing.md`（仅留文件结构、`workflow.js` 与共享组件清单）、`references/prototype-visual-spec.md`（仅留 Antd 6 默认主题说明与图表/少量局部约定）；
  - 删除 `references/prototype-shell.md`、`references/prototype-component-behavior.md`、`references/prototype-role-permission.md`（确认其中未代码化且必要的条款已并入 `SKILL.md` 或 `workflow.js` 注释）；
  - 同步更新 `references/design-sources/ant-design-official/ADAPTATION.md` 及同目录 6 篇组件规范的顶部阅读须知（去掉 Tabler 主题与 `tablerTheme.ts` 要求），以及 `skills/spm-prototype-review/SKILL.md`、`skills/spm-fix/SKILL.md`、`contracts/prototype-review-checklist.md`、`contracts/fix-propagation-rules.md`、`contracts/start-action-matrix.md`、`USAGE.md`、`README.md`、`UPGRADE-V2.md`；
  - 在唯一权威处（`references/prototype-writing.md` 的共享组件清单）写明「四类 DOM 锚点由组件输出、页面不手写」及其对应组件，`skills/spm-prototype/SKILL.md` 只引用不重复。
- **必须留下的证据**：改动文件行数对比表、全仓库关键词 grep 结果（验证无断链、无 Tabler/Vite/已删文档与已删脚本残留）及 `test-resource-integrity.py` 通过输出。
- **完成判据**：
  - 所有被保留或新增的规范相互之间零矛盾、无死链；
  - 规范中提及的所有文件路径、组件导出名、脚本参数均可在仓库中一一对应。
- **不能据此宣布的结论**：不能据此宣布该规范能实际产出合格业务原型。

#### T-5｜产物层端到端验证与旧模板清理

- **输入**：T-1～T-4 完成后的全套新规范与新模板；一份真实项目 Design 事实集（如仓库已有样例或独立测试素材）。
- **动作**：
  - 用 `D:/work/ShitPM/.tmp/prd-narrative-sequence-20261026/租金清分/output/prototype/src/` 历史项目页面文本跑 `devcheck.js` 第 2 项“研发解释文字”与第 5 项空值检查，统计并调整误报词表；
  - 在隔离目录严格按新 `spm-prototype` 流程生成一套业务原型；
  - 用真实浏览器对新生成原型进行全路由、全角色、全数据状态、关键弹窗/表单交互验收，并执行新版 `spm-prototype-review` 流程；
  - 验收确认后清理 `templates/prototype-vite/`（按 `D-5` 已定方案）。
- **必须留下的证据**：`devcheck` 词表验证记录、隔离生成原型的代码量/token 感受记录、浏览器交互验收记录、Review 报告与执行结项报告。
- **完成判据**：
  - 生成产物无需构建可直接预览，视觉为统一 Antd 6 默认风格，无 Tabler 残留；
  - 业务页面、字段、状态机流转与角色差异均完整表达且与 Design 一致；
  - 浏览器 console 零 error、零 `devcheck` warn。
- **不能据此宣布的结论**：不能在未实测 Cloudflare 上传通路时宣称线上部署已验证（未实测须如实注明）。

### 7.2 每项改动卡

#### F-1｜零构建运行时与极简 `原型工具.bat`

- **表象**：P-1（原型工程依赖 Vite 8 + 2 万余文件 `node_modules` + 5 项构建批处理）。
- **根因**：RC-1（以交付前端源码的工程架构来支撑只需预览和托管的原型）。
- **根因证据**：`templates/prototype-vite/package.json`、`原型工具.bat`、`prototype-source-check.py`。
- **修复层**：实现层。
- **修改内容**：在 `D:/work/ShitPM/scripts/prototype-runtime-builder/` 建立仓库侧运行时打包工具产出 `vendor/runtime.js` + `vendor/babel.min.js`，并在 `templates/prototype/` 实现多文件 `.jsx` 运行时模块加载器；新模板去掉 `package.json`、`package-lock.json`、`vite.config.js`、`node_modules`、`dist/`；重写 `原型工具.bat` 为 2 项（本地预览 / 上传 Cloudflare，上传走 robocopy 暂存镜像 `.pages-upload/` 后 `npx wrangler pages deploy ".pages-upload"`）。
- **不修改哪一层**：不修改 Design、PRD 规则与生成逻辑，也不改变业务事实边界。
- **最终产物证据**：隔离目录下不执行任何 `npm` 构建即可在本地浏览器完整打开多文件页面并交互。
- **仅有哪种证据时仍不能宣布完成**：仅有“运行时文件打包成功”而未在无工程构建步骤下（不运行 `npm ci` / `npm run build`）实际浏览器预览通过时，不能宣布完成。

#### F-2｜移除 Tabler 主题，回归 Ant Design 6 原生默认主题

- **表象**：P-3（已撤回非颜色覆盖却仍保留双套主题文件、CSS 变量和 `Tabler*` 命名）。
- **根因**：RC-3（历史 Tabler 主题遗留形成双层视觉映射负担）。
- **根因证据**：`src/theme/tablerTheme.ts`、`src/theme/tablerTokens.ts`、`src/styles/global.css`、`src/shared/ui/index.jsx`。
- **修复层**：实现层 + 规范层。
- **修改内容**：删除 `tablerTheme.ts` 与 `tablerTokens.ts`；使用 Antd 6 原生默认 `ConfigProvider`，顶层底色改由 Antd `<Layout>` / `theme.useToken()` 控制（不依赖 `body` 读取局部 `.css-var-*` 变量）；`TablerChart` 更名为 `Chart` 并改用 Antd 默认色板；`shared/ui` 移除所有 `Tabler*` 前缀导出，图标改由 `vendor/runtime.js` 虚拟模块全量暴露 `@ant-design/icons`（替代原 `shared/icons/` 子集转发层）；同步清理 `references/design-sources/ant-design-official/` 7 篇文件的 Tabler 阅读须知。
- **不修改哪一层**：不修改页面业务逻辑、状态机模型与角色权限定义。
- **最终产物证据**：浏览器渲染确认采用 Antd 6 原生风格，页面源码与样式表中无 `tabler` / `--layout-bg` 等遗留引用。
- **仅有哪种证据时仍不能宣布完成**：仅靠 grep 无 `tabler` 字样、未经真实浏览器检查组件对比度与布局间距时，不能宣布完成。

#### F-3｜规则代码化（14 项）、四类 DOM 锚点、5 张样板页与 `devcheck.js`（11 项）

- **表象**：P-2、P-4（文档臃肿且 AI 屡次在标题、状态机、权限、空值、占位符上出错）。
- **根因**：RC-2、RC-4（本可确定性代码化和运行期自动拦截的约束全靠 AI 看长文记忆）。
- **根因证据**：`docs/plans/2026-11-22-prototype-rule-classification.md` §二.1～§二.2。
- **修复层**：实现层。
- **修改内容**：在模板实现 `project.config.js`、壳层自动 `data-page` 与一级页头抑制、`workflow.js` + `<FlowActions>` + `<StatusTag>`、`<BatchBar>`、`<QueryCard>`、`DetailList` 权限裁剪、`DataTable` 列类型与 `scopeHint`、顶栏“数据状态”演示开关、5 张样板页、以及受 `localhost`/`127.0.0.1`/`?devcheck=1` 控制的 `devcheck.js`（避免误报合法日期 `"-"` 与业务枚举 `"无"`）。同时把四类 DOM 锚点（`data-page`/`data-field`/`data-operation`/`data-state`）写进组件契约：`DataTable`、`DetailList`、`FormSection` 输出 `data-field`，`FlowActions`/`BatchBar`/`RowActions`/`ActionBar`/`PageHeader` 输出 `data-operation`，`StatusTag` 输出 `data-state`，壳层输出 `data-page`；页面与样板页 JSX 不再手写这四类锚点。
- **不修改哪一层**：不修改上游 Design 事实结构，也不由共享组件替业务做高影响产品决策。
- **最终产物证据**：5 张样板页运行全通过且 `devcheck.js` 11 项误报可控、可精准告警违规项；5 张样板页 DOM 中四类锚点齐全，页面 JSX 源码零手写锚点（下游旁挂式标注依赖此项，T-0 实测有 `data-field` 命中率 92.3%、无则 69.2%）。
- **仅有哪种证据时仍不能宣布完成**：仅模板代码写完、未在真实业务 Design 生成测试中验证 AI 复用顺畅度与 `devcheck` 误报率时，不能宣布完成。

#### F-4｜Prototype 规范体系瘦身收敛

- **表象**：P-2（7 份文档共 1119 行，存在 5～7 遍重复和局部打架）。
- **根因**：RC-2（用散文复述实现与设计）。
- **根因证据**：`skills/spm-prototype/SKILL.md` 及 6 份 `references/prototype-*.md` 统计与冲突分析。
- **修复层**：规范层。
- **修改内容**：按 `2026-11-22-prototype-rule-classification.md` §三，压缩 `SKILL.md`、`page-types.md`、`writing.md`、`visual-spec.md`，删除 `shell.md`、`component-behavior.md`、`role-permission.md`；同步更新 `spm-prototype-review/SKILL.md`、`spm-fix/SKILL.md`、`contracts/prototype-review-checklist.md`、`contracts/fix-propagation-rules.md`、`references/design-sources/ant-design-official/`、`USAGE.md`、`README.md`、`UPGRADE-V2.md`。
- **不修改哪一层**：不修改模板具体运行时逻辑（由 F-1/F-2/F-3 负责），不改 PRD/Design 阶段 Skill。
- **最终产物证据**：全库跨文档 grep 无死链、无旧版规则冲突，新 AI 仅读精简后文档即可正确理解工程入口与 9 条判断规则。
- **仅有哪种证据时仍不能宣布完成**：仅删减文档字数、未通过真实任务验证“删除这些文字后生成产物不退化”时，不能宣布完成。

#### F-5｜Python 检查脚本与阶段导航脚本精简重构

- **表象**：P-5（876 行脚本绑死 Vite 结构，输出大量低信噪比非确定性结果消耗 token）。
- **根因**：RC-5（静态检查承担了应由数据模型和运行时承担的职责，且与构建链绑定）。
- **根因证据**：`prototype-source-check.py`、`prototype-shared-guard.py`、`prototype-consistency-check.py`、`stage-context.py`。
- **修复层**：实现层 + 规范层。
- **修改内容**：删除 `prototype-source-check.py`、`prototype-shared-guard.py` 及 `test-prototype-source-check.py`、`test-prototype-shared-guard.py`；砍掉 `prototype-consistency-check.py` 旧 JSX/HTML 扫描逻辑，仅留 `workflow`/`routes` 与 `设计集清单.json` 比对；更新 `stage-context.py` 指向 `templates/prototype` 并移除已删脚本；同步修改 `test-prototype-consistency-check.py`、`test-shitpm-regression.py`、`test-design-index.py`。
- **不修改哪一层**：不修改 `design-index.py`、`prd-consistency-check.py` 等上游及 PRD 业务检查逻辑。
- **最终产物证据**：更新后的测试套件全部通过，且新生成原型可顺畅跑通检查链。
- **仅有哪种证据时仍不能宣布完成**：仅删掉报错测试用例或仅脚本返回 exit 0，不能宣布完成。

## 8. 失败/停止条件

| 触发条件 | 说明 | 处理动作 | 是否允许继续 |
|---|---|---|---|
| 已锁定决策被新证据推翻 | 实施前发现 D-1 / D-3 / D-4 / D-5 的前提不成立（如浏览器兼容性硬伤） | 回到 §5 重新定稿后再进入 T-1 | 否 |
| 预打包零构建探针（T-1）出现无法克服的兼容问题 | 如浏览器端加载 Antd 6 或 JSX 转译存在严重性能瓶颈/报错/样式丢失 | 保留复现日志与截图，回退并重新评估 D-1 选项 | 否 |
| `devcheck.js` 词表（T-5）在历史样本上误报率过高 | 若正常业务文案频繁误触发“研发解释文字”警告，会逼迫 AI 无效改文案 | 收窄词表或调整匹配规则，经重新实测确认低误报后再保留该检查项 | 否（阻塞 T-5 结项） |
| 规范精简后真实生成任务出现业务语义漏表达 | 删除 `role-permission.md` 等文档后，若端到端生成遗漏关键权限/状态机逻辑 | 定位缺失的判断锚点，补充到 `SKILL.md` 判断规则或模板 `workflow.js` 注释中并重测 | 否（阻塞 T-5 结项） |
| 仅单元测试或样板页通过，未完成真实 Design 端到端验证 | 缺少从 Design 到可交互原型的实证 | 标记为“部分完成”，不得宣布整轮迭代完成 | 否 |

## 9. 最终验收

> 注：本计划方案已定稿。以下为执行完成后必须逐层核验的验收结构，判定口径固定，不设待填占位。

### 9.1 规范是否正确

- **权威文件**：`skills/spm-prototype/SKILL.md`、`skills/spm-prototype-review/SKILL.md`、`skills/spm-fix/SKILL.md`、保留的 `references/prototype-*.md`、`references/design-sources/ant-design-official/`、`contracts/`、`USAGE.md`、`README.md`、`UPGRADE-V2.md`。
- **规则一致性证据**：全仓 grep 确认无残留 `Tabler`、`tablerTheme`、`npm run build`、`package.json`（针对原型工程）、`prototype-nobuild`、已删除 reference 及已删除脚本引用；`test-resource-integrity.py` 全通过。
- **冲突表述检查**：逐条核对一级页标题、角色切换方式、筛选形态、默认主题等易冲突项仅在唯一权威处定义。
- **高影响事项**：§5 决策已全部锁定；执行中若出现推翻决策的新事实，按 §8 停止条件处理。
- **判定口径**：以下各条全部满足为通过；任一关键项不满足为未通过，逐条记录缺口。

### 9.2 实现是否正确

- **修改文件**：`templates/prototype/`、`scripts/prototype-runtime-builder/`、`原型工具.bat`、删除列表与更新后的 `scripts/python/*.py` 及 `test-*.py`（含 `test-shitpm-regression.py`、`test-design-index.py`）。
- **确定性行为证据**：零构建多文件 `.jsx` 本地预览成功拉起并加载；`devcheck.js` 11 项检查实测命中且非本地静默；四类 DOM 锚点由组件自动输出（样板页 JSX 零手写）；Python 脚本及回归测试全通过。
- **消费者/回归证据**：`stage-context.py`、`spm-prototype-review`（`spm-fix`）调用路径全部跑通。
- **基线失败与本轮失败**：明确对照 T-0 基线，确保无新增回归失败。
- **判定口径**：以下各条全部满足为通过；任一关键项不满足为未通过，逐条记录缺口。

### 9.3 产物是否有效

- **目标产物**：模板 5 张样板页 + 隔离目录基于真实 Design 生成的端到端业务原型。
- **事实对照证据**：业务原型的页面、字段、状态机流转、角色权限与 Design 逐项核对无幻觉、无关键遗漏。
- **真实场景/浏览器/研发试读证据**：真实浏览器遍历全部路由、角色、数据状态（正常/空/加载/失败）及关键交互，console 零 error / 零 warn；Antd 6 默认主题视觉整齐无溢出。
- **用户可见或可操作结果**：用户可直接双击 `原型工具.bat` → 选 `1` 本地预览，无需在原型工程内安装 `node_modules`、等待构建或记忆命令。
- **仍未验证的内容**：如未连接真实 Cloudflare 账号实测第 2 项上传，须显式写明“Cloudflare 线上上传通路未实测”。
- **判定口径**：以下各条全部满足为通过；任一关键项不满足为未通过，逐条记录缺口。

### 9.4 总结结论

- **规范层**：按 §9.1 判定口径逐条核验后给出通过 / 未通过及证据。
- **实现层**：按 §9.2 判定口径逐条核验后给出通过 / 未通过及证据。
- **产物层**：按 §9.3 判定口径逐条核验后给出通过 / 未通过及证据。
- **本轮总状态**：方案已定稿，尚未进入执行；执行完成前不填通过结论。
- **不得省略的负面结论**：本方案尚未经过实测验证；在 T-1～T-5 实证完成前，不得认为去构建方案及精简规范已可稳定替代现有 Vite 工程。

## 10. 不在本计划中的问题

| ID | 问题 | 发现证据 | 为什么不纳入本轮 | 后续建议 | 是否需要用户决策 |
|---|---|---|---|---|---|
| O-1 | 看板页、公共页（登录/个人中心/结果/异常）、快照横切模式的专门样板页 | `2026-11-22-prototype-rule-classification.md` §1b（L56） | 使用频率较低，首批先做最高频的 5 类核心页型样板以控制模板体积 | 判别表先保留一句话指引；后续若真实项目高频命中再补样板 | 否 |
| O-2 | 仓库内历史 `.tmp/` 下的旧 Vite 验收原型迁移 | 历史测试/验收目录 | 属于历史归档/过程测试产物，不属于运行模板或规范 | 不做批量迁移，保持原状或按需清理 | 否 |
| O-3 | 上游 `spm-design` / `spm-prd` 阶段的规范与检查脚本优化 | `AGENTS.md`、各 Stage SKILL | 与本次 Prototype 主题、去构建和减负目标无关，避免范围蔓延 | 若后续需要简化其他阶段，单开对应阶段迭代计划 | 否 |
