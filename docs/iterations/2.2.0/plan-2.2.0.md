# 2.2.0 迭代计划：Figma 三层视觉指南 + 生成前 DESIGN.md 驱动 + 三场景原生轻原型重构

> 版本号：2.2.0
> 日期：2026-12-08
> 状态：已完成
> 决策人：梁超（产品经理）
> 执行人：AI 执行者（第二轮独立盲审修订，主人拍板确认后分批执行）
> 依据：`D:/work/ShitPM/docs/iteration-plan-template.md`、`D:/work/ShitPM/AGENTS.md`、`D:/work/tmp/shitpm-figma-design-research/REPORT.md`、`D:/work/tmp/shitpm-claude-design-research/REPORT.md`、`D:/work/tmp/shitpm-design-masters-research/REPORT.md`、`C:/Users/guduj/.gemini/antigravity-cli/brain/49902980-6ef5-4153-af36-425fe706563c/scratch/colleague.html`、第一轮盲审报告 `D:/work/tmp/shitpm-v2-2.2.0-plan-review/plan-review.md`、第二轮盲审报告 `D:/work/tmp/shitpm-v2-2.2.0-plan-review/plan-review-r2.md`、主人 2026-12-08 架构校准与纠偏指令（Figma 三层指南 + `DESIGN.md` 仅作生成前风格输入不做生成后一键换肤 + 三场景原生支持 + 选项 1 混合离线图表方案）
> 关联执行报告：[execution-report.md](./execution-report.md)
> 迭代说明：[iteration-note-2.2.0.md](./iteration-note-2.2.0.md)
> 版本历史：[version-history.md](../version-history.md)

---

## 1. 当前状态与执行边界

### 1.1 当前状态

- **当前已确认事实**：
  - 仓库为 `D:/work/ShitPM`，分支 `prototype-shadcn`，HEAD `f33e6e7`；工作区基线为 3 个未跟踪文件 `HANDOFF-architecture-rethink.md`、`HANDOFF-v0.3.1-blueprint.md`、`HANDOFF-v0.3.1-plan-and-acceptance.md` 与 `docs/iterations/2.2.0/`，无其他未提交改动（来源：2026-12-08 执行 `git status --short`、`git rev-parse`）。
  - `docs/iterations/version-history.md:24` 当前把 `2.2.0` 写成「原型 AntD 13 类页面库迁移」，与本轮升级架构冲突（来源：文件第 24 行）。
  - 现行原型模板 `templates/prototype/` 共 221 个受版本控制文件、合计 12,980,062 字节；其中 `vendor/` 3 个文件合计 5,987,458 字节（`runtime.js` 2,524,098、`babel.min.js` 3,175,946、`tailwind-browser.js` 287,414），`examples/` 113 个文件合计 6,505,136 字节，`src/shared/ui/primitives/` 68 个文件（来源：`git ls-files templates/prototype`、`Get-ChildItem` 统计）。
  - `templates/prototype/index.html` 共 914 行，自带 `.jsx` 加载器与 Babel 浏览器编译，入口加载 `vendor/runtime.js`、`vendor/babel.min.js`（来源：`templates/prototype/index.html:709-711`、`:892-895`）。
  - `scripts/prototype-runtime-builder/` 有 5 个受版本控制文件（`build.mjs`、`package.json`、`package-lock.json`、`src/runtime-entry.jsx`、`.gitignore`），本地 `node_modules/echarts` 已存在 Apache ECharts `6.1.0`（Apache-2.0），其单文件离线构建 `dist/echarts.min.js` 为 `1,121,883` 字节，可直接复用提取而无需联网下载（来源：2026-12-08 本地目录与 `package.json` 核查）。
  - `contracts/context-loading.manifest.json` 当前只有 `align`、`design`、`prd` 三个阶段；`context-pack.py` 的 `--stage` 只允许 `design` 和 `prd`（来源：manifest 第 4–188 行；`scripts/python/context-pack.py:427`）。
  - `design-set.py` 的 `VALID_TYPES = ("map", "system", "contract", "module")`，`ID_RE = ^(MAP|SYS|CON|MOD)-\d{3}$`，`MAP_ID_RE = \b(MAP|SYS|CON|MOD|DEC)-\d{3}\b`；`--semantic` 只有 `fact` 和 `organization`；`_staged_provenance_updates` 固定遍历 `("prd", "prototype")`；`schemas/design-set.schema.json` 四处 ID 正则均写死 `^(MAP|SYS|CON|MOD)-\d{3}$`（来源：`design-set.py:42-47, 163-168, 782-825, 1059, 1067`；`design-set.schema.json:27, 51, 77, 87`）。
  - `design-index.py` 的 `VALID_TYPES` 与 `design-set.py` 同步；`compile_index` 的 `summary` 键集受 `test-design-index.py:304` 精确断言；`main()` 只要 `data["errors"]` 非空即返回退出码 1（来源：`design-index.py:34, 1254-1309, 1726`）。
  - `stage-context.py` 的 `design_change_status()` 探测进行中事务 `active.json`（只记录文件 ID/路径/sha256，不含 `semantic`）；`MINIMAL_READ_SET["prototype"]` 与 `["prototype-review"]` 尚未接入 `context-pack.py` 与新指南体系（来源：`stage-context.py:96-125, 181-205`）。
  - `prototype-consistency-check.py` 扫描 `src/modules/` 与 `modules/demo/`；`_strip_comments_and_strings` 在匹配 `MANUAL_ANCHOR_RE` 前会抹空全部单引号、双引号与反引号模板字符串；`_parse_routes` 只读取 `entry["component"]` 与 `entry["element"]`，不读 `entry["page"]`；业务源码手写四类 `data-*` 一律报 `manual_dom_anchor`（来源：`prototype-consistency-check.py:120-175, 384-438`）。
  - `prototype-mark-notes.py` 扫描源码后缀为 `.jsx/.js/.tsx/.ts`，页面映射依赖 `routes.*` 的 `title` 与 `data-page`（来源：`prototype-mark-notes.py:445-472`）。
  - `templates/prototype/mark/mark.js` 存在四处 React/shadcn 硬耦合：从 `#root [data-page]` 取当前页面名；`input` 锚点仅查 `.proto-field-control[data-field]` 或 `label [data-field]`；`overlayRoots()`/`narrowScopes()` 只认 `[role=dialog]`/`[data-slot=dialog-content]` 且裁剪容器写死 `.proto-data-table, [role=dialog]`；`MutationObserver` 的 `attributeFilter` 只有 `["style", "class", "data-page"]`（来源：`mark.js:161, 178, 209, 253-282, 704-717, 828-833`）。
  - `scripts/prototype-inspect.mjs` 存在多处隐性硬耦合：`extractAppMetadata` 硬调用 `window.Babel.transform`；`waitForRouteSettle` 等待 `#root [data-page], #root [data-result]`；多处写死 `[data-slot=dialog-*]`、`.app-shell-header`、`.workspace-tabs`、`.border-foreground`、`.proto-data-table`、`.proto-row-actions`、`aside nav button`、`text-destructive`；`flowBlocks` 对 `[data-page]` 直属子元素顺序算垂直 `gap`，既在 `gap > 44` 时误报合法 48px，又会在横向左右分栏时因 `gap < 0` 报假红；`visual` 段只有 6 项几何量；退出码只看 `issues.length`（来源：`prototype-inspect.mjs:213-295, 435-543, 564-648, 899, 937, 1057`）。
  - 现行视觉规范只有 `references/prototype-visual-craft.md`（49 行）与 `references/prototype-visual-spec.md`（48 行），缺乏分层按需加载，且仅有「字号差 ≤1 档、18px 仅弹窗」等上限约束，无下限判据、无中文行高、无表面亮度差、无「组间 ≥ 组内 2 倍」，也不覆盖 BI 报表与态势驾驶舱场景（来源：两份文件全文）。
  - `templates/prototype/src/shared/devcheck.js` 含 12 项自检（含 `primary-title`、`font-size` 写死 7 档、`empty-value`、`table-header-wrap`、`placeholder-title`、`device-explain`）；`src/App.jsx`、`useHashRoute.js`、`contexts.jsx`、`feedback.jsx` 共同提供单页 Hash 路由/页签切换脏表单守卫与操作成功 Toast（来源：对应源码）。
  - `templates/prototype/原型工具.bat` 的 `mime` 表（第 51 行）已有 `.woff2` 和 `.jsx`（缺 `.mjs`）；`robocopy /XF`（第 84 行）排除 `原型工具.bat`、`README.md`、`wrangler.toml`、`.gitignore`、`notes.todo.md`（本无 `.jsx` 排除项）。
  - `scripts/python/test-resource-integrity.py:24` 校验 `$BUNDLE/(references|templates|contracts)/...` 的 `.md/.json/.html/.py` 引用；14 个既有 `test-*.py` 中 4 个强耦合 `.jsx`，另有 `test-design-set.py`、`test-shitpm-regression.py`、`test-resource-integrity.py`、`test-context-loading.py` 需同步覆盖新能力。
  - `USAGE.md:251` 存在一处既有历史悬空引用 `templates/prototype-feedback-classification.md`（基线仓库已无此文件，非 2.2.0 引入，登记于第 10 节 O-9）。
  - 本机 Node 为 v24.17.0，全局 `%APPDATA%/npm/node_modules/playwright` 与 `%LOCALAPPDATA%/ms-playwright` 浏览器目录存在。
  - 主人 2026-12-08 已明确拍板升级与纠偏方向：**全面贴近 Figma 官方三层 `guidelines/` 渐进披露架构 + 项目层 `DESIGN.md` 作为生成前风格输入（支持内置 3 套预设包、自定义或外部现成 `DESIGN.md`，不做生成后一键换肤与多余皮肤抽象层）+ 操作型中后台 / 分析型 BI / 态势型驾驶舱三场景原生支持 + 选项 1 混合离线图表方案（内联 SVG + 按需单文件离线 ECharts）**。

- **当前已观察到的表象**：
  - 业务页面退化成等宽卡片自上而下堆叠，一屏无唯一焦点，页与页之间只换内容不换节奏（P-1）。
  - 同一项目跨页风格漂移，生成原型前缺少统一风格输入文件，也无法在设计阶段放入预设或外部 `DESIGN.md` 驱动整套原型风格（P-2）。
  - 视觉规则只有上限没有下限，AI 为不违规把层级做平，且僵硬的「18px 仅弹窗」「≤1 档」与 BI/驾驶舱大指标冲突（P-3）。
  - 写任何页面都要整份读两份视觉文件，规则形容词多、无 `prototype` 阶段按需卡片装载（P-4）。
  - 改壳层或样式必须重建 `vendor/runtime.js`，业务项目无法按选定风格定制视觉，也无法支持单页深色驾驶舱与浅色中后台同仓混用（P-5）。
  - 换纯原生后，Mark 角标与表单 `<input>` 锚点、`<dialog>` 作用域会静默失效（P-6）。
  - 巡检把合法 48px 报异常、把左右分栏误判 `gap < 0` 假红，且隐性依赖 Babel/`#root`/Tailwind 类名（P-7）。
  - 巡检 `visual` 只有 6 个对齐/透明度数，无法分模式输出层级、间距、边框占比与亮度差证据（P-8）。
  - 修改视觉体验文件会误触发 PRD 同步、浪费 token，且 PRD-only 项目可能被强制写体验蓝图（P-9）。
  - 68 件基础件与 113 个示例占 12.98MB，维护重且易被整页抄袭（P-10）。
  - 旧 AntD 规范源与现行模板口径冲突（P-11）。
  - 原生模板字符串页面手写锚点会被一致性检查抹空或 `manual_dom_anchor` 阻断，且强判「同页不重复」会误杀跨区块消歧与表格多行（P-12）。
  - 现有体系只面向纯 B 端表单后台，缺乏 BI 报表联动筛选、态势型驾驶舱大屏（无侧栏+局部深色覆写）及离线交互图表支撑（P-13）。
  - 直接用 `file://` 打开原生 ES 模块 `index.html` 会静默 CORS 白屏；若仅靠 `beforeunload` 替代脏表单守卫，Hash 路由与页签切换会静默丢失离页保护（P-14）。

- **当前尚未确认的事项（全部收敛至第 5 节 D-1～D-5）**：
  - 旧 React/shadcn 模板、`examples/`、`prototype-runtime-builder/` 与 AntD 规范源的处置方式（D-1）。
  - `2.2.0` 是否正式取代原 AntD 迁移草案（D-2）。
  - 体验蓝图在 `PRD-only` / `simple` / `full` 场景下的默认触发与深度策略（D-3）。
  - 一级页面主标题与四类导航壳层的默认口径（D-4）。
  - 存量旧版（2.1.x React/shadcn `routes.jsx`）原型项目的升级边界（D-5）。

- **本轮目标**：
  - **仓库层**：按 Figma Make kit 官方结构建立 `references/guidelines/{Guidelines.md, foundations/, composition/, components/}` 三层渐进披露规范体系，接入 `context-loading.manifest.json` 的 `stages.prototype` 与 `card_sections` 按需 `--card` 装载，内置 3 套开箱预设 `DESIGN.md` 风格包（清爽企业浅色、现代极简工作台、深色态势驾驶舱）。
  - **项目层（生成前风格输入）**：在 `output/design/体验指南/` 建立 `DESIGN.md`（生成前风格唯一输入源：支持从 3 套预设选取、按项目定制或直接放入外部现成 `DESIGN.md`，`spm-prototype` 按此一次生成对应配色、表面质感、组件外观与图表色板，不做生成后免改页面换皮抽象）+ `页面布局方案.md`（每页 10–15 行 + 对齐 ASCII 线框图，固定 `### 页面布局：<页面名>`），与业务事实层和 PRD 彻底隔离（`guide`/`GUI`/`experience` 分轨，PRD-only 跳过、零涨 PRD token）。
  - **三场景与离线图表**：纯原生轻原型原生支持「操作型中后台（`operate`）/ 分析型 BI 报表（`bi`）/ 态势型驾驶舱大屏（`cockpit`，含无侧栏全屏与单页深色覆写）」同仓混用，采用选项 1 混合离线图表方案（轻量内联 SVG + 按需单文件离线 ECharts 6.1.0 + `src/charts.js` 读取 `tokens.css` 变量实现图表主题联动，无图表项目零体积负担）。
  - **工具链与盲审闭环**：全面闭环第一轮盲审全部 16 条问题（R-P0-1～5、R-P1-1～7、R-P2-1～4），用「生成前指定 `DESIGN.md` 驱动 3 场景同仓静态夹具」+ 15 个确定性测试完成三层验收。

### 1.2 执行边界

- **本轮范围**：
  - 治理：`docs/iterations/version-history.md` 候选行改写；`docs/iterations/2.2.0/` 三件套。
  - 规范层：第 4.1 节列出的 `references/guidelines/**`、原型规范、Design 模板、8 个 Skill、5 份契约、1 份 Schema、4 份说明文档。
  - 实现层：第 4.2 节列出的 6 个 Python 脚本、1 个 Node 巡检脚本、14 个既有测试回归与修改、1 个新增测试 `test-native-prototype.py`。
  - 模板层：`templates/prototype/` 替换为纯原生轻壳；新增按需图表插件目录 `templates/prototype-addons/charts/`；旧资产按 D-1 处置。
  - 产物层：本地 3 场景同仓静态夹具（由生成前选定 `DESIGN.md` 驱动操作型 + BI + 态势驾驶舱生成效果与离线 ECharts 主题联动）+ 浏览器巡检与 Mark 双态验证；不跑真实业务项目全量 LLM 实测。
- **本轮不修改 / 明确不做**：
  - **明确不做生成后免改页面换皮抽象**：不引入额外皮肤层（如独立 `theme.css` 换皮框架），不强行禁止业务页面写贴合选定 `DESIGN.md` 的结构与局部样式，不做「生成后替换 `DESIGN.md` 仅改 CSS 零改页面」实测（登记于第 10 节 O-10）。
  - `D:/work/ShitPM-v3` 任何文件。
  - `contracts/design-review-checklist.md` 既有第 1–36 项与 X1–X9 条款（本轮仅在末尾新增体验蓝图按需检查项）。
  - `scripts/python/source-index.py`、`scripts/python/prd-consistency-check.py`、`scripts/python/prd-style-lint.py`、`scripts/python/stage-prep.py` 的既有逻辑。
  - `contracts/metadata-anchor-rules.md`（旧版兼容文件，登记在第 10 节 O-7）。
  - `output/verification/` 验证包扩展、移动端窄屏规则、真实业务项目全量 LLM 实测。
  - 计划定稿前不修改除 `docs/iterations/2.2.0/plan-2.2.0.md` 以外的任何仓库文件；全过程不执行未经授权的 `git add`、`git commit`、`git push`。
- **允许修改的层**：规范层、实现层、模板层、测试层；产物层仅做确定性静态夹具与浏览器验证。
- **执行前置条件**：
  - 本 v2 计划通过第二轮独立盲审并修订，状态改为 `待确认`；主人对 D-1～D-5 拍板确认后开工。
  - 工作区基线仍为 3 个未跟踪 `HANDOFF-*.md` 与 `docs/iterations/2.2.0/`。
  - 本机全局 `playwright` 与 Chromium 可用；若不可用，T-3/T-4 的浏览器验收只能记为「部分完成」，不得用静态检查替代。
  - 执行日志、截图、基线测试输出与夹具项目统一放在 `D:/work/tmp/shitpm-v2-2.2.0-exec/`，不写进仓库。
- **不可逆动作**：
  - 旧 React/shadcn 模板、构建链与 AntD 规范源的归档或删除（D-1 拍板后执行；提取 `echarts.min.js` + `LICENSE` + `NOTICE` 至 `templates/prototype-addons/charts/` 后再清理 `node_modules/`）。
  - `docs/iterations/version-history.md` 第 24 行改写（D-2 拍板后执行）。

### 1.3 五条硬护栏对照

| 护栏 | 本计划的落地方式 | 验证位置 |
|---|---|---|
| 第一验收标准 | 每条视觉规则用「情境 → 做什么 → 避免什么 → 为什么」+ 可判定数值/决策树表达，消除「美观」「协调」等主观词 | 第 3 节、第 4.1 节、T-2 |
| 第一架构不变量 | 业务事实只在 Design 业务层；生成前风格权威只在 `体验指南/DESIGN.md`，`tokens.css` 与页面/图表忠实落实它（不造第二套数值源）；`guide` 禁入业务文件 `depends_on` 与 PRD 输入 | 第 4.1/4.2 节、T-1、T-3、T-4 |
| 检查脚本只读 | 所有 Python/Node 检查脚本只输出差异清单与只读 `visual` 测量数，严禁 `--fix` 或自动写产品文件入口 | 第 4.2 节、T-4 |
| 裁剪防丢资产 | 第 4.4 节逐文件逐条款写清唯一增量去向或替代规则，并保留单页 Hash/页签脏表单守卫、Toast、自定义弹窗 `confirm: false`、`devcheck` 业务规则 | 第 4.4 节、T-3、T-4 |
| 业务内容纯中文 | 除主人明确要求的业界跨生态通用名 `DESIGN.md` 与 `Guidelines.md` 外，项目体验目录、布局方案文件名（`页面布局方案.md`）、固定页头（`### 页面布局：<页面名>`）、表头与示例业务字段一律纯中文日常业务名 | 第 4.1 节、T-1、T-2、T-3 |

### 1.4 第一轮盲审 16 条问题闭环总表

> 本 v2 计划已将第一轮盲审报告 `D:/work/tmp/shitpm-v2-2.2.0-plan-review/plan-review.md` 的全部 **5 条 P0 + 7 条 P1 + 4 条 P2** 从根上织入正文，下表提供快速核验索引：

> 第二轮盲审报告 `D:/work/tmp/shitpm-v2-2.2.0-plan-review/plan-review-r2.md` 的 **8 条 P1 + 10 条 P2** 已全部织入本计划；逐条修订后的精确行号与改法见 `D:/work/tmp/shitpm-v2-2.2.0-plan-review/revision-log-r2.md`。

| 盲审编号 | 问题摘要 | 本计划闭环方案与落地位置 |
|---|---|---|
| **R-P0-1** | `prototype-consistency-check.py` 抹空模板字符串、不认 `route.page`/`src/pages/`、强判同页不重复误杀跨区块消歧与表格多行 | 剥离注释后提取模板 HTML `data-*` 字面量，`${...}` 动态插值跳过静态集合改由 `workflow.js` + `devcheck.js` 兜底；唯一性收敛为「同 `[data-mark-scope]` 内同类交互锚点及 `<th>`/`<dt>` 不重复」；适配 `src/pages/`、`pages/demo/`、`route.page`（见 4.2、T-4、F-10） |
| **R-P0-2** | `prototype-inspect.mjs` 隐性依赖 `window.Babel`、`#root`、Tailwind/shadcn 类名，`flowBlocks` 误杀左右分栏，5 项 `visual` 缺算法边界 | 移除 `window.Babel`（改动态 `import()` 或 Node 解析）、`#root`→`#app`、全量改语义属性并兼容无侧栏驾驶舱；`flowBlocks` 仅判水平重叠且垂直上下区块（`<4` 或 `>64` 含 `±1px` 容差，65px 及以上进 `issues`、52px 仅进 `visual`，并排除 `absolute` 浮层）；补齐透明背景回溯/HSB 转换/除零保护/去重面积及分模式只读报数（见 4.2、T-4、F-9） |
| **R-P0-3** | `mark/mark.js` 丢失原生 `<input>` 锚点、`dialog[open]` 作用域、`[hidden]` 监听与表格裁剪 | 同步改造四处底层选择器与监听（见 4.2、4.4.1、T-3、F-7） |
| **R-P0-4** | `design-set.py` 遗漏 `MAP_ID_RE`/Schema `decisions` 正则，`--semantic experience` 未阻断混改非 `guide` 文件，Prototype `record-inputs` 未要求登记 `GUI-*` | 同步扩展 `MAP_ID_RE` 与 Schema 全部 ID 正则；`check_manifest` 硬禁非 `guide` 依赖 `GUI-*`；`--semantic experience` 硬校验全事务均为 `guide` 否则退出码 2；PRD `record-inputs` 拒 `GUI-*`，Prototype 必含清单中全部 `type == "guide"` 的 ID（无 `guide` 文件时允许不含，见 4.2、T-1、F-2） |
| **R-P0-5** | 裁剪静默丢失 Hash 路由/页签切换脏表单守卫与全局 Toast | `src/router.js`/`src/app.js` 保留轻量 `setLeaveChecker(fn)`（覆盖路由、页签切/关、角色切换，与 `beforeunload` 互补），提供轻量原生 `notify(message, tone)` 与 `confirmDialog`（见 4.1、4.4.1、T-3、F-5） |
| **R-P1-1** | `prototype-review-checklist.md` 漏改第 13/20/23/24 项与规则分层，漏 `confirm: false`；`spm-fix/SKILL.md:40` 漏改 | 补全清单重写范围（规则分层 + 第 11、13、15、17–26、29–34 项，合计 19 项）并保留 `confirm: false`；同步改造 `spm-fix/SKILL.md:40` 为同步 `output/prototype/tokens.css` 与受影响页面（见 4.4.4、4.4.5、T-1、T-2） |
| **R-P1-2** | 未处理 `PRD-only` 跳过、`design-index.py` 非阻断 `experience` 汇总、固定页头语法及 `DESIGN.md`→`tokens.css` 上下游关系 | 明确 PRD-only 跳过；`design-index.py` 仅在含 `guide` 时写顶层 `experience`、不进 `errors`、不动 `summary` 键；页头定死 `### 页面布局：<页面名>`；明确 `DESIGN.md` 是生成前风格权威源、`tokens.css` 是其原型侧变量落实（见 3、4.1、4.2、T-1、D-3） |
| **R-P1-3** | 原生 `<script type="module">` 直接 `file://` 打开静默 CORS 白屏 | `index.html` 内置普通内联 `<script>` 检测 `file:` 并在 `#app` 显示中文引导框指向 `原型工具.bat`（见 4.4.1、T-3、F-5） |
| **R-P1-4** | `manifest` 缺 `stages.prototype` 的 `passes` 与 `card_sections`；`context-pack.py` 阶段划分错位 | `stages.prototype` 定义 `writing`/`review` passes 与 11 张 `card_sections` 短卡；`design-experience` 为可选 pack；`design-md-spec` 拆为 `design-design-md-spec` / `prototype-design-md-spec` 两个分阶段 section ID；`context-pack.py --stage prototype` 归入 T-2 与 manifest 同步（见 4.1、T-2、F-3） |
| **R-P1-5** | `stage-context.py` 的 `design_change.kind` 缺少数据源、`MINIMAL_READ_SET` 漏同步 | `design_change_status()` 按 `active.json` ID 前缀确定性输出 `experience` 或 `business_or_organization`；同步更新 `MINIMAL_READ_SET["prototype"]` 与 `["prototype-review"]`（见 4.2、T-1、T-2） |
| **R-P1-6** | 一级页标题、18px/≤1 档上限、Hero 亮度差三处口径冲突 | 一级页标题入 D-4；正式废除「18px 仅弹窗」「≤1 档」刚性上限；`surfaces.md` 明确全页唯一焦点横幅 Hero 与驾驶舱视觉主区豁免 7%/12% 亮度差（见 4.1、T-2、D-4） |
| **R-P1-7** | T-3/T-4 夹具顺序倒挂、`test-design-set.py` 漏改 | 建 3 场景静态夹具前移至 T-3（含生成前指定 `DESIGN.md` 驱动三场景与离线 ECharts 联动实测）；T-1 同步扩充 `test-design-set.py`；T-4 专注脚本适配与全量 15 个测试（见 4.4.7、第 6 节、T-1、T-3、T-4） |
| **R-P2-1** | 原 D-4/D-5 越界为内部实现细节，缺 2 项真实高影响决策 | 原 D-4/D-5 收回第 4 节工程设计；第 5 节 D-1～D-5 聚焦归档处置、版本取代、PRD-only/模式深度、一级页标题口径、存量 React 原型升级边界（见第 5 节） |
| **R-P2-2** | `原型工具.bat` 与 `test-resource-integrity.py` 描述偏差、`USAGE.md:251` 既有悬空引用 | 修正 `.bat`（删 `.jsx` 增 `.mjs`，`.woff2` 已存在）；修正资源校验扩展 `css|js|mjs|bat|svg` 与 `references/guidelines/`；`USAGE.md:251` 记入 O-9（见 4.4.1、4.4.7、第 10 节） |
| **R-P2-3** | 「双栏系统切换」命名易误导 | 统一命名为「顶栏系统切换 + 侧栏」，并列 4 种导航壳层（含无侧栏全屏驾驶舱）（见 4.1、4.4.1、T-3） |
| **R-P2-4** | `devcheck.js` 漏保留 4 项业务规则、字号白名单写死 7 档 | 明确保留 `empty-value`/`table-header-wrap`/`placeholder-title`/`device-explain`，字号校验改为动态读取 `tokens.css` 的 `--text-*` 计算值集合（见 4.4.1、T-3） |

---

## 2. 表象 → 根因映射

| ID | 表象 | 级别 | 根因 ID | 根因所在层 | 复现证据 | 同根因的其他表象 | 当前判断 |
|---|---|---|---|---|---|---|---|
| P-1 | 业务页面退化成等宽卡片自上而下堆叠，一屏无唯一焦点 | P0 | RC-1 | 规范层 | `references/prototype-visual-craft.md:28-34` 无版面配比与焦点规则；`business.jsx` 粗粒度预制板固化堆叠 | P-2、P-8、P-13 | 已确认 |
| P-2 | 同项目跨页风格漂移，生成原型前缺少统一 `DESIGN.md` 风格输入源 | P0 | RC-2 | 规范层 + 实现层 | `templates/design-*.md` 与 `spm-design/SKILL.md:183-207` 无体验层；`.interface-design/system.md` 活在原型阶段且无法在生成前承接外部或预设 `DESIGN.md` | P-1、P-9 | 已确认 |
| P-3 | 视觉规则只有上限没有下限，且 18px/≤1 档僵硬上限与 BI/驾驶舱大指标冲突 | P1 | RC-3 | 规范层 | `prototype-visual-craft.md:29`「字号差 ≤1 档」；`prototype-visual-spec.md:18`「18px 仅弹窗」；无下限与中文行高 | P-1、P-13 | 已确认 |
| P-4 | 写任何页面都要整份读两份视觉文件，规则形容词多、无按需卡片装载 | P1 | RC-3 | 规范层 + 实现层 | `prototype-visual-craft.md`/`prototype-visual-spec.md` 单文件整读；manifest 无 `prototype` 阶段与 `card_sections` | P-3 | 已确认 |
| P-5 | 改壳层或样式须重建 `vendor/runtime.js`，业务项目无法按选定风格定制或局部深色驾驶舱 | P0 | RC-5 | 实现层 | `prototype-visual-spec.md:48`；`spm-prototype/SKILL.md:12` 锁死全部壳层与样式基建 | P-10、P-11、P-13 | 已确认 |
| P-6 | 换原生后 Mark 角标、原生 `<input>` 锚点与 `<dialog>` 作用域静默失效 | P0 | RC-6 | 实现层 | `mark.js:161, 178, 209, 253-282, 704-717, 828-833` 硬依赖 `#root`、`.proto-field-control`、Radix Portal | P-12 | 已确认 |
| P-7 | 巡检把 48px 与左右分栏误判假红，且隐性依赖 Babel/`#root`/Tailwind 类名 | P0 | RC-4 | 实现层 | `prototype-inspect.mjs:213-295, 480-496, 524-531, 564-647, 899, 937` | P-8 | 已确认 |
| P-8 | 巡检 `visual` 只有 6 个对齐/透明度数，无法分模式采集层级与亮度差证据 | P1 | RC-4 | 实现层 | `prototype-inspect.mjs:534-543, 1057` | P-1、P-7 | 已确认 |
| P-9 | 改视觉表现会触发 PRD 同步、浪费 token；PRD-only 项目若强写体验指南亦增负 | P1 | RC-7 | 规范层 + 实现层 | `fix-propagation-rules.md:43-50` 无体验行；`design-set.py:782-825` 同时更新两个下游且无事务类型校验 | P-2 | 已确认 |
| P-10 | 68 件基础件与 113 个示例占 12.98MB，维护重且易被整页复制 | P2 | RC-5 | 实现层 | `templates/prototype` 221 文件 12,980,062 字节；`examples/` 113 文件 6,505,136 字节 | P-5 | 已确认 |
| P-11 | 旧 AntD 规范源与现行模板口径冲突 | P2 | RC-5 | 规范层 | `references/design-sources/ant-design-official/ADAPTATION.md` 写「使用 AntD 6 原生默认主题」 | P-5 | 已确认 |
| P-12 | 原生页面模板字符串锚点会被一致性脚本抹空或 `manual_dom_anchor` 阻断 | P0 | RC-6 | 实现层 | `prototype-consistency-check.py:120-175, 418-438` 抹空全部字符串、硬禁手写、不认 `route.page` 与 `src/pages/` | P-6 | 已确认 |
| P-13 | 体系仅覆盖单调 B 端表单后台，无法承接分析型 BI 报表与态势型深色驾驶舱及离线图表 | P0 | RC-1 + RC-5 | 规范层 + 模板层 | `prototype-page-types.md:17` 仅一行「看板图表 ≤4、不下钻」；无无侧栏全屏壳层与单页深色覆写机制；ECharts 锁死在 2.5MB `runtime.js` 内 | P-1、P-3、P-5 | 已确认 |
| P-14 | 原生 ES 模块 `file://` 直接打开静默白屏；仅靠 `beforeunload` 丢失单页路由/页签脏表单守卫 | P0 | RC-5 + RC-6 | 模板层 + 实现层 | 浏览器对 `file://` `<script type="module">` 施 CORS 拦截；`beforeunload` 不监听 Hash 切换与页签关闭（`useHashRoute.js:35`、`contexts.jsx:34`） | P-5、P-6 | 已确认 |

---

## 3. 根因证据

### RC-1｜美观被押在粗粒度预制板上，且缺乏三场景版面策略

- **根因描述**：现行范式把视觉质量寄托在 shadcn 默认样式与 `SectionCard`/`QueryCard`/`DetailList`/`MetricCard`/`ActionBar` 五类粗粒度预制板上，页面设计责任萎缩为「挑哪个组件」；同时页型体系只考虑单调操作型中后台，没有为分析型 BI 报表（多维联动筛选 + 指标卡矩阵 + 交互图表）与态势型驾驶舱大屏（无侧栏全屏 + 大 KPI 焦点 + 非对称多图网格 + 局部深色高对比）建立结构与层级范式。
- **复现步骤**：
  1. 阅读 `templates/prototype/src/shared/ui/business.jsx` 与 `references/prototype-page-types.md:9-18`。
  2. 对照 `references/prototype-visual-craft.md:28-34`：仅有「主按钮 ≤1」「区块间距 > 块内间距」，无非对称配比、无组间/组内比例、无 BI 与驾驶舱骨架规范。
  3. 尝试用现行模板生成 BI 联动报表或无侧栏深色态势驾驶舱，均因壳层锁死、看板禁下钻、18px/≤1 档字号上限而受阻。
- **复现结果**：7 类业务页型全部以 React 组件组合描述；无三场景分轨策略；无反平庸非对称构图规则。
- **为什么不是表象级补丁**：调整某页卡片宽度或放宽一条看板字数，下一张页面仍退化回等宽堆叠；根因是「版式由组件决定」而非「版式由场景与页面任务决定」。
- **现有机制为什么没解决**：`spm-prototype` 无按场景分轨的 `composition/` 规则；Review 第 29–32 项未区分操作型/分析型/态势型。
- **证据边界**：
  - **已证明**：现有组件表与视觉规则无法支撑非对称构图及 BI/驾驶舱三场景。
  - **仅推断**：按三场景分轨 + `页面布局方案.md` 先规划再编码，能稳定产出差异化构图。
  - **待验证**：T-3 用 3 场景同仓夹具（操作型 + BI + 深色驾驶舱）在浏览器实测截图对照。

### RC-2｜Design 缺少生成前风格输入（`DESIGN.md`）与逐页规划层

- **根因描述**：Design 目前只承载业务事实，缺乏生成前的项目级视觉风格输入（`DESIGN.md`）与逐页布局规划（`页面布局方案.md`）。视觉数值散落在原型阶段的 `.interface-design/system.md`、Tailwind 样式与 React 壳层中，导致生成原型前无法先选定预设或放入外部现成 `DESIGN.md`（如 `awesome-design-md` 或企业品牌规范），各页面在生成时只能即兴推导配色、表面层级、组件外观与图表色板，造成同项目跨页漂移。
- **复现步骤**：
  1. 检索 `templates/design-*.md` 与 `skills/spm-design/SKILL.md:183-207`，无体验层目录或风格输入文件。
  2. 查看 `.interface-design/system.md` 与 `skills/spm-prototype/SKILL.md:61`：只有原型生成时才顺带写出，无法在 Design 阶段或原型生成前作为独立风格输入让产品经理确认。
- **复现结果**：`rg "体验指南|DESIGN\.md|页面布局方案"` 在 `templates/` 与 `skills/spm-design/` 0 命中。
- **为什么不是表象级补丁**：在 `spm-prototype` 中加「请保持风格一致」不能建立生成前唯一风格输入源；而反过来在生成后强行维护一套「免改页面皮肤抽象层」又会带来过高的工程与维护成本。最合理的解是把 `DESIGN.md` 定位为**生成前风格输入**，让 `spm-prototype` 一次把配色、表面质感、组件外观与图表色板忠实生成到位。
- **现有机制为什么没解决**：`.interface-design/system.md` 属于原型下游局部文件，Design 阶段不存在，且没有与 `tokens.css` 和 `src/charts.js` 形成清晰的生成输入关系。
- **证据边界**：
  - **已证明**：Design 无体验蓝图层，原型生成前无标准 `DESIGN.md` 风格输入与预设包。
  - **仅推断**：在生成前放置选定的 `DESIGN.md`（含局部深色驾驶舱覆写段）+ `页面布局方案.md`，可驱动 `tokens.css`、页面样式与 `src/charts.js` 一次生成统一视觉与离线图表主题。
  - **待验证**：T-3/T-4 用生成前指定的 `DESIGN.md` 驱动 3 场景夹具，在浏览器核验配色、表面阶梯、组件外观、局部深色驾驶舱与离线 ECharts 色板全部忠实落实 `DESIGN.md`。

### RC-3｜视觉规则单文件、形容词化、只有上限无下限，且未按需装载

- **根因描述**：现行视觉规范集中在两份 48–49 行短文件中，未按 Figma Make kit 架构拆分为 `Guidelines.md` + `foundations/` + `composition/` + `components/`，也未接入 `context-loading.manifest.json` 的 `card_sections` 按需装载；同时规则只有上限（字号差 ≤1 档、18px 仅弹窗）而无下限（至少两条层级向量同向、跳档或补偿、组间 ≥ 组内 2 倍、中文行高、表面亮度差），也没有「项目 `DESIGN.md` 冲突裁决优先于通用规则」的机制。
- **复现步骤**：
  1. 阅读 `references/prototype-visual-craft.md` 与 `references/prototype-visual-spec.md` 全文。
  2. 检查 `contracts/context-loading.manifest.json`：`stages` 仅含 `align`、`design`、`prd`，无 `prototype` 阶段；`context-pack.py:427` 仅接受 `design|prd`。
- **复现结果**：每次生成原型都整份读取两份视觉文件；上限规则将 AI 推向保守平铺，且缺少开箱预设 `DESIGN.md` 风格包。
- **为什么不是表象级补丁**：在旧单文件上继续叠文字只会进一步推高每次生成的常驻 token，违背最高目标 #1 与 Figma「More context isn't always better」原则。
- **现有机制为什么没解决**：`spm-prototype` 不走 `context-pack.py`，无按页型/模式 `--card` 装载路径。
- **证据边界**：
  - **已证明**：manifest 无 `prototype` 阶段，现有规则无下限与冲突裁决机制。
  - **仅推断**：拆成 `Guidelines.md` 极短总入口 + 按需 `--card` 短卡后，单页生成加载的视觉规则 `characters` 实测不高于旧全量视觉规则基线（或给出实测差异说明）。
  - **待验证**：T-2 用 `context-pack.py --stage prototype --pass writing --card ... --dry-run` 对比单页按需装载与旧全量基线。旧基线文件集合固定为 `references/prototype-visual-spec.md`（2,637 字符）+ `references/prototype-visual-craft.md`（1,491 字符），合计 **4,128 字符**；若把 `references/prototype-writing.md`（4,618 字符）也计入，合计 **8,746 字符**。统一按 `context-pack.py` 输出的 `characters` 计量，旧基线用同口径命令 `python -c "from pathlib import Path; fs=['references/prototype-visual-spec.md','references/prototype-visual-craft.md']; print(sum(len(Path(f).read_text(encoding='utf-8')) for f in fs))"` 复核；新装载用 `python scripts/python/context-pack.py --stage prototype --pass writing --card layout --card hierarchy --dry-run` 读取输出中的 `characters`。

### RC-4｜浏览器巡检耦合旧栈、误杀非对称分栏与 48px，且缺分模式视觉测量

- **根因描述**：`scripts/prototype-inspect.mjs` 一方面硬依赖 `window.Babel.transform`、`#root`、`[data-slot=dialog-*]` 与多处 Tailwind/shadcn 类名，换成原生模板会直接崩溃或超时；另一方面 `flowBlocks` 对 `[data-page]` 直属子元素无差别算垂直 `gap`，既在 `gap > 44` 误报合法 48px，又会在非对称左右分栏或驾驶舱多图网格中因横向并排（`gap < 0`）直接报错；同时 `visual` 段只有 6 项几何量，未给出透明背景回溯、HSB 亮度差、除零保护与按 `data-mode` 分轨报数算法。
- **复现步骤**：
  1. 查阅 `scripts/prototype-inspect.mjs:213-295, 435-543, 564-648, 899, 937`。
  2. 在无 `window.Babel`、挂载点为 `#app` 或含左右分栏的页面运行巡检，分别触发 `routes=[]`、`#root` 等待 15s 超时、`abnormal_block_gap` 负间距误报。
- **复现结果**：源码实证全部命中（详见第一轮盲审 R-P0-2）。
- **为什么不是表象级补丁**：仅改 44→48 无法解决 Babel/`#root`/Tailwind 崩溃、分栏负间距误报、以及透明背景导致亮度算成 `0%` 或 `NaN` 的问题。
- **现有机制为什么没解决**：巡检脚本是针对旧 React/shadcn 单列/固定组件结构写的，未解耦至语义属性与几何投影判定。
- **证据边界**：
  - **已证明**：上述全部耦合点与算法缺陷均在 `prototype-inspect.mjs` 源码中直接确认。
  - **仅推断**：改用动态 `import()` + 语义属性 + 水平投影重叠检测 + 透明背景祖先链回溯后，三场景页面均可稳定输出可读 `visual` 指标。
  - **待验证**：T-4 在 3 场景夹具上连续跑两次巡检，验证 48px/左右分栏/深色驾驶舱均退出 0、65px 仍可检出、两次 `visual` 数值差异 ≤5%。

### RC-5｜旧 React/shadcn 重壳与运行时构建链维护昂贵，阻碍定制与按需图表

- **根因描述**：旧模板把 React 19、Radix、Tailwind、Babel、ECharts 全量塞进 6MB `vendor/` 预打包运行时，并附带 68 件基础件、17 个业务组件与 113 个示例页（合计 12.98MB），再通过「严禁修改壳层」把业务项目锁死在单一布局形态里；普通后台被迫背负 ECharts 与全套运行时体积，而真正需要离线 ECharts 图表的 BI/驾驶舱页又无法脱离重建链自由按选定 `DESIGN.md` 表达样式。同时原模板用 React Context 实现的离页守卫与轻提示若在原生化时只用 `beforeunload` 替代，会导致单页路由/页签切换保护丢失。
- **复现步骤**：
  1. 统计 `templates/prototype/`：221 文件、12.98MB；`scripts/prototype-runtime-builder/package.json` 含 45 个依赖。
  2. 核对 `skills/spm-prototype/SKILL.md:12` 与 `templates/prototype/index.html:709-711`。
  3. 核对 `templates/prototype/src/shared/useHashRoute.js:35` 与 `contexts.jsx:34` 的 `setLeaveChecker` 逻辑。
- **复现结果**：基础模板过重、样式与壳层锁死；`node_modules/echarts/dist/echarts.min.js`（1.07MB）可独立拆出作按需离线图表插件。
- **为什么不是表象级补丁**：在旧模板上删几个示例不改变「预打包运行时 + 壳层锁死」架构；彻底替换为纯原生轻壳 + `tokens.css` 变量化 + 按需离线 ECharts 才能从根解耦，让业务页面可以忠实按生成前选定的 `DESIGN.md` 自由表达结构与质感。
- **现有机制为什么没解决**：旧规范把「不修改壳层」和 `vendor/runtime.js` 写成了硬验收项（Review 第 11、19 项）。
- **证据边界**：
  - **已证明**：旧模板体量、锁定规则与离线 ECharts 单文件可用性均已核实。
  - **仅推断**：基础纯原生模板（不含按需图表插件）可控制在 300KB 以内，且保留完整离页守卫、Toast、角色切换、状态机与 `file://` 友好提示。
  - **待验证**：T-3 统计新模板受控文件数与字节数（最终 25 个文件、144,695 字节），并验证普通页零 ECharts 负担、BI/驾驶舱页按需加载离线 `assets/echarts.min.js` 正常渲染。

### RC-6｜一致性检查与 Mark 运行时强绑定旧 JSX/组件自动输出模式，换原生会直接阻断或静默失效

- **根因描述**：现行锚点契约将「谁输出锚点」绑死在 React 共享组件上，`prototype-consistency-check.py` 在匹配前抹空全部 JS 字符串并硬阻断 `manual_dom_anchor`、只认 `src/modules/` 与 `route.component`；同时强行要求锚点「同页不重复」会误杀合法的多行表格 `<td>` 与跨 `[data-mark-scope]` 消歧。`mark/mark.js` 则依赖 `#root`、`.proto-field-control`、Radix `[role=dialog]`/`[data-slot=dialog-content]` 与仅监听 `style/class/data-page` 的 `MutationObserver`，换成原生 `<label> + <input data-field>` 与原生 `<dialog>` + `[hidden]` 后会静默失标。
- **复现步骤**：
  1. 查阅 `prototype-consistency-check.py:120-175, 384-438`：`_strip_comments_and_strings` 会把 ES 模块导出的反引号 HTML 模板字符串全部替换为空格。
  2. 查阅 `mark/mark.js:161, 178, 209, 253-282, 704-717, 828-833`：原生 `<input data-field>` 与 `<dialog open>` 均不命中选择器与观察器。
- **复现结果**：两套工具在原生页面上分别表现为「扫不出/误阻断」与「静默脱标/弹层不刷新」（详见第一轮盲审 R-P0-1、R-P0-3）。
- **为什么不是表象级补丁**：单独改页面写法或单独放宽一条正则都会导致另一端脱节，必须同步重构 DOM 锚点契约、一致性检查解析器与 Mark 运行时四处底层逻辑。
- **现有机制为什么没解决**：旧契约没有将「DOM 属性协议」与「React 组件实现」解耦。
- **证据边界**：
  - **已证明**：`prototype-consistency-check.py` 与 `mark.js` 的具体耦合行号已全部核实。
  - **仅推断**：改为「剥离 JS 注释后解析模板 HTML 字面量 + 跳过 `${...}` 动态插值由 `workflow.js`/`devcheck.js` 兜底 + 同 `[data-mark-scope]` 内唯一」并更新 `mark.js` 四处底层适配，可实现零误报零脱标。
  - **待验证**：T-3/T-4 在带多行表格、跨区块同名字段、`<dialog>` 弹层、动态流转按钮的夹具上实测三脚本与浏览器 Mark 双态。

### RC-7｜Design 事务与传播规则未隔离「业务事实」与「体验蓝图」，存在穿透漏洞

- **根因描述**：现行 `design-set.py`、`design-set.schema.json`、`stage-context.py` 与 `fix-propagation-rules.md` 没有 `guide` 文件类型和 `experience` 语义分轨。若仅简单跳过 PRD 而不做事务级硬约束（`MAP_ID_RE` 同步、非 `guide` 文件禁依赖 `GUI-*`、`--semantic experience` 硬校验全事务均为 `guide`、PRD `record-inputs` 拒 `GUI-*`、Prototype `record-inputs` 必登记清单中全部 `type == "guide"` 的 ID），混改事务会引发 `provenance` 与 `check-inputs` 指纹比对自相矛盾，或调整体验指南后 Prototype 未被标为 `affected`。同时，若不显式允许 `PRD-only` 跳过体验蓝图，会反向推高纯 PRD 项目的 Design token。
- **复现步骤**：
  1. 查阅 `design-set.py:42-47, 240-256, 521-527, 782-825, 1059, 1067` 与 `design-set.schema.json:27, 51, 77, 87`。
  2. 查阅 `stage-context.py:181-205`（`active.json` 不记录 `semantic`）与 `design-index.py:1254-1309`（`errors` 非空即退出 1）。
- **复现结果**：缺少强类型隔离时，修改体验指南会误伤 PRD 或导致 provenance 漂移（详见第一轮盲审 R-P0-4、R-P1-2、R-P1-5）。
- **为什么不是表象级补丁**：口头约定「改视觉别动 PRD」无确定性拦截，必须由 Schema + `design-set.py` + `fix-propagation-rules.md` + `spm-fix` 形成机械闭环。
- **现有机制为什么没解决**：设计集只有 4 种业务类型，未给体验蓝图设立独立轨道。
- **证据边界**：
  - **已证明**：现有 Schema、脚本与传播表均缺 `guide`/`experience` 机械隔离。
  - **仅推断**：补齐四处硬校验后，修改体验指南只会标记 Prototype `affected`，PRD 全程保持 `current`。
  - **待验证**：T-1 在 `test-design-set.py` 中用缺陷注入验证混改阻断（退出码 2）、PRD 拒 `GUI-*`、业务文件依赖 `GUI-*` 阻断、`experience` 提交后 PRD `current` / Prototype `affected`。

---

## 4. 三层归属

| 根因/改动 ID | 根因或改动 | 修复层 | 规范层依赖 | 实现层依赖 | 产物层证据 | 不替代的验收 |
|---|---|---|---|---|---|---|
| RC-1 / F-4、F-5 | Figma 三层视觉指南 + 三场景版面范式 + 消灭粗粒度预制板 | 规范层 + 模板层 | `references/guidelines/**`、`prototype-page-types.md` | `templates/prototype/`、`templates/prototype-addons/charts/` | 3 场景同仓夹具截图（操作型 + BI + 态势驾驶舱） | 不能替代真实业务项目的产品判断 |
| RC-2 / F-1、F-5 | Design 体验蓝图层（生成前风格输入 `DESIGN.md` + `页面布局方案.md`） | 规范层 + 模板层 | `templates/design-experience-*.md`、`design-md-spec.md`、`spm-design` | `tokens.css`、`src/charts.js`、`design-index.py` | 生成前指定 `DESIGN.md` 驱动 3 场景一次生成到位（配色/表面/组件外观/ECharts 色板与 `DESIGN.md` 逐项对应） | 不能替代产品经理对品牌风格的确认 |
| RC-3 / F-3、F-4 | `Guidelines.md` 极短入口 + 11 张按需短卡接入 `context-pack.py` | 规范层 + 实现层 | `references/guidelines/**` | `context-loading.manifest.json`、`context-pack.py`、`stage-context.py` | `context-pack --stage prototype --dry-run` 按需 vs 全量 `characters` 记录（旧基线 4,128 字符） | 不能替代视觉审美验收 |
| RC-4 / F-9 | `prototype-inspect.mjs` 去 Babel/`#root`/Tailwind、修分栏与 48px 误报、增分模式只读 `visual` 测量 | 实现层 | `composition/{layout,hierarchy,surfaces}.md` | `scripts/prototype-inspect.mjs` | 3 场景夹具巡检退出 0、48px/分栏不报、65px 仍报（进 `issues`）、52px 仅进 `visual`、两次 `visual` 差异 ≤5% | 不能替代人工审美与层级判断 |
| RC-5 / F-5、F-12、F-13 | 纯原生轻壳替换 React 重壳 + 保留离页守卫/Toast/`file://` 提示 + 按需离线 ECharts | 模板层 + 规范层 | `prototype-writing.md`、`data-and-charts.md` | `templates/prototype/**`、`templates/prototype-addons/charts/**`、`src/devcheck.js` | 新基础模板体量统计、离线 ECharts 主题联动渲染、Hash/页签离页拦截实测 | 不能替代真实项目长期维护验证 |
| RC-6 / F-6、F-7、F-8、F-10 | 原生 DOM 锚点契约 + 一致性检查/Mark/机械抽取三工具全适配 | 实现层 + 规范层 | `prototype-writing.md` 锚点节、`prototype-mark-injection.md` | `prototype-consistency-check.py`、`mark/mark.js`、`prototype-mark-notes.py` | 含表格多行、跨区块消歧、`<dialog>`、动态流转按钮的夹具三脚本通过 + Mark 双态实测 | 不能替代 Mark 文案与 Design 语义核对 |
| RC-7 / F-2 | `guide`/`GUI`/`experience` 强类型隔离 + `PRD-only` 跳过边界 | 规范层 + 实现层 | `fix-propagation-rules.md`、`spm-fix`、`spm-prd`、`design-review-checklist.md` | `design-set.py`、`design-set.schema.json`、`design-index.py`、`stage-context.py` | `test-design-set.py` 混改阻断（exit 2）、PRD 拒 `GUI`、`experience` 提交 PRD 保持 `current` | 不能替代真实 PRD 重跑验证 |

### 4.1 规范层

- **权威文件**：
  - **仓库层 Figma 三层视觉与排版指南（新增 `references/guidelines/`）**：
    - 总入口：`references/guidelines/Guidelines.md`（极短总入口 + 阅读顺序 + 按页型/任务路由表 + **冲突裁决铁律**）。
    - 基础与风格层 `references/guidelines/foundations/`：
      - `design-md-spec.md`（标准 `DESIGN.md` 七段必填规范 + 外部现成 `DESIGN.md` 如 `awesome-design-md` 或企业品牌规范的接入规则）
      - `preset-enterprise-light.md`（预设 1：清爽企业中后台，参考 `colleague.html` 与 Figma/Linear 浅灰蓝画布 + 白面 + 浅色内块 + 品牌实心主按钮）
      - `preset-minimal-workbench.md`（预设 2：现代极简工作台，参考 Linear/Datadog 低噪中性色 + 高密度数据视图）
      - `preset-cockpit-dark.md`（预设 3：深色态势驾驶舱与 BI，深色底 + 提亮抬起面板 + 0.5px 细轮廓 + 高可读 8 色数据色板 + 大 KPI 态势层次）
    - 构图与层级层 `references/guidelines/composition/`（统一按「情境 → 做什么 → 避免什么 → 为什么」写法，按操作型 / 分析型 BI / 态势型驾驶舱三轨生效）：
      - `layout.md`（非对称网格、组间 ≥ 组内 2 倍、不均匀空间节奏、三大模式页面骨架范式及同项目混用规范）
      - `hierarchy.md`（一屏一焦点、至少两条层级向量同向、跳档或字重/颜色/间距补偿、大数字对比与看板一屏一问；**正式废除旧版「18px 仅弹窗」「相邻字号差 ≤1 档」僵硬上限**）
      - `surfaces.md`（「Surface color creates hierarchy, not borders」、负空间 → 表面色块 → 细线三级阶梯、分隔线不与大间距并存、禁相邻双硬分隔、嵌套圆角 = 外圆角 − 间距、外内边距 ≥ 内边距；亮度差浅色常规容器 ≤7%、深色 ≤12%，**全页唯一焦点横幅 Hero 与态势驾驶舱视觉主区明确豁免**）
    - 组件与打磨层 `references/guidelines/components/`（决策树 + 变体频率预算 + 正误示例，彻底废除粗粒度预制板）：
      - `navigation.md`（4 种导航壳层：单侧栏导航、顶栏系统切换 + 侧栏、顶部导航、无侧栏全屏驾驶舱；侧栏调暗退后；页签规则：最多 8 个、`sessionStorage` 刷新恢复、超出时优先淘汰最早的非固定且非当前页签，固定页签与当前页不淘汰）
      - `actions-and-forms.md`（每区一主按钮 + 变体频率预算、渐进披露优先于弹窗、动作永远在数据之上、脏表单离页守卫与轻提示规则）
      - `data-and-charts.md`（高密度表格/合并列/极值截断、BI 指标卡矩阵与顶置多维联动筛选、图表选型与色板绑定边界：迷你趋势/进度/徽标用零依赖内联 SVG，BI/驾驶舱复杂交互图按需用本地离线 UMD `assets/echarts.min.js`，由 `src/charts.js` 以 `new URL('../assets/echarts.min.js', import.meta.url)` 注入脚本并读 `globalThis.echarts`，再读 `tokens.css` 变量；该段与 4.2 节保持同一写法）
      - `polish-and-review.md`（全状态覆盖、极值字符串压测、证据表/最便宜修法（删 → 原生 → 复用 → 调值 → 加）/变更三态审查纪律）
  - **Design 阶段模板与 Skill**：
    - 新增 `templates/design-experience-design-md.md`（对应项目层 `output/design/体验指南/DESIGN.md`）、`templates/design-experience-layout.md`（对应项目层 `output/design/体验指南/页面布局方案.md`）。
    - 更新 `templates/design-map.md`、`skills/spm-design/SKILL.md`、`skills/spm-design-review/SKILL.md`、`skills/spm-fix/SKILL.md`、`skills/spm-prd/SKILL.md`、`skills/spm-start/SKILL.md`。
  - **Prototype 阶段规范与 Skill**：
    - 重写 `skills/spm-prototype/SKILL.md`、`skills/spm-prototype-review/SKILL.md`、`skills/spm-prototype-mark/SKILL.md`。
    - 重写 `references/prototype-writing.md`、`references/prototype-page-types.md`、`references/prototype-mark-injection.md`。
    - 替代并按 D-1 归档/删除 `references/prototype-visual-spec.md`、`references/prototype-visual-craft.md`、`references/design-sources/ant-design-official/**`、`references/design-sources/interface-design/{craft-rules,system-template}.md`。
  - **契约、Schema 与说明文档**：
    - `contracts/context-loading.manifest.json`、`contracts/fix-propagation-rules.md`、`contracts/prototype-review-checklist.md`、`contracts/design-review-checklist.md`（末尾增 1 项）、`contracts/start-action-matrix.md`（补 1 句）。
    - `schemas/design-set.schema.json`。
    - `README.md`、`USAGE.md`、`UPGRADE-V2.md`、`templates/prototype/README.md`。

- **本轮修复的核心规则**：
  1. **冲突裁决铁律（写入 `Guidelines.md`）**：
     - 第一层 **项目事实与产品契约**（Design 业务事实、DOM 锚点、角色权限隐藏、状态机、无障碍可聚焦、零外部 CDN）不可被任何风格覆盖；
     - 第二层 **项目 `output/design/体验指南/DESIGN.md`** 决定风格、色彩表面阶梯、字体字号行高、圆角海拔、组件外观与图表色板；
     - 第三层 **通用 `composition/` 与 `components/`** 决定跨风格布局结构、视觉层级、去卡片化与审查纪律；
     - **当 `DESIGN.md` 与通用视觉工艺冲突时，项目 `DESIGN.md` 胜出**，通用规则仅在 `DESIGN.md` 未覆盖处生效（保证外部贴入的 `DESIGN.md` 不被通用规则反压）。
  2. **项目层体验蓝图与生成前风格驱动**：
     - 目录：`output/design/体验指南/`，含两份文件：
       - `DESIGN.md`（登记为 `GUI-001`，`type: "guide"`）：定位为**生成前风格输入**。生成原型前，用户放入哪份 `DESIGN.md`（从 3 套开箱预设包选取、按项目定制、或直接贴入外部现成 `DESIGN.md`），`spm-prototype` 就按这份 `DESIGN.md` 一次生成对应配色、表面质感、组件外观与图表色板的原生原型。必填七段——① 产品气质与默认模式（操作型 / 分析型 BI / 态势型驾驶舱，允许声明局部页面覆写）、② 色彩与表面阶梯（画布底色、主容器面、次级内块、抬起浮层、文字四阶、品牌与四类语义色）、③ 字体字号与中文行高（中文标题 1.3–1.4、正文 1.7–1.8、表格紧凑行高、禁负字距、字号阶梯含大 KPI 档）、④ 间距圆角与海拔（间距刻度、嵌套圆角基准、浅色环+紧投影 vs 深色提亮+0.5px 细轮廓）、⑤ 组件视觉外观（按钮/输入框/表格/页签/卡片/驾驶舱面板质感）、⑥ 图表配色序列（8 色主序列 `--chart-1..8` + 网格/坐标/提示框色）、⑦ 局部模式覆写与禁则（例如「同系统默认浅色操作型，驾驶舱页面通过 `data-mode="cockpit"` 独立启用深色态势面板」）。
       - `页面布局方案.md`（登记为 `GUI-002`，`type: "guide"`，`depends_on: ["GUI-001"]`）：借鉴 Figma Plan Mode 先规划再编码思路；每页固定使用可解析标题 `### 页面布局：<页面名>`（与模块设计 `### 页面：<页面名>` 区分，避免 `design-index.py` 语义混用）；每页 10–15 行（`simple` 模式可 10 行紧凑版，依 D-3）写明：本页界面模式（操作型 / 分析型 BI / 态势型驾驶舱）、壳层形态、唯一视觉焦点、首眼到下一步动线、非对称分区比例、表面轻重阶梯、图表选用（无 / 内联 SVG / 离线 ECharts）与信息合并策略、页内披露优先于弹窗，附对齐迷你 ASCII 线框图。
     - **样式落实原则（拒绝过度抽象）**：`output/design/体验指南/DESIGN.md` 是风格唯一权威源；`spm-prototype` 将其中的设计变量写入 `output/prototype/tokens.css`（含 `[data-mode="cockpit"]` 局部覆写）并由 `src/charts.js` 自动读取 `--chart-1..8` 等变量驱动离线 ECharts 主题；**不强设额外的皮肤抽象层**，业务页面可直接编写贴合该 `DESIGN.md` 风格的结构与局部样式，同时遵守「颜色/字号/间距优先引用 `tokens.css` 变量、不写死 `#hex`/`rgb()`、不另起第二套视觉定义」。
     - **PRD-only 跳过边界**：仅当项目含 Prototype 交付目标（或后续按需启动原型前）才生成 `体验指南/`；纯 PRD 项目跳过，Design Review 的「体验蓝图完整」项标不适用。
  3. **三场景分轨与选项 1 混合离线图表边界**：
     - 三大界面模式可在同一原型工程内自由混用，由路由元数据 `mode: 'operate' | 'bi' | 'cockpit'` 挂在页面根节点 `data-mode="..."`：
       - `operate`（操作型中后台）：列表、审核/档案详情、多步/分组表单、工作台；常规容器浅色亮度差 ≤7%（全页唯一焦点横幅 Hero 豁免）；
       - `bi`（分析型 BI 报表）：顶置多维联动筛选条、指标卡矩阵、多图非对称网格与明细下钻联动；
       - `cockpit`（态势型驾驶舱大屏）：支持无侧栏全屏画布（`shell: 'cockpit'`）、单页 `data-mode="cockpit"` 独立深色/高对比主题覆写（深色容器提亮 ≤12% + 0.5px 细轮廓、不用阴影、态势主视觉区豁免亮度差）、大 KPI 视觉焦点、16:9/宽屏非对称网格。
     - 图表双轨策略（选项 1）：迷你趋势线/进度条/轻量指示 → 零依赖内联 SVG；BI 与驾驶舱交互图表 → 按需将仓库 `templates/prototype-addons/charts/echarts.min.js` 复制到 `output/prototype/assets/echarts.min.js`，经 `src/charts.js` 离线渲染；无图表项目不复制该文件，保持零额外体积。
     - **离线 ECharts 加载方式（唯一方案，不得二选一）**：采用 UMD 单文件 `assets/echarts.min.js`。`src/charts.js` 以 `new URL('../assets/echarts.min.js', import.meta.url)` 解析出相对 `src/` 上一级的 `assets/` 路径（即 `output/prototype/assets/echarts.min.js`，不是 `src/assets/`），首次调用时动态创建 `<script src=...>` 注入并返回同一个幂等 Promise 缓存，脚本 `onload` 后统一读取 `globalThis.echarts` 取实例；禁止 `import * as echarts from './assets/echarts.min.js'`（UMD 无命名导出）与重复注入；不采用 `echarts.esm.min.mjs` 路线，`.mjs` MIME 仅作为 `原型工具.bat` 的通用健壮性修补保留。
  4. **原生 DOM 锚点契约（唯一权威定义，解决 R-P0-1 / R-P0-3 / 原 D-5 收回工程选型）**：
     - 页面模块承载格式选定为「ES 模块导出 `html` 模板字符串 + `mount(root, ctx)` 挂载函数」（无需构建与额外 fetch 往返，静态可分析）；DOM 锚点采用页面 HTML 直接手写（零封装、无回潮成组件库风险）。
     - `data-page` + `data-primary` + `data-mode`：由 `src/app.js` 路由容器唯一输出，页面禁止手写 `data-page`。
     - `data-field`、`data-operation`、`data-state`、`data-mark-scope`：由页面 HTML 手写，值与 Design 中文名逐字一致；**同一 `[data-mark-scope]` 内同类交互锚点及 `<th>`/`<dt>` 表头锚点不重复**，允许跨 `[data-mark-scope]` 重名（由 Mark 第 4 段消歧）与表格体 `<td>`/行内操作循环重复；`src/ui/` 轻组件禁止输出业务锚点。
     - 表单输入控件允许常规同级 `<label for="x">名称</label><input id="x" data-field="名称">`，原生 `input`/`select`/`textarea` 或自定义 `[data-field-kind="input"]` 均被 Mark 识别为 `input` 锚点。
  5. **按需装载结构（解决 R-P1-4）**：
     - `contracts/context-loading.manifest.json` 新增 `stages.prototype`：
       - `passes.writing`：`["prototype-core", "prototype-writing", "prototype-guidelines"]`（`prototype-guidelines` 默认仅装极短总入口 `Guidelines.md`，按需通过 `--card` 加载子卡）
       - `passes.review`：`["prototype-core", "prototype-review", "prototype-guidelines"]`（按需追加 `--card polish-and-review` 等）
       - `prototype-guidelines.card_sections` 映射 11 张短卡：`prototype-design-md-spec`、`preset-enterprise-light`、`preset-minimal-workbench`、`preset-cockpit-dark`、`layout`、`hierarchy`、`surfaces`、`navigation`、`actions-and-forms`、`data-and-charts`、`polish-and-review`；每页只按界面模式与任务传 2–4 个 `--card`，避免全量读取。`prototype-design-md-spec` 的 `stage` 为 `prototype`，指向 `references/guidelines/foundations/design-md-spec.md` 的 prototype 专用 marker。
     - `stages.design` 新增独立可选 pack `design-experience`（含 `design-design-md-spec` + 两份体验蓝图模板，不塞进默认 `writing` pass，避免 PRD-only 项目涨 token；需要规划原型时通过 `--pack design-experience` 追加装载）。`design-design-md-spec` 的 `stage` 为 `design`，与 `prototype-design-md-spec` 指向同一文件但使用各自 marker（或 `selector: whole`），避免改 `context-pack.py` 的阶段隔离校验。

- **规则不负责的内容**：具体业务事实、权限口径、状态机流转、金额计算、页面字段取舍仍由 Design 业务事实层决定；视觉指南与 `DESIGN.md` 只管怎么呈现，不管呈现什么业务事实。
- **规范层完成条件**：
  - 每条量化规则只在唯一短卡中权威定义，`Guidelines.md` 与 Skill 只做路由和引用，不复述判据。
  - `manifest` 所有新增 section marker 与文件一一对应，`test-resource-integrity.py` 通过。
  - 除 `DESIGN.md`、`Guidelines.md` 外，全部项目产物文件名、章节头、表头与业务示例均为纯中文日常业务名。
  - 高影响未决项全部列入第 5 节 D-1～D-5，无越界工程细节。

### 4.2 实现层

- **权威实现或真实消费者**：
  1. `scripts/python/design-set.py` & `schemas/design-set.schema.json`（闭环 R-P0-4、原 D-4 收回既定工程设计）：
     - `VALID_TYPES` 增 `"guide"`；`ID_RE` 与 `MAP_ID_RE` 同步增 `GUI`；`design-set.schema.json` 中 `files[].id`、`files[].depends_on[]`、`decisions[].owner_file_id`、`decisions[].affects[]` 正则同步增 `GUI`。
     - `type == "guide"` 时 `module` 必须为 `null`。
     - `check_manifest` 硬禁止非 `guide` 文件（`map`/`system`/`contract`/`module`）的 `depends_on` 含 `GUI-*`（允许 `guide` 依赖其他 `guide` 或业务文件，例如 `GUI-002` 依赖 `GUI-001`）。
     - `commit` / `commit-single` 的 `--semantic` 扩展为 `fact | organization | experience`；**当 `--semantic experience` 时硬校验本次事务涉及的全部文件 `type` 必须均为 `guide`**，只要混入任一非 `guide` 文件即返回退出码 2 报错阻断；合法 `experience` 提交仅更新 `prototype.json`（包含对应 `GUI-*` 的目标置 `affected`），绝不触碰 `prd.json`。
     - `record-inputs`：当 `--artifact prd` 时显式拒绝任何 `GUI-*` ID（退出码 2）；当 `--artifact prototype` 且清单存在 `type == "guide"` 文件时，`--inputs` 必须包含清单中全部 `type == "guide"` 的 ID（按文件类型判定，不按编号或文件名猜；若项目无 `guide` 文件则允许不含任何 `GUI-*`，向后兼容）。
  2. `scripts/python/design-index.py`（闭环 R-P1-2）：
     - `VALID_TYPES` 同步增 `"guide"`；`guide` 走非模块解析，不触发业务实体报错。
     - 当且仅当清单存在 `type == "guide"` 文件时，解析 `页面布局方案.md` 的固定标题 `### 页面布局：<页面名>`，在输出 JSON 顶层新增 `experience` 汇总对象（`design_md_present`、`layout_pages`、`missing_pages`、`orphan_pages`、`page_modes`）；**不写入阻断性 `errors`，不改变既有 `summary` 键集合**（确保存量 `test-design-index.py` 等单测向后兼容）。
     - 存量项目新增 `体验指南/` 与 `GUI-*` 后，旧落盘索引缺 `experience` 键，首次一致性检查会因「索引内容与 Design 文件的确定性编译结果不一致」退出 2；`UPGRADE-V2.md` 与 T-1 必须写明「先执行 `python scripts/python/design-index.py compile` 重编译索引，再跑一致性检查」，并把该场景纳入 `test-design-index.py`。
  3. `scripts/python/context-pack.py`（闭环 R-P1-4）：
     - 归入 T-2 与 `context-loading.manifest.json` 同步修改；`--stage` 增加 `prototype`；支持 `--stage prototype --pass writing|review [--card ...]`（使用 `prototype-design-md-spec`）与 `--stage design --pack design-experience`（使用 `design-design-md-spec`），两者指向同一文件但 marker 独立。
  4. `scripts/python/stage-context.py`（闭环 R-P1-5）：
     - `design_change_status()` 依据 `active.json` 记录的文件 ID 前缀做确定性分类：涉及文件全为 `GUI-*` 时输出 `"kind": "experience"`，其余输出 `"kind": "business_or_organization"`（不伪造 `fact`/`organization`）。
     - 同步更新 `MINIMAL_READ_SET["prototype"]`（含 `contracts/context-loading.manifest.json`、`scripts/python/context-pack.py`、`references/guidelines/Guidelines.md`、`templates/prototype`、`references/prototype-writing.md`、`references/prototype-page-types.md`）与 `MINIMAL_READ_SET["prototype-review"]`。
  5. `scripts/python/prototype-consistency-check.py`（闭环 R-P0-1、D-5）：
     - 若检测到 `src/routes.jsx` 与 `vendor/runtime.js`（旧 2.1.x 模板特征，依 D-5 方案 A），直接返回退出码 2 并给出明确迁移边界提示。
     - `_parse_routes` 优先读取 `entry["page"]`（兼容 `component`/`element`）；源码扫描目录改为 `src/pages/`、demo 夹具前缀改为 `pages/demo/`。
     - 新增模板 HTML 锚点扫描器：先仅剥离 JS 注释（不沿用 `_strip_comments_and_strings` 抹空字符串），再从模板字符串/HTML 片段提取 `data-page`/`data-field`/`data-operation`/`data-state`/`data-mark-scope` 字面量；含 `${...}` 动态模板插值的节点跳过静态字面量集合校验，改由 `workflow.js` 校验与浏览器 `devcheck.js` 兜底。
     - 规则反转与收敛：`src/pages/` 禁止手写 `data-page`；`src/ui/` 禁止输出任何业务 `data-*` 锚点；`src/pages/` 必须手写业务锚点并与 Design 同名，唯一性检查收敛为「**同一 `[data-mark-scope]` 内同类交互锚点及 `<th>`/`<dt>` 表头锚点不重复**」，允许跨 `[data-mark-scope]` 消歧与多行 `<td>`/行内操作循环重复。
  6. `scripts/python/prototype-mark-notes.py`：
     - 源码扫描后缀扩展为 `.js/.mjs/.html`（兼容读取 `.ts/.tsx/.jsx`）；页面映射链固定为 `src/routes.js` 的 `title` → `route.page` → `src/pages/<page>.js`（不再依赖页面内手写 `data-page`）；保留字段表/操作表机械映射、噪音过滤与跨次编号稳定；未归属条目的来源链接指向页面模块而非 `routes.js`。
  7. `scripts/prototype-inspect.mjs`（闭环 R-P0-2）：
     - 彻底移除 `window.Babel.transform`：改为在浏览器内动态 `import('./src/routes.js')` + `import('./src/role.js')`（或 Node 侧静态解析），彻底零 Babel 依赖；`waitForRouteSettle` 改为 `#app [data-page], #app [data-result]`。
     - 全量清除 Tailwind/shadcn 类名依赖，改为语义属性与原生结构选择器，并严格区分两套选择器写法：
       - **Playwright locator 选择器**：用于 `page.locator(...)` 的等待与点击，允许写 `[role=dialog]:visible`。
       - **`page.evaluate()` 内 CSS 选择器**：严禁写 `:visible`，统一用 `dialog[open], [role=dialog]` 配合 `getComputedStyle` 与 `getBoundingClientRect` 判可见；误用会让 `evaluate` 抛 `SyntaxError`。
       - **语义属性完整清单**：`[data-nav-item]`、`[data-nav-group]`、`[data-shell-header]`、`[data-brand]`、`[data-page-footer]`、`[data-page-action-bar]`、`[data-action-bar]`、`[data-tabs]`、`[data-tab-active]`、`[data-table-scroll]`/`table`、`[data-row-actions]`、`[data-role-switch]`、`[data-role-option]`、`dialog[open]`、`[data-dialog-close]`、`[data-dialog-footer]`、`[data-dialog-title]`、`[data-tone="danger"]`。
       - **类名到语义属性完整映射（12 组）**：已覆盖 7 组——`.app-shell-header`→`[data-shell-header]`、`.workspace-tabs`→`[data-tabs]`、`.border-foreground`→`[data-tab-active]`、`.proto-data-table`→`[data-table-scroll]`、`.proto-row-actions`→`[data-row-actions]`、`text-destructive`→`[data-tone="danger"]`、`.proto-section-card`→`[data-mark-scope]`；本轮补齐 5 组——`.brand`→`[data-brand]`、`.page-footer`→`[data-page-footer]`、`.page-action-bar`→`[data-page-action-bar]`、`.page-head-actions`/`.proto-toolbar-actions`/`.proto-toolbar-inline-actions`/`.proto-query-actions`→`[data-action-bar]`。角色名证据优先读 `[data-role-switch]` 文本，`[data-brand]` 仅作兼容兜底，避免 `brand_text` 退化。
       - 当页面为无侧栏驾驶舱（`shell="cockpit"`，无 `[data-nav-item]`）时，跳过侧栏菜单可见性泄漏校验而不误报。
       - 修复 `flowBlocks` 间距检测算法：先排除 `position` 为 `fixed`/`sticky`/`absolute` 的子块与带 `[data-overlay]` 的浮层（驾驶舱图例、角标、悬浮指标卡），再仅对**水平投影存在有效重叠**（`Math.min(prevRect.right, nextRect.right) - Math.max(prevRect.left, nextRect.left) > 4`）且**垂直上下排列**（`nextRect.top >= prevRect.bottom - 2`）的相邻流式块计算垂直 `gap`，彻底不误杀非对称左右分栏与驾驶舱网格；`abnormal_block_gap` 仅硬阻断 `< 4` 或 `> 64`（含 `±1px` 容差，即 65px 及以上进 `issues`），合法 48px 不报错，52px 等非档位间距只进只读 `visual` 而不进阻断性 `issues`。
     - 扩充只读 `visual` 测量段（只进 `visual`，**绝不进 `issues`，不影响退出码**）：保留兼容壳层字段，新增 `pageMode`（`operate | bi | cockpit`）及 5 项分模式视觉数——① `typeScaleRatio`（首屏最大/次大字号比，排除 `#proto-mark-root` 与不可见节点，单字号时返回 `null`）、② `fontWeightCount`（同屏不同字重种类数）、③ `blockGapRatio`（相邻块组间中位间距 / 块内中位间距，分母为 0 返回 `null`）、④ `borderedAreaRatio`（非嵌套顶层可见带实色边框容器的去重矩形并集面积 / 可视主区面积，上限 1.0）、⑤ `surfaceBrightnessDelta`（主内容容器与画布的 HSB `V` 差值百分比：透明背景沿祖先链回溯首个非全透明实色，经 1×1 canvas 统一转 sRGB 解决 `oklch()`/`color-mix()`，再算 HSB `V` 差；标注是否含豁免 Hero/驾驶舱主区）。
  8. **原型模板与运行时基建（`templates/prototype/` + `templates/prototype-addons/charts/`）**：
     - 基础模板 `templates/prototype/`：
       - `index.html`：极简静态入口，`#app` 挂载点，引入 `tokens.css`、`src/base.css`、`src/app.js` 与旁挂 `mark/mark.css`、`mark/mark.js`；内置普通内联 `<script>` 检测 `location.protocol === 'file:'` 时立即渲染友好中文指引（闭环 R-P1-3）。
       - `tokens.css`：忠实落实生成前选定 `DESIGN.md` 的全量设计变量（色彩、表面阶梯、字体字号与中文行高、间距、圆角、海拔、图表 `--chart-1..8` + `[data-mode="cockpit"]` 局部深色变量覆写）。
       - `src/base.css`：重置、中文排版基线与轻组件基础样式（直接消费 `tokens.css` 变量，不另设多余皮肤抽象层）。
       - `src/app.js`、`src/shell.js`（4 种导航壳层：单侧栏导航、顶栏系统切换 + 侧栏、顶部导航、无侧栏全屏驾驶舱；`app.js` 唯一输出 `data-page`/`data-mode` 与 `[data-tabs]`/`[data-tab-active]`；`shell.js` 唯一输出 `[data-nav-item]`/`[data-nav-group]`/`[data-shell-header]`/`[data-brand]`/`[data-page-footer]`）、`src/router.js`（Hash 路由 + query + 404 视图 + `setLeaveChecker(fn)` 离页守卫）、`src/role.js`（角色切换触发离页守卫 + 权限菜单/路由拦截 + 403 视图 + `[data-role-switch]`/`[data-role-option]`）、`src/workflow.js`（数据结构不变，保留 `successMessage` 与 `confirm`）、`src/routes.js`（含 `page` 与 `mode: 'operate'|'bi'|'cockpit'`、`shell`）、`src/charts.js`（薄封装：按 UMD 方案以 `new URL('../assets/echarts.min.js', import.meta.url)` 动态注入 `<script>` 并做幂等 Promise 缓存，`onload` 后读 `globalThis.echarts`；自动从 `getComputedStyle(pageRoot || document.documentElement)` 读 `--chart-1..8` 与文字/表面/边框变量驱动离线 ECharts 主题及局部深色联动；同时提供轻量内联 SVG 迷你图辅助）。
       - `src/ui/`：≤8 个无锚点纯原生轻组件（按钮、输入、选择、表格、页签、弹层含 `confirmDialog`、状态标记、空态 + 轻量 `notify(message, tone)` Toast），不含业务 `data-*` 锚点（闭环 R-P0-5）。纯布局语义属性由该层输出：`[data-page-action-bar]`（页头主操作区）、`[data-action-bar]`（区块工具条/查询操作容器）、`[data-table-scroll]`（表格横向滚动容器）、`[data-row-actions]`（行内操作容器）；弹层统一输出原生 `<dialog>` + `data-dialog-close` / `data-dialog-footer` / `data-dialog-title` 三个框架属性（`<dialog>` 同时带 `role="dialog"` 供巡检兜底），供巡检与 `devcheck.js` 稳定识别。
       - `src/devcheck.js`（闭环 R-P2-4、R2-P1-3、R2-P1-6、R2-P1-8）：保留全部有效检查（`page-anchor`、`ops`、`fields`、`primary-button`、`hardcode-color`、`horizontal-overflow`、`empty-value`、`table-header-wrap`、`placeholder-title`、`device-explain`、原生 `alert`/`confirm` 拦截），新增 `role-switch`（`[data-role-switch]` 存在且可点）与 `dialog-frame`（`<dialog>` 同时具备 `data-dialog-close`、`data-dialog-footer`、`data-dialog-title`）；四条规则的新选择器逐条写死：`fields` → `input[data-field], select[data-field], textarea[data-field], [data-field-kind="input"][data-field]`；`primary-button` → `button[data-tone="primary"], [data-variant="primary"]`；`device-explain` → `[data-page-action-bar], [data-action-bar]`；`primary-title` → 按 D-4 与 `[data-shell]` 形态判定；`font-size` 改为动态读取当前页 `tokens.css` 声明的 `--text-*` 计算值集合（不再写死旧 7 档）。
       - `mark/mark.js` & `mark/mark.css`（闭环 R-P0-3）：落地四处原生底层适配（`input` 选择器与 `field` 排除、`dialog[open]` 纳入遮罩与收窄、`MutationObserver` 增 `open`/`hidden`/`data-mark-scope`、裁剪容器兼容 `table, [data-table-scroll], dialog[open], [role=dialog]`；页面根改 `#app [data-page]`）。
       - `原型工具.bat`（闭环 R-P2-2）：第 51 行 `mime` 表移除 `.jsx` 并补充 `.mjs`（`.woff2` 已存在），保留本地预览与 Cloudflare 上传双入口及 `robocopy /XF` 排除项。
     - 按需离线图表插件 `templates/prototype-addons/charts/`（选项 1）：
       - 存放从现有 `scripts/prototype-runtime-builder/node_modules/echarts/dist/echarts.min.js` 提取的 Apache ECharts 6.1.0 UMD 单文件（1,121,883 字节，sha256 `B66B25AEB4DF84E33199DC21694014D336D222CBD9DEB0E5A7C14BD6AA0D0FD0`）与 `LICENSE`（11,990 字节，Apache-2.0）、`NOTICE`（168 字节，Apache-2.0 §4(d) 归属声明）+ `README.md`，目标目录固定为 `{echarts.min.js, LICENSE, NOTICE, README.md}`；不放进基础 `templates/prototype/`，仅在项目含 BI/驾驶舱交互图表时复制到 `output/prototype/assets/echarts.min.js`，全离线零 CDN。
  9. **测试套件**：更新 8 个既有测试（4 个 `.jsx` 耦合测试 + `test-design-set.py` + `test-shitpm-regression.py` + `test-resource-integrity.py` + `test-context-loading.py`），回归 6 个无耦合测试，新增 `test-native-prototype.py`（合计 15 个确定性测试）。

- **实现层不承担的判断**：脚本不判断业务语义、不补写产品事实、不替产品经理决定品牌风格、不自动修改任何产品文件。
- **实现层完成条件**：
  - 全部修改的 Python 脚本 `python -m py_compile` 通过；`prototype-inspect.mjs` 语法与浏览器实跑退出 0。
  - 14 个既有测试 + 1 个新增测试全绿（或基线失败与本轮严格区分）。
  - 缺陷注入用例全部命中预期错误码；所有脚本无 `--fix`、无自动写产品文件入口。

### 4.3 产物层（生成前 `DESIGN.md` 驱动三场景同仓静态夹具）

- **目标产物**：
  - 静态夹具项目 `D:/work/tmp/shitpm-v2-2.2.0-exec/fixture-native/`（T-3 构建，T-4 全量脚本与测试验收），在生成前指定一份完整 `output/design/体验指南/DESIGN.md`（基于 `preset-enterprise-light.md` 定制，含第 7 段局部深色驾驶舱覆写规则）与 `页面布局方案.md`，由其一次驱动生成含 **3 类界面模式**的同仓原型：
    1. **操作型中后台页（`data-mode="operate"`）**：工单列表与审核页——列表 + 顶置筛选 + 批量操作 + 审核 `<dialog>` 弹窗表单（含常规同级 `<label> + <input data-field>` 与跨区块同名字段第 4 段消歧）+ 状态机按钮（含动态流转与 `successMessage` Toast）+ 脏表单离页守卫（覆盖 Hash 切换、页签切换/关闭、角色切换）。
    2. **分析型 BI 报表页（`data-mode="bi"`）**：运营分析报表页——顶置多维联动筛选条 + 指标卡矩阵（带比较基线）+ 本地离线 `output/prototype/assets/echarts.min.js`（UMD，`src/charts.js` 以 `new URL('../assets/echarts.min.js', import.meta.url)` 注入 `<script>` 后读 `globalThis.echarts`；折线/柱状双图再读 `tokens.css` 的 `--chart-1..8` 与文字/边框变量）+ 联动明细表格（合并列与极值长文本截断）。
    3. **态势型驾驶舱页（`data-mode="cockpit"`）**：运行态势大屏页——无侧栏全屏画布（`shell: 'cockpit'`）+ 单页 `data-mode="cockpit"` 独立深色高对比覆写（验证同系统浅色企业后台与深色态势驾驶舱同仓共存）+ 大 KPI 视觉焦点 + 非对称多图离线 ECharts 网格（仪表盘/柱线组合，自动读取 `[data-mode="cockpit"]` 深色图表变量）+ 1 个绝对定位浮层（图例/角标模拟，验证 `flowBlocks` 不计入流式块）+ 返回后台入口。
    - 全局覆盖：2 个角色（管理员/普通操作员，菜单隐藏 + 按钮隐藏 + 受限路由 403，`[data-role-switch]` 触发器 + `[data-role-option]` 选项齐全可点）、1 条状态机、1 个原生 `<dialog>` 弹层（`data-dialog-close` / `data-dialog-footer` / `data-dialog-title` 齐全）、1 处离页守卫、页签最多 8 个 + `sessionStorage` 刷新恢复 + 第 9 个淘汰最早非固定且非当前页签、Mark 双态（有/无 `notes.md`）与标签显隐三态。
  - **额外零图表体积对照验证**：核对仅含操作型中后台页的无图表副本，证明其不复制 `assets/echarts.min.js`，基础目录无额外图表体积。
  - **浏览器截图与巡检报告**：`D:/work/tmp/shitpm-v2-2.2.0-exec/screens/`（3 场景页面截图、角色/弹层/Mark 三态/`file://` 提示截图）与连续两次 `prototype-inspect.mjs` 报告。

- **本轮要证明的结果**：
  1. 生成前指定的 `DESIGN.md`（浅色企业中后台 + 局部深色驾驶舱覆写 + 8 色图表色板）在 `tokens.css`、3 个页面及离线 ECharts 图表中全部忠实落地，页面无硬编码 `#hex`/`rgb()`。
  2. 3 个页面分别体现操作型、分析型 BI、态势型深色驾驶舱 3 种截然不同的版面配比与视觉节奏，每页只有一个明确焦点；左右分栏、驾驶舱多图网格与绝对定位浮层不被 `prototype-inspect.mjs` 误报 `abnormal_block_gap`。
  3. 同一浅色中后台项目内，驾驶舱页面可独立以无侧栏深色态势模式运行，BI 与驾驶舱的离线 ECharts 图表分别正确消费浅色/深色主题变量，且浏览器 Network 仅请求 `output/prototype/assets/echarts.min.js`（200 OK）、零外部 CDN 请求。
  4. 角色切换、权限隐藏、403、状态机按钮、Toast、Hash/页签/角色切换离页守卫、Mark 角标（含 `<input>`、`<dialog>` 遮罩、跨区块第 4 段消歧、无 `notes.md` 静默、隐藏/展示标签）全部在浏览器实测通过。
  5. `file://` 直接打开 `index.html` 显示友好中文提示框，不静默白屏；普通无图表项目验证不含 `assets/echarts.min.js`。
  6. `prototype-inspect.mjs` 的 `visual` 段分模式稳定输出 5 项新视觉测量数，连续两次运行差异 ≤5%。

- **产物层不接受的替代证据**：仅脚本 exit 0、仅单测通过、仅文件存在、仅打开首页不核验 3 场景与离线 ECharts 主题联动。
- **产物层完成条件**：
  - 3 场景截图与 `DESIGN.md`、`页面布局方案.md` 逐项对照一致（配色/表面阶梯/字号行高/图表色板/非对称配比与焦点均吻合）。
  - 巡检退出 0，1440×900 无横向溢出，console 零 error，`devcheck.js` 零告警，网络请求零外部 CDN。
  - Mark 双态与标签显隐三态、`file://` 提示、离页守卫三入口均在浏览器实测留证。

### 4.4 旧文件与旧规则裁剪去向对照表

> 硬护栏 #4 要求：每删一项，必须写清「唯一增量内容迁往哪张卡」或「已被哪条新规则覆盖」。以下按目录逐项完整列出，无兜底省略。

#### 4.4.1 原型模板 `templates/prototype/` 与按需插件

| 旧文件或目录 | 现状 | 处置 | 唯一增量去向或替代条款 | 验证方式 |
|---|---|---|---|---|
| `templates/prototype/index.html`（914 行） | React 入口 + `.jsx` 加载器 + Babel 编译 | 替换 | 新 `index.html` 仅做静态入口、`#app` 挂载点、样式/模块脚本加载与 `file://` CORS 友好中文提示；路由由 `src/app.js` 承担 | 无 `vendor/`、无 Babel；`file://` 打开见中文引导 |
| `templates/prototype/vendor/runtime.js`（2,524,098 字节） | 预打包 React/Radix/ECharts 运行时 | 归档或删除（D-1） | 原生浏览器 API + `tokens.css` + 按需离线 ECharts 插件（`templates/prototype-addons/charts/echarts.min.js`） | `rg "vendor/runtime"` 活动目录 0 命中 |
| `templates/prototype/vendor/babel.min.js`（3,175,946 字节） | 浏览器内 JSX 编译 | 归档或删除（D-1） | 原生 ES 模块直接运行 | 新模板无 `.jsx` 文件 |
| `templates/prototype/vendor/tailwind-browser.js`（287,414 字节） | 浏览器内 Tailwind 编译 | 归档或删除（D-1） | `tokens.css` + `src/base.css` + 贴合选定 `DESIGN.md` 的页面样式 | 新模板无 Tailwind 运行时与类名 |
| `templates/prototype/src/App.jsx` | 页签容器 + 路由 + 角色 + 离页守卫 | 替换 | `src/app.js`：Hash 路由、页签状态机（最多 8 个、`sessionStorage` 刷新恢复、超出时优先淘汰最早的非固定且非当前页签；输出 `[data-tabs]`/`[data-tab-active]`）、角色切换、403/404、`data-page`/`data-mode` 唯一输出、调用 `router.js` 离页守卫 | 3 场景夹具逐路由可达 |
| `templates/prototype/src/main.jsx` | React 挂载入口 | 替换 | `src/app.js` 末尾 `mountApp()`；`index.html` 直接 `<script type="module">` | 挂载点改为 `#app`，无 `#root` |
| `templates/prototype/src/styles/global.css` | Tailwind 主题与全局样式 | 替换 | 拆为 `tokens.css`（落实 `DESIGN.md` 全量变量与局部深色覆写）+ `src/base.css`（重置与排版基线），不强设多余皮肤抽象层 | 页面无硬编码色值，变量与 `DESIGN.md` 一致 |
| `templates/prototype/src/theme/tokens.js` | JS 侧 token 镜像 | 删除 | `tokens.css` 为原型唯一变量源；`src/charts.js` 与 `src/devcheck.js` 实时读 `getComputedStyle` CSS 变量 | `rg "tokens\.js"` 活动目录 0 命中 |
| `templates/prototype/src/shared/ui/primitives/**`（68 件） | shadcn/Radix 包装件 | 归档或删除（D-1） | 原生语义标签 + `src/ui/` 下 ≤8 个无锚点纯原生轻组件（按钮、输入、选择、表格、页签、弹层、状态标记、空态）；`src/ui/` 输出 `[data-page-action-bar]`/`[data-action-bar]`/`[data-table-scroll]`/`[data-row-actions]` 与弹层 `data-dialog-*` 布局属性，但不输出业务 `data-*` 锚点 | 新 `src/ui/` 文件数 ≤8 且不含业务 `data-*` 锚点 |
| `templates/prototype/src/shared/ui/business.jsx`（17 个业务组件） | `QueryCard`/`SectionCard`/`DetailList`/`MetricCard`/`ActionBar` 等 | 归档或删除（D-1） | 版面由 `页面布局方案.md` 与 `composition/layout.md` 决定；结构用语义 HTML `<section>` 与 `src/ui/` 轻组件表达 | 活动模板无 `QueryCard` 等预制板名 |
| `templates/prototype/src/shared/ui/manifest.js`（97 条索引） | 组件索引 | 删除 | `src/ui/README.md` 列出轻组件用途与禁用锚点规则 | `rg "UI_MANIFEST"` 活动目录 0 命中 |
| `templates/prototype/src/shared/ui/{anchors,business,contexts,feedback,form,index}.jsx`、`hooks/`、`lib/` | 组件附属能力、脏守卫与 Toast | 归档或删除（D-1），能力保留 | 离页守卫迁入 `src/router.js` 的 `setLeaveChecker(fn)`（覆盖 Hash 切换、页签切/关、角色切换，并与 `beforeunload` 互补）；Toast 与危险确认迁入 `src/ui/` 的 `notify(message, tone)` + `confirmDialog`；表单用原生 `<form>` + `checkValidity()` | 夹具实测 Hash/页签/角色切离页拦截与 `workflow.js` Toast |
| `templates/prototype/src/components/layout/{app-header,app-sidebar,workspace-tabs}.jsx` | 固定单一壳层 | 替换 | `src/shell.js`：原生支持 4 种壳层——单侧栏导航、顶栏系统切换 + 侧栏、顶部导航、无侧栏全屏驾驶舱；顶栏输出 `[data-shell-header]` 与 `[data-brand]`，页脚输出 `[data-page-footer]` | 夹具覆盖侧栏与无侧栏驾驶舱，4 种形态在规范定义完备 |
| `templates/prototype/src/shared/role.jsx` | React 角色上下文 | 替换 | `src/role.js`：`ROLES`、当前角色、`canSeeMenu`、`canAccessRoute`、切换时触发离页守卫并持久化；与 `src/shell.js` 协作输出 `[data-role-switch]`（当前角色触发器，文本含角色名）与 `[data-role-option]`（每个可选角色项），403 视图在此渲染 | 2 角色切换菜单与按钮差异实测通过 |
| `templates/prototype/src/shared/charts/Chart.jsx` | 旧图表封装（AntD/shadcn Chart） | 归档或删除（D-1） | 图表能力迁入 `src/charts.js`：内联 SVG 迷你图 + 按需离线 UMD ECharts 双轨；`src/ui/` 不保留图表包装件 | BI/驾驶舱图表经 `src/charts.js` 渲染 |
| `templates/prototype/src/shared/Forbidden.jsx` | React 403 视图 | 归档或删除（D-1） | 403 视图迁入 `src/role.js`：无权限路由显示原生 403 页并保留返回入口 | 受限路由 403 实测 |
| `templates/prototype/src/shared/NotFound.jsx` | React 404 视图 | 归档或删除（D-1） | 404 视图迁入 `src/router.js`：未匹配 Hash 显示原生 404 页并保留返回入口 | 未知路由 404 实测 |
| `templates/prototype/src/shared/tabs.js` | 页签状态机（React 侧） | 归档或删除（D-1） | 页签状态机迁入 `src/app.js`，页签规则迁入 `references/guidelines/components/navigation.md`；保留三条行为：最多 8 个页签、`sessionStorage` 刷新恢复、超出时优先淘汰最早的非固定且非当前页签（固定页签与当前页不淘汰） | 刷新后页签恢复；打开第 9 个页签时最早非固定页签被淘汰 |
| `templates/prototype/src/shared/devcheck.js` | 12 项 DOM 自检 | 重写 | `src/devcheck.js`：保留 `page-anchor`、`ops`、`fields`、`primary-button`、`hardcode-color`、`horizontal-overflow`、`empty-value`、`table-header-wrap`、`placeholder-title`、`device-explain`、原生 `alert`/`confirm` 拦截，新增 `role-switch` 与 `dialog-frame`；新选择器写死为 `fields` → `input[data-field], select[data-field], textarea[data-field], [data-field-kind="input"][data-field]`、`primary-button` → `button[data-tone="primary"], [data-variant="primary"]`、`device-explain` → `[data-page-action-bar], [data-action-bar]`、`primary-title` → 按 D-4 与 `[data-shell]` 形态判定；`font-size` 改读 `tokens.css` `--text-*` 动态变量集合 | 正向注入 2 个主按钮、1 个空字段、1 段研发解释文字时各报 1 条告警 |
| `templates/prototype/src/shared/useHashRoute.js` | Hash 路由 hook | 替换 | `src/router.js`：解析 `#/path?query`、同路径 query 更新、404 兜底、`setLeaveChecker(fn)` | 同路径换 query 重渲染且离页守卫生效 |
| `templates/prototype/src/routes.jsx` | 路由注册表（JSX） | 替换 | `src/routes.js`：`{ path, title, page, mode, shell, menu, module, parent, roles, pinned }`，`page` 为页面模块名，`mode` 为 `operate|bi|cockpit` | 一致性检查与巡检可解析全部字段 |
| `templates/prototype/src/workflow.js` | 状态机配置 | 保留并改注释 | 数据形状不变：`workflows = { key: { label, states, actions } }`（保留 `confirm`、`successMessage`、`roles`、`from`）；注释改指原生按钮渲染 | 一致性检查解析不变 |
| `templates/prototype/src/project.config.js` | 项目名与页脚 | 保留 | 字段不变：`name`、`shortName`、`copyright`、`homePath` | `document.title` 与 Brand 同步 |
| `templates/prototype/examples/**`（113 文件、6,505,136 字节） | 示例页与独立预览 | 归档或删除（D-1） | 能力迁入 `references/prototype-page-types.md`（覆盖三场景页型）与 `references/guidelines/components/` 正误示例；不再交付整页示例 | 新模板无 `examples/` |
| `templates/prototype/.interface-design/system.md` | 原型内第二套视觉源 | 删除替换 | 生成前唯一风格权威源迁至 `output/design/体验指南/DESIGN.md`，原型侧由 `tokens.css` 落实变量 | `rg "interface-design"` 活动目录 0 命中 |
| `templates/prototype/mark/mark.js`（880 行） | Radix Portal 与 `#root` 假设 | 重写适配 | `#app [data-page]`、`input/select/textarea/[data-field-kind="input"]` 选择器与 `field` 排除、`dialog[open]` 遮罩与收窄、`MutationObserver` 增 `open/hidden/data-mark-scope`、裁剪容器兼容 `table, [data-table-scroll], dialog[open], [role=dialog]` | 夹具验证 `<input>`、`<dialog>`、第 4 段消歧与双态 |
| `templates/prototype/mark/mark.css`（377 行） | 角标与面板样式 | 重写 | 变量化跟随 `tokens.css`（浅色与深色驾驶舱均高可读）；z-index 分层不变 | 浅色页与深色驾驶舱页角标均清晰可读 |
| `templates/prototype/mark/notes.md` | 模板空标注 | 保留 | 格式不变（`# 页面名` + `## 编号 控件名 类型 [区块名]`） | 机械抽取输出可直接写入 |
| `templates/prototype/原型工具.bat`（111 行） | 本地预览 + Cloudflare 上传 | 保留微调 | 第 51 行 `mime` 表移除 `.jsx`、补充 `.mjs`（`.woff2` 已存在）；保留两入口与第 84 行 `robocopy /XF` 排除项 | 双击起本地服务且 `.mjs` MIME 正确；上传目录无工具文件 |
| `templates/prototype/README.md` | 面向 AI 的目录说明 | 重写 | 新目录表（含 `tokens.css`、`src/base.css`、`src/charts.js`、按需 `assets/echarts.min.js` 的 UMD 加载说明、4 种壳层、页签三条规则、`[data-role-switch]`/`[data-role-option]`、弹层 `data-dialog-*` 及不可 `file://` 打开提示）；不列已删除的 `public/logo.png` | README 与实际模板目录逐项一致 |
| `templates/prototype/public/favicon.svg`、`.gitignore` | 图标与忽略规则 | 保留 | 无增量 | 文件存在 |
| `templates/prototype/public/logo.png` | 项目 Logo 占位图，当前无任何引用 | 删除（无增量内容） | 无增量内容；项目如需 Logo，按选定 `DESIGN.md` 生成 `[data-brand]` 内联 SVG 或新图，不复用旧占位图；`README.md` 目录表同步不列该文件 | `rg "logo\.png"` 活动模板 0 命中 |
| *(新增)* `templates/prototype-addons/charts/` | 按需单文件离线 ECharts | 新增 | 提取自 `prototype-runtime-builder/node_modules/echarts/dist/echarts.min.js`（v6.1.0，Apache-2.0）+ `LICENSE` + `NOTICE` + `README.md`；README 记录 echarts@6.1.0、上游地址、1,121,883 字节、sha256、提取命令与许可证/归属声明位置；仅含 BI/驾驶舱图表项目按需复制到 `output/prototype/assets/echarts.min.js` | 普通后台不含此文件；BI/驾驶舱页离线渲染零 CDN |

#### 4.4.2 运行时构建链

| 旧文件或目录 | 现状 | 处置 | 唯一增量去向或替代条款 | 验证方式 |
|---|---|---|---|---|
| `scripts/prototype-runtime-builder/build.mjs` | esbuild 打包 `runtime.js` | 归档或删除（D-1） | 纯原生零构建，不再打包运行时 | `rg "prototype-runtime-builder"` 活动目录 0 命中 |
| `scripts/prototype-runtime-builder/src/runtime-entry.jsx` | 运行时入口 | 归档或删除（D-1） | 能力由原生浏览器 API + 按需 `echarts.min.js` 承担 | 同上 |
| `scripts/prototype-runtime-builder/{package.json,package-lock.json,.gitignore}` | 构建依赖 | 归档或删除（D-1） | 仓库不再维护原型构建链 | `rg "esbuild"` 仅在历史/归档目录命中 |
| `scripts/prototype-runtime-builder/node_modules/`（未进版本库） | 本地依赖（含 `echarts` 6.1.0） | 先提取 ECharts 再清理 | `echarts/dist/echarts.min.js` + `LICENSE` + `NOTICE` 迁至 `templates/prototype-addons/charts/`；其余删除 | 提取后校验 `Test-Path` 为 False |

#### 4.4.3 规范文件 `references/`

| 旧文件或章节 | 现状 | 处置 | 唯一增量去向或替代条款 | 验证方式 |
|---|---|---|---|---|
| `references/prototype-visual-spec.md` 全文（48 行） | 字号/间距/圆角/壳层/页签/表格边距/重建要求 | 替代并归档/删除（D-1） | 规则分层与冲突裁决迁入 `guidelines/Guidelines.md`；数值规范迁入 `guidelines/foundations/design-md-spec.md` 与 3 套预设 + `tokens.css`；壳层与页签迁入 `guidelines/components/navigation.md`（含三条页签行为：最多 8 个、`sessionStorage` 刷新恢复、超出时优先淘汰最早的非固定且非当前页签）；表格边距迁入 `guidelines/components/data-and-charts.md`；验收边界迁入 `guidelines/components/polish-and-review.md`；第 48 行重建命令删除；旧「18px 仅弹窗」正式废除 | `rg "prototype-visual-spec"` 活动目录 0 命中 |
| `references/prototype-visual-craft.md:13-25`「页面设计判断」四项 | 场景/骨架/区块分配/动作 | 迁入升级 | 迁入 `templates/design-experience-layout.md`（`页面布局方案.md` 必填行）与 `guidelines/composition/layout.md`（新增界面模式与非对称配比） | 布局方案模板覆盖全部四类信息并增三场景 |
| `references/prototype-visual-craft.md:27-30`「层级」 | 一屏一焦点、字号差 ≤1 档、字重 ≤3 | 迁入升级 | 迁入 `guidelines/composition/hierarchy.md`：正式废除「≤1 档」刚性上限，新增「至少两条层级向量同向」「跳档或字重/颜色/间距补偿」「大数字对比与看板一屏一问」 | 短卡含完整上下限与三场景口径 |
| `references/prototype-visual-craft.md:32-35`「密度」 | 区块间距 > 块内间距、间距档位、表格行高、不套卡片 | 迁入升级 | 间距与分组阶梯迁入 `guidelines/composition/layout.md` 与 `surfaces.md`（升级为「组间 ≥ 组内 2 倍」「三级分组阶梯」「禁相邻双硬分隔」「亮度差浅色 ≤7%/深色 ≤12% 且 Hero/驾驶舱主区豁免」）；表格行高与合并列迁入 `guidelines/components/data-and-charts.md` | 判据均可量化计算 |
| `references/prototype-visual-craft.md:37-42`「状态」 | 交互态与数据态 | 迁入 | 迁入 `guidelines/components/polish-and-review.md`「全状态覆盖」与「极值字符串压测」 | 短卡含全状态与极值压测表 |
| `references/prototype-visual-craft.md:44-50`「判定」 | 静态打磨、焦点计数、不写死颜色 | 迁入升级 | 迁入 `guidelines/components/polish-and-review.md`（升级为「证据表 + 最便宜修法 + 变更三态」审查纪律）与 `guidelines/Guidelines.md` 硬约束 | Review 契约直接引用 |
| `references/prototype-page-types.md` 全文（31 行） | 7 类业务页 + 公共页组件组合表、`examples/` 引用、一级页禁标题 | 重写升级 | 升级为「三场景 × 页型 → 版面与图表策略」（操作型：查询表/轻工具栏表/批量表/多步表单/配置分组表单/审核与档案详情；分析型 BI：联动筛选报表/指标卡矩阵+交互图；态势型驾驶舱：无侧栏大屏+局部深色覆写；公共页）；删除 `examples/` 与组件英文名；一级页标题按 D-4 口径写清 | 无 shadcn/示例引用，覆盖三场景 |
| `references/prototype-writing.md` 全文（64 行） | React 工程、锁定壳层、39 项组件导出、lucide-react、禁止手写锚点 | 彻底重写 | 改为纯原生轻原型目录、可定制区与薄基建区、生成前 `DESIGN.md` → `tokens.css` + `src/charts.js` 与页面样式落实规范、页面 ES 模块写法、`routes.js`/`workflow.js`/`role.js` 契约、按需离线 ECharts 边界、原生手写 DOM 锚点契约（同 `[data-mark-scope]` 内唯一）与 `devcheck.js` 规则 | 无 React/`lucide-react`/`vendor` 引用 |
| `references/prototype-mark-injection.md:51-56, 170-188, 246` | 依赖旧组件与 Radix Portal | 重写适配 | 锚点分类与选择器改为原生 HTML 属性（含 `<input>` 同级匹配、`dialog[open]`、`[hidden]` 页签、`[data-table-scroll]`）；保留第 246 行零外部 CDN 禁令并注明同样适用原生模板与离线 ECharts | 无旧组件名与 Radix Portal 描述 |
| `references/design-sources/ant-design-official/**`（7 个文件） | AntD 6 规范源 | 归档或删除（D-1/D-2） | 不再作为活动规范；未来若重启 AntD 路线可从归档恢复 | 活动目录 `rg "ant-design-official"` 0 命中 |
| `references/design-sources/interface-design/{craft-rules,system-template}.md` | 7 条工艺与旧 system 模板 | 归档或删除（D-1） | 7 条工艺分别并入 `guidelines/composition/{layout,hierarchy,surfaces}.md` 与 `components/polish-and-review.md`；模板结构并入 `guidelines/foundations/design-md-spec.md` 与 `templates/design-experience-design-md.md` | 全部条目在新体系可定位 |
| `references/design-sources/interface-design/{README.md,LICENSE}` | 归属说明与 MIT 许可 | 保留 | 保留 MIT 许可；README 注明规则已迁入 `references/guidelines/` | 许可文件存在 |

#### 4.4.4 契约 `contracts/`

| 旧条款 | 现状 | 处置 | 唯一增量去向或替代条款 | 验证方式 |
|---|---|---|---|---|
| `prototype-review-checklist.md:5-14`「规则分层与判定口径」 | 写 `.interface-design/system.md` 与旧三层 | 重写 | 对齐 `Guidelines.md` 三层裁决：第一层产品事实与平台契约（不可覆盖）、第二层项目 `output/design/体验指南/DESIGN.md`（生成前风格权威，胜过通用 craft）、第三层通用 `guidelines/composition` 与 `页面布局方案.md` | 无 `system.md`，裁决口径唯一 |
| 第 11 项（第 29 行）零构建工程完整 | 要求 `vendor/runtime.js`、`babel.min.js`、`routes.jsx` | 重写 | 改为原生工程完整：`index.html`、`tokens.css`、`src/base.css`、`src/app.js`、`src/routes.js`、`src/workflow.js`、`src/role.js`、`原型工具.bat`（含 BI/驾驶舱图时核对离线 `assets/echarts.min.js`） | 无 `vendor`/`routes.jsx` |
| 第 13 项（第 31 行）Review 只读边界 | 含 `vendor/` | 改表述 | 改为「Review 不得手工修改 `src/`、`tokens.css`、`index.html` 或其他原型文件」（闭环 R-P1-1） | 无 `vendor/` |
| 第 15 项（第 33 行）四类 DOM 锚点 | `routes.jsx` 且禁止手写 | 反转重写 | 改为 `routes.js` + `src/pages/` 手写业务锚点同名且同 `[data-mark-scope]` 内不重复；`data-page` 禁手写、`src/ui/` 禁锚点 | 与 `prototype-consistency-check.py` 一致 |
| 第 17 项（第 35 行）视觉验收边界 | 引用 `prototype-visual-spec.md` | 改引用 | 改指 `references/guidelines/Guidelines.md`、`components/polish-and-review.md` 与巡检 `visual` 段 | 链接可达 |
| 第 18 项（第 36 行）视觉 token 与色彩合规 | 引用 `system.md` 与 `tokens.js` | 重写 | 改为 `tokens.css` 落实 `DESIGN.md` 数值；业务页面不写 `#hex`/`rgb()`、不引未定义变量、不背离选定 `DESIGN.md` | 无 `system.md`/`tokens.js` |
| 第 19 项（第 37 行）共享 UI 使用与行为契约 | 禁止改壳层、强制 `src/shared/ui/` | 重写 | 改为「`tokens.css`、`src/base.css` 与 `src/pages/` 按选定 `DESIGN.md` 自由定制；薄基建区不破坏路由/角色/状态机/Mark 契约；`src/ui/` 轻组件不含业务锚点」 | 无「锁定壳层」 |
| 第 20 项（第 38 行）空数据与加载态表达 | 引用 `DataStateContext` 与旧视觉规范 | 重写 | 改为原生空态/加载态/错误态（页面内 `[data-state]` 覆盖，空态说明原因与下一步，不混用错误文案，闭环 R-P1-1） | 无 `DataStateContext` |
| 第 21 项（第 39 行）图标与图表统一 | 要求 `lucide-react`、统一 `Chart` | 重写 | 改为选项 1 双轨规范：图标与迷你图用内联 SVG（零外部图标库），BI/驾驶舱交互图用本地离线 `assets/echarts.min.js` + `src/charts.js` 读取 `tokens.css` 色板（零 CDN） | 无 `lucide-react` |
| 第 22 项（第 40 行）筛选形态与组件边界 | 引用 `QueryCard`/`Toolbar`/`Drawer` | 重写 | 改为操作型「≤4 项单行筛选、≥5 项可折叠筛选区」、BI 报表「顶置多维联动筛选条」，弹层操作位不重复 | 无 `QueryCard`/`Toolbar` |
| 第 23 项（第 41 行）跨层运行时契约 | 引用 `useDirtyGuard`/`useFeedback()`/Portal | 重写 | 改为原生 `setLeaveChecker`（覆盖 Hash/页签/角色切换）+ `beforeunload`、`notify()` Toast 与 `<dialog>` 确认（禁原生 `alert`/`confirm`）、Hash `query`、1440 无横向溢出、`<dialog>` 弹层（闭环 R-P0-5/R-P1-1） | 无 `useDirtyGuard`/`useFeedback`/Portal |
| 第 24 项（第 42 行）角色权限与状态机表达 | 引用 `FlowActions`/`showWhenDisallowed` | 重写 | 改为原生状态按钮（无权限不渲染、状态不满足不渲染，需置灰时显式声明；**保留「自定义弹窗未设 `confirm: false` 致双确认」判据**）、角色切换清理无权限页签与 403、数据范围按角色实测（闭环 R-P1-1） | 无 `FlowActions`，保留 `confirm: false` |
| 第 25 项（第 43 行）页面类型结构与官方布局 | 引用 shadcn 官方结构 | 重写 | 改指 `prototype-page-types.md` 新版三场景版面策略与 `页面布局方案.md`（保留分页总条数、空值 `—`、长文本截断、表头不折行） | 无 shadcn |
| 第 26 项（第 44 行）一级页面标题口径 | 一级页一律禁标题 | 按 D-4 调整 | 依 D-4 拍板口径更新（推荐：侧栏+页签形态禁主标题，纯顶部导航与无侧栏驾驶舱允许渲染页面头） | 与 `devcheck.js` 一致 |
| 第 29–32 项（第 47–50 行）焦点、字号、边框、密度 | 只有旧上限与固定 7 档 | 升级重写 | 分别升级为：① 一屏一焦点 + 至少两条层级向量同向 + 变体频率预算；② 字号依 `DESIGN.md` 阶梯（正式废除「18px 仅弹窗」「≤1 档」），相邻层级跳档或字重/颜色/间距补偿 + 中文行高；③ 三级分组阶梯 + 禁相邻双硬分隔 + 常规容器亮度差 ≤7%/≤12%（Hero/驾驶舱主区豁免）；④ 组间 ≥ 组内 2 倍 + 外内边距 ≥ 内边距 + 嵌套圆角公式 + 禁嵌套卡片 | 四项均含可量化下限与三场景口径 |
| 第 33 项（第 51 行）控件状态齐全 | 改引用 | 改引用 | 权威来源改指 `references/guidelines/components/polish-and-review.md` | 链接可达 |
| 第 34 项（第 52 行）`system.md` 一致性 | 要求 `.interface-design/system.md` | 重写 | 改为「`tokens.css`、页面视觉样式及 `src/charts.js` 主题与 `output/design/体验指南/DESIGN.md` 一致，且无第二套视觉定义」 | 无 `system.md` |
| `design-review-checklist.md` 末尾 | 无体验蓝图项 | 新增 1 项 | 新增「37. 体验蓝图完整（按需）」：仅当存在 `体验指南/` 或项目含 Prototype 交付目标时触发；检查 `DESIGN.md` 七段完整、`页面布局方案.md` 每页 `### 页面布局：<页面名>` 与页面清单逐字对应、纯中文业务名；PRD-only 标不适用（闭环 R-P1-2） | 新项可解析且不阻塞 PRD-only |
| `fix-propagation-rules.md:43-50` 传播方向表 | 无体验行 | 新增 1 行 + 原则第 17 条 | 新增「体验蓝图变化（`DESIGN.md` / `页面布局方案.md`）→ 体验指南 → 仅同步 Prototype（按改动范围更新 `tokens.css` 及受影响页面，不要求事后免改页换皮），PRD 保持 `current`」 | 传播表与 `design-set.py` 一致 |
| `context-loading.manifest.json` | 仅 align/design/prd | 扩展 | 新增 `stages.prototype`（`passes: writing/review`、`packs: prototype-core/prototype-writing/prototype-guidelines/prototype-review`、`card_sections` 11 张短卡）；`stages.design` 新增可选 `design-experience` pack；`design-md-spec` 拆为 `design-design-md-spec`（`stage: design`）与 `prototype-design-md-spec`（`stage: prototype`），同指一个文件、marker 各自独立（闭环 R-P1-4、R2-P1-4） | JSON 合法，marker 唯一，`context-pack` 通过 |
| `start-action-matrix.md` | 只列产物状态 | 补 1 句 | 在 Design 存在行补「存在 `体验指南/` 时提示已选定生成前风格 `DESIGN.md`，可直接据此生成原型」 | 文件含该句 |

#### 4.4.5 Skill 旧表述

| 文件与位置 | 旧表述 | 新表述 | 验证方式 |
|---|---|---|---|
| `skills/spm-prototype/SKILL.md:3` description | 「零构建 React 19 + shadcn/Radix」 | 「零构建纯原生三场景轻原型（由生成前 `DESIGN.md` 驱动，支持按需离线图表）」 | `rg "shadcn"` 0 命中 |
| `skills/spm-prototype/SKILL.md:10-12` 运行前提 | React 模板、`vendor/`、一串严禁修改壳层 | 原生轻原型目录、生成前 `DESIGN.md` → `tokens.css` + `src/charts.js` 与页面忠实落实、`src/pages/` 业务编辑源、按需复制 `templates/prototype-addons/charts/echarts.min.js` | 与新模板一致 |
| `skills/spm-prototype/SKILL.md:15-56` 核心规则、组件契约与视觉入口 | 17 个业务组件契约表、68 件详表、旧 7 档字号、禁手写锚点 | 删除 17 件组件契约表；改为按 `context-pack.py --stage prototype --pass writing --card ...` 装载 `references/guidelines/`、先读生成前 `体验指南/DESIGN.md` 与 `页面布局方案.md`、手写 DOM 锚点契约、三场景混用、8 个轻组件清单 | 无 `QueryCard`/`FlowActions`/`system.md` |
| `skills/spm-prototype/SKILL.md:57-64` 执行流程 | 删 `examples/`、改 `.jsx`、写 `system.md` | 走 `stage-context.py` + `context-pack.py`；首次生成按 `DESIGN.md` 一次写出 `tokens.css`、页面样式与按需离线 ECharts；修改原型仅动受影响页面；`record-inputs` 必须登记清单中全部 `type == "guide"` 的 ID | 无 `.jsx`/`vendor` |
| `skills/spm-prototype-review/SKILL.md:3, 10, 17-31` | 「shadcn/Radix 规范执行」、`vendor/`、`routes.jsx`、旧六条专项 | 改为原生轻原型工程检查、读 `context-pack --stage prototype --pass review`、按 `Guidelines.md` 三层裁决与证据表/最便宜修法/变更三态纪律审查、六条专项适配三场景与 `DESIGN.md` 一致性 | 无 `shadcn`/`vendor`/`CardAction`/`lucide-react` |
| `skills/spm-prototype-mark/SKILL.md:11-13, 25, 34-36, 44, 53` | `vendor/`、`routes.jsx`、`.jsx`、Portal | 改为原生 `routes.js`、`src/pages/*.js`、`dialog[open]` 与原生表单选择器；保持零源码侵入与双态交付 | 无 `vendor`/`routes.jsx`/`Portal` |
| `skills/spm-design/SKILL.md:10-25, 72-86, 183-225` | 五项目录无体验层、`commit` 仅 `fact|organization` | 新增按需第六项 `output/design/体验指南/`（`DESIGN.md` 生成前风格输入 + `页面布局方案.md`，PRD-only 可跳过）；按需 `--pack design-experience`；`commit` 补 `experience` 语义说明 | 章节含体验指南与 PRD-only 边界 |
| `skills/spm-design-review/SKILL.md:27-46` | 无体验蓝图审查 | 增加按需检查项 37（仅含体验指南或 Prototype 目标时查完整性、逐页对应与中文名，不查审美） | 检查项可定位 |
| `skills/spm-fix/SKILL.md:13-19, 38-41` | 无体验蓝图分轨；**第 40 行写同步 `.interface-design/system.md`** | 增加「体验蓝图变化（`--semantic experience`）仅同步 Prototype，PRD 保持 `current`」；**第 40 行改为「体验指南变化时同步 `output/prototype/tokens.css` 与受影响页面，不改 PRD」**（闭环 R-P1-1） | 无 `.interface-design/system.md` |
| `skills/spm-prd/SKILL.md:8` | 未声明体验指南边界 | 补一句「`output/design/体验指南/`（`GUI-*`）仅服务原型，不是 PRD 事实源，PRD 不读取也不登记为输入」 | 文件含该句 |
| `skills/spm-start/SKILL.md:17` | 未提体验状态 | 补一句「存在 `体验指南/` 时在原型可用动作旁提示已选定生成前 `DESIGN.md` 风格」 | 文件含该句 |

#### 4.4.6 对外说明与版本记录

| 文件与位置 | 旧表述 | 新表述 | 验证方式 |
|---|---|---|---|
| `README.md:38-39, 96, 108` | React 19 + shadcn/Radix 交互原型 | 纯原生三场景轻原型（Figma 三层指南 + 生成前 `DESIGN.md` 风格驱动 + 按需离线 ECharts） | 无 `shadcn`/`React` 原型表述 |
| `USAGE.md:235, 243-244, 279` | `.jsx` 加载入口、`vendor/` 预打包、React + shadcn | 纯原生轻原型、生成前 `DESIGN.md` 驱动 `tokens.css` 与页面样式、按需 `assets/echarts.min.js`、不可直接 `file://` 打开须走 `原型工具.bat`、Mark 原生选择器 | 无 `vendor`/`shadcn` |
| `UPGRADE-V2.md:36, 39, 109` | React 18 + AntD 6 / `vendor/runtime.js`，未提体验指南升级步骤 | 纯原生三场景轻原型（仅保留一句历史说明「2.2.0 前曾采用 React 预打包运行时」）；新增「存量项目加入 `体验指南/` 后须先执行 `design-index.py compile` 重编译索引」说明 | 无现行 `vendor` 描述；含重编译说明 |
| `docs/iterations/version-history.md:24` | `2.2.0`「原型 AntD 13 类页面库迁移」 | `2.2.0`「Figma 三层视觉指南 + 生成前 DESIGN.md 驱动 + 三场景原生轻原型重构」（AntD 转 `2.3.0` 候选，依 D-2） | 行内容与计划一致 |

#### 4.4.7 测试夹具与校验脚本

| 文件与位置 | 旧依赖 / 缺口 | 处置 | 验证方式 |
|---|---|---|---|
| `test-design-index.py:277-287` | `OrderPage.jsx`、`routes.jsx` | 改为 `pages/order.js` + `routes.js`；补测含 `guide` 时 `experience` 顶层汇总且不破坏既有 `summary` 键；新增「旧索引 + 新增 `guide` → 重编译后通过」用例 | 测试通过 |
| `test-modeling-defects.py:292-299, 381-387` | `routes.jsx` | 改为 `routes.js` | 测试通过 |
| `test-prototype-consistency-check.py`（6 处） | `routes.jsx`、`.jsx`、`src/modules/`、`manual_dom_anchor` | 改为 `routes.js`、`src/pages/*.js`、原生手写锚点反转断言（含模板字符串、`${...}` 跳过、同 scope 唯一、跨 scope 允许） | 测试通过 |
| `test-prototype-mark-notes.py`（4 处） | `src/modules/*.jsx`、页面映射只看 `routes.js` | 改为 `src/pages/*.js`；补测 `title → route.page → src/pages/<page>.js` 映射链，未归属条目的来源链接指向页面模块而非 `routes.js` | 测试通过 |
| `test-design-set.py` | 缺少 `guide`/`GUI`/`experience` 测试（闭环 R-P1-7、R2-P2-2） | **T-1 同步新增**：`guide` 登记与 `MAP_ID_RE`、非 `guide` 依赖 `GUI` 阻断、混改 `--semantic experience` 退出码 2 阻断、PRD `record-inputs` 拒 `GUI`、`--artifact prototype` 漏登任一 `type == "guide"` ID 时失败（正例：全部 `guide` ID 通过；反例：漏一个或项目无 `guide` 时不强制）、合法 `experience` 提交后 PRD `current` / Prototype `affected` | 测试通过 |
| `test-shitpm-regression.py:29-45, 111-143` | 废弃清单与 4 个直接回归脚本 | 增补本轮废弃文件至 `RETIRED_DOCS`；`DIRECT_REGRESSION_SCRIPTS` 增加 `test-native-prototype.py`；保留工具清单补 `prototype-inspect.mjs` 与 `context-pack.py` | 测试通过 |
| `test-resource-integrity.py:24-78` | 只认 `md|json|html|py` 后缀、只扫描顶层 `*.md`（闭环 R-P2-2） | 扩展路径正则后缀覆盖 `css|js|mjs|bat|svg`；Markdown 链接与目录检查覆盖 `references/guidelines/**/*.md`；归档目录 `docs/archive/` 不纳入活动引用扫描 | 新三层指南全部纳入校验并通过 |
| `test-context-loading.py:119-128` | 只测 `design`/`prd` | 新增 `prototype` 阶段 `writing`/`review` passes、11 张 `card_sections` 按需装载、`design-experience` 可选 pack 用例；同时验证 `--stage design --pack design-experience --dry-run` 与 `--stage prototype --pass writing --card prototype-design-md-spec --dry-run` 均成功，且两个 section ID 的 `stage` 校验互不串台 | 测试通过 |
| `test-native-prototype.py`（新增） | 无原生三场景回归测试 | T-4 新增：跑通 3 场景夹具三脚本 + 全量缺陷注入（缺锚点、同 scope 重复锚点、手写 `data-page`、`src/ui/` 锚点、未知页/状态/操作、旧 `routes.jsx` 阻断、48px 与分栏不报、65px 仍报、52px 属非档位只进 `visual` 不进 `issues`、横向溢出、删除 `data-role-switch`、页脚压住内容、同一操作栏两按钮错行、弹层横向溢出）+ `devcheck.js` 正向注入（2 个主按钮、1 个空字段、1 段研发解释文字各报 1 条）+ 页签刷新恢复/第 9 个淘汰 + 无图表副本不含 `echarts.min.js` 断言 | 测试通过 |
| `test-context-runtime.py`、`test-anti-hallucination.py`、`test-phase7-scenarios.py`、`test-prd-consistency-semantics.py`、`test-prd-simplification.py`、`test-prd-style-lint.py` | 与原型模板无耦合 | 全量回归，不改 | 测试通过 |

---

## 5. 用户必须决策的事项

> 仅保留真正影响产品形态、资产处置与版本治理的 5 项高影响决策（原草稿中的清单 JSON 字段名与手写锚点实现细节已收回第 4 节工程设计，不再占用主人决策）。

| ID | 决策问题 | 为什么阻塞 | 选项及取舍 | 影响层 | 影响范围 | 当前状态 |
|---|---|---|---|---|---|---|
| **D-1** | 旧 React/shadcn 模板（12.98MB）、`prototype-runtime-builder/` 与 AntD 规范源如何处置 | 决定 T-2/T-3 资产清理方式与可回退性；未拍板前不得执行不可逆归档或删除 | **A（推荐）**：移入 `docs/archive/prototype-react-shadcn/` 保留一版可回退（校验脚本与 `rg` 搜索排除 `docs/archive/`）；**B**：工作区直接删除，仅靠 Git 历史回溯（仓库最轻）；**C**：原位停用（易误引用，不推荐） | 模板层 + 规范层 | `templates/prototype/`、`scripts/prototype-runtime-builder/`、`references/design-sources/ant-design-official/` | 已决策：A（主人 2026-12-08 确认） |
| **D-2** | `2.2.0` 是否正式取代 `version-history.md` 第 24 行的原 AntD 迁移草案 | 决定版本号归属与排期；不拍板版本历史与本计划直接冲突 | **A（推荐）**：`2.2.0` 正式改为本迭代，AntD 迁移转 `2.3.0` 候选；**B**：保留 AntD 为 `2.2.0`，本迭代改号 `2.3.0`；**C**：永久取消 AntD 迁移 | 治理层 | `docs/iterations/version-history.md` | 已决策：A（主人 2026-12-08 确认） |
| **D-3** | 体验蓝图（`DESIGN.md` + `页面布局方案.md`）在 `PRD-only`、`simple`、`full` 下的触发与深度策略 | 决定纯 PRD 项目是否零负担，以及 `spm-design` 的分支与 `design-review-checklist` 触发口径 | **A（推荐）**：`PRD-only` 项目完全跳过体验蓝图；含 Prototype 目标时 `simple` 写 `DESIGN.md` + 10 行紧凑布局方案，`full` 写完整 `DESIGN.md` + 15 行布局方案与 ASCII 线框；**B**：含 Prototype 时仅 `full` 写布局方案，`simple` 只写 `DESIGN.md`（省 token 但简单项目跨页仍可能漂移）；**C**：无论是否做原型均强制写完整版（违背降本目标，不推荐） | 规范层 + 实现层 | `skills/spm-design/SKILL.md`、`contracts/design-review-checklist.md`、`templates/design-experience-*.md` | 已决策：A（主人 2026-12-08 确认） |
| **D-4** | 一级页面主标题与四类导航壳层的默认口径 | V2 现行规范与 `devcheck.js` 硬禁一级页渲染标题，但新架构引入「顶部导航」与「无侧栏全屏驾驶舱」，无侧栏/页签时页面缺少标题承接位 | **A（推荐）**：有侧栏+页签形态（单侧栏 / 顶栏系统切换+侧栏）一级页继续禁主标题以保紧凑；纯顶部导航与无侧栏全屏驾驶舱允许渲染页面标题头；**B**：全形态放开一级页渲染标题头（类似 `colleague.html`）；**C**：全形态维持一级页一律禁主标题 | 规范层 + 实现层 | `references/prototype-page-types.md`、`contracts/prototype-review-checklist.md`（第 26 项）、`templates/prototype/src/devcheck.js`、`scripts/prototype-inspect.mjs` | 已决策：A（主人 2026-12-08 确认） |
| **D-5** | 存量旧版（2.1.x React/shadcn `routes.jsx`）原型项目的升级边界 | `2.2.0` 落地后脚本改为面向原生 `routes.js` + `src/pages/`；需明确旧项目如何处理 | **A（推荐）**：`2.2.0` 仅面向新建原生原型；检查与巡检脚本检测到旧 `routes.jsx` + `vendor/runtime.js` 时报错退出并提示「属 2.1.x 旧模板项目，需人工决定迁移或沿用旧版本分支」（边界清晰、零双栈包袱）；**B**：脚本短期双兼容 `.jsx` 与 `.js`（增加长期维护成本，不推荐） | 实现层 + 规范层 | `scripts/python/prototype-consistency-check.py`、`scripts/prototype-inspect.mjs`、`UPGRADE-V2.md` | 已决策：A（主人 2026-12-08 确认） |

---

## 6. 执行顺序

| 步骤 | 前置条件 | 层级 | 动作 | 修改范围 | 交付物 | 完成判据 | 失败后的动作 |
|---|---|---|---|---|---|---|---|
| **T-0** | D-1～D-5 全部拍板 | 证据 + 治理 | 核对分支与基线；全量运行 14 个 `test-*.py` 保存退出码与输出快照；改写 `version-history.md` 第 24 行；确认工作目录 `D:/work/tmp/shitpm-v2-2.2.0-exec/` | `docs/iterations/version-history.md`、`D:/work/tmp/shitpm-v2-2.2.0-exec/baseline-tests.txt` | 基线快照、版本历史更新 | 14 项测试基线退出码留证；`version-history.md` 一致；工作区无意外改动 | 停止，复核基线与 D-2 |
| **T-1** | T-0 完成 | 规范 + 实现 | 建 `templates/design-experience-{design-md,layout}.md`；改 `design-set.py`、`design-set.schema.json`、`design-index.py`、`stage-context.py`；同步 `fix-propagation-rules.md`、`design-review-checklist.md`、`start-action-matrix.md` 与 5 个 Design 侧 Skill（含 `spm-fix/SKILL.md:40`）；扩充 `test-design-set.py` 与 `test-design-index.py` | 第 4.1/4.2 节 Design 侧文件与对应单测 | 体验蓝图两模板、强类型分轨脚本与单测 | `design-set.py` 混改 `--semantic experience` 退出 2、PRD 拒 `GUI`、非 `guide` 依赖 `GUI` 阻断；`design-index.py` 非阻断输出 `experience` 且不破 `summary`；`test-design-set.py` 与 `test-design-index.py` 绿 | 停止，修隔离漏洞后再继续 |
| **T-2** | T-1 完成 | 规范 + 实现 | 建立 `references/guidelines/` 三层体系（`Guidelines.md` + `foundations/` 4 件含 3 预设 + `composition/` 3 件 + `components/` 4 件）；同步更新 `context-loading.manifest.json`（含 `stages.prototype` passes & 11 张 `card_sections`、`design-experience` 可选 pack、`design-design-md-spec`/`prototype-design-md-spec` 分阶段 ID）与 `context-pack.py`、`stage-context.py` 读取集合；全项重写 `prototype-review-checklist.md`（规则分层 + 19 项：第 11、13、15、17–26、29–34 项）；按 D-1 归档/删除旧视觉两文件与旧规范源；更新 `test-resource-integrity.py` 与 `test-context-loading.py` | `references/guidelines/**`、`contracts/{context-loading.manifest.json,prototype-review-checklist.md}`、`scripts/python/{context-pack.py,stage-context.py,test-resource-integrity.py,test-context-loading.py}` | 12 份指南文件、按需装载配置、characters 对照记录 | `test-resource-integrity.py` 与 `test-context-loading.py` 通过；`--stage design --pack design-experience --dry-run` 与 `--stage prototype --pass writing --card ... --dry-run` 均成功且单页 characters 不高于旧全量视觉基线；旧视觉词活动目录 0 命中 | 保留证据停止，修 marker 或冲突条款 |
| **T-3** | T-2 完成 | 模板 + 规范 + 夹具 | 先提取 `echarts.min.js`（v6.1.0）+ `LICENSE` + `NOTICE` 至 `templates/prototype-addons/charts/` 并写 README，再按 D-1 处置旧模板与构建链；新建纯原生 `templates/prototype/`（含 `tokens.css`、`src/base.css`、`src/charts.js`、4 壳层 `shell.js`、离页守卫 `router.js`、页签状态机 `app.js`、角色属性 `role.js`、Toast+`<dialog>` `src/ui/`、新版 `devcheck.js`、四处适配后的 `mark.js`、`file://` 提示、`原型工具.bat`）；重写 3 个原型 Skill、3 份原型规范与 3 份对外文档；**构建由生成前 `DESIGN.md` 驱动的 3 场景同仓静态夹具并完成浏览器与离线 ECharts 主题联动实测** | `templates/prototype/**`、`templates/prototype-addons/charts/**`、`skills/spm-prototype*/SKILL.md`、`references/prototype-{writing,page-types,mark-injection}.md`、`{README,USAGE,UPGRADE-V2}.md`、`D:/work/tmp/shitpm-v2-2.2.0-exec/fixture-native/` | 新模板、离线图表插件、3 场景夹具与浏览器截图证据 | 新基础模板零 `.jsx`/零 `vendor`/零 CDN；3 场景页（操作/BI/深色驾驶舱）忠实落实生成前 `DESIGN.md` 且离线 ECharts 浅/深色主题联动正常、console 零 error；Network 命中 `output/prototype/assets/echarts.min.js`；`原型工具.bat` 对 `.mjs`/`.js` MIME 正确；页签刷新恢复与第 9 个淘汰；离页守卫、Mark 双态、`file://` 提示与无图表零 ECharts 体积实测通过 | 停止，回到 T-2/T-3 修模板或规范 |
| **T-4** | T-3 完成 | 实现 + 测试 | 全面适配 `prototype-consistency-check.py`、`prototype-mark-notes.py`、`prototype-inspect.mjs`（去 Babel/`#root`/Tailwind、修分栏与 48px、增 5 项分模式 `visual` 测量）；修改 4 个 `.jsx` 耦合测试与 `test-shitpm-regression.py`；新增 `test-native-prototype.py`（3 场景三脚本 + 全量缺陷注入 + 无图表副本断言）；全量跑 15 个测试并在夹具跑两次巡检验证稳定性 | 3 个确定性脚本 + 6 个测试文件 + 全量 15 个测试 | 适配后脚本、15 个测试输出、缺陷注入记录、两次 `visual` 稳定性对照 | 15 个测试全绿；夹具三脚本退出 0；48px 与左右分栏不报、65px 仍报（进 `issues`）、52px 属非档位只进 `visual`；全量缺陷注入命中；两次 `visual` 数值差异 ≤5% | 标记部分完成并列失败项，不降低验收门槛 |
| **T-5** | T-4 完成 | 收口 | 撰写双读者 `iteration-note-2.2.0.md` 与三层 `execution-report.md`；回填 `version-history.md` 状态；最终核对四处版本号/状态/链接一致与 `git status` | `docs/iterations/2.2.0/{iteration-note-2.2.0.md,execution-report.md}`、`docs/iterations/version-history.md` | 交付三件套 | 四处元数据完全一致；三层验收均有实证与负面边界声明；工作区干净无越界文件 | 保持部分完成状态，不宣布完成 |

---

## 7. 每步完成判据

### 7.1 步骤判据

#### T-0｜基线与治理

- **输入**：`D:/work/ShitPM` 当前工作区、D-1～D-5 拍板结论、`docs/iterations/version-history.md`。
- **动作**：核对分支与 HEAD；运行全部 14 个 `scripts/python/test-*.py` 并保存退出码与输出摘要至 `D:/work/tmp/shitpm-v2-2.2.0-exec/baseline-tests.txt`；依 D-2 改写 `version-history.md` 第 24 行。
- **必须留下的证据**：`baseline-tests.txt`、`git status --porcelain=v1`、`version-history.md` diff。
- **完成判据**：
  - 14 个既有测试退出码全部记录且基线状态清楚。
  - `version-history.md` 第 24 行更新为本迭代内容与备注。
  - 工作区无基线之外的意外改动。
- **不能据此宣布的结论**：不能据此宣布规范、脚本或模板改动成立。

#### T-1｜Design 体验蓝图层与强类型分轨

- **输入**：T-0 基线、D-3 结论、`schemas/design-set.schema.json`、`design-set.py`、`design-index.py`、`stage-context.py`、`fix-propagation-rules.md`、5 个 Design 侧 Skill。
- **动作**：
  1. 新增 `templates/design-experience-design-md.md`（七段必填，写明生成前风格输入定位、3 套预设指引与局部模式覆写段）与 `templates/design-experience-layout.md`（每页固定 `### 页面布局：<页面名>`，写明模式/壳层/唯一焦点/动线/非对称配比/表面阶梯/图表策略/信息合并 + 对齐 ASCII 线框图）。
  2. 同步 `schemas/design-set.schema.json` 与 `design-set.py`：`VALID_TYPES` 增 `guide`、`ID_RE`/`MAP_ID_RE`/Schema 四处正则增 `GUI`、`check_manifest` 硬禁非 `guide` 依赖 `GUI-*`、`--semantic experience` 硬校验全事务均为 `guide`（否则退出码 2）、合法 `experience` 仅将含对应 `GUI-*` 的 Prototype 标 `affected`、`record-inputs --artifact prd` 拒 `GUI-*`、`--artifact prototype` 在有 `guide` 时校验 `--inputs` 包含清单中全部 `type == "guide"` 的 ID（无 `guide` 文件时不强制）。
  3. 同步 `design-index.py`：`VALID_TYPES` 增 `guide`，解析 `### 页面布局：<页面名>` 写入顶层非阻断 `experience` 对象，不动 `errors` 与既有 `summary` 键；存量项目新增 `体验指南/` 后必须先执行 `python scripts/python/design-index.py compile` 重编译索引，再跑一致性检查，避免旧索引缺 `experience` 键导致退出 2。
  4. 同步 `stage-context.py`：`design_change_status()` 按 `active.json` 文件 ID 前缀确定性输出 `kind: "experience" | "business_or_organization"`。
  5. 更新 `fix-propagation-rules.md`、`design-review-checklist.md`（末尾增按需检查项 37）、`start-action-matrix.md`、`templates/design-map.md` 与 5 个 Design 侧 Skill（含 `skills/spm-fix/SKILL.md:40` 去除 `.interface-design/system.md`）。
  6. 在 `test-design-set.py` 与 `test-design-index.py` 补齐全部正反向单测并运行；`test-design-index.py` 增加「旧索引 + 新增 `guide` → 重编译后通过」用例，并在 `UPGRADE-V2.md` 写明存量项目重编译步骤。
- **必须留下的证据**：`python -m py_compile` 输出、`test-design-set.py` 与 `test-design-index.py` 通过输出（含混改 `experience` 退出 2、PRD 拒 `GUI`、非 `guide` 依赖 `GUI` 阻断、合法 `experience` 后 PRD `current`/Prototype `affected` 的原始 JSON、旧索引重编译前后对照）。
- **完成判据**：
  - 上述 4 类隔离约束全部由确定性单测证真；PRD-only 项目在 `design-index.py` 与 `design-set.py` 上零额外错误、零字段破坏；旧索引 + 新增 `guide` 在重编译后通过。
  - `skills/spm-fix/SKILL.md` 不再出现 `.interface-design/system.md`。
  - 两份体验模板除 `DESIGN.md` 文件名外，所有标题、表头、示例均为纯中文业务名。
- **不能据此宣布的结论**：不能据此宣布视觉规则按需装载生效或原生原型可用。

#### T-2｜Figma 三层视觉指南、按需装载与检查清单重写

- **输入**：T-1 完成、四份调研报告、`contracts/context-loading.manifest.json`、`context-pack.py`、`prototype-review-checklist.md`。
- **动作**：
  1. 创建 `references/guidelines/` 12 份文件：`Guidelines.md` 总入口（含冲突裁决铁律与路由表）；`foundations/{design-md-spec,preset-enterprise-light,preset-minimal-workbench,preset-cockpit-dark}.md`；`composition/{layout,hierarchy,surfaces}.md`；`components/{navigation,actions-and-forms,data-and-charts,polish-and-review}.md`。每条规则统一按「情境 → 做什么 → 避免什么 → 为什么」写，并覆盖三场景分轨与豁免口径（废除 18px/≤1 档僵硬上限；明确 Hero 与驾驶舱主区豁免 7%/12% 亮度差）。
  2. 更新 `contracts/context-loading.manifest.json`、`scripts/python/context-pack.py`（`--stage` 增 `prototype`）与 `scripts/python/stage-context.py`（更新 `MINIMAL_READ_SET["prototype"]` 与 `["prototype-review"]`）：定义 `stages.prototype` 的 `writing`/`review` passes 与 11 张 `card_sections` 短卡，以及 `stages.design` 的可选 `design-experience` pack；`design-md-spec` 拆为 `design-design-md-spec`（`stage: design`）与 `prototype-design-md-spec`（`stage: prototype`），同指 `references/guidelines/foundations/design-md-spec.md`、marker 各自独立，避免跨阶段复用触发 `context-pack.py` 的阶段隔离报错；`components/data-and-charts.md` 写死 UMD 加载路径与 `globalThis.echarts` 读取方式。
  3. 全面重写 `contracts/prototype-review-checklist.md`：规则分层 + 第 11、13、15、17–26、29–34 项（合计 19 项，第 26 项依 D-4；保留第 24 项 `confirm: false` 规则）。
  4. 按 D-1 归档或删除旧 `prototype-visual-{spec,craft}.md`、`references/design-sources/ant-design-official/**`、`references/design-sources/interface-design/{craft-rules,system-template}.md`（保留 MIT `LICENSE`）。
  5. 更新并运行 `test-resource-integrity.py` 与 `test-context-loading.py`。
- **必须留下的证据**：12 份指南文件清单与 marker 列表、`test-resource-integrity.py` / `test-context-loading.py` 输出、`context-pack.py --stage design --pack design-experience --dry-run` 与 `--stage prototype --pass writing --card layout --card hierarchy --dry-run` 的原始输出及 `characters` 对照记录（旧基线固定为 `prototype-visual-spec.md` 2,637 + `prototype-visual-craft.md` 1,491 = 4,128 字符，按 `python -c "from pathlib import Path; fs=['references/prototype-visual-spec.md','references/prototype-visual-craft.md']; print(sum(len(Path(f).read_text(encoding='utf-8')) for f in fs))"` 复核；若含 `prototype-writing.md` 则基线 8,746 字符）、旧词检索输出。
- **完成判据**：
  - 12 份指南无重复判据，`Guidelines.md` 仅做路由与裁决。
  - `test-resource-integrity.py` 与 `test-context-loading.py` 全绿；`--stage design --pack design-experience --dry-run` 与 `--stage prototype --pass writing --card ... --dry-run` 均成功；单页按需 `--card` 装载 `characters` 不高于旧全量视觉规则基线（`prototype-visual-spec.md` + `prototype-visual-craft.md` = 4,128 字符；含 `prototype-writing.md` 时为 8,746 字符），或给出实测差异说明。
  - `rg "prototype-visual-spec|prototype-visual-craft|ant-design-official|interface-design/craft-rules|DataStateContext|useDirtyGuard|useFeedback"` 在活动规范与契约目录 0 命中（排除 `docs/archive/` 与历史目录）。
- **不能据此宣布的结论**：不能据此宣布原型模板或检查脚本已适配新规范。

#### T-3｜纯原生轻原型模板、离线图表插件、Mark 适配与三场景夹具实测

- **输入**：T-2 完成、D-1/D-4 结论、`templates/prototype/` 旧模板、`scripts/prototype-runtime-builder/node_modules/echarts/dist/echarts.min.js`。
- **动作**：
  1. 先从 `scripts/prototype-runtime-builder/node_modules/echarts/` 提取 `dist/echarts.min.js`（v6.1.0，1,121,883 字节，sha256 `B66B25AEB4DF84E33199DC21694014D336D222CBD9DEB0E5A7C14BD6AA0D0FD0`）、`LICENSE`、`NOTICE` 至 `templates/prototype-addons/charts/`，并在删除旧构建链之前写 `README.md`（记录 echarts@6.1.0、上游地址、字节数、sha256、提取命令、`LICENSE` 与 `NOTICE` 位置）；随后按 D-1 归档或删除旧 `templates/prototype/` 与 `scripts/prototype-runtime-builder/`（清理 `node_modules/`）。
  2. 构建新 `templates/prototype/`：`index.html`（含 `file://` CORS 友好中文提示）、`tokens.css`（全量变量 + `[data-mode="cockpit"]` 覆写）、`src/base.css`、`src/app.js`（页签最多 8 个、`sessionStorage` 刷新恢复、第 9 个淘汰最早非固定且非当前页签）、`src/shell.js`（4 种导航壳层，输出 `[data-shell-header]`/`[data-brand]`/`[data-page-footer]`）、`src/router.js`（含 `setLeaveChecker` 与 404）、`src/role.js`（含 403、`[data-role-switch]`/`[data-role-option]`）、`src/workflow.js`、`src/routes.js`、`src/charts.js`（UMD：`new URL('../assets/echarts.min.js', import.meta.url)` 注入 `<script>`、幂等 Promise 缓存、读 `globalThis.echarts`，再读 `tokens.css` 变量绑定浅/深色主题 + 轻量内联 SVG 辅助）、`src/ui/`（≤8 个无锚点轻组件 + `notify` Toast + `confirmDialog`；弹层输出 `<dialog>` + `data-dialog-close`/`data-dialog-footer`/`data-dialog-title`；操作区输出 `[data-page-action-bar]`/`[data-action-bar]`）、`src/devcheck.js`（保留全部有效业务检查 + 新增 `role-switch`/`dialog-frame` + 四条规则新选择器 + 动态读 `--text-*` + 依 D-4 判 `primary-title`）、四处适配后的 `mark/mark.js` 与变量化 `mark/mark.css`、微调 `原型工具.bat`（移 `.jsx` 补 `.mjs`，`.mjs`/`.js` MIME 正确）与重写 `README.md`。
  3. 重写 `skills/spm-prototype/SKILL.md`、`skills/spm-prototype-review/SKILL.md`、`skills/spm-prototype-mark/SKILL.md`、`references/prototype-{writing,page-types,mark-injection}.md` 与 `README.md`/`USAGE.md`/`UPGRADE-V2.md`。
  4. **构建由生成前 `DESIGN.md` 驱动的 3 场景同仓静态夹具** `D:/work/tmp/shitpm-v2-2.2.0-exec/fixture-native/`（操作型中后台页 + 分析型 BI 报表页 + 态势型深色无侧栏驾驶舱页，覆盖 2 角色与 `[data-role-switch]`/`[data-role-option]`、1 状态机、1 `<dialog>` 弹层与三个 `data-dialog-*` 属性、1 跨区块同名字段消歧、1 脏表单离页守卫、页签 9 个与刷新恢复、1 个绝对定位浮层、离线 ECharts UMD 浅/深色主题联动、Mark 双态）以及一份仅含操作页的无图表对照目录，开展浏览器实测。
- **必须留下的证据**：新基础模板文件清单与字节数统计、3 场景夹具截图与 `DESIGN.md` 落实对照表、浏览器 console/network（Network 面板确认请求落到 `output/prototype/assets/echarts.min.js`，200 OK，零外网 CDN 请求）/devcheck 日志、`原型工具.bat` 对 `.mjs` 与 `.js` MIME 的响应头记录、离线 ECharts 浅色 BI 与深色驾驶舱两套变量联动验证记录、无图表对照目录不含 `echarts.min.js` 核验、角色切换触发器与选项可点、页签刷新恢复与第 9 个淘汰最早非固定页签记录、离页守卫（Hash/页签/角色切）与 Mark 双态+标签显隐三态验证记录、`file://` 打开提示截图。
- **完成判据**：
  - 新基础模板无 `.jsx`、无 `vendor/`、无 `node_modules`、无外部 CDN、基础体量显著下降且无图表项目不含 `echarts.min.js`。
  - 3 场景页面在 1440×900 下无横向溢出、console 零 error、`devcheck.js` 零告警；配色、表面阶梯、组件外观、浅色 BI 图表与深色驾驶舱图表均忠实落实生成前选定的 `DESIGN.md`。
  - 浏览器 Network 面板确认离线 ECharts 请求落到 `output/prototype/assets/echarts.min.js`（200 OK，零外网请求）；`原型工具.bat` 本地服务对 `.mjs` / `.js` 返回正确 MIME。
  - 刷新后页签恢复；打开第 9 个页签时最早的非固定且非当前页签被淘汰，固定页签与当前页保留。
  - `[data-role-switch]` 存在且可点、`[data-role-option]` 覆盖全部可选角色；`<dialog>` 同时具备 `data-dialog-close` / `data-dialog-footer` / `data-dialog-title`。
  - Mark 在有/无 `notes.md` 两态、`<input>` 锚点、`<dialog>` 遮罩、跨区块第 4 段消歧与「隐藏标签/展示标签」均正常工作；离页守卫三入口均弹出原生确认 `<dialog>`。
- **不能据此宣布的结论**：不能据此宣布一致性脚本、机械抽取与浏览器巡检脚本全部回归通过；它们在 T-4 验收。

#### T-4｜三脚本适配、缺陷注入与全量 15 个确定性测试

- **输入**：T-3 新模板与 3 场景夹具、14 个既有测试。
- **动作**：
  1. 适配 `scripts/python/prototype-consistency-check.py`（旧 `routes.jsx` 阻断提示、认 `route.page`/`src/pages/`/`pages/demo/`、剥注释解析模板 HTML 字面量与跳过 `${...}`、反转手写规则并收敛同 `[data-mark-scope]` 内唯一、`data-page` 与 `src/ui/` 禁手写）。
  2. 适配 `scripts/python/prototype-mark-notes.py`（`.js/.mjs/.html`；页面映射链固定为 `routes.js` 的 `title` → `route.page` → `src/pages/<page>.js`；未归属条目的来源链接指向页面模块而非 `routes.js`）。
  3. 适配 `scripts/prototype-inspect.mjs`（移除 `window.Babel`、`#root`→`#app`、按 4.2 第 7 项 12 组映射表逐项替换：既有 7 组 `.app-shell-header`→`[data-shell-header]`、`.workspace-tabs`→`[data-tabs]`、`.border-foreground`→`[data-tab-active]`、`.proto-data-table`→`[data-table-scroll]`、`.proto-row-actions`→`[data-row-actions]`、`text-destructive`→`[data-tone="danger"]`、`.proto-section-card`→`[data-mark-scope]`；补齐 5 组 `.brand`→`[data-brand]`、`.page-footer`→`[data-page-footer]`、`.page-action-bar`→`[data-page-action-bar]`、`.page-head-actions`/`.proto-toolbar-actions`/`.proto-toolbar-inline-actions`/`.proto-query-actions`→`[data-action-bar]`；区分 Playwright locator 的 `[role=dialog]:visible` 与 `page.evaluate()` 内 `dialog[open], [role=dialog]`；`flowBlocks` 水平重叠校验、`<4`/`>64` 容差、65px 及以上进 `issues`、52px 仅进 `visual`、排除 `position: fixed/sticky/absolute` 与 `[data-overlay]` 浮层；`auditOpenModal` 内容节点取 `dialog[open]`（`[role=dialog]` 兜底）、`ensureNoOpenDialog` 用 `dialog[open]` 判开并调用 `dialog.close()`、彻底删除 `[data-slot=dialog-*]` 依赖；5 项分模式只读 `visual` 测量不进 `issues`）。
  4. 更新 4 个 `.jsx` 耦合测试与 `test-shitpm-regression.py`；新增 `test-native-prototype.py`，覆盖 3 场景夹具三脚本 + 全量缺陷注入 + `devcheck.js` 正向注入（故意放 2 个主按钮、1 个空字段/空值、1 段研发解释文字，各报 1 条告警；删除 `data-role-switch` 报错；页脚压住内容报 1 条；同一 `[data-action-bar]` 两个按钮错行报 1 条；弹层内容横向溢出报 `modal_horizontal_overflow`）+ 无图表副本不含 `echarts.min.js` 断言。
  5. 运行全部 15 个 `scripts/python/test-*.py`，并在 3 场景夹具上连续跑两次 `prototype-inspect.mjs` 验证 `visual` 稳定性。
- **必须留下的证据**：15 个测试原始输出、夹具三脚本原始输出、全部缺陷注入命中记录（缺锚点、同 scope 重复锚点、手写 `data-page`、`src/ui/` 锚点、未知页/状态/操作、旧 `routes.jsx` 阻断、48px 与左右分栏不报、65px 仍报且进 `issues`、52px 属非档位只进 `visual` 不进 `issues`、横向溢出、删除 `data-role-switch`、页脚压住内容、同一 `[data-action-bar]` 两个按钮错行、弹层内容横向溢出报 `modal_horizontal_overflow`）、`devcheck.js` 正向注入命中记录（2 个主按钮/1 个空字段/1 段研发解释文字各 1 条）、两次巡检 `visual` JSON 对比、巡检 console 无 `SyntaxError` 记录。
- **完成判据**：
  - 15 个确定性测试全绿（或明确标注与 T-0 一致的基线项）。
  - 3 场景夹具三脚本全部退出 0；全部缺陷注入精确命中预期错误码。
  - 48px 与非对称左右分栏/驾驶舱网格/绝对定位浮层均不报 `abnormal_block_gap`；65px 与 `<4px` 异常间距仍进 `issues`；52px 等非档位间距只进 `visual`、不进 `issues`。
  - 12 组类名映射全部有语义属性替代；页脚压住内容、同一操作栏两个按钮错行、弹层横向溢出各精确报 1 条；删除 `data-role-switch` 报错；`devcheck.js` 三类正向注入（2 个主按钮、1 个空字段、1 段研发解释文字）各报 1 条，证明规则活着而非空匹配。
  - 巡检 `page.evaluate()` 内未混入 `:visible`，console 无 `SyntaxError`。
  - 同一页面两次巡检 `visual` 数值差异 ≤5%，且 `visual` 不改变退出码。
- **不能据此宣布的结论**：不能据此宣布真实业务项目 LLM 生成全量通过，也不能把 `visual` 数值当作主观审美合格证明。

#### T-5｜三件套收口与版本历史回填

- **输入**：T-0 至 T-4 全部原始证据。
- **动作**：撰写双读者 `docs/iterations/2.2.0/iteration-note-2.2.0.md` 与三层验收 `docs/iterations/2.2.0/execution-report.md`；回填 `docs/iterations/version-history.md` 的 `2.2.0` 行状态与相对链接。
- **必须留下的证据**：三件套、`version-history.md` diff、`git status --porcelain=v1`。
- **完成判据**：
  - 版本号、状态词、相对链接在计划、迭代说明、执行报告、版本历史四处完全一致。
  - 执行报告规范/实现/产物三层结论各自有实证与负面边界声明。
  - 工作区仅含本轮允许改动文件，无执行临时目录渗入仓库。
- **不能据此宣布的结论**：不得把确定性测试与静态夹具通过写成真实业务项目全量实测通过。

### 7.2 每项改动卡

#### F-1｜Design 体验蓝图两件套与 PRD-only 跳过边界

- **表象**：Design 无体验层，生成原型前缺少统一 `DESIGN.md` 风格输入导致跨页漂移（P-2、P-9）。
- **根因**：RC-2、RC-7。
- **根因证据**：`templates/design-*.md` 与 `skills/spm-design/SKILL.md:183-207` 无体验目录；`design-review-checklist.md` 无按需体验检查项。
- **修复层**：规范层。
- **修改内容**：新增 `templates/design-experience-design-md.md`（七段必填，定位生成前风格输入）与 `templates/design-experience-layout.md`（固定 `### 页面布局：<页面名>`、三场景标注、ASCII 线框图）；更新 `spm-design`（含 PRD-only 跳过边界）、`spm-design-review`、`design-review-checklist.md`（第 37 项按需触发）、`spm-prd`（明确不读体验层）、`spm-start` 与 `start-action-matrix.md`。
- **不修改哪一层**：不改业务事实模板既有章节，不改 PRD 事实闭包与生成逻辑。
- **最终产物证据**：夹具中 `DESIGN.md` 七段完整、`页面布局方案.md` 3 页标题与页面清单逐字对应；PRD-only 单测零新增负担。
- **仅有哪种证据时仍不能宣布完成**：仅有模板文件存在，不能宣布体验蓝图可稳定驱动原生原型生成。

#### F-2｜设计集 `guide`/`GUI`/`experience` 强类型隔离

- **表象**：改视觉体验会误伤 PRD，且混改事务或漏登记会导致 provenance 自相矛盾（P-9）。
- **根因**：RC-7。
- **根因证据**：`design-set.py:42-47, 240-256, 782-825, 1059, 1067`；`design-set.schema.json:27, 51, 77, 87`；`stage-context.py:181-205`；`design-index.py:1254-1309`；`spm-fix/SKILL.md:40`。
- **修复层**：实现层 + 规范层。
- **修改内容**：Schema 与 `design-set.py` 完整闭合 `guide`/`GUI`/`MAP_ID_RE`/非 `guide` 禁依赖 `GUI`/混改 `--semantic experience` 退出 2/PRD 拒 `GUI`/Prototype 登记清单中全部 `type == "guide"` 的 ID；`design-index.py` 非阻断输出 `experience` 不改 `summary`；`stage-context.py` 确定性判定 `design_change.kind`；同步 `fix-propagation-rules.md` 与 `spm-fix/SKILL.md:40`；补入 `test-design-set.py` 正反例。
- **不修改哪一层**：不改 `fact`/`organization` 既有事务逻辑，不改 PRD 一致性脚本。
- **最终产物证据**：`test-design-set.py` 全部隔离正反用例通过，`experience` 提交后 PRD `current`、Prototype `affected`。
- **仅有哪种证据时仍不能宣布完成**：仅 `design-set.py check` 通过，不能宣布混改阻断与传播隔离成立。

#### F-3｜`prototype` 阶段按需卡片装载与 `design-experience` 可选包

- **表象**：写页面整份读视觉规范，token 浪费且按页型装载粒度不足（P-4）。
- **根因**：RC-3。
- **根因证据**：`contracts/context-loading.manifest.json` 无 `prototype` 阶段；`context-pack.py:427` 仅支持 `design|prd`；`stage-context.py:96-125` 未同步。
- **修复层**：实现层 + 规范层。
- **修改内容**：manifest 新增 `stages.prototype`（`writing`/`review` passes + 4 packs + 11 张 `card_sections`）与 `stages.design` 可选 `design-experience` pack；`design-md-spec` 拆为 `design-design-md-spec`（`stage: design`）与 `prototype-design-md-spec`（`stage: prototype`），同指一个文件、marker 独立；`context-pack.py --stage` 增 `prototype`；`stage-context.py` 更新 `MINIMAL_READ_SET`；扩充 `test-context-loading.py` 同时覆盖两个阶段 dry-run。
- **不修改哪一层**：不改 `align` 与 `prd` 既有 pack 与 pass。
- **最终产物证据**：`context-pack --stage design --pack design-experience --dry-run` 与 `--stage prototype --pass writing --card ... --dry-run` 均成功，且单页 `characters` 不高于旧全量视觉基线（`prototype-visual-spec.md` + `prototype-visual-craft.md` = 4,128 字符；含 `prototype-writing.md` 时为 8,746 字符）；`test-context-loading.py` 通过。
- **仅有哪种证据时仍不能宣布完成**：仅 JSON 语法通过，不能宣布按需卡片组合与 marker 抽取正确。

#### F-4｜Figma 三层视觉指南体系与 3 套开箱预设风格包

- **表象**：规则单文件、形容词多、无下限、无三场景支持、旧上限与 Hero/BI/驾驶舱冲突（P-1、P-3、P-13）。
- **根因**：RC-1、RC-3。
- **根因证据**：`prototype-visual-craft.md:28-34`、`prototype-visual-spec.md:13-22`、`colleague.html:94-103`。
- **修复层**：规范层。
- **修改内容**：新建 `references/guidelines/Guidelines.md`（冲突裁决铁律+路由）、`foundations/`（`design-md-spec.md` + 3 套预设 `DESIGN.md`）、`composition/`（`layout.md`、`hierarchy.md`、`surfaces.md`）、`components/`（`navigation.md`、`actions-and-forms.md`、`data-and-charts.md`、`polish-and-review.md`）；废除 18px/≤1 档刚性上限并明确 Hero/驾驶舱主区亮度差豁免；全面重写 `prototype-review-checklist.md`（规则分层 + 19 项：第 11、13、15、17–26、29–34 项）。
- **不修改哪一层**：不改业务事实与状态机规则。
- **最终产物证据**：12 份短文件 marker 完整、`test-resource-integrity.py` 通过、3 场景夹具按规则落地。
- **仅有哪种证据时仍不能宣布完成**：仅文档落盘，不能宣布规范可在原型中落地生效。

#### F-5｜纯原生轻原型模板与核心运行时契约保留

- **表象**：React 重壳锁死样式、无法按选定 `DESIGN.md` 自由生成，原生化易丢失离页守卫/Toast/`file://` 提示（P-5、P-10、P-13、P-14）。
- **根因**：RC-2、RC-5。
- **根因证据**：`templates/prototype/` 221 文件 12.98MB、`useHashRoute.js:35`、`contexts.jsx:34`、`feedback.jsx`、`index.html:765, 895`。
- **修复层**：模板层。
- **修改内容**：重建 `templates/prototype/`：`index.html`（含 `file://` 中文提示）、`tokens.css`（落实 `DESIGN.md` 全量变量 + `[data-mode="cockpit"]` 深色覆写）、`src/base.css`、`src/{app,shell,router,role,workflow,routes,charts,devcheck}.js`（4 种导航壳层；`app.js` 页签最多 8 个 + `sessionStorage` 刷新恢复 + 第 9 个淘汰最早非固定且非当前页签；`shell.js` 输出 `[data-shell-header]`/`[data-brand]`/`[data-page-footer]`；`role.js` 输出 `[data-role-switch]`/`[data-role-option]` 与 403；Hash/页签/角色切换 `setLeaveChecker` 离页守卫；`charts.js` 按 UMD 方案 `new URL('../assets/echarts.min.js', import.meta.url)` 注入并读 `globalThis.echarts`；`devcheck.js` 新增 `role-switch`/`dialog-frame` 与四条规则新选择器）、`src/ui/`（≤8 轻组件 + `notify` Toast + `confirmDialog`；弹层输出 `<dialog>` + `data-dialog-close`/`data-dialog-footer`/`data-dialog-title`；操作区输出 `[data-page-action-bar]`/`[data-action-bar]`）、微调 `原型工具.bat`；不引入冗余皮肤抽象层。
- **不修改哪一层**：不改 `workflow.js` 数据形状；不改 `原型工具.bat` 双入口。
- **最终产物证据**：新模板体量统计、3 场景夹具浏览器验证、离页守卫与 `file://` 提示截图。
- **仅有哪种证据时仍不能宣布完成**：仅首页能打开，不能宣布三场景与离页守卫可用。

#### F-6｜原生 DOM 锚点契约重构

- **表象**：原生页面手写锚点被阻断、同页不重复误杀跨区块消歧与表格多行（P-12）。
- **根因**：RC-6。
- **根因证据**：`prototype-consistency-check.py:145-175`、`prototype-mark-injection.md:110-120`。
- **修复层**：规范层 + 实现层。
- **修改内容**：在 `prototype-writing.md` 确立原生 DOM 锚点契约——`data-page`/`data-mode` 由 `app.js` 唯一输出，业务四类锚点由 `src/pages/` 手写并与 Design 同名，唯一性收敛为「同 `[data-mark-scope]` 内同类交互锚点及 `<th>`/`<dt>` 表头锚点不重复」，保留跨 scope 消歧与 `<td>` 重复，`src/ui/` 禁锚点。
- **不修改哪一层**：不改四类锚点属性名本身。
- **最终产物证据**：夹具中跨区块同名字段与表格多行正常通过，缺锚点/同 scope 重复/手写 `data-page`/`src/ui/` 锚点均被拦截。
- **仅有哪种证据时仍不能宣布完成**：仅规则文本更新，不能宣布三件确定性工具已对齐。

#### F-7｜Mark 运行时四处原生适配

- **表象**：换原生后 `<input>` 锚点、`<dialog>` 作用域与 `[hidden]` 页签切换静默脱标（P-6）。
- **根因**：RC-6。
- **根因证据**：`mark/mark.js:161, 178, 209, 253-282, 704-717, 828-833`。
- **修复层**：实现层（模板运行时）。
- **修改内容**：更新 `#app [data-page]`、`input/select/textarea/[data-field-kind="input"]` 选择器与 `field` 排除、`dialog[open]` 遮罩与收窄、`MutationObserver` 增 `open`/`hidden`/`data-mark-scope`、裁剪容器兼容 `table, [data-table-scroll], dialog[open], [role=dialog]`；变量化 `mark.css` 兼容浅色与深色驾驶舱。
- **不修改哪一层**：不改 `notes.md` 文本格式与编号稳定规则。
- **最终产物证据**：3 场景夹具中原生 `<input>`、`<dialog>` 弹层、跨区块第 4 段消歧、深色驾驶舱角标与有/无 `notes.md` 双态浏览器实测通过。
- **仅有哪种证据时仍不能宣布完成**：仅主页面出现角标，不能宣布 `<input>`、`<dialog>` 与无 `notes.md` 静默正常。

#### F-8｜机械抽取脚本 `prototype-mark-notes.py` 适配

- **表象**：原生 `.js/.mjs/.html` 页面与 `routes.js` 映射覆盖不全（P-6）。
- **根因**：RC-6。
- **根因证据**：`prototype-mark-notes.py:445-472`。
- **修复层**：实现层。
- **修改内容**：扫描后缀增 `.mjs`/`.html`；页面映射链固定为 `src/routes.js` 的 `title` → `route.page` → `src/pages/<page>.js`；未归属条目的来源链接必须指向页面模块而非 `routes.js`；保留机械映射、噪音过滤与跨次编号稳定。
- **不修改哪一层**：不改抽取列名、分类与五类规则顺序。
- **最终产物证据**：夹具执行 `prototype-mark-notes.py` 生成的 `notes.md` 与 Design 字段/操作逐条对应且被 `mark.js` 准确挂载；未归属条目的来源链接指向 `src/pages/<page>.js` 而非 `routes.js`。
- **仅有哪种证据时仍不能宣布完成**：仅生成文件，不能宣布角标命中率与分类正确。

#### F-9｜浏览器巡检 `prototype-inspect.mjs` 解耦重塑与分模式视觉测量

- **表象**：巡检依赖 Babel/`#root`/Tailwind 类名、误杀 48px 与左右分栏、缺少分模式视觉测量（P-7、P-8）。
- **根因**：RC-4。
- **根因证据**：`prototype-inspect.mjs:213-295, 435-543, 564-648, 899, 937, 1057`。
- **修复层**：实现层。
- **修改内容**：移除 `window.Babel`（改动态 `import()` 或 Node 解析）、`#root`→`#app`、按 4.2 第 7 项 12 组映射表全量替换类名（既有 7 组：`.app-shell-header`→`[data-shell-header]`、`.workspace-tabs`→`[data-tabs]`、`.border-foreground`→`[data-tab-active]`、`.proto-data-table`→`[data-table-scroll]`、`.proto-row-actions`→`[data-row-actions]`、`text-destructive`→`[data-tone="danger"]`、`.proto-section-card`→`[data-mark-scope]`；补齐 5 组：`.brand`→`[data-brand]`、`.page-footer`→`[data-page-footer]`、`.page-action-bar`→`[data-page-action-bar]`、`.page-head-actions`/`.proto-toolbar-actions`/`.proto-toolbar-inline-actions`/`.proto-query-actions`→`[data-action-bar]`）并兼容无侧栏驾驶舱；修复 `flowBlocks` 仅判水平重叠且垂直上下区块（`<4` 或 `>64` 含 `±1px` 容差，65px 及以上进 `issues`、52px 仅进 `visual`），排除 `position: fixed/sticky/absolute` 与 `[data-overlay]` 浮层；`auditOpenModal` 内容节点取 `dialog[open]`（`[role=dialog]` 兜底）、`ensureNoOpenDialog` 用 `dialog[open]` 判开并调用 `dialog.close()`、彻底删除 `[data-slot=dialog-*]` 依赖；Playwright locator 可用 `[role=dialog]:visible`，`page.evaluate()` 内统一用 `dialog[open], [role=dialog]` 配合 `getComputedStyle`/`getBoundingClientRect`；新增 `pageMode` + 5 项只读 `visual` 指标（含透明背景祖先链回溯 + 1×1 canvas 转 HSB `V`、除零保护、顶层边框去重并集面积），只报数不进 `issues`；检测旧 `routes.jsx` 时按 D-5 提示退出。
- **不修改哪一层**：不改退出码语义（仍仅由 `issues.length` 决定）。
- **最终产物证据**：3 场景夹具退出 0（左右分栏、48px、深色驾驶舱、绝对定位浮层均不误报），65px 异常间距仍进 `issues`（52px 属非档位只进 `visual`），页脚压住内容/同一操作栏两按钮错行/弹层横向溢出各报 1 条，巡检 console 无 `SyntaxError`，两次运行 `visual` 差异 ≤5%。
- **仅有哪种证据时仍不能宣布完成**：仅 48px 不报错，不能宣布无 Babel 运行、分栏不误杀与透明背景 HSB 算法正确。

#### F-10｜一致性检查 `prototype-consistency-check.py` 原生模板字符串适配

- **表象**：原生模板字符串页面锚点被抹空或报 `manual_dom_anchor`（P-12）。
- **根因**：RC-6。
- **根因证据**：`prototype-consistency-check.py:120-175, 384-438`。
- **修复层**：实现层。
- **修改内容**：按 D-5 拦截旧 `routes.jsx`；`_parse_routes` 支持 `route.page`；目录改 `src/pages/` 与 `pages/demo/`；剥离 JS 注释后从模板字符串提取 HTML `data-*` 字面量，跳过 `${...}` 动态插值；`data-page` 与 `src/ui/` 禁手写，业务锚点收敛为同 `[data-mark-scope]` 内不重复。
- **不修改哪一层**：不改 Design Index 编译逻辑与 `workflow.js` 数据模型解析器。
- **最终产物证据**：3 场景夹具退出 0；缺锚点、同 scope 重复、手写 `data-page`、`src/ui/` 锚点、未知页/状态/操作均被精确拦截。
- **仅有哪种证据时仍不能宣布完成**：仅退出 0，不能宣布动态插值豁免与同 scope 重复拦截同时成立。

#### F-11｜测试套件升级与新增 `test-native-prototype.py`

- **表象**：4 个既有测试绑定 `.jsx`，缺少 `guide` 隔离与三场景原生回归保障（P-9、P-12、P-13）。
- **根因**：RC-5、RC-6、RC-7。
- **根因证据**：4 个测试文件 14 处 `.jsx` 引用与 4.4.7 节盘点。
- **修复层**：测试层。
- **修改内容**：更新 4 个 `.jsx` 测试 + `test-design-set.py` + `test-shitpm-regression.py` + `test-resource-integrity.py` + `test-context-loading.py`；新增 `test-native-prototype.py` 覆盖 3 场景夹具、全量缺陷注入与无图表副本零 ECharts 断言。
- **不修改哪一层**：不削弱任何既有断言，不用 skip 换绿。
- **最终产物证据**：15 个测试全部通过的原始日志。
- **仅有哪种证据时仍不能宣布完成**：仅单测全绿，不能宣布真实浏览器渲染与离线 ECharts 主题联动生效。

#### F-12｜旧资产裁剪与全仓口径统一

- **表象**：12.98MB 旧模板、旧构建链、旧 AntD 源与多处文档口径冲突（P-5、P-10、P-11）。
- **根因**：RC-5。
- **根因证据**：第 4.4 节逐项清单。
- **修复层**：模板层 + 规范层 + 治理层。
- **修改内容**：先提取离线 ECharts 至 `templates/prototype-addons/charts/`，再按 D-1/D-2 处置旧资产；同步更新 `README.md`、`USAGE.md`、`UPGRADE-V2.md`、`version-history.md` 与 8 个 Skill。
- **不修改哪一层**：不改 `0.2.0`、`0.2.1.1`、`2.1.1`、`2.1.2` 历史迭代记录。
- **最终产物证据**：活动目录旧词检索 0 命中、归档/删除清单、`git status` 终态。
- **仅有哪种证据时仍不能宣布完成**：仅删除旧文件，不能宣布全仓引用已清理且测试通过。

#### F-13｜选项 1 混合离线图表方案落地

- **表象**：BI 报表与态势驾驶舱缺少离线交互图表，而普通中后台不愿背负重图表库体积（P-5、P-13）。
- **根因**：RC-1、RC-5。
- **根因证据**：`scripts/prototype-runtime-builder/package.json:44` 与本地 `node_modules/echarts/dist/echarts.min.js`（v6.1.0，1,121,883 字节，Apache-2.0）。
- **修复层**：模板层 + 规范层。
- **修改内容**：仓库建立 `templates/prototype-addons/charts/{echarts.min.js,LICENSE,NOTICE,README.md}`，README 记录 echarts@6.1.0、上游地址、1,121,883 字节、sha256 `B66B25AEB4DF84E33199DC21694014D336D222CBD9DEB0E5A7C14BD6AA0D0FD0`、提取命令与 `LICENSE`/`NOTICE` 位置；`templates/prototype/src/charts.js` 按 UMD 方案以 `new URL('../assets/echarts.min.js', import.meta.url)` 动态注入 `<script>`、幂等 Promise 缓存并读取 `globalThis.echarts`，实现离线按需加载与 `getComputedStyle` 变量主题映射（自动跟随 `tokens.css` 的浅色变量与 `[data-mode="cockpit"]` 深色覆写变量），并提供轻量内联 SVG 迷你图辅助；在 `guidelines/components/data-and-charts.md` 与 `spm-prototype` 写清按需复制条件与 UMD 加载方式。
- **不修改哪一层**：不放进基础 `templates/prototype/`，不引入构建步骤或任何外部 CDN。
- **最终产物证据**：BI 报表页（浅色主题）与深色驾驶舱页（深色主题）离线 ECharts 渲染截图、浏览器 Network 确认请求落到 `output/prototype/assets/echarts.min.js`（200 OK，零外部请求）、无图表普通项目不含 `assets/echarts.min.js` 核验。
- **仅有哪种证据时仍不能宣布完成**：仅把 `echarts.min.js` 复制进仓库，不能宣布离线主题联动生效。

---

## 8. 失败/停止条件

| 触发条件 | 说明 | 处理动作 | 是否允许继续 |
|---|---|---|---|
| D-1 至 D-5 任一未拍板 | 涉及资产处置、版本取代、PRD-only 边界、一级页标题、存量项目兼容 | 停止执行，等待主人拍板 | 否 |
| 基线测试出现 T-0 之外的新增失败 | 环境或前置改动破坏既有回归 | 保留日志，停止推进，先定位根因 | 否 |
| 非 `guide` 文件 `depends_on` 含 `GUI-*`、PRD `record-inputs` 接受 `GUI-*`，或 Prototype `record-inputs` 漏登任一 `type == "guide"` ID | 业务事实与体验蓝图隔离失效 | 停止 T-1，修复 `design-set.py` 校验并补缺陷注入 | 否 |
| 混改事务使用 `--semantic experience` 未被退出码 2 阻断 | 会导致 `provenance` 与 `check-inputs` 自相矛盾 | 停止 T-1，修硬校验后再继续 | 否 |
| 新基础模板出现 `.jsx`、`vendor/`、外部 CDN、`node_modules` 或默认塞入 `echarts.min.js` | 旧范式回潮或普通项目背负图表体积 | 停止 T-3，清理违规文件并复核模板边界 | 否 |
| 3 场景夹具页面样式或离线 ECharts 配色未忠实落实生成前选定的 `DESIGN.md`（或出现硬编码 `#hex`/`rgb()`） | 生成前风格驱动未生效 | 停止 T-3，修正 `tokens.css`、`src/charts.js` 或页面样式 | 否 |
| 原生 `<input>`、`<dialog>` 弹层或无 `notes.md` 态下 Mark 脱标/报错 | Mark 底层适配不完整 | 停止 T-3，修 `mark.js` 选择器或观察器 | 否 |
| `prototype-consistency-check.py` 抹空模板字符串或误杀跨区块消歧/`<td>` 多行 | 解析器与唯一性口径未收敛 | 停止 T-4，修解析器与用例 | 否 |
| `prototype-inspect.mjs` 仍报 48px 或左右分栏 `abnormal_block_gap`，或 65px 不再报，或 52px 误进 `issues`，或 `visual` 影响退出码 | 巡检阈值/投影算法或通道隔离失败 | 停止 T-4，回退并修正巡检脚本 | 否 |
| 任一检查脚本出现 `--fix` 或自动写产品文件入口 | 违反硬护栏 #3（检查脚本只读） | 立即移除该入口并停止执行 | 否 |
| 将真实项目全量 LLM 实测当作默认验收步骤 | 违反 `AGENTS.md` 验证红线 | 停止，恢复确定性验收口径 | 否 |

---

## 9. 最终验收

### 9.1 规范是否正确

- **权威文件**：`references/guidelines/**`（12 文件）、`templates/design-experience-{design-md,layout}.md`、`references/prototype-{writing,page-types,mark-injection}.md`、`contracts/{context-loading.manifest.json,fix-propagation-rules.md,prototype-review-checklist.md,design-review-checklist.md,start-action-matrix.md}`、`schemas/design-set.schema.json`、8 个 Skill。
- **规则一致性证据**：每条量化判据仅在唯一短卡定义；`Guidelines.md` 与 `prototype-review-checklist.md` 冲突裁决口径完全一致；`manifest` marker 与 12 份指南逐一对应；`test-resource-integrity.py` 全通过。
- **冲突表述检查**：活动规范、契约与 Skill 中检索 `shadcn|Radix|vendor/runtime|CardAction|lucide-react|interface-design/system\.md|68 件|严禁修改壳层|DataStateContext|useDirtyGuard|useFeedback|prototype-visual-spec|prototype-visual-craft` 均为 0 命中（`docs/archive/` 与历史目录除外）。
- **高影响未决事项**：D-1～D-5 全部有主人拍板结论并落盘。
- **结论**：通过。12 份指南、2 份体验模板、5 份契约、Schema 与 8 个 Skill 口径一致；`test-resource-integrity.py`、`test-context-loading.py` 与 `test-design-set.py` 均为退出码 0；D-1～D-5 均有主人 2026-12-08 拍板结论并已落盘。

### 9.2 实现是否正确

- **修改文件**：第 4.2 节列出的 6 个 Python 脚本、`scripts/prototype-inspect.mjs`、`schemas/design-set.schema.json`、`contracts/context-loading.manifest.json`、新 `templates/prototype/**`、`templates/prototype-addons/charts/**`、8 个更新测试与 1 个新增测试。
- **确定性行为证据**：`python -m py_compile` 全通过；15 个 `test-*.py` 全绿；`design-set.py` 四类隔离缺陷注入全部命中；`prototype-consistency-check.py` 与 `prototype-inspect.mjs` 全量缺陷注入命中（含 12 组类名映射、删除 `data-role-switch`、页脚压住内容、同一操作栏两按钮错行、弹层横向溢出、`devcheck.js` 三类正向注入）；48px 与分栏不报、65px 仍报（进 `issues`）、52px 属非档位只进 `visual`；两次 `visual` 差异 ≤5%。
- **消费者/回归证据**：`test-resource-integrity.py`、`test-context-loading.py`、`test-shitpm-regression.py` 及 6 个无耦合 PRD/建模测试全绿；`design-index.py` 旧测试无字段破坏。
- **基线失败与本轮失败**：以 T-0 `baseline-tests.txt` 快照为基准逐项区分。
- **结论**：通过。`python -m py_compile` 全通过；15 个 `test-*.py` 全部退出码 0；`test-native-prototype.py` 7 组自含用例通过，覆盖三场景三脚本、静态缺陷注入、布局与视觉缺陷注入、`data-role-switch` 缺失、`devcheck.js` 四类正向注入、页签刷新恢复与第 9 个淘汰、无图表副本边界；夹具连续两次巡检退出码 0 且 `visual` 数值最大差异 0.00%。

### 9.3 产物是否有效

- **目标产物**：`D:/work/tmp/shitpm-v2-2.2.0-exec/fixture-native/`（由生成前选定 `DESIGN.md` 驱动生成的 3 场景同仓原型 + 无图表对照目录）、`screens/` 浏览器截图、Mark 双态验证记录、连续两次 `prototype-inspect.mjs` 报告。
- **事实对照证据**：3 页（操作型/BI/驾驶舱）的页面名、字段、操作、状态与夹具 Design 逐条对应；无未定义业务事实；`DESIGN.md` 配色/表面/图表色板与 `页面布局方案.md` 版面配比均与截图一致。
- **真实场景/浏览器/研发试读证据**：1440×900 逐路由、逐角色、逐 `<dialog>` 弹层实测；console 零 error；`devcheck.js` 零告警；Network 确认请求落到 `output/prototype/assets/echarts.min.js`（200 OK，零外网 CDN）；浅色 BI 与深色驾驶舱的离线 ECharts 主题联动正常；无图表对照目录不含 `assets/echarts.min.js`；刷新后页签恢复、第 9 个淘汰最早非固定页签；`[data-role-switch]`/`[data-role-option]` 与弹层三个 `data-dialog-*` 属性齐全。
- **用户可见或可操作结果**：角色切换与 403、状态机按钮与 Toast、Hash/页签/角色切离页守卫、BI 顶置筛选与离线 ECharts 图表联动、无侧栏深色态势驾驶舱共存、Mark 角标（含 `<input>`/`<dialog>`/第 4 段消歧/双态显隐）、`file://` 中文提示框。
- **仍未验证的内容**：真实业务项目全量 LLM 端到端生成、移动端与窄屏布局、真实 Cloudflare Pages 线上发布（仅验证脚本入口，不实际发布）。
- **结论**：通过。`fixture-native/` 的 3 个页面与 Design 逐条对应；1440×900 浏览器实测 53/53 通过、console error 0、devcheck 零告警；离线 ECharts 仅请求本地 `assets/echarts.min.js`，浅色 BI 与深色驾驶舱主题联动正常；无图表副本不含 `assets/echarts.min.js`；Mark 双态、页签刷新恢复与第 9 个淘汰、`file://` 中文提示均有截图与报告留证。

### 9.4 总结结论

- **规范层**：通过。
- **实现层**：通过。
- **产物层**：通过。
- **本轮总状态**：已完成。
- **不得省略的负面结论**：默认不跑烧 token 的真实项目全量 LLM 实测；静态夹具通过不等于真实业务项目已验证；巡检 `visual` 只提供确定性几何/色彩数据，不替代人工主观审美验收。

### 9.5 验证红线声明

- 本轮验收严格遵循 `AGENTS.md` §1.2 与 §2.5：全部基于规范一致性、15 个确定性单测、缺陷注入、生成前 `DESIGN.md` 驱动的 3 场景同仓静态夹具与浏览器巡检。
- **默认不跑烧 token 的全量 LLM 实测**；仅在主人另行明确授权时才作为附加验证执行，且不替代上述确定性验收。

---

## 10. 不在本计划中的问题

| ID | 问题 | 发现证据 | 为什么不纳入本轮 | 后续建议 | 是否需要用户决策 |
|---|---|---|---|---|---|
| O-1 | AntD 13 类页面库迁移 | `docs/iterations/version-history.md:24`、`references/design-sources/ant-design-official/` | 与本轮原生轻原型路线冲突，两套模板并存会分裂事实源 | 依 D-2 转 `2.3.0` 候选或永久取消 | 是（D-2） |
| O-2 | `output/verification/` 验证包扩展 | `contracts/fix-propagation-rules.md:50` | 本轮聚焦体验层与原型架构重构，不改变业务规则验证包机制 | 后续评估体验规则是否需要验证条目 | 否 |
| O-3 | 移动端 / 窄屏响应式规范与验收 | 本轮验收分辨率锁定桌面 1440×900（及驾驶舱 16:9 宽屏） | 移动端交互范式与桌面中后台/大屏差异大，需独立定义规范与巡检视口 | 有真实移动/小程序原型需求时单独立项 | 否 |
| O-4 | 真实 Cloudflare Pages 线上发布 | `原型工具.bat` 上传入口保留 | 涉及外部发布与授权，不属本地确定性验收范围 | 主人在真实项目交付时手动执行 | 是（发布时） |
| O-5 | 真实业务项目全量 LLM 端到端实测 | `AGENTS.md` §1.2 验证红线 | 禁止把烧 token 全量实测当作默认验收步骤 | 仅在主人明确授权时另立实测任务 | 是 |
| O-6 | 全站深色中后台默认主题（非驾驶舱）完整验收 | 本轮已通过 `preset-cockpit-dark.md` + `data-mode="cockpit"` 覆盖深色驾驶舱与单页深色覆写，未对所有操作型表单页全量验收深色对比度 | 避免操作型页面双倍验收面；架构与变量已支持随时扩展 | 有全站深色中后台需求时按 `2.2.x` 补齐操作页深色验收 | 否 |
| O-7 | `contracts/metadata-anchor-rules.md` 旧版兼容文件清理 | 该文件标注「旧版兼容」 | 不在本轮原型主链路，清理需评估历史项目兼容 | 后续治理迭代单独评估 | 否 |
| O-8 | 跨页面一致性自动聚合巡检（如全站同类列表页主字号是否统一） | `prototype-inspect.mjs` 当前按单页记录 `visual` | 单页分模式测量先闭环稳定，跨页汇总规则尚未冻结 | 后续迭代在 `visual` 汇总段追加跨页方差指标 | 否 |
| O-9 | `USAGE.md:251` 既有悬空引用 `templates/prototype-feedback-classification.md` | 第一轮盲审第 3 节核实：基线仓库已无该文件，非 2.2.0 引入 | 属既有历史悬空引用，不强行在本轮扩写反馈分类模板 | 在后续文档修复（`2.2.1`）中清理该引用或补齐对应小节 | 否 |
| O-10 | 生成后一键换肤 / 热替换 `DESIGN.md` 零改业务页换皮 | 主人 2026-12-08 纠偏指令 | 为生成后零改页换皮维护额外皮肤抽象层（如独立 `theme.css`）工程与限制成本过高，不符合降本原则；`DESIGN.md` 定位为生成前风格输入已满足核心诉求 | 若生成后确需整体大改风格，通过 `spm-fix` 按变更范围同步 `tokens.css` 与受影响页面，不单设免改页换皮抽象层 | 否（已拍板不做） |
