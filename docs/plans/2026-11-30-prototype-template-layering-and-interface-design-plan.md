# Prototype 模板分层与灵动页面生成迭代计划

> 日期：2026-11-30
> 状态：已执行并验收通过（2026-11-30）
> 决策人：梁超
> 执行人：Codex（执行时单独授权）
> 依据：D:/work/ShitPM/docs/plans/2026-11-30-prototype-shadcn-full-replacement-plan.md、用户 2026-11-30 关于“模板定死会否影响 interface-design 目标、公司页签与标题规则、自建组件是否全量对齐 shadcn”的确认讨论
> 关联执行报告：D:/work/ShitPM/docs/reports/2026-11-30-prototype-layering-execution-acceptance.md（执行过程日志见 D:/work/ShitPM/.tmp/prototype-layering-execution-log.md，临时区）

<!--
本文件是执行基线，不是执行报告。
先填写事实和根因，再填写修复方案。不得把未确认的推断写成产品事实。
每项改动必须说明修复所在层，并说明哪一层没有被修改。
“规范正确”“实现正确”“产物有效”必须分别验收，任一项不能替代其他项。
-->

## 1. 当前状态与执行边界

### 1.1 当前状态

- **当前已确认事实**：
  - 61 件本地组件中，57 件与 `apps/v4/registry/new-york-v4/ui/*.tsx` 去 import 后逐字一致；`code-block/questionnaire/trace` 属 v4+base，class 串核对一致；`sonner` 仅主题读取实现不同（来源：D:/work/ShitPM/docs/reports/2026-11-30-prototype-shadcn-component-parity.md，原始逐行比对记录见 D:/work/ShitPM/.tmp/prototype-shadcn-execution-log.md）。
  - 业务壳层为自建：`app-header.jsx` / `app-sidebar.jsx` / `workspace-tabs.jsx`；侧栏是普通 `button + ChevronDown`，官方 `sidebar.jsx` 未接入（来源：D:/work/ShitPM/templates/prototype/src/components/layout/app-sidebar.jsx:27、:116）。
  - 页签栏为自建 `div + button`，高度 40、底部 2px 指示条（来源：D:/work/ShitPM/templates/prototype/src/components/layout/workspace-tabs.jsx:6、:13）。
  - 16 个业务组件、Form 兼容层、Combobox、Result、Upload 属自建或兼容层；它们组合官方 primitives（来源：D:/work/ShitPM/templates/prototype/src/shared/ui/business.jsx:120、:150、:449；primitives/form.jsx:1；primitives/combobox.jsx:1；primitives/result.jsx:1；primitives/upload.jsx:1）。
  - `StatusTag` 仍使用 emerald/amber/sky/red 自定义色板（来源：D:/work/ShitPM/templates/prototype/src/shared/ui/business.jsx:645）。
  - Skill 生成流程仍要求“按页型复制样板页”（来源：D:/work/ShitPM/skills/spm-prototype/SKILL.md:60）。
  - 页型文档把 7 页结构列为固定结构，如查询表格固定 `QueryCard + SectionCard + DataTable + ActionBar`（来源：D:/work/ShitPM/references/prototype-page-types.md:9）。
- **当前已观察到的表象**：
  - 模板业务页看起来像“默认版式”，后续生成容易被整页复制。
  - 公司习惯（页签栏、标题层级）与 interface-design 的页面自主设计尚未分层。
  - 自建组件与官方 shadcn 的边界未写入权威规范。
- **当前尚未确认的事项**：
  - 样例页是否继续保留在 `templates/prototype/src/modules/`，还是移到 `templates/prototype/examples/` 并由模板生成时剔除。
  - 公司页签栏规则中“超长标题”“最大页签数”“是否记住会话页签”的最终口径。
  - 状态色是否新增业务语义 token（`--status-success/warning/info/danger`），还是仅用官方 Badge variant。
  - 页面自主设计的审查是否需要人工签收，以及签收人。
- **本轮目标**：
  - 建成“公司底线统一、项目规范可覆盖、单页视觉自主”的三层生成体系。
  - 模板交付不再复制 7 页固定版式；示例页仅作参考与验收。
  - 自建业务组件保留薄封装，基础控件全部对齐官方 shadcn。

### 1.2 执行边界

- **本轮范围**：
  - 模板分层、壳层接入官方 Sidebar、页签栏组件化、Skill 与 reference 规则改写、示例页降级。
  - `StatusTag` / `Result` / `MetricCard` 的自定义色收敛到语义 token 或官方 Badge variant。
  - 生成与审查流程加入 interface-design 的页面设计判断卡。
- **本轮不修改**：
  - 任何真实项目 `output/prototype/`（旧项目冻结）。
  - `vendor/` 第三方运行时，除非官方组件接入确实需要新增依赖。
  - Design / PRD 阶段产物。
  - `test-prototype-mark-notes.py` 的 3 条既有失败（另行修复）。
- **允许修改的层**：
  - 规范层：`skills/`、`references/`、`contracts/`。
  - 实现层：`templates/prototype/`、`scripts/prototype-inspect.mjs`。
  - 产物层：仅新增 `.tmp/prototype-layering-baseline/`、`.tmp/prototype-layering-sample/`、`.tmp/prototype-layering-verify/` 验收产物；既有 `.tmp/prototype-sample/` 冻结为输入基线，不在本轮修改。
- **执行前置条件**：
  - 用户确认 D-1 / D-2 / D-3 / D-4。
  - 当前 4173 本地服务可用，或执行时重新启动。
  - `prototype-consistency-check.py` 与 `prototype-inspect.mjs` 当前基线已通过。
- **不可逆动作**：
  - 无。所有改动可通过 git 工作区回滚；不执行 `git commit / git push`。

## 2. 表象 → 根因映射

| ID | 表象 | 级别 | 根因 ID | 根因所在层 | 复现证据 | 同根因的其他表象 | 当前判断 |
|---|---|---|---|---|---|---|---|
| P-1 | 7 个业务页像默认模板，后续生成会复制固定版式 | P1 | RC-1 | 规范层 | `skills/spm-prototype/SKILL.md:60`、`references/prototype-page-types.md:9` | 页面死板、信息层级不随内容变化 | 已确认 |
| P-2 | 页签栏、标题规则与页面视觉规则混在一起 | P1 | RC-2 | 规范层 | `references/prototype-visual-spec.md:14`、`skills/spm-prototype/SKILL.md:50-52` | 生成时把公司习惯当页面设计自由度，或把页面设计当公司规范 | 已确认 |
| P-3 | 侧栏是自写 `NavNode`，官方 Sidebar 组件闲置 | P1 | RC-3 | 实现层 | `templates/prototype/src/components/layout/app-sidebar.jsx:27、:116` | 无收起、无移动端抽屉、官方能力未被消费 | 已确认 |
| P-4 | `StatusTag` / `Result` / `MetricCard` 仍有第二套色板 | P2 | RC-4 | 实现层 | `business.jsx:645、:188`、`primitives/result.jsx:4` | 视觉与 shadcn token 不一致 | 已确认 |
| P-5 | 审查只验合规，不验“页面是否真的做了设计判断” | P1 | RC-5 | 规范层 | `skills/spm-prototype-review/SKILL.md:30` | 合规通过但页面仍然死板 | 已确认 |

## 3. 根因证据

### RC-1｜样板页被误用为默认版式

- **根因描述**：Skill 把“按页型复制样板页”写入首次生成主流程；页型文档把结构写死。生成器因此先复制版式，再做事实替换，interface-design 的判断变成后置或缺失。
- **复现步骤**：
  1. 读取 `skills/spm-prototype/SKILL.md` 第 60 行。
  2. 读取 `references/prototype-page-types.md` 的“样板页/核心结构”列。
  3. 按流程生成新项目，观察是否会先复制 `BillList.jsx` 等页面。
- **复现结果**：流程明确要求复制样板页，页面结构在复制时确定。
- **为什么不是表象级补丁**：换一个项目仍会复制同样的 7 类结构。
- **现有机制为什么没解决**：`prototype-visual-craft.md` 只有通用约束，没有“先做页面设计判断再写页面”的阻断流程。
- **证据边界**：
  - **已证明**：文档要求复制样板页。
  - **仅推断**：真实生成结果一定死板（需要产物验收确认）。
  - **待验证**：用同一 Design 分别生成 2 个不同页型，检查布局是否由内容驱动。

### RC-2｜公司规范与页面设计未分层

- **根因描述**：公司规范（页签、标题、卡片边界）和单页视觉设计（信息层级、密度、组合）都写在同一套视觉规范中，没有明确“谁能覆盖谁”。
- **复现步骤**：
  1. 读取 `references/prototype-visual-spec.md`。
  2. 读取 `skills/spm-prototype-review/SKILL.md` 第 30 行。
  3. 区分哪些规则是公司底线、哪些是项目可覆盖、哪些是单页设计自由。
- **复现结果**：规则能找到，但优先级与覆盖关系没有定义。
- **为什么不是表象级补丁**：任何新规则继续追加进同一文件，冲突会重复出现。
- **现有机制为什么没解决**：没有“公司底线 / 项目规范 / 单页设计”三层优先级契约。
- **证据边界**：
  - **已证明**：当前规则未声明优先级。
  - **仅推断**：生成器会因冲突而机械执行公司规范。
  - **待验证**：加入项目 system.md 覆盖样例后，检查生成器是否保留公司底线。

### RC-3｜官方 Sidebar 未接入壳层

- **根因描述**：壳层侧栏是自写递归导航，官方 `SidebarProvider/Sidebar/SidebarMenu` 组件虽然存在但没有消费者，因此收起、图标态、移动端 Sheet 能力不可用。
- **复现步骤**：
  1. 打开 `templates/prototype/src/components/layout/app-sidebar.jsx`。
  2. 搜索 `SidebarProvider|SidebarMenu|SidebarTrigger`，确认无使用。
  3. 浏览器打开 1440×900 页面，侧栏固定 256px，无收起按钮。
- **复现结果**：`w-64` 固定侧栏，官方能力闲置。
- **为什么不是表象级补丁**：新增项目都会复制该壳层，问题会继续传播。
- **现有机制为什么没解决**：模板为满足多级菜单快速落地，采用了自写递归结构。
- **证据边界**：
  - **已证明**：自写侧栏存在、官方 Sidebar 未被消费。
  - **仅推断**：官方 Sidebar 能完整承接现有多级菜单。
  - **待验证**：接入后实测多级菜单、权限过滤、收起、移动端与路由激活。

### RC-4｜业务层保留第二套色板

- **根因描述**：`StatusTag`、`Result`、`MetricCard` 为表达状态语义直接写 emerald/amber/sky/red，绕过 shadcn token 与 Badge variant。
- **复现步骤**：
  1. 读取 `business.jsx:645` 与 `primitives/result.jsx:4`。
  2. 执行全量 hex / 命名色扫描。
  3. 打开账单列表、详情页、404 页比对状态标签颜色。
- **复现结果**：同一状态语义存在官方 token 和第二套色板两套来源。
- **为什么不是表象级补丁**：每新增一个状态组件都会继续写 Tailwind 调色板。
- **现有机制为什么没解决**：官方 Badge variant 只有 default/secondary/destructive/outline，不足以表达业务状态分类。
- **证据边界**：
  - **已证明**：第二套色板存在。
  - **仅推断**：收敛到 token 后视觉可接受。
  - **待验证**：生成状态色映射并人工确认。

### RC-5｜审查缺少“设计判断”证据

- **根因描述**：审查项覆盖 token、权限、锚点、文案，但没有要求生成者留下“为什么这样排布”的页面设计判断，也没有人工验收视觉灵动性。
- **复现步骤**：
  1. 读取 `skills/spm-prototype-review/SKILL.md` 五条专项检查。
  2. 生成一页完全等宽卡片堆叠的页面。
  3. 运行审查，确认静态检查可能仍通过。
- **复现结果**：合规项不含“信息主次是否成立”。
- **为什么不是表象级补丁**：任何死板页面只要 token 合规就能通过。
- **现有机制为什么没解决**：视觉工艺规则未转成生成前判断卡与审查证据。
- **证据边界**：
  - **已证明**：审查项缺少设计判断证据。
  - **仅推断**：加入判断卡能明显改善页面质量。
  - **待验证**：同一 Design 前后对照。

## 4. 三层归属

| 根因/改动 ID | 根因或改动 | 修复层 | 规范层依赖 | 实现层依赖 | 产物层证据 | 不替代的验收 |
|---|---|---|---|---|---|---|
| RC-1 / F-1 | 样例与模板分层，生成流程改为“先设计判断后写页面” | 规范 + 实现 | `skills/spm-prototype/SKILL.md`、`references/prototype-page-types.md` | `templates/prototype/examples/`、`src/routes.jsx` | `.tmp/prototype-sample` 新样例 | 文档改完不能替代真实页面生成验证 |
| RC-2 / F-2 | 定义公司底线、项目覆盖、单页自由三层优先级 | 规范 | `references/prototype-visual-spec.md`、`contracts/prototype-review-checklist.md` | 无 | 项目 system.md 样例 | 规则存在不能替代冲突场景实测 |
| RC-3 / F-3 | 壳层接入官方 Sidebar | 实现 | 无 | `components/layout/app-sidebar.jsx`、`App.jsx` | 浏览器实测 | 组件接入不能替代交互与权限回归 |
| RC-4 / F-4 | 状态色收敛到语义 token / Badge | 实现 | `references/prototype-visual-spec.md` | `business.jsx`、`primitives/result.jsx` | 页面截图 | 色板收敛不能替代业务状态语义确认 |
| RC-5 / F-5 | 增加页面设计判断卡与人工验收 | 规范 | `references/prototype-visual-craft.md`、`skills/spm-prototype-review/SKILL.md` | 无 | 前后对照报告 | 判断卡存在不能替代人工看页面 |
| RC-2 / F-6 | 页签栏组件化并固化公司规则 | 实现 + 规范 | `references/prototype-visual-spec.md` | `components/layout/workspace-tabs.jsx` | 页签交互实测 | 样式一致不能替代关闭/回退/拦截测试 |

### 4.1 规范层

- **权威文件**：
  - D:/work/ShitPM/skills/spm-prototype/SKILL.md
  - D:/work/ShitPM/skills/spm-prototype-review/SKILL.md
  - D:/work/ShitPM/references/prototype-visual-spec.md
  - D:/work/ShitPM/references/prototype-visual-craft.md
  - D:/work/ShitPM/references/prototype-page-types.md
  - D:/work/ShitPM/contracts/prototype-review-checklist.md
- **本轮修复的规则**：
  - 公司底线：页签行为、标题层级、状态完整、可访问性、锚点、token。
  - 项目规范：密度、布局偏好、品牌表达，允许在 `.interface-design/system.md` 声明。
  - 单页设计：主任务、信息优先级、区块节奏、图表位置由 Design 与页面内容决定。
- **规则不负责的内容**：
  - 具体业务字段、状态机、角色权限事实。
  - 具体项目的页面数量与菜单层级。
- **规范层完成条件**：
  - 三层优先级唯一且无相反表述。
  - 生成流程不再要求复制样板页。
  - 审查必须有“设计判断证据”栏目。
  - 高影响未知列为待决策，不静默拍板。

### 4.2 实现层

- **权威实现或真实消费者**：
  - D:/work/ShitPM/templates/prototype/src/App.jsx
  - D:/work/ShitPM/templates/prototype/src/components/layout/app-header.jsx
  - D:/work/ShitPM/templates/prototype/src/components/layout/app-sidebar.jsx
  - D:/work/ShitPM/templates/prototype/src/components/layout/workspace-tabs.jsx
  - D:/work/ShitPM/templates/prototype/src/shared/ui/business.jsx
- **本轮修复的机制**：
  - 官方 Sidebar 承载导航；页签栏保留公司组件但抽清楚职责。
  - 示例页从默认模板分离；首次复制模板时排除示例。
  - 状态色统一由语义 token 或 Badge variant 提供。
- **实现层不承担的判断**：
  - 业务状态分类是否正确。
  - 项目页面应该采用哪种布局。
  - 公司规范是否需要修改。
- **实现层完成条件**：
  - 官方 Sidebar 消费路径真实存在，收起与移动端可用。
  - 7 个示例页仍可运行，但不再进入默认生成路径。
  - 状态色扫描无第二套 Tailwind 调色板。
  - 既有消费者（模板示例与 `.tmp/prototype-sample`）未被静默破坏。

### 4.3 产物层

- **目标产物**：D:/work/ShitPM/.tmp/prototype-layering-sample/ 与 D:/work/ShitPM/.tmp/prototype-layering-verify/（验收产物）；输入基线为冻结的 .tmp/prototype-sample/ 与模板示例页
- **本轮要证明的结果**：
  - 同一模板不再输出固定版式，页面结构由 Design 事实与设计判断驱动。
  - 公司页签与标题规则稳定存在。
  - 视觉层级明显优于“等宽卡片机械堆叠”。
- **产物层不接受的替代证据**：
  - 仅文档更新、仅静态扫描 0 命中、仅 consistency 通过。
  - 仅截图存在但不看信息主次与页面节奏。
- **产物层完成条件**：
  - 生成至少 2 个不同页型的新页面，均不复制示例页整页结构。
  - 页面设计判断卡填写完整并可追溯 Design 依据。
  - 用户人工看页并确认“不死板、有层级”。
  - `prototype-consistency-check.py` 与 `prototype-inspect.mjs` 通过。

## 5. 用户必须决策的事项

| ID | 决策问题 | 为什么阻塞 | 选项及取舍 | 影响层 | 影响范围 | 当前状态 |
|---|---|---|---|---|---|---|
| D-1 | 示例页放在 `templates/prototype/examples/` 还是保留 `src/modules/` 并由复制脚本剔除 | 决定模板目录契约与 Skill 生成路径 | A：移到 `examples/`（推荐，模板与示例边界清晰）；B：保留 `src/modules/`（路径稳定，但容易被继续当默认版式） | 规范 + 实现 | `templates/prototype/`、`skills/spm-prototype/SKILL.md`、复制流程 | 已决策：A |
| D-2 | 页签栏公司规则是否包含会话恢复、最大页签数、超长标题截断 | 不决策会导致实现口径漂移 | A：会话恢复 + 最多 8 个 + 180px 截断（推荐）；B：仅当前已实现行为，其余后置 | 规范 + 实现 | `workspace-tabs.jsx`、`src/shared/tabs.js`、视觉规范 | 已决策：A |
| D-3 | 状态色是否新增业务语义 token（`--status-success/warning/info/danger`） | 官方 v4 没有状态色 token，直接用 Badge variant 表达力不足 | A：新增 4 个业务状态 token（推荐）；B：只用 Badge 的 default/secondary/destructive/outline（更贴官方但状态区分弱） | 规范 + 实现 | `global.css`、`business.jsx`、`result.jsx` | 已决策：A |
| D-4 | 页面视觉是否需要用户人工签收 | 不签收则“灵动”仍是机器自评 | A：交付前用户抽看关键页（推荐）；B：AI 自评并记录结论（选 B 时 T-9 降级为记录步骤，§8 第 6 行签收口径同步改写） | 规范 | `spm-prototype-review/SKILL.md`、验收流程 | 已决策：A |

## 6. 执行顺序

| 步骤 | 前置条件 | 层级 | 动作 | 修改范围 | 交付物 | 完成判据 | 失败后的动作 |
|---|---|---|---|---|---|---|---|
| T-0 | D-1–D-4 已决策 | 证据 | 冻结当前模板与样例基线，记录现有 7 页截图与实现状态 | `.tmp/prototype-layering-baseline/` | 基线截图、git diff、执行日志 | 基线证据齐全 | 停止并补证据 |
| T-1 | T-0 完成 | 规范 | 写入公司底线 / 项目覆盖 / 单页自由三层规则与优先级，先收敛 `prototype-visual-spec.md` 页签高度口径（:12 页签栏 40 与 :18 页签项高 32 的矛盾） | `references/prototype-visual-spec.md`、`contracts/prototype-review-checklist.md` | 分层规范 | 冲突表述清零 | 回到决策 |
| T-2 | T-1 完成 | 规范 | 改写页型文档：只给判别与能力组合，不给固定版式；加入页面设计判断卡 | `references/prototype-page-types.md`、`prototype-visual-craft.md`、`skills/spm-prototype/SKILL.md` | 新生成协议 | 不再要求复制样板页 | 停止并修正规范 |
| T-3 | T-2 完成 | 实现 | 按官方 Sidebar 重写壳层导航，保留角色过滤、多级菜单、路由激活 | `templates/prototype/src/components/layout/app-sidebar.jsx`、`App.jsx` | 官方 Sidebar 壳层 | 桌面收起与移动端抽屉可用 | 保留自建侧栏并记录偏差 |
| T-4 | T-3 完成 | 实现 | 页签栏抽成统一公司组件并实现 D-2 规则 | `workspace-tabs.jsx`、`src/shared/tabs.js` | 页签规则实现 | 关闭回退、未保存拦截、权限清理实测通过 | 回退该步并记录 |
| T-5 | D-3 已决策 | 实现 | 状态色收敛：新增 token 或 Badge variant 映射 | `global.css`、`business.jsx`、`primitives/result.jsx` | 状态色映射表 | 第二套 Tailwind 色板清零 | 保留旧色并记录风险 |
| T-6 | T-2–T-5 完成 | 实现 | 示例页按 D-1 迁移或隔离，模板默认路由改为空示例 | `templates/prototype/examples/` 或 `src/modules/`、`routes.jsx` | 分层模板 | 首次复制不携带固定业务版式 | 停止并请求决策 |
| T-7 | T-6 完成 | 产物 | 用同一模板生成 2 个不同页型新页面 | `.tmp/prototype-layering-sample/` | 2 页新样例 + 设计判断卡 | 页面结构不复制示例页 | 回到规范层修正 |
| T-8 | T-7 完成 | 产物 | 全量回归：一致性、巡检、7 示例页、新 2 页、角色与页签交互 | `.tmp/prototype-layering-verify/` | 验证报告与截图 | 全部通过且 issues 为空 | 修复后复跑，不改验收口径 |
| T-9 | T-8 完成 | 产物 | 用户人工抽看关键页并签收“页面不死板、有层级” | 用户确认 | 签收记录 | 用户明确确认 | 标记部分完成，不得宣布完成 |

## 7. 每步完成判据

### 7.1 步骤判据

#### T-0｜冻结基线

- **输入**：`templates/prototype/`、`.tmp/prototype-sample/`、当前 git diff。
- **动作**：保存 7 页 1440×900 截图、关键文件清单、检查输出。
- **必须留下的证据**：截图路径、consistency 输出、inspect 输出。
- **完成判据**：
  - 基线目录存在且截图尺寸正确。
  - 当前修改范围可回溯。
- **不能据此宣布的结论**：不能据此宣布新目标已完成。

#### T-1｜规范分层

- **输入**：`prototype-visual-spec.md`、`prototype-review-checklist.md`。
- **动作**：写入三层优先级与公司底线规则。
- **必须留下的证据**：规范 diff、冲突扫描输出。
- **完成判据**：
  - 公司底线、项目覆盖、单页自由各自唯一归属。
  - 页签与标题规则完整且无冲突。
- **不能据此宣布的结论**：不能据此宣布实现已生效。

#### T-2｜生成协议改写

- **输入**：`prototype-page-types.md`、`prototype-visual-craft.md`、`spm-prototype/SKILL.md`。
- **动作**：移除“复制样板页”主流程，改为设计判断卡。
- **必须留下的证据**：Skill diff、页面设计判断卡模板。
- **完成判据**：
  - 生成前必须输出主任务、信息优先级、区块节奏、规则覆盖。
  - 页型文档不再定义唯一核心结构。
- **不能据此宣布的结论**：不能据此宣布生成页面一定灵动。

#### T-3｜官方 Sidebar 接入

- **输入**：`primitives/sidebar.jsx`、当前路由与角色过滤逻辑。
- **动作**：用 `SidebarProvider/Sidebar/SidebarMenu` 重写壳层。
- **必须留下的证据**：浏览器实测输出、截图。
- **完成判据**：
  - 桌面可收起，移动端可抽屉打开。
  - 多级菜单、权限过滤、当前路由激活不回退。
- **不能据此宣布的结论**：不能据此宣布全部壳层交互正确，仍需 T-4/T-8。

#### T-4｜页签规则落地

- **输入**：D-2 决策、`workspace-tabs.jsx`、`src/shared/tabs.js`。
- **动作**：实现公司页签规则。
- **必须留下的证据**：自动交互测试或浏览器操作记录。
- **完成判据**：
  - 关闭当前页回退正确。
  - 未保存离页触发确认。
  - 权限切换清理无权页签。
- **不能据此宣布的结论**：不能据此宣布视觉层级有效。

#### T-5｜状态色收敛

- **输入**：D-3 决策、`global.css`、`business.jsx`、`result.jsx`。
- **动作**：统一状态色来源。
- **必须留下的证据**：色板扫描、页面截图。
- **完成判据**：
  - emerald/amber/sky/red 业务色板清零。
  - 状态语义仍可区分。
- **不能据此宣布的结论**：不能据此宣布状态业务语义正确。

#### T-6｜模板与示例分层

- **输入**：D-1 决策、当前 `src/modules/`。
- **动作**：迁移或隔离示例页，更新复制流程。
- **必须留下的证据**：目录结构、Skill 生成路径 diff。
- **完成判据**：
  - 模板可运行但不携带 7 页固定版式。
  - 示例页仍可单独访问。
- **不能据此宣布的结论**：不能据此宣布新页面设计有效。

#### T-7｜新页型产物验证

- **输入**：同一模板、两份不同页面 Design 事实。
- **动作**：按新协议生成 2 页。
- **必须留下的证据**：页面源码、设计判断卡、截图。
- **完成判据**：
  - 两页结构不同且由内容驱动。
  - 未整页复制示例。
- **不能据此宣布的结论**：不能据此宣布用户一定认可视觉效果。

#### T-8｜全量回归

- **输入**：模板、示例、新样例。
- **动作**：运行 consistency、inspect、页面巡检、角色与页签交互。
- **必须留下的证据**：命令输出、截图、问题清单。
- **完成判据**：
  - consistency exit 0。
  - inspect issues []。
  - console/page error 0。
- **不能据此宣布的结论**：不能据此宣布视觉目标完成，仍需 T-9。

#### T-9｜人工签收

- **输入**：关键页截图或本地预览地址。
- **动作**：用户查看页面并确认。
- **必须留下的证据**：用户明确回复。
- **完成判据**：用户确认页面不死板、层级清楚。
- **不能据此宣布的结论**：不能据此宣布规范与实现无缺陷，仍以 T-8 为准。

### 7.2 每项改动卡

#### F-1｜样例与模板分层

- **表象**：7 页像默认版式。
- **根因**：生成流程要求复制样板页。
- **根因证据**：`skills/spm-prototype/SKILL.md:60`。
- **修复层**：规范 + 实现。
- **修改内容**：示例页独立、生成流程改为设计判断。
- **不修改哪一层**：不修改 Design / PRD 事实源。
- **最终产物证据**：2 个新页型不复制示例。
- **仅有哪种证据时仍不能宣布完成**：仅文档更新。

#### F-2｜三层规则优先级

- **表象**：公司规则与页面设计混在一起。
- **根因**：未定义覆盖关系。
- **根因证据**：视觉规范与 Skill 无优先级声明。
- **修复层**：规范。
- **修改内容**：公司底线 / 项目覆盖 / 单页自由。
- **不修改哪一层**：不修改具体项目事实。
- **最终产物证据**：项目 system.md 覆盖样例。
- **仅有哪种证据时仍不能宣布完成**：仅规则存在。

#### F-3｜官方 Sidebar 接入

- **表象**：侧栏固定、无收起。
- **根因**：自写 `NavNode` 未消费官方 Sidebar。
- **根因证据**：`app-sidebar.jsx:27、:116`。
- **修复层**：实现。
- **修改内容**：壳层改用官方 Sidebar 组件。
- **不修改哪一层**：不修改业务权限事实。
- **最终产物证据**：桌面与移动端实测。
- **仅有哪种证据时仍不能宣布完成**：仅组件 import 存在。

#### F-4｜状态色收敛

- **表象**：状态标签用第二套色板。
- **根因**：业务状态色无 token / variant 映射。
- **根因证据**：`business.jsx:645`、`result.jsx:4`。
- **修复层**：实现。
- **修改内容**：统一状态色来源。
- **不修改哪一层**：不修改状态机语义。
- **最终产物证据**：页面状态可区分且扫描清零。
- **仅有哪种证据时仍不能宣布完成**：仅扫描通过。

#### F-5｜页面设计判断卡

- **表象**：合规但死板。
- **根因**：生成与审查缺少设计判断证据。
- **根因证据**：`spm-prototype-review/SKILL.md:30`。
- **修复层**：规范。
- **修改内容**：生成前填写主任务、信息优先级、区块节奏、规则覆盖。
- **不修改哪一层**：不把主观审美写成硬规则。
- **最终产物证据**：新页面设计判断卡与页面一致。
- **仅有哪种证据时仍不能宣布完成**：仅判断卡存在。

#### F-6｜页签规则组件化

- **表象**：页签规则散在样式与 App 逻辑中。
- **根因**：页签是自建组件，公司规则未集中。
- **根因证据**：`workspace-tabs.jsx`、`src/shared/tabs.js`、`App.jsx`。
- **修复层**：规范 + 实现。
- **修改内容**：页签行为统一在组件与规范中。
- **不修改哪一层**：不修改路由与权限事实。
- **最终产物证据**：关闭、回退、拦截、权限清理实测。
- **仅有哪种证据时仍不能宣布完成**：仅样式正确。

## 8. 失败/停止条件

| 触发条件 | 说明 | 处理动作 | 是否允许继续 |
|---|---|---|---|
| D-1–D-4 未确认 | 会影响目录契约、页签口径、状态色与人工验收 | 停止执行，仅保留计划 | 否 |
| 官方 Sidebar 无法承接多级菜单或权限过滤 | 壳层核心能力回退 | 保留自建侧栏并记录偏差 | 是（仅继续后续步骤） |
| 新生成页面仍复制示例结构 | interface-design 目标未达成 | 回到 T-2 修正生成协议 | 否 |
| 公司规范与项目 system.md 冲突 | 优先级不清 | 停止并请求用户决策 | 否 |
| consistency / inspect 出现新失败 | 实现或产物回退 | 修复后复跑，不降低判据 | 否 |
| 仅静态检查通过但用户未签收 | 视觉目标未证明 | 标记部分完成 | 否 |

## 9. 最终验收

### 9.1 规范是否正确

- **权威文件**：`skills/spm-prototype/SKILL.md`、`skills/spm-prototype-review/SKILL.md`、`references/prototype-visual-spec.md`、`references/prototype-page-types.md`、`contracts/prototype-review-checklist.md`。
- **规则一致性证据**：三层优先级唯一；无“复制样板页”与“不要定死版式”并存。
- **冲突表述检查**：页签、标题、状态色、示例页口径无相反表述。
- **高影响未决事项**：D-1–D-4 必须全部关闭。
- **结论**：[通过 / 部分通过 / 未通过]

### 9.2 实现是否正确

- **修改文件**：`App.jsx`、`app-sidebar.jsx`、`workspace-tabs.jsx`、`src/shared/tabs.js`、`business.jsx`、`primitives/result.jsx`、`src/styles/global.css`、示例目录。
- **确定性行为证据**：官方 Sidebar 收起 / 移动端、页签关闭回退 / 拦截 / 权限清理。
- **消费者/回归证据**：7 个示例页与 2 个新页型全部可运行。
- **基线失败与本轮失败**：3 条 `test-prototype-mark-notes.py` 既有失败不纳入本轮判据。
- **结论**：[通过 / 部分通过 / 未通过]

### 9.3 产物是否有效

- **目标产物**：`.tmp/prototype-layering-sample/` 与 `.tmp/prototype-layering-verify/`。
- **事实对照证据**：页面字段、状态、角色、动作全部来自样例 Design。
- **真实场景/浏览器/研发试读证据**：7 示例页 + 2 新页型巡检通过，关键页 1440×900 截图。
- **用户可见或可操作结果**：页面结构随内容变化；公司页签与标题规则稳定。
- **仍未验证的内容**：真实多项目长期使用效果；用户审美偏好仍需 T-9 签收。
- **结论**：[通过 / 部分通过 / 未通过]

### 9.4 总结结论

- **规范层**：[通过 / 部分通过 / 未通过]
- **实现层**：[通过 / 部分通过 / 未通过]
- **产物层**：[通过 / 部分通过 / 未通过]
- **本轮总状态**：[已完成 / 部分完成 / 已停止 / 未完成]
- **不得省略的负面结论**：[哪些目标没有被证明]

## 10. 不在本计划中的问题

| ID | 问题 | 发现证据 | 为什么不纳入本轮 | 后续建议 | 是否需要用户决策 |
|---|---|---|---|---|---|
| O-1 | `test-prototype-mark-notes.py` 3 条失败 | 2026-11-30 pytest 输出 | 既有缺陷，与本轮目标无关 | 单独修复 mark-notes 语义 | 否 |
| O-2 | 旧版 Toast / Toaster 并存 | `primitives/toast.jsx`、`toaster.jsx` | 先收敛状态色与生成流程，避免扩大范围 | 后续统一到 Sonner | 是 |
| O-3 | 顶栏搜索建议是否改用 Command | `app-header.jsx` 自写搜索结果 | 属视觉与交互优化，不是本轮根因 | 下一轮壳层打磨 | 否 |
| O-4 | 真实项目迁移与在线部署 | 旧项目冻结约束 | 本轮只改模板与验收样例 | 新模板稳定后另立迁移计划 | 是 |
