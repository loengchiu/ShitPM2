# PRD 分工重构、书面可读性修复迭代计划

> 日期：2026-11-25
> 状态：已执行（T-0~T-6 完成，子代理 review 的 P0/P1 已修，待用户验收）
> 决策人：梁超
> 执行人：AI（lead）
> 依据：
> - `D:/work/ShitPM/docs/iteration-plan-template.md`
> - `D:/work/ShitPM/docs/plans/2026-11-24-prd-page-centric-refactor-iteration-plan.md`
> - 试跑产物实测：`D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prd/prd.v2-trial.md` 对照同项目旧稿 `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prd/prd.md`
> - Design 事实源：`D:/work/交投软件中心/智慧服务区/垃圾费管理/output/design/设计地图.md`、`output/design/模块设计/垃圾费管理/垃圾费管理.md`、`.workflow/runtime/context/design/index/design-index.json`
> - 2026-11-25 用户方案确认：选定方向 B（重划 PRD 承载范围）；导出不升格固定重模板；常规字段正文简述、仅关键字段保留 3~4 列精简表；流程图用 mermaid 代码块，不使用 draw.io，本轮只要求写出 mermaid 代码、不要求渲染验证；本轮不以 `spm-prototype-mark` 为前置；可读性不采用表格占比量化判据；语体保持克制专业书面业务中文
> 关联执行报告：无（执行证据见 §9）

<!--
本文件是执行基线，不是执行报告。
先填写事实和根因，再填写修复方案。不得把未确认的推断写成产品事实。
每项改动必须说明修复所在层，并说明哪一层没有被修改。
“规范正确”“实现正确”“产物有效”必须分别验收，任一项不能替代其他项。
-->

## 1. 当前状态、执行边界

### 1.1 当前状态

- **当前已确认事实**：
  - Design 是唯一事实源，原型与 PRD 各自直读 Design。界面布局、控件形态与控件级明细由原型承载；PRD 承担业务主流程、流程图、状态流转、角色权限与数据隔离、跨页规则、页面操作流程、字段口径与验收场景。PRD 不再复述原型画面上一眼可见的信息，但字段本身必须用正文讲清（来源：用户 2026-11-25 决策 D-1、D-2）。
  - 2026-11-24 执行的页面合并重构落地了 25 个 PRD 相关未提交文件（含 `references/prd-writing-rules.md`、`templates/prd.md`、`scripts/python/prd-consistency-check.py`、`scripts/python/prd-style-lint.py` 等），当前均在工作区未提交状态；另有 5 个无关的 `prototype-mark` 未提交文件（`references/prototype-mark-injection.md`、`scripts/python/prototype-mark-notes.py`、`skills/spm-prototype-mark/SKILL.md`、`templates/prototype/mark/mark.css`、`templates/prototype/mark/mark.js`）、以及 3 个同属这 25 个 PRD 文件批次、原计划未点名的文件（`references/prd-glossary-format.md`、`references/verification-and-oracle.md`、`contracts/context-loading.manifest.json`，实测均无旧口径命中，基线归属在 T-0 记录）（来源：`git status --short`，工作区未提交 = 30 个已跟踪修改 + 2 个未跟踪计划文件，其中 PRD 相关 25 个、`prototype-mark` 相关 5 个）。
  - 2026-11-24 已完成 `prd-style-lint.py` 瘦身（378 行，仅保留 `STYLE004/005/006/007/008/009/014/015` 确定性硬检查，不再误伤正常排版；见文件头 docstring `:1-12`）；该脚本不检查表格占比、字段承载方式或语体，对本轮目标病证零敏感（来源：`D:/work/ShitPM/scripts/python/prd-style-lint.py:1-12`，实测 `prd.v2-trial.md` 输出“无问题”、EXIT=0）。
  - 现行 `D:/work/ShitPM/references/prd-writing-rules.md:82-97` 强制字段全量保留、逐列等于 7 列录入型或 5 列只读型且同区块禁混用、复杂写操作用 7 键固定清单、导出写全 10 键规格；`D:/work/ShitPM/scripts/python/prd-consistency-check.py:322-492` 将 4 列角色表字面表头、页面固定三键、5/7 列字段表头写成 `blocked`（exit 1）硬门禁（来源：`references/prd-writing-rules.md:82-97`、`prd-consistency-check.py:239-241`、`:377/:384`、`:431/:440`、`:458/:466`）。
  - 脚本的严重度实际分层与计划初期理解不同：`field_missing` 走 `possible_omission`（`prd-consistency-check.py:2818-2828`、`:2879-2880`），退出码 0；只有 `deterministic_conflict` 返回 1（`:2944-2946`），来源是各类幻觉、确定性属性差异、内部字段与权限反转，以及结构门禁 `blocked`（`:2454-2461`）。
  - 现行 5/7 列试跑稿实测 `prd-consistency-check.py --module 垃圾费管理` 返回 `evaluated / needs_semantic_judgment`，`deterministic_conflicts 0`、`possible_omissions 0`、`total_attribute_mismatch 1`。即脚本今天并没有拦住旧形态，问题在规范层而不在脚本门禁。
  - 极限路径参考实测（D-2=C 方案的代价基准）：完全不建字段表、字段只在正文段落说明时，脚本返回 exit 0 但产生 141 条 `possible_omissions`（其中字段 107 条，等于 Design 索引全部字段）；同时 `field_hallucinated`（`:2119`）遍历的是字段表提取结果，无字段表时字段级幻觉拦截同时失效。本轮选定 D-2=B（保留关键字段精简表），精简表内字段仍走原提取路径，因此上述失效范围小于该极限值，但只写进正文的常规字段仍依赖正文识别，T-3 必须补正文路径。
  - 4 列弹性字段表实测直接 `blocked：「字段表表头」`、exit 1；5 列标准表头内注入编造字段仍稳定 `deterministic_conflict`、exit 1（来源：本轮实测，`prd-consistency-check.py:458-467`、`:2119-2140`）。
  - mermaid 与脚本的关系已实测：`extract_prd_states` 依赖 `_strip_code_blocks`（`prd-consistency-check.py:768-786`、`:830`）剥离 fenced block，图内状态名对脚本不可见——纯箭头文本、`stateDiagram-v2`、`flowchart TD` 三种写法均返回空状态集，只有状态迁移表能提取；此外 `shared_md.parse_tables_with_context`（`shared_md.py:132-170`）不跳过 fenced block，图内以 `|` 开头的行会被解析成幽灵表格。
- **当前已观察到的表象**：
  - 按 2026-11-24 规范试跑生成的 `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prd/prd.v2-trial.md`（654 行，511 非空行）对照同项目旧稿 `prd.md`（765 行，483 非空行）：表格从 23 张涨至 34 张，页面基础规则这类键值列表从旧稿 0 行涨至 157 行（同一正则 `^\s*[-*]\s*\*\*[^*]+\*\*\s*[：:]` 实测），正文段落从 187 行降至 11 行（扣去 4 行导出小标题仅 7 段）；`output/prd/diagrams/` 不存在，0 张流程图。
  - 单页 `3.1.5 季度账单详情`（`prd.v2-trial.md:296-490`）堆砌 9 张表（7 张字段表 + 1 张操作表 + 1 张验收表）；同一区块被强拆成 `账单汇总录入 / 账单汇总只读`、`分摊明细录入 / 分摊明细只读`，1 个字段的 `申报摘要` 单独占 7 列宽表，标题附带 `（录入类，7 列）` 机器标注。
  - 操作流转被割裂且双写：`季度账单详情` 先在 4 列操作表（`:380-389`）列出操作，紧接着在 `:401-433` 用 7 键清单重复抄写 `新增分摊门店 / 通过 / 驳回`；全模块业务主流程只剩 `:55` 一段 180 字压缩摘要，缺乏分阶段业务流转、状态驱动界面形态、连贯操作过程叙述。
  - 纯详情页被迫填入占位噪音，如 `默认筛选：本页不提供筛选，固定展示当前账单`（`:167`、`:305`）；导出规格无论简繁全铺固定 9~10 键，反而丢掉 Design `:823-824` 的结算表规格/备注原文模板。
  - 讨论期间在《垃圾费管理》目录下产生了 3 个临时局部试读文件（`prd.v2-human-sample.md`、`prd.v2-journey-sample.md`、`prd.v2-merged-sample.md`），需在本轮收尾清理。
- **当前尚未确认的事项**：
  - 本计划本身待用户确认后开始执行。
  - `prd-consistency-check.py` 放宽结构门禁、增加正文 Design 词表匹配后，在真实项目重跑稿上的字段识别召回率与归因成本待产物层实测验证。
- **本轮目标**：
  - 在保留 2026-11-24 重构正向收益（去对象单元/页面功能双轨、模块公共规则 + 平权页面节、精简版 `prd-style-lint.py`）的前提下，按方向 B 重写 PRD 写作规范、模板、样板、Skill、Review 检查项。
  - 撤销 `prd-consistency-check.py` 绑架文档形态的 5/7 列表头、固定三键、固定 4 列角色表字面门禁，使脚本支持“常规字段正文简述 + 关键字段 3~4 列精简表”，同时守住模块、页面、角色、状态覆盖与幻觉冲突底线。
  - 同步受影响测试并通过全部目标单测，在《垃圾费管理》重跑完整新版 `prd.v2-trial.md`（含 mermaid 主流程图与状态迁移表）完成可读性、事实完整度、脚本检查三项实测。

### 1.2 执行边界

- **本轮范围**：
  - 规范层（13 个文件）：
    - `D:/work/ShitPM/references/prd-writing-rules.md`
    - `D:/work/ShitPM/templates/prd.md`
    - `D:/work/ShitPM/references/prd-writing-examples.md`
    - `D:/work/ShitPM/references/prd-scene-checklist.md`
    - `D:/work/ShitPM/references/data-definition-rules.md`
    - `D:/work/ShitPM/skills/spm-prd/SKILL.md`
    - `D:/work/ShitPM/skills/spm-prd-review/SKILL.md`
    - `D:/work/ShitPM/contracts/prd-review-checklist.md`
    - `D:/work/ShitPM/contracts/metadata-anchor-rules.md`
    - `D:/work/ShitPM/USAGE.md`
    - 核查并在发现口径残留时同步：`D:/work/ShitPM/contracts/prd-writing.profile.json`、`D:/work/ShitPM/contracts/fix-propagation-rules.md`、`D:/work/ShitPM/skills/spm-fix/SKILL.md`
  - 实现层（3 个脚本 + 受影响测试）：
    - `D:/work/ShitPM/scripts/python/prd-consistency-check.py`
    - `D:/work/ShitPM/scripts/python/shared_md.py`（`parse_tables_with_context` 与 `parse_headings` 补 `in_fence` 跳过，避免 mermaid 代码块内 `|` 行被误解析为表格）
    - `D:/work/ShitPM/scripts/python/stage-prep.py`（仅 `--legacy` 路径复用，本轮只清理 `:194`、`:241`、`:291` 中把 5/7 列称为标准格式的注释口径，不动行为）
    - 受影响测试：`test-prd-consistency-semantics.py`、`test-prd-simplification.py`、`test-design-index.py`、`test-anti-hallucination.py`、`test-phase7-scenarios.py`、`test-prd-style-lint.py`、`test-context-loading.py`
    - 回归确认：`test-shitpm-regression.py`、`test-resource-integrity.py`
  - 产物层（1 个真实项目试跑稿，不碰正式稿）：
    - 重跑：`D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prd/prd.v2-trial.md`（流程图以 mermaid 代码块写在文档内，不生成 `diagrams/` 目录与 PNG）
    - 清理 3 个临时试读稿：`prd.v2-human-sample.md`、`prd.v2-journey-sample.md`、`prd.v2-merged-sample.md`
- **本轮不修改**：
  - 工作区 5 个既有 `prototype-mark` 未提交文件（`references/prototype-mark-injection.md`、`scripts/python/prototype-mark-notes.py`、`skills/spm-prototype-mark/SKILL.md`、`templates/prototype/mark/mark.css`、`templates/prototype/mark/mark.js`）。本轮不以该能力作为分工前置条件，PRD 与原型的分工依据是 Design。
  - Design 阶段所有规范、脚本及《垃圾费管理》Design 事实源。
  - 《垃圾费管理》正式已评审 PRD `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prd/prd.md`。
  - `scripts/python/prd-style-lint.py` 核心规则（已为轻量确定性硬检查，且不承担可读性判定；除非实测出现误报，否则不动）。
  - 其余历史项目的存量 PRD。
- **允许修改的层**：
  - 规范层、实现层、产物层（限定上述试跑稿）。
- **执行前置条件**：
  - 用户确认本计划。
  - 执行前记录工作区 25 个 PRD 改动文件基线，确保回滚边界严控在 PRD 文件内，严禁整仓 `git checkout`。
- **不可逆动作**：
  - 无（不执行 `git commit` / `git push`，不覆盖正式 `prd.md`；删除 3 个本次会话新建的临时试读文件前先核对路径）。

## 2. 表象 → 根因映射

| ID | 表象 | 级别 | 根因 ID | 根因所在层 | 复现证据 | 同根因的其他表象 | 当前判断 |
|---|---|---|---|---|---|---|---|
| P-1 | 单页堆 9 张表、小字段强占 7 列宽表，读起来像规格速查表 | P1 | RC-1 | 规范层 | `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prd/prd.v2-trial.md:296-490` | P-2 | 已确认 |
| P-2 | 同一区块被撕裂成“录入类 7 列 / 只读类 5 列”两张表，标题带机器标注，纯详情页填占位键值 | P1 | RC-2 | 规范层 + 实现层 | `D:/work/ShitPM/references/prd-writing-rules.md:84-89`、`D:/work/ShitPM/scripts/python/prd-consistency-check.py:458-467` | P-1 | 已确认 |
| P-3 | 业务主流程缩成 180 字一段、0 张流程图，操作按“4 列简表 + 7 键表单”双写，缺少连贯流程叙述 | P1 | RC-3 | 规范层 | `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prd/prd.v2-trial.md:55`、`:380-433` | P-1 | 已确认 |
| P-4 | 导入导出硬套固定 10 键槽位撑长篇幅，反而在概括中丢失 Design 原文结算表模板 | P2 | RC-4 | 规范层 | `D:/work/ShitPM/references/prd-writing-rules.md:93-97`、`prd.v2-trial.md:437-461` | P-1 | 已确认 |
| P-5 | 局部改写若不改 PRD 职责边界，删掉坏表后单页形态退回旧稿，仍过重；过度追求人话又滑向口语化或翻译腔 | P1 | RC-1 | 规范层 | 对照 `prd.md:508-641` 与 `prd.v2-journey-sample.md`、`prd.v2-merged-sample.md` | P-1, P-3 | 已确认 |

## 3. 根因证据

### RC-1｜PRD 仍按“无原型独立交付”扛全量 UI 字段表，未按 Design 与原型重新划分承载范围

- **根因描述**：现行规范要求 PRD 独立让前端不看原型即可还原全部区块、控件、空值、常规展示字段（`references/prd-writing-rules.md:20`、`:82`、`skills/spm-prd/SKILL.md:12`），忽视界面布局与控件形态在真实交付中由原型承载，而两者的共同事实源是 Design。结果 PRD 不得不把原型画面上一眼可见的列表列、基础筛选框、常规表单字段全部铺成大表，淹没业务流转、规则与异常主线。
- **复现步骤**：
  1. 读取 `D:/work/ShitPM/references/prd-writing-rules.md:19-21`、`:82` 与《垃圾费管理》Design 事实源第四章（页面区块字段与操作设计）。
  2. 对比 `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prd/prd.v2-trial.md` 与同项目 `prd.md` 的正文占比、单页表数。
- **复现结果**：`prd.v2-trial.md` 6 个页面建出 34 张表，正文段落仅 7 段；即使撤销 5/7 列拆表，只要继续按“独立还原 UI”铺字段表，单页篇幅与形态依然接近迭代前旧稿。
- **为什么不是表象级补丁**：如果只润色单篇 PRD 文风而不改“PRD 承载范围”定位，下一次生成任何新模块都会重新长出几十张 UI 规格表。
- **现有机制为什么没解决**：2026-11-24 重构出于防漏考虑取消了删减裁量权，反向固化了“字段全量保留入表”，未把原型可见信息与 PRD 业务规则分层。
- **证据边界**：
  - **已证明**：现行规范 `:82`、`:86-87` 强制字段全量保留与 5/7 列表头（已实查）；用户已于 2026-11-25 明确方向 B 分工，并二次确认字段表达采用「常规字段正文简述 + 关键字段 3~4 列精简表」。
  - **仅推断**：改为正文简述后，研发结合原型与 Design 不会增加沟通成本，且阅读效率显著提升。
  - **待验证**：在《垃圾费管理》重跑稿上以“顺序通读 + 抽表自洽 + Design 事实核对”实测验证。
  - **不在本根因范围内**：本轮不以 `spm-prototype-mark` 是否可用作为分工前提。原型是否带 Mark 不影响 PRD 承载范围的划分，因为界面明细的唯一事实源是 Design；该能力的迭代独立进行（见 O-1）。

### RC-2｜一致性检查脚本用死板表头、固定键名反向绑架文档形态；正文简述路径下字段漏报与幻觉拦截同时失效

- **根因描述**：两个问题并存，严重度不同，不能混为一谈。
  1. **硬门禁（exit 1）**：`prd-consistency-check.py:322-492` 把 `角色权限` 精确 4 列字面表头（`:377`、`:384`）、每个页面节固定 `页面基础规则` 三键（`:431`、`:440`）、`字段规格` 逐列精确等于 7 列录入型或 5 列只读型（`:458`、`:466`）设为 `blocked`，再经 `:2454-2461` 转成 `deterministic_conflict` 并 `exit 1`。只要写 3~4 列弹性字段表或省掉三键，稿子根本进不到比对阶段。
  2. **漏报（exit 0，非阻断）**：`_compare_indexed_structure`（`:2100-2103`）的 `field_missing` 只从 Markdown 字段表检索，不认正文简述，且 `extract_prd_fields`（`:634`）要求表头含“字段”才采集。走全量正文简述后，字段集为空，`field_missing` 会等于 Design 全部字段，归入 `possible_omission`、退出码 0。同一原因让 `field_hallucinated`（`:2119`）失去输入，字段级幻觉拦截一并失效。
- **复现步骤**：
  1. 查阅 `prd-consistency-check.py:239-241`、`:376-385`、`:415-467`、`:598-731`、`:2100-2140`、`:2818-2828`、`:2944-2946`。
  2. 用四种稿件形态各跑一次 `--module 垃圾费管理`：现行 5/7 列试跑稿、4 列弹性字段表稿、关键字段精简表 + 常规字段正文混排稿、导语式页面稿。
- **复现结果**：
  | 稿件形态 | 退出码 | 结论 |
  |---|---|---|
  | 现行 5/7 列 `prd.v2-trial.md` | 0 | `evaluated / needs_semantic_judgment`，det 0、omit 0，属性差异 1；脚本未拦住旧形态 |
  | 4 列弹性字段表 | 1 | `blocked`「字段表表头必须逐列等于 7 列录入型或 5 列只读型标准」 |
  | 无字段表、字段全写正文 | 0 | 141 条 `possible_omission`（其中字段 107 条 = Design 索引全部字段），真实缺口被噪音淹没 |
  | 5 列标准表头 + 编造字段 | 1 | `deterministic_conflict` 命中编造字段，幻觉拦截有效（仅在仍有字段表时成立） |
- **为什么不是表象级补丁**：不改脚本门禁，任何符合方向 B 的人读 PRD 都会被直接 `blocked`；不改字段存在性检索方式，字段说明写得再清楚也会被当成漏项，而且脚本会同时失去幻觉拦截能力——两个方向的失效都不会自己暴露。
- **现有机制为什么没解决**：2026-11-24 六轮修订持续围绕提升静态提取精度收紧表头与标题正则，违背仓库 `AGENTS.md` §1“指令优先于脚本、不为迁就脚本扭曲最终产物”原则；同时 `stage-prep.py:193-247`、`:291` 仍按 5/7 列理解字段表，提取链下游继续沿用旧口径。
- **证据边界**：
  - **已证明**：上述四组退出码与计数为本轮实测；`:377`、`:434`、`:462`、`:2100`、`:2119` 硬拦截与提取逻辑已实查；`stage-prep.py:193-247` 的 5/7 列分支与 `:2247` 的复用关系已实查。
  - **仅推断**：放宽表头与三键门禁、增加正文 Design 词表匹配后，仍能保持对幻觉页面/角色/状态及 3~4 列精简表内编造字段的稳定拦截；正文白名单匹配在真实稿件上的漏匹配率待实测。
  - **待验证**：修改后通过 `test-anti-hallucination.py`、`test-prd-consistency-semantics.py` 及《垃圾费管理》真实重跑验证。

### RC-3｜去对象单元后缺失叙事顺序约束，且操作写法被锁死为“简表 + 7 键表单”

- **根因描述**：废除对象单元后，规范（`references/prd-writing-rules.md:66-91`）未在页面节建立“先业务流转与状态形态、再操作规则、后字段与验收”的阅读顺序，反而规定一上来写基础规则键值和字段规格，并强制复杂写操作拆成 7 个孤立单键（`适用角色 / 输入 / 校验 / 二次确认 / 成功结果 / 失败保留 / 后续去向`）。同时未明确书面语边界，导致人工改写时容易走偏成英文四拍槽位或口语化表达。
- **复现步骤**：
  1. 阅读 `D:/work/ShitPM/references/prd-writing-rules.md:66-91` 与 `D:/work/ShitPM/templates/prd.md:88-165`。
  2. 检视 `prd.v2-trial.md:53-56`、`:296-434` 的正文行数（全篇仅 7 段连贯文字）与操作重复现象。
- **复现结果**：读者进入核心页面先被 3 屏字段表打断，核心写操作既在 4 列简表写一遍又在 7 键清单抄一遍，无法一次通读看清“谁在什么状态下按什么顺序操作、哪里会失败”。
- **为什么不是表象级补丁**：只靠口头提示“写得像人话”缺乏明确结构顺序、详略加权与书面语准则，AI 会在“填表腔”“英文四拍模板腔”“口语体”之间摇摆。
- **现有机制为什么没解决**：`contracts/prd-review-checklist.md:94-96` 反而把“缺 5/7 列字段表、缺 7 键清单”设为 P1 缺陷，正向惩罚自然书面叙述。
- **证据边界**：
  - **已证明**：`prd-writing-rules.md:91`、`templates/prd.md:124`、`prd-review-checklist.md:96` 明确要求 7 键单键清单；`prd.v2-trial.md` 未生成流程图。
  - **仅推断**：确立“三层递进顺序（业务流转与状态形态 → 操作规则 → 页面字段与验收）+ 按页复杂度加权 + 专业书面中文 + 抽表自洽检查”可兼顾可读性与零歧义。
  - **待验证**：在《垃圾费管理》完整重跑稿（涵盖列表页、详情页、汇总页、退场对账页）逐页实测。

### RC-4｜个别项目导出漏写被过度上升为全量固定 10 键导出模板

- **根因描述**：能源数据监测 PRD 曾漏写 10 张导出表的列清单，2026-11-24 规范将其泛化为强约束（`references/prd-writing-rules.md:93-97`、`templates/prd.md:140-163`、`contracts/prd-review-checklist.md:128`），要求任何有导入导出的页面必建 `导入导出规格` 并填满 9~10 个固定键。
- **复现步骤**：
  1. 查阅 `D:/work/ShitPM/references/prd-writing-rules.md:93-97` 与 `D:/work/ShitPM/skills/spm-prd-review/SKILL.md:39`。
  2. 对照 `prd.v2-trial.md:435-461`、`552-565`、`629-641`（每个导出块堆砌 10 行固定键，却漏掉了 Design `:823-824` 的规格与备注原文模板）。
- **复现结果**：把常规文件格式、单行排序等低信息量项强行撑大，挤占真正重要的业务口径（如具体计算列、隔离边界、特殊文案模板）。
- **为什么不是表象级补丁**：不取消固定 10 键槽位，所有带导出的页面都会继续被固定填表模板拖长。
- **现有机制为什么没解决**：规范和 Review 把“导出槽位齐全”当成通用防漏标准，而非“忠实承接 Design 已定义的业务导出口径”。
- **证据边界**：
  - **已证明**：用户已于 2026-11-25 明确“导出只是某个需求的失误，不用上升高度”。
  - **仅推断**：改为“按 Design 实际定义写清导出的触发权限、范围、关键列/模板与限制，不强套 10 键”后，既精简篇幅又不丢关键模板。
  - **待验证**：在《垃圾费管理》3 处导出（清运结算表、门店季度账单、季度账单汇总表、退场对账确认单）重跑验收。

## 4. 三层归属

| 根因/改动 ID | 根因或改动 | 修复层 | 规范层依赖 | 实现层依赖 | 产物层证据 | 不替代的验收 |
|---|---|---|---|---|---|---|
| RC-1, RC-3, RC-4 / F-1 | 重写写作规范、模板、示范样板（PRD 承载范围、常规字段正文简述 + 关键字段精简表、专业书面语、三层顺序、导出降级、mermaid 流程图） | 规范层 | 无 | `context-loading.manifest.json` 标记完整 | 重跑稿结构统计、抽表测试、用户试读 | 规范写清不代表脚本兼容或产物自然可读 |
| RC-1, RC-3, RC-4 / F-2 | 同步 Skill、Review 检查项、辅助参考与 `USAGE.md` | 规范层 | F-1 完成 | 无 | `rg` 零旧规则残留检查 | 文档一致不代表单测和脚本正确 |
| RC-2 / F-3 | 松绑 `prd-consistency-check.py` 结构门禁，补正文 Design 词表匹配与 `role_result` 解耦，`shared_md.py` 补 `in_fence` 跳过，清理 `stage-prep.py` 注释口径 | 实现层 | F-1 锚点定义 | 无 | 重跑稿运行脚本 exit 0 且准确识别真实缺口 | 脚本 exit 0 不替代可读性与语义试读 |
| RC-2 / F-4 | 同步 7 个受影响单测并运行全套目标测试回归 | 实现层 | F-1, F-2 | F-3 完成 | 测试执行原始输出全通过 | 单测全绿不证明真实项目 PRD 好读 |
| 全部 / F-5 | 清理临时试读稿，完整重跑《垃圾费管理》`prd.v2-trial.md` 并完成试读对照 | 产物层 | F-1, F-2 完成 | F-3, F-4 完成 | 重跑稿 + mermaid 主流程图 + Design 逐项对照 + 脚本输出 | 单项目验证不替代历史项目批量迁移 |

### 4.1 规范层

- **权威文件**：
  - `D:/work/ShitPM/references/prd-writing-rules.md`
  - `D:/work/ShitPM/templates/prd.md`
  - `D:/work/ShitPM/references/prd-writing-examples.md`
  - `D:/work/ShitPM/references/prd-scene-checklist.md`
  - `D:/work/ShitPM/references/data-definition-rules.md`
  - `D:/work/ShitPM/skills/spm-prd/SKILL.md`
  - `D:/work/ShitPM/skills/spm-prd-review/SKILL.md`
  - `D:/work/ShitPM/contracts/prd-review-checklist.md`
  - `D:/work/ShitPM/contracts/metadata-anchor-rules.md`
  - `D:/work/ShitPM/USAGE.md`
  - （核查同步）`D:/work/ShitPM/contracts/prd-writing.profile.json`、`D:/work/ShitPM/contracts/fix-propagation-rules.md`、`D:/work/ShitPM/skills/spm-fix/SKILL.md`
- **本轮修复的规则**：
  - **承载范围**：Design 是唯一事实源，原型与 PRD 各自直读 Design。界面布局、控件形态与控件级明细由原型承载，PRD 不复述画面可见信息；PRD 承载业务主流程、流程图、状态流转、角色权限与数据隔离、跨页业务规则、页面操作流程、字段口径和完整验收场景。分工依据是 Design，不以原型是否带 Mark 标注为条件。
  - **专业书面语体**：明确要求克制、简洁、准确的书面业务中文；禁止口语化、聊天气息；禁止套用“入口状态/操作路径/关键结果/落地状态”等模板槽位；禁止在标题/表头中使用“X 与 Y / X 及 Y / X 和 Y”拼名。
  - **页面三层组织、按复杂度加权**：保留 `模块公共规则 + 各平权页面节` 骨架。多状态或重交互页面按“① 业务流转与状态形态 → ② 操作规则与异常边界 → ③ 页面字段、导入导出（按需）、验收场景”组织；简单列表、查询、配置页从简（导语交代入口、权限、默认排序/分页/空态 + 2~3 句核心动作 + 字段说明 + 验收场景），不硬凑空泛流程故事，纯详情页不填“本页不提供筛选”等占位项。
  - **常规字段正文简述 + 关键字段精简表**：每个页面先用连贯段落把常规字段讲清——名称、业务来源、取值或计算口径、校验规则、展示差异；公式、快照、状态差异、动态必填、易混淆命名的关键字段在段落中单独展开。**仅关键字段建 3~4 列精简表**，推荐列「字段名 / 口径说明 / 校验规则」，不复用 7 列录入型与 5 列只读型，不再按页签与弹窗分别建表。逐页判断哪些字段算关键：影响金额计算、状态判定、权限可见性或对外导出列口径的字段算关键，其余进正文段落。列名必须落在脚本可采集范围内——实测 `extract_prd_fields`（`prd-consistency-check.py:634-642`）要求表头含“字段”且另有一列命中 `类型` 或 `说明/含义/用途/展示规则`，否则整表静默跳过：「字段名|类型|说明」「字段名|口径说明|校验规则」「字段|取值口径|说明」「字段名|类型|必填|说明」均被采集；「字段|取值或计算口径|校验与展示」「字段|取值口径|校验」「字段名|取值口径|校验」实测返回空集。推荐列名同时受上条语体约束：禁止含“与”的列名。
  - **字段归属与代价提示**：规范需同时写明两种承载方式的实现代价——脚本字段集来自「精简表行 + 正文命中」两路，精简表里的字段天然被采集，只写进正文的字段依赖正文识别，漏写不产生告警而是直接算作缺失，因此叙述必须覆盖 Design 已定义字段，不能只挑关键字段写；漏写字段在本轮判定为真实缺陷。
  - **操作与导出去重降级**：废除“4 列操作简表 + 7 键固定单键清单”双写，简单操作一句带过，核心写操作用连贯书面段落或有序步骤讲清前置条件、联动、结果与失败保留；导入导出不设固定 10 键强制槽位，按 Design 实际定义的触发权限、范围、关键列或原文模板据实写清。
  - **流程图与状态表达**：含多角色审批或状态分支的模块，在 `业务主流程` 内用 ```` ```mermaid ```` 代码块画主流程，不生成外部图文件、不要求 PNG 或 draw.io 源文件，纯查询/单页简单配置不强制绘图。**`核心状态流转` 必须用状态迁移表**（列「状态 / 触发动作 / 下一状态」），不得只把状态写进 mermaid 图。理由已实测：`prd-consistency-check.py:768-786`、`:830` 的 `_strip_code_blocks` 会剥离 fenced block，图内状态名对脚本不可见，只画在图里等于 Design 状态全部进 `possible_omission`。**首列必须叫「状态」，不能叫「当前状态」**：`:848`、`:871` 的 `state_cols` 只认 `状态/展示状态/下一状态` 三个精确名，用「当前状态」会让初始状态漏提取（实测表头 `当前状态|触发动作|下一状态` 只提取到 `['已通过']`，丢掉 `待确认`；换用「状态」则两个都提取到）。《垃圾费管理》因 `待确认` 同时出现在「下一状态」列里掩盖了这个洞，换一个没有回退路径的项目必然漏。另：mermaid 代码块内不要写以 `|` 开头的行。这原本只是 `shared_md.py:132-170` 不跳过 fenced block 造成的实现瑕疵，本轮由 T-3 直接给 `parse_tables_with_context`、`parse_headings` 补 in_fence 跳过修掉，不把这条反直觉限制写进写作规范当作长期约束。
  - **抽表自洽与通读标准**：Review 纳入“顺序通读可复述流转 + 抽掉任意表格上下文仍自洽 + 书面语克制”审查口径。
- **规则不负责的内容**：
  - 不规定具体前端组件库实现、接口路径、数据库表结构或纯视觉样式。
  - 不修改 Design 与 `spm-prototype-mark` 的规则内容。
  - 不以表格数量、表格行占比、键值行占比等版面统计量作为可读性判据。
- **规范层完成条件**：
  - 上述权威文件完成重写与同步，保持 `<!-- context:...:start/end -->` 标记完整、`context-pack.py` 正常装载。
  - 全规范目录 `rg` 扫描“7 列录入型|5 列只读型|固定单键清单|4 列简表|字段全量保留|4 列角色权限|固定 4 列|角色权限.*4 列|drawio|同名 PNG”返回 0 命中（排除 `docs/plans/` 历史记录）。

### 4.2 实现层

- **权威实现或真实消费者**：
  - `D:/work/ShitPM/scripts/python/prd-consistency-check.py`
  - `D:/work/ShitPM/scripts/python/shared_md.py`（`parse_tables_with_context`、`parse_headings` 由 `prd-consistency-check.py` 复用）
  - `D:/work/ShitPM/scripts/python/stage-prep.py`（仅 `--legacy` 路径复用，只清理注释口径）
  - 消费者与测试：`D:/work/ShitPM/scripts/python/test-prd-consistency-semantics.py`、`test-prd-simplification.py`、`test-design-index.py`、`test-anti-hallucination.py`、`test-phase7-scenarios.py`、`test-prd-style-lint.py`、`test-context-loading.py`、`test-shitpm-regression.py`、`test-resource-integrity.py`
- **本轮修复的机制**：
  - `evaluate_prd_page_structure`（`:322-492`）：删除字段表逐列匹配 5/7 列硬门禁（`:458-467`）；删除强制独立 `页面基础规则` 子标题及固定三键阻断（`:415-440`）；`角色权限` 表校验放宽为首列含“角色”且列数 ≥ 2；`验收场景` 校验接受带数据行的表或非空列表条目；保留模块、`模块公共规则`、`角色权限` 表、三段式页面节编号、每页 `验收场景` 五项轻骨架校验。
  - 角色与权限提取（`:943-1042`）：`extract_prd_roles` 与 `extract_prd_permission_capabilities` 同步放宽表头判定（首列含“角色”且列数 ≥ 2，不再要求逐列等于 `角色/核心能力/可见数据范围/隔离规则`）。**必须连带改列定位**：`extract_prd_permission_capabilities:995` 现用固定索引 `value = row[1].strip()` 取核心能力，表头放宽后两列表（如 `角色|可见数据范围`）会把数据范围当成核心能力喂进权限能力比对；改为按表头名定位「核心能力」列，找不到该列时跳过该表而不是取第 2 列。
  - 字段提取与存在性比对（`:598-731`、`:2093-2141`）：`extract_prd_fields` 在字段表之外增加正文提取路径——以 Design 索引字段名集合为词表，按页面节范围在正文中做匹配，只用于消除假 `field_missing`。**该路径是纯白名单匹配，不产生候选名**：词表内没有的名字永远不会被它识别出来，因此它本身不可能产出幻觉。`_compare_indexed_structure` 的 `field_missing` 同时认可字段表提取集与正文命中集。**确定性 `field_hallucinated`（exit 1）只由 3~4 列关键字段精简表驱动**（`:2119` 遍历的 `prd_fields` 就是字段表提取结果）；正文里编造的字段名不进入确定性拦截，交 `spm-prd` 自检与 `spm-prd-review` 语义对照——理由：要抓纯正文里的编造字段就得做自由抽取，自由抽取的误报量与字段表头放宽叠加后无法用「归因清单」人工核实，会重新把噪音变成阻断。
  - 页面权限与角色提取（`:942-1040`）：`_page_base_rule_values` 当前在 `:952-954` 硬要求页面节存在 `页面基础规则` 子标题，否则整页 `continue`——松绑固定三键后，写导语式页面的稿子会让 `extract_prd_permission_pages`、`extract_prd_permission_role_pairs` 返回空集，进而使 `perm_result`、`perm_pair_result` 缺失项暴涨，并让 `compare_permission_polarity`（`:1541`）失去输入、权限反转漏检（反转计入 `deterministic_conflicts`，是 exit 1）。因此必须同步改造该函数：页面节无 `页面基础规则` 子标题时，以页面节自身 H4 至首个 H5 之间的导语段落为取值区间，键支持 `- **键**：`、`> **键**：`、`**键**：` 三种写法，并从导语中识别入口、适用角色与可见数据范围。
  - **配套：`role_result` 必须与页面权限分支解耦**（`:2738-2754`）。现行逻辑用 `both_sides_extracted`（依赖 `prd_has_page_semantic`，即页面级角色对是否提得到）一把决定 `perm_result`、`perm_pair_result`、`role_result` 三者；一旦某页导语提不到角色，`role_result` 被整体覆盖成 `not_evaluated`，连 `角色权限` 表里编造的角色都不再进 `deterministic_conflicts`（`:2811`/`:2846`）——反幻觉能力随可读性改造一起丢失，且静默。改造要求：`role_result` 只取决于 `extract_prd_roles` 的产出与 Design 角色清单，不受 `prd_perm_pages`/`prd_perm_pairs` 是否为空影响。
  - 规范侧配套约束：每页顶部保留 1~3 行轻量加粗键（`菜单路径`、`适用角色`、`可见数据范围`），删除的是 `页面基础规则` 子标题与其中的占位键，不是这三个键本身。这样权限提取不依赖导语猜测，导语回退只是兜底。
  - `find_page_body_landing_issues`（`:2161-2210`）：**实测只需撤回原判断**——它比对的是"Design 页面名 vs 模块下 H4 页面节标题名 + 合并/并入说明"，不读正文段落也不读字段，正文简述改写不会影响其输出。因此本条不列为改造项，也不要求改造前后计数对比；若 T-3 跑完发现该计数有变动，说明改动波及了标题解析，属于意外，回头查而不是调判据。
  - `STRUCTURE_CONTAINER_HEADINGS`（`:243-247`）：补齐新版常用页面子标题，避免页面/对象上下文误判。
  - `stage-prep.py`（`:193-247`、`:291`）：**降级为口径清理，不是改造项**。实测 `_build_field_attributes` 唯一调用点是 `:317`，`_load_design_entities_from_md` 只在 `_extract_legacy_design_states`（`:2273`）和 `:2426` 的 `legacy-stage-prep` 分支被调；有 `manifest` 的项目走 `structure_source = "design-index"`（`:2420`），`design-index.py` 也不 import stage-prep。即 PRD 主链不经过它。本轮只改注释与分支说明，把“5/7 列是权威字段格式”的表述去掉，不碰行为、不要求实测提取结果不变。
- **实现层不承担的判断**：
  - 不通过正则判断“正文语体是否口语化”“是否抽表自洽”“业务流转是否讲透”——全部交由 `spm-prd` 自检与 `spm-prd-review` 人工/AI 语义审查。
  - 不判断 mermaid 图画得对不对——图形正确性由 Review 与人工试读负责；脚本只保证状态迁移表可提取。
- **实现层完成条件**：
  - `prd-consistency-check.py` 对关键字段精简表稿、4 列弹性字段表、导语式页面边界返回 `evaluated` 且不误阻断；对幻觉页面、幻觉角色、幻觉状态、幻觉字段仍稳定返回 `deterministic_conflict`（exit 1）。
  - 正文简述路径下 `possible_omissions` 的字段项必须全部可归因。改造前基准实测 107 条 = Design 全量（正文简述路径未识别任何字段）；改造后 T-3 需输出逐条归因清单，每个剩余字段项标注「真实漏写」或「已登记语义判断」，归因完毕才算通过。条数本身不是判据，禁止用条数下降充当通过证据。
  - 全部 9 个相关 Python 测试文件逐个运行通过，区分历史基线（若有）与本轮改动。

### 4.3 产物层

- **目标产物**：
  - `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prd/prd.v2-trial.md`（主流程图以 mermaid 代码块内嵌，`核心状态流转` 用状态迁移表）
- **本轮要证明的结果**：
  - 覆盖《垃圾费管理》全部 6 个页面（清运商户档案、清运商户档案详情、季度账单、季度账单详情、季度账单汇总、退场对账）及 `模块公共规则`；常规字段用正文段落承载、关键字段只保留 3~4 列精简表、无 5/7 列拆表、无 7 键双写、无占位废话、无口语化与模板槽位腔。
  - 每个页面用连续段落把本页 Design 已定义字段讲清，涉及计算、快照、校验、命名约束的关键字段重点展开；结算表规格/备注原文模板、门店账单隔离与命名、菜单显隐与角色切换、列表默认排序与分页、6 页验收场景全部无损承接 Design。
  - 抽掉任意表格，整篇业务流程、状态切换与操作规则仍通顺自洽；主流程图能让人一次读出角色交接与状态分支。
- **产物层不接受的替代证据**：
  - 不接受仅 `prd-style-lint.py` exit 0 作为可读性证明：该脚本实测对 34 张表的试跑稿输出“无问题”、EXIT=0，对本轮目标病证零敏感。
  - 不接受仅 `prd-consistency-check.py` exit 0 或仅单测全绿作为产物有效证明。
  - 不接受表格数量、表格行占比等版面统计量作为可读性判据。
- **产物层完成条件**：
  - `prd-style-lint.py` 退出码 0；`prd-consistency-check.py --module 垃圾费管理`（通过 stdin 传入 `prd.v2-trial.md` 或临时验证而不覆盖正式 `prd.md`）无 `deterministic_conflict`，且 `possible_omission` 逐项核实无真实漏项。
  - mermaid 代码块结构自检通过（代码块非空、首行为 `flowchart`/`graph`/`sequenceDiagram`/`stateDiagram-v2` 之一、每条边两端节点在图中均有定义、图中出现的状态名与 `核心状态流转` 表的当前状态与下一状态集合一致），`核心状态流转` 状态表可被脚本提取。本轮不要求渲染验证：`mmdc` 未安装，仓库内无 mermaid 渲染器，渲染观感由用户自行在编辑器查看。
  - 完成 Design 事实无损对照、抽表自洽检查，交付用户终审试读。

## 5. 用户必须决策的事项

| ID | 决策问题 | 为什么阻塞 | 选项及取舍 | 影响层 | 影响范围 | 当前状态 |
|---|---|---|---|---|---|---|
| D-1 | PRD 与原型对界面明细的承载分工（方向 A vs 方向 B） | 决定 PRD 是否继续逐页铺全量 UI 字段表 | A：保齐全量 UI 字段表、仅修回旧书面语；B：界面布局与控件明细由原型承载，PRD 聚焦业务流转、状态、权限、核心规则、字段口径与验收，分工依据为 Design | 规范、实现、产物 | 全局 PRD 规范、脚本、产物 | 已决策：选 B（2026-11-25） |
| D-2 | PRD 中字段的表达方式 | 决定是否建字段表及脚本如何判定字段存在 | A：常规字段彻底不提；B（本轮选定）：常规字段用正文连续段落简述 + 关键字段保留 3~4 列精简表；C：全部字段正文简述、彻底不建字段表 | 规范、实现、产物 | 页面节、一致性脚本 | 已决策：选 B（2026-11-25 二次确认；精简表列数 3~4 列，不复用 5/7 列） |
| D-3 | 导出规格是否维持固定 10 键重模板 | 决定导出节篇幅与审查判据 | A：维持固定 10 键强制模板；B：按具体需求据实写清关键口径、范围、特殊列或模板，不上升为通用重模板 | 规范、产物 | `prd-writing-rules.md`、`prd-review-checklist.md` | 已决策：选 B（2026-11-25） |
| D-4 | 正文语言风格 | 避免再次滑向口语体或英文模板槽位腔 | 统一采用克制、准确、连贯的书面业务中文 | 规范、产物 | 规范、示范样板、试跑稿 | 已决策：克制书面语（2026-11-25） |
| D-5 | 一致性检查脚本边界 | 不松绑则方向 B 产物必然被 `blocked` | 移除 5/7 列表头与页面固定三键阻断；字段存在性同时认可正文简述与字段表；保留模块/页面/角色/状态及精简表内编造字段拦截 | 实现 | `prd-consistency-check.py`、`shared_md.py`、`stage-prep.py` 及 9 个目标测试 | 已决策：按清单松绑（2026-11-25） |
| D-6 | 是否确认本迭代计划并开始执行 | 遵循计划确认后再改动仓库规范与代码原则 | 确认执行 / 提出局部修订 | 全部 | 本计划 T-0 ~ T-6 | 待决策 |
| D-7 | 流程图载体 | 决定产物形态与判据能否执行 | A：draw.io 源文件 + 同名 PNG（`scripts/` 下零 drawio 能力，判据不可执行）；B（本轮选定）：mermaid 代码块内嵌文档，状态另用状态迁移表 | 规范、产物 | `prd-writing-rules.md`、`templates/prd.md`、`spm-prd/SKILL.md`、`prd-review-checklist.md`、`USAGE.md` | 已决策：选 B（2026-11-25） |
| D-8 | 本轮是否以 `spm-prototype-mark` 为前置 | 决定分工论证的地基与是否阻塞执行 | A：等 prototype-mark 就绪再分工；B（本轮选定）：分工依据为 Design，不以原型标注能力为前提，prototype-mark 另行迭代 | 规范、产物 | 本计划全部 | 已决策：选 B（2026-11-25） |

## 6. 执行顺序

| 步骤 | 前置条件 | 层级 | 动作 | 修改范围 | 交付物 | 完成判据 | 失败后的动作 |
|---|---|---|---|---|---|---|---|
| T-0 | D-6 确认 | 证据 | 记录当前 PRD 改动文件清单（25 个）与基线测试状态；确认 5 个 `prototype-mark` 文件不在改动范围内；另记录 `references/prd-glossary-format.md`、`references/verification-and-oracle.md`、`contracts/context-loading.manifest.json` 三个同批未提交文件的归属（本轮只读核对，不改） | 只读 | 基线清单与测试快照 | 清单无遗漏、三个未归属文件已有交代，隔离边界明确 | 停止并核对工作区状态 |
| T-1 | T-0 完成 | 规范 | 重写 `prd-writing-rules.md`、`templates/prd.md`、`prd-writing-examples.md` | 上述 3 文件 | 方向 B 权威规范、轻模板、书面语样板 | context 标记完整，`context-pack.py` 正常装载，无旧 5/7 列字段表、7 键清单、drawio 引用残留 | 修正标记或冲突表述后重试 |
| T-2 | T-1 完成 | 规范 | 同步 `spm-prd`、`spm-prd-review`、`prd-review-checklist`、`prd-scene-checklist`、`data-definition-rules`、`metadata-anchor-rules`、`USAGE.md` 及核查其余 3 处辅助文件 | 规范层其余文件 | 口径一致的全套 Skill 与契约 | 全规范目录 `rg` 扫描旧约束为 0，无内部自相矛盾 | 补齐漏改处，不进入 T-3 |
| T-3 | T-2 完成 | 实现 | 改造 `prd-consistency-check.py` 结构门禁、角色权限提取、正文 Design 词表匹配与 `role_result` 解耦；`shared_md.py` 补 `in_fence` 跳过；清理 `stage-prep.py` 注释口径 | `prd-consistency-check.py`、`shared_md.py`、`stage-prep.py` | 松绑后的一致性检查脚本 | 语法通过；混排稿 exit 0 且输出逐条归因清单（每项标注真实漏写或已登记语义判断，无未归因项）；4 列弹性表不再 blocked；导语式页面权限不空集；mermaid `|` 行不产生幽灵表 | 保留证据并修正提取逻辑 |
| T-4 | T-3 完成 | 实现 | 同步受影响测试夹具与断言，逐个运行 9 个 Python 测试文件验证回归 | `scripts/python/test-*.py`（仅受影响测试） | 全绿测试输出 | 9 个测试全部退出码 0，幻觉拦截用例全部有效 | 定位失败用例并区分基线或回归，不跳过 |
| T-5 | T-4 完成 | 产物 | 清理 3 个临时试读文件；按新规范完整重跑《垃圾费管理》`prd.v2-trial.md`，主流程用 mermaid 代码块，状态用迁移表 | `垃圾费管理/output/prd/prd.v2-trial.md`（不碰 `prd.md`，不建 `diagrams/`） | 方向 B 完整试跑稿 | 全 6 页覆盖、mermaid 代码块结构自检通过（不要求渲染）、抽表自洽、书面语克制 | 重写不达标页面直到满足判据 |
| T-6 | T-5 完成 | 产物 | 对 `prd.v2-trial.md` 跑 `prd-style-lint.py`、`prd-consistency-check.py`、Design 逐项对照，输出验收记录 | 只读（可按需写执行报告） | 分层验收结果与旧版对照 | lint exit 0、consistency 无确定性冲突、事实无损、提交用户试读 | 若暴露规范或脚本缺口，回退对应层修正 |

## 7. 每步完成判据

### 7.1 步骤判据

#### T-0｜基线盘点、隔离确认

- **输入**：`git status --short`、9 个 Python 测试路径。
- **动作**：核对当前工作区未提交文件归属，明确排除 5 个 `prototype-mark` 文件与正式 `prd.md`。
- **必须留下的证据**：受保护文件列表、本轮目标文件清单。
- **完成判据**：
  - 5 个 `prototype-mark` 文件明确保护。
  - `references/prd-glossary-format.md`、`references/verification-and-oracle.md`、`contracts/context-loading.manifest.json` 三个同批未提交文件已在清单中标注归属（属上一轮遗留或本轮同步对象），无“来源不明”项。
  - 本轮目标文件无越界。
- **不能据此宣布的结论**：不能证明规范或代码改动有效。

#### T-1｜重写核心写作规范、模板、样板

- **输入**：本计划 §4.1 规则定调、现有 3 份文件及 `context-loading.manifest.json` 标记要求。
- **动作**：重写 `references/prd-writing-rules.md`、`templates/prd.md`、`references/prd-writing-examples.md`。
- **必须留下的证据**：`context-pack.py --project-root <项目根> --stage prd --pass writing` 与 `--pass module` 装载成功输出；样板无口语化、无英文四拍槽位、无 5/7 列拆表、无 drawio 引用。
- **完成判据**：
  - 明确 PRD 承载范围与 Design 事实源关系、常规字段正文简述与关键字段精简表的分界、三层页面顺序、书面语准则、导出降级、抽表自洽、mermaid 主流程与状态迁移表分工。
  - 示范样板同时覆盖重交互页与轻量汇总页，体现详略加权，并给出含 mermaid 代码块的正确示例。
- **不能据此宣布的结论**：不能宣布其余 Skill、脚本或真实产物已同步。

#### T-2｜同步全套 PRD Skill、Review 契约、辅助文档

- **输入**：T-1 定稿的 3 份核心文档。
- **动作**：逐份更新 `skills/spm-prd/SKILL.md`、`skills/spm-prd-review/SKILL.md`、`contracts/prd-review-checklist.md`、`references/prd-scene-checklist.md`、`references/data-definition-rules.md`、`contracts/metadata-anchor-rules.md`、`USAGE.md`，并核查 `prd-writing.profile.json`、`fix-propagation-rules.md`、`spm-fix/SKILL.md`。
- **必须留下的证据**：全仓库 `rg` 搜索旧约束词（`7 列录入型|5 列只读型|固定单键清单|4 列简表|字段全量保留|4 列角色权限|固定 4 列|角色权限.*4 列|drawio|同名 PNG`）结果为空（排除 `docs/plans/`）。**词表 0 命中不等于禁令消失**：另需输出「反向禁令清单」——列出 `references/`、`templates/`、`contracts/`、`skills/`、`USAGE.md` 中所有含“禁止/严禁/不得”且指向文档形态、篇幅或字段删减的句子（已知至少含 `references/prd-writing-rules.md:82`「严禁删减业务字段」、`:91`「禁止把多按钮、多条件页面压成散文段」），逐条判定删除或改写并记录处置结果。
- **`详见原型` 禁词必须保留**：`contracts/prd-writing.profile.json:17` 的 `forbidden_expressions`（`:10-31`）当前含 `"详见原型"`。方向 B 之后这条禁令反而更关键——一旦允许"某字段详见原型"，常规字段的正文简述就会被逐条掏空，PRD 退化成原型索引页。T-2 需明确写死：该禁词保留，字段的取值口径与校验规则必须写在 PRD 正文，原型只承载控件形态与布局，不替代字段说明。同批禁词（"按配置""按规范""同常规""待补充""需支持""需考虑""待定""按业务规则""具体数值见""TBD""TODO" 等）一并保留。
- **完成判据**：
  - `spm-prd` 与 `spm-prd-review` 判据完全一致，不再把缺 5/7 列字段表、缺字段表或缺 10 键导出判为 P1。
  - `USAGE.md` 如实说明 PRD 与原型对 Design 的分工，以及字段正文简述的落地要求。
- **不能据此宣布的结论**：不能宣布脚本执行正常或真实产物合格。

#### T-3｜松绑 `prd-consistency-check.py` 结构门禁、字段比对，清理 `stage-prep.py` 口径

- **输入**：`D:/work/ShitPM/scripts/python/prd-consistency-check.py`、`D:/work/ShitPM/scripts/python/stage-prep.py`、`D:/work/ShitPM/scripts/python/shared_md.py` 及 T-1/T-2 定稿。
- **动作**：修改 `evaluate_prd_page_structure`、`extract_prd_roles`、`extract_prd_permission_capabilities`、`_page_base_rule_values`、`extract_prd_fields`（`:638` 列名判定）、`extract_prd_states`（`:848`、`:871` 列名兼容）、`_compare_indexed_structure`、`role_result` 覆盖段（`:2738-2754`）、`STRUCTURE_CONTAINER_HEADINGS`；`shared_md.py` 的 `parse_tables_with_context` 与 `parse_headings` 增加 in_fence 跳过；修正 `stage-prep.py` 中把 5/7 列表述为权威格式的注释与分支说明。
- **必须留下的证据**：`python -m py_compile` 通过；四种稿件形态（5/7 列旧稿、4 列弹性表、关键字段精简表 + 常规字段正文、导语式页面）运行输出；注入幻觉页面/角色/字段仍退出码 1；改造前后 `possible_omissions` 字段条数与逐条归因清单（改造前实测 107 条 = Design 全量）。
- **完成判据**：
  - 删掉 5/7 列表头与固定三键 `blocked` 门禁。
  - 正文简述的常规字段不再产生假 `field_missing`；判据是逐条归因清单（每条剩余字段项标注“真实漏写”或“已登记语义判断”），不是漏报条数下降本身。
  - **推荐精简表头 `字段名\|口径说明\|校验规则` 被 `extract_prd_fields` 正常采集**（该表头含“说明”改造前即可采集）；同时放宽 `:638` 列名词表纳入 `口径`/`校验`，使不含“说明”字的 `字段名\|取值口径\|校验`（改造前实测返回空集）也能正常采集，并留放宽前后的表头采集对照表。
  - **状态表首列用「状态」时前后两个状态都提取到**；若规范允许「当前状态」，则 `:848`、`:871` 的 `state_cols` 必须补该名，并留无回退路径状态的对照实测。
  - **`role_result` 不再被页面权限分支覆盖**：构造「页面导语提不到角色 + `角色权限` 表含编造角色」的稿子，仍返回 exit 1。
  - 幻觉页面、幻觉角色、幻觉状态保持 exit 1；**字段级幻觉拦截的有效范围明确限定为 3~4 列精简表覆盖的字段**，正文中的编造字段名不纳入确定性拦截（由 Review 语义对照负责），此口径在计划与规范中一致表述。
  - `shared_md.py` 跳过 fenced block 后，mermaid 图内 `|` 行不再产生幽灵表格，且原有表格解析用例全部通过。
- **不能据此宣布的结论**：不能宣布全套回归测试通过或真实 PRD 好读。

#### T-4｜同步并运行受影响测试套件

- **输入**：T-3 完成后的脚本及 9 个目标测试文件。
- **动作**：更新受旧门禁/旧断言影响的测试夹具与断言，新增“正文简述字段不误报缺失 + 关键字段精简表被采集（含 `字段名|口径说明|校验规则`）+ 弹性表头放行 + 精简表内编造字段仍被拦截 + 幻觉角色/状态仍拦截 + 页面导语提不到角色时幻觉角色仍拦截 + 导语式页面权限不空集 + mermaid 图内 `|` 行不产生幽灵表格”用例，逐个运行全部 9 个测试（直接执行 `python scripts/python/<test>.py`）。
- **必须留下的证据**：9 个测试脚本原始执行退出码与通过计数。
- **完成判据**：
  - 9 个测试全部退出码 0。
  - **幻觉拦截有效性按字段表覆盖范围评估，不按“全量字段”评估**：字段级幻觉拦截（`_compare_indexed_structure:2119` 遍历 `prd_fields`）只覆盖 3~4 列精简表里的字段，这是本迭代的既定边界，不是回归。判据要求：精简表内注入的编造字段必须 exit 1；正文里单独编造的字段名不要求脚本拦截，由 `spm-prd-review` 语义对照覆盖。
  - 未通过删弱反幻觉测试换取绿灯。
- **不能据此宣布的结论**：单测全绿不能替代真实项目 PRD 试跑与可读性验收。

#### T-5｜重跑《垃圾费管理》方向 B 完整 PRD

- **输入**：《垃圾费管理》Design 唯一事实源（`设计地图.md`、`垃圾费管理系统级基线.md`、`垃圾费管理.md`、`跨模块契约`）及新规范。
- **动作**：删除 3 个临时试读文件；按新规范从零重写 `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prd/prd.v2-trial.md`（不碰 `prd.md`），`业务主流程` 写 mermaid 代码块，`核心状态流转` 写状态迁移表。
- **必须留下的证据**：重跑稿路径、mermaid 代码块全文与结构自检结果（首行图类型、边两端节点定义、状态名与状态迁移表集合比对）、状态迁移表提取结果、与旧 `prd.v2-trial.md` 的正文段数与单页表数对照。
- **完成判据**：
  - 覆盖全部 6 个页面，普通列表/查询页简练，核心详情页流转清晰。
  - 每个页面用连续段落覆盖本页 Design 已定义字段；关键字段、公式、尾差、快照、并发、降级、结算表与门店账单原文模板、6 页验收零丢失。
  - 全文为克制书面业务中文，无口语化、无英文四拍槽位、无 5/7 列拆表、无机器后缀。
- **不能据此宣布的结论**：未跑完脚本验证与用户试读前不能宣布产物验收通过。

#### T-6｜端到端检查、交付试读

- **输入**：T-5 生成的 `prd.v2-trial.md` 与内嵌 mermaid 流程图。
- **动作**：运行 `prd-style-lint.py` 与 `prd-consistency-check.py --module 垃圾费管理`（通过 stdin 读取 `prd.v2-trial.md`，不改动 `prd.md`）；逐项抽检 Design 事实无损与抽表自洽；汇总分层验收结果交用户试读。
- **必须留下的证据**：lint 原始退出码与输出、consistency 原始退出码与分类摘要、Design 逐项对照结果。
- **完成判据**：
  - `prd-style-lint.py` 退出码 0。**注意该脚本对可读性零敏感**：实测它对现行 34 张表的 `prd.v2-trial.md` 也输出“无问题”并退出 0，所以 lint 通过只证明格式与禁词没退化，不能作为“稿子像人写的”的证据。
  - `prd-consistency-check.py` 退出码 0（无 `deterministic_conflict`），`possible_omission` 逐条核实无真实业务缺口。
  - 5 个 `prototype-mark` 文件和《垃圾费管理》正式 `prd.md` 均未被修改。
- **不能据此宣布的结论**：单项目试跑通过不能推断全量历史项目均已完成迁移。

### 7.2 每项改动卡

#### F-1｜重写 PRD 核心写作规范、模板、示范样板

- **表象**：`prd.v2-trial.md` 单页 9 张表，主流程仅 180 字，像规格速查表；局部改写时缺乏书面语与承载范围基准易走偏。
- **根因**：RC-1、RC-3、RC-4。
- **根因证据**：`references/prd-writing-rules.md:82-97`、`templates/prd.md:92-163`、`prd.v2-trial.md:55`、`:296-490`。
- **修复层**：规范层。
- **修改内容**：在 `references/prd-writing-rules.md`、`templates/prd.md`、`references/prd-writing-examples.md` 落地 PRD 承载范围与 Design 关系、克制书面语、三层页面顺序、常规字段正文简述 + 关键字段 3~4 列精简表（废除 5/7 列拆表）、去操作双写、导出降级、mermaid 主流程与状态迁移表分工、抽表自洽要求。
- **不修改哪一层**：不修改 Design 规范、不修改 `spm-prototype-mark`、不修改实现层脚本。
- **最终产物证据**：重跑后的《垃圾费管理》`prd.v2-trial.md` 与用户试读评价。
- **仅有哪种证据时仍不能宣布完成**：仅有规范写完或 `context-pack.py` 装载通过，未完成脚本同步与真实项目重跑验收。

#### F-2｜同步 Skill、Review 检查项、辅助文档口径

- **表象**：`spm-prd`、`spm-prd-review`、`prd-review-checklist.md`、`data-definition-rules.md`、`USAGE.md` 仍要求 5/7 列字段表、7 键操作清单、固定 10 键导出、全量 UI 字段表与 drawio 流程图。
- **根因**：RC-1、RC-3、RC-4。
- **根因证据**：`contracts/prd-review-checklist.md:90-97`、`:173`、`skills/spm-prd/SKILL.md:73-75`、`:126`、`templates/prd.md:52`、`references/prd-writing-rules.md:123`、`USAGE.md:129`、`:215`、`:222`。
- **修复层**：规范层。
- **修改内容**：同步全部关联 Skill 与契约文件，消除新旧规范冲突；Review 新增“顺序通读流转清晰、抽表骨架自洽、书面语克制”审查项，删除“缺字段表/缺 7 键清单/drawio PNG 缺失”类 P1。
- **不修改哪一层**：不修改实现层脚本与真实项目正式文档。
- **最终产物证据**：全规范目录 `rg` 扫描旧规则词（含 `4 列角色权限|固定 4 列|角色权限.*4 列`）与 `drawio|同名 PNG` 均 0 命中，且 T-2 的「反向禁令清单」全部处置完毕（无“保留”状态的冲突句）。
- **仅有哪种证据时仍不能宣布完成**：仅有文档扫描通过，未运行实现层脚本与产物试跑。

#### F-3｜松绑 `prd-consistency-check.py` 门禁、补正文简述字段比对、清理 `stage-prep.py` 口径

- **表象**：脚本对非 5/7 列表头、无固定三键报 `blocked`（exit 1）；只写在正文里的常规字段报假 `field_missing`；松绑三键但不同步改造 `_page_base_rule_values` 时，导语式页面权限提取返回空集，权限缺失项暴涨且权限反转漏检。
- **根因**：RC-2。
- **根因证据**：`scripts/python/prd-consistency-check.py:376-467`、`:598-731`、`:2100-2140`、`:2818-2828`、`scripts/python/stage-prep.py:193-247`、`:291`。
- **修复层**：实现层。
- **修改内容**：删掉 5/7 列字段表头与固定三键阻断；放宽 `角色权限` 表与弹性表解析并改为按表头名定位「核心能力」列；`field_missing` 同时认可正文命中（正文路径只做 Design 词表白名单匹配，不产生候选名）；`role_result` 与页面权限分支解耦；同步改造 `_page_base_rule_values`，页面节无 `页面基础规则` 子标题时改从页面导语取值，保住权限页/权限角色对/权限反转三条比对链路；`shared_md.py` 补 in_fence 跳过；`stage-prep.py` 的 5/7 列分支只改注释口径，不动行为。
- **不修改哪一层**：不修改 `design-index.py`、不修改 `prd-style-lint.py`、不修改 `prototype-mark-notes.py`。
- **最终产物证据**：重跑的 `prd.v2-trial.md` 执行脚本退出码 0，字段漏报逐条归因清单完成（无未归因条目），且注入幻觉测试仍返回退出码 1，导语式页面权限提取不再返回空集。
- **仅有哪种证据时仍不能宣布完成**：仅有脚本退出码 0，未通过 9 个回归测试及真实 PRD 人工核对。

#### F-4｜同步受影响单测并验证回归

- **表象**：现有单测（如 `test-prd-consistency-semantics.py:296-311`、`test-prd-simplification.py:90-91`）仍断言旧 5/7 列表头与固定三键阻断。
- **根因**：RC-2。
- **根因证据**：`rg` 扫描 `scripts/python/test-*.py` 命中清单。
- **修复层**：实现层。
- **修改内容**：按新契约更新受影响单测夹具与断言，新增“正文简述字段不误报缺失 + 关键字段精简表采集 + 精简表内编造字段拦截 + 弹性表头放行 + 页面导语提不到角色时幻觉角色仍拦截 + 导语式页面权限不空集 + mermaid `|` 行不产生幽灵表”测试用例，跑通全部 9 个测试。
- **不修改哪一层**：不修改规范层文档，不修改无关模块测试。
- **最终产物证据**：9 个测试脚本原始通过输出。
- **仅有哪种证据时仍不能宣布完成**：仅有单测全绿，未在真实项目试跑产物并验证可读性。

#### F-5｜重跑《垃圾费管理》方向 B 完整 PRD

- **表象**：现有 `prd.v2-trial.md` 不像人写、无流程图、字段表堆砌，且同目录残留 3 个讨论期临时试读文件。
- **根因**：RC-1 ~ RC-4 在产物层的综合体现。
- **根因证据**：`prd.v2-trial.md` 实测（34 张表、7 段正文、0 图）。
- **修复层**：产物层。
- **修改内容**：清理 3 个临时试读稿；严格按新规范与 Design 事实源重写 `prd.v2-trial.md`，常规字段用正文段落承载、关键字段只保留 3~4 列精简表，`业务主流程` 内嵌 mermaid 图，`核心状态流转` 用状态迁移表。
- **不修改哪一层**：不修改《垃圾费管理》正式 `prd.md`、不修改 Design 事实源、不修改 Prototype 源码。
- **最终产物证据**：新版 `prd.v2-trial.md`、内嵌 mermaid 图、lint 与 consistency 原始输出、Design 逐项对照结果。
- **仅有哪种证据时仍不能宣布完成**：仅有脚本通过而未经用户试读确认手感达标。

## 8. 失败/停止条件

| 触发条件 | 说明 | 处理动作 | 是否允许继续 |
|---|---|---|---|
| D-6 未获确认 | 用户未拍板本计划或要求调整方案边界 | 停留在计划修订阶段，不改动任何规范、代码或产物 | 否 |
| 误触保护文件 | 发现改动波及 5 个 `prototype-mark` 未提交文件或正式 `prd.md` | 立即停止并恢复受保护文件 | 否 |
| 松绑导致反幻觉失效 | `test-anti-hallucination.py` 无法稳定拦截幻觉页面、角色、状态，或 3~4 列精简表内的编造字段不再进 `deterministic_conflicts` | 停止推进至产物层，修复脚本提取逻辑 | 否 |
| 正文简述字段漏写失控 | 正文路径只做 Design 词表白名单匹配，不产候选名；若实测仍有大量 Design 已定义字段因写法差异匹配不到，使 `field_missing` 无法人工归因 | 回到实现层调整匹配口径（放宽同义写法或在页面节范围上收窄），不进入产物层 | 否 |
| 角色幻觉拦截被导语关闭 | 页面导语提不到角色时 `role_result` 仍被覆盖成 `not_evaluated`，`角色权限` 表里的编造角色不再 exit 1 | 回到实现层解耦 `role_result` 与页面权限分支，未解耦前不进入产物层 | 否 |
| mermaid 图被当作事实来源 | 出现状态只写在图里、`核心状态流转` 缺表，或图内 `|` 行被解析成幽灵表格 | 回到规范层或重跑对应页面修正 | 否 |
| 重跑稿出现事实丢失或语体回退 | Design 核心公式、快照、模板、权限或验收丢失，或再次出现表格堆砌/口语化/模板槽位腔 | 回到规范层或重跑对应页面修正，不交付带病产物 | 否 |
| 仅单测或脚本通过但产物未验证 | 缺少真实重跑稿与流程图实测证据 | 标记部分完成，不得宣布完成 | 否 |

## 9. 最终验收

### 9.1 规范是否正确

- **权威文件**：`references/prd-writing-rules.md`（11 节，含承载分工、字段表达、流程图与状态表达）、`templates/prd.md`（155 行）、`references/prd-writing-examples.md`（233 行）为唯一口径；`skills/spm-prd/SKILL.md`、`skills/spm-prd-review/SKILL.md`、`contracts/prd-review-checklist.md`、`references/data-definition-rules.md`、`references/prd-scene-checklist.md`、`USAGE.md` 已同步
- **规则一致性证据**：旧口径扫描词表（`7 列录入型|5 列只读型|固定单键清单|4 列简表|字段全量保留|4 列角色权限|固定 4 列|角色权限.*4 列|drawio|同名 PNG|output/prd/diagrams`）全仓命中仅剩测试的 forbidden 断言、`prd-consistency-check.py:323` 的反向 docstring、`references/prd-writing-rules.md:88` 的验收表 4 列、`skills/spm-prd/SKILL.md:139` 的「不建 `output/prd/diagrams/`」
- **冲突表述检查**：反向禁令 `严禁删减业务字段`、`禁止把多按钮、多条件页面压成散文段` 已删除；`详见原型` 禁词保留（`contracts/prd-writing.profile.json:17`）
- **高影响未决事项**：`DEC-006`（商户管理接入方式）保留在 PRD 未决事项，未由本轮静默拍板
- **结论**：通过

### 9.2 实现是否正确

- **修改文件**：`scripts/python/prd-consistency-check.py`、`scripts/python/shared_md.py`、`scripts/python/test-prd-consistency-semantics.py`、`scripts/python/test-prd-simplification.py`、`scripts/python/test-design-index.py`、`scripts/python/test-anti-hallucination.py`，以及上述规范层文件
- **确定性行为证据**：字段三级门禁（`field_absent` 计入 `deterministic_conflicts`）、状态表缺失门禁（`states_absent`）、验收表四列语义门禁、`_page_leading_keys` 只认页面导语、`_prose_mentions` 子句级判据（假阳性与假阴性双向探针通过）、`shared_md.py` 的 `_fence_flags` 使 fenced block 不再产生幽灵表格与幽灵标题
- **消费者/回归证据**：`test-prd-consistency-semantics.py`、`test-prd-simplification.py`、`test-design-index.py`（27 tests OK）、`test-anti-hallucination.py`、`test-phase7-scenarios.py`、`test-prd-style-lint.py`、`test-context-loading.py`、`test-resource-integrity.py` 全部退出 0
- **基线失败与本轮失败**：`test-shitpm-regression.py` 在 T-0 基线即失败（`test-prototype-mark-notes.py:260` `assert "A_s = T - A_m" in amount`），属 `prototype-mark` 范围，本轮未触碰该 5 个受保护文件（SHA256 前 8 位复验未变）
- **结论**：通过

### 9.3 产物是否有效

- **目标产物**：`D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prd/prd.v2-trial.md`（535 行、52702 字节、7 个 H4、35 个 H5、15 张表、120 段正文、1 个 `mermaid flowchart TD`）；旧 3 个试读稿已删；正式稿 `prd.md` 未改（SHA256 360497CD）
- **事实对照证据**：`prd-consistency-check.py` 退出 0、`evaluated`、`total_missing 1`、`total_hallucinated 0`、`total_field_absent 0`、`total_deterministic_attribute_mismatch 0`；唯一 missing 是 Design 索引脏角色 `均可在各自数据范围内新增和编辑`（`design-index.json` 的「清运商户档案详情」`attributes.roles` 原文含逗号描述被 `_split_design_roles` 按 `[、,，；;]` 切出，属 Design 提取缺陷，PRD 不应伪造）；107 个 Design 字段全部有正文或精简表口径交代；Design 42 条验收标准的判别串全部落在 PRD 验收场景中
- **真实场景/浏览器/研发试读证据**：`prd-style-lint.py` 输出「无问题」退出 0；尚未做研发试读与浏览器通读
- **用户可见或可操作结果**：PRD 由「表格 + 键值清单」形态改为「三层叙述 + 关键字段精简表」形态，主流程以 mermaid 图表达，状态流转以 `状态/触发动作/角色/条件/下一状态/失败保留` 六列表表达
- **仍未验证的内容**：研发试读者通读、历史存量项目 PRD 迁移、Design 侧脏角色的问题修复
- **结论**：部分通过（脚本与事实对照通过，人工试读未做）

### 9.4 总结结论

- **规范层**：通过
- **实现层**：通过
- **产物层**：部分通过（缺研发试读）
- **本轮总状态**：单项目试跑完成，待用户确认
- **不得省略的负面结论**：单项目试跑通过不代表历史项目存量 PRD 已迁移；`prd-style-lint.py` 对旧形态稿同样输出「无问题」，它的通过不能当作可读性证据；Design 索引的脏角色属上游缺陷，本轮未修。

## 10. 不在本计划中的问题

| ID | 问题 | 发现证据 | 为什么不纳入本轮 | 后续建议 | 是否需要用户决策 |
|---|---|---|---|---|---|
| O-1 | 工作区 5 个既有 `prototype-mark` 未提交改动 | `git status --short` | 属独立旁挂标注迭代，与本轮 PRD 重构解耦；本轮分工依据是 Design，不依赖该能力 | 本轮严禁触碰，后续单独提审或提交 | 否 |
| O-2 | 存量项目旧 PRD（如《能源数据监测》《审计系统》《垃圾费管理》正式稿）改写 | `D:/work/交投软件中心/.../output/prd/` | 遵循局部验证先行，避免未验收前污染已评审正式稿 | 本轮试跑稿经用户确认后，按需逐项目单开任务重跑 | 是 |
| O-3 | 昨日未追踪计划 `2026-11-24-prd-page-centric-refactor-iteration-plan.md` 归档与 git 提交 | `git status --short` | 本轮聚焦规则纠偏与验收，未获授权执行 `git commit` | 待本轮验收通过后，由用户决定是否合并提交 | 是 |
