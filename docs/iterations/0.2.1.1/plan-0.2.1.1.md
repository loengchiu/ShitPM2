# 0.2.1.1 迭代计划：建模增强与版本治理落地

> 版本号：0.2.1.1
> 日期：2026-12-07
> 状态：部分完成
> 决策人：梁超（产品经理）
> 执行人：AI 执行者（按本计划逐项执行，人工确认计划后再动工）
> 依据：`D:/work/ShitPM/docs/iteration-plan-template.md`（V2 既有 10 节模板，复用）、`D:/work/ShitPM-v3/references/domain-modeling.md`、`D:/work/ShitPM-v3/references/codable-specs.md`、`D:/work/ShitPM-v3/references/grill.md`、独立审查报告 `D:/work/tmp/shitpm-v2-0.2.1.1-plan-review/plan-review.md`、主人 2026-12-07 的 5 项决策
> 关联执行报告：[`execution-report.md`](./execution-report.md)（T-4 新建）
> 迭代说明：[`iteration-note-0.2.1.1.md`](./iteration-note-0.2.1.1.md)（T-4 新建）
> 版本历史：[`../version-history.md`](../version-history.md)（T-0 新建）

## 1. 当前状态与执行边界

### 1.1 当前状态

- **当前已确认事实**：
  - V2 仓库 `D:/work/ShitPM` 当前在 `prototype-shadcn` 分支，另有 `designv3` 与 `main` 分支，没有 `master` 分支（来源：2026-12-07 执行 `git branch -a`）。
  - V2 当前提交是 `64ac038`；`main` 是 `prototype-shadcn` 的祖先，落后 2 个提交；`designv3` 与 `prototype-shadcn` 已双向分叉（`main...prototype-shadcn` 计数 `0 2`，`designv3...prototype-shadcn` 计数 `1 5`）。
  - V2 当前 `git status --short` 为 3 个未跟踪的 `HANDOFF-*.md` 加 `?? docs/iterations/`；`docs/iterations/` 内当前只有 `0.2.1.1/plan-0.2.1.1.md`。这 4 项是工作区基线，不属于本轮新增改动（来源：2026-12-07 执行 `git status --short` 与目录枚举）。
  - `docs/iteration-plan-template.md` 已存在，是 10 节模板（第 17、46、58、89、129、140、153、198、211、250 行）。`docs/iterations/plan-template.md`、`docs/iterations/version-history.md`、`templates/iteration-note.md` 当前都不存在。本轮复用前者，不新建第二份重复模板。
  - `docs/README.md` 当前只列 `docs/plans/`、`docs/reports/`、`docs/wiki/`，没有指向 `docs/iterations/`。
  - V2 状态机规范仍是六列表格，表头为 `状态 | 含义 | 操作人 | 触发动作 | 下一状态 | 限制条件`（来源：`references/design-state-format.md:5`、`references/design-writing.md:228`、`templates/design-module.md:54`）。
  - V2 `design-index.py` 的旧状态机识别条件是 `状态` + `下一状态` + (`触发动作` 或 `操作人`)，列数可变，不是严格只认六列；它当前不识别 8+7 新表（来源：`scripts/python/design-index.py:716-772`）。终态判定在 `:811`，只在动作和下一状态都为空时成立，不能据此单独证明循环型零终态误报的全部根因。
  - V2 `stage-prep.py` 的 `_extract_states_from_tables` 明确只支持六列规范格式，缺任一列直接 `continue`；初始态按“每个实体第一个非通配、非终态状态”推断（来源：`scripts/python/stage-prep.py:374-399`、`:458-468`）。
  - V2 `prd-consistency-check.py --legacy` 通过 `_load_design_entities_from_md` 调用 `stage_prep.generate_design_metadata`，再用返回的 `states` 参与 PRD 状态对比（来源：`scripts/python/prd-consistency-check.py:2464-2499`、`:2675-2678`）。新 8+7 表走旧路径会解析不到状态，形成静默空状态假通过。
  - V2 `prototype-consistency-check.py` 当前只做集合匹配：收集 Design 状态名和操作名，比较 `workflow.js` 的 `states[].label`、`actions[].label/key/operation`、`from` 键是否在集合中，不逐字核对英文键与动作名来源（来源：`scripts/python/prototype-consistency-check.py:468-496`、`:586-644`）。
  - V2 原型模板 `templates/prototype/src/workflow.js:2-31` 的流程键是 `bill`、`stock`，每个流程有 `label`（`账单`、`出库申请`）；`actions` 只有 `key/label/from/roles/next` 等字段，没有 `operation`。`references/prototype-writing.md:13` 的 actions 契约同样没有 `operation`。
  - V2 `prd-style-lint.py` 当前 CLI 只有位置参数 `prd_file`、`--format`、`--output`，没有 `--project-root` 或 Design 路径参数；只有 `severity == "error"` 才退出 1（来源：`scripts/python/prd-style-lint.py:341-374`）。当前没有 `STYLE016`；历史文档曾把 `STYLE016` 用于句长规则，本轮不复用该编号。
  - V2 `shared_md.py` 有 `load_design_manifest`（`scripts/python/shared_md.py:24-35`），没有 `load_facts_bundle` 或 `output/facts/` 兼容层。
  - V2 `schemas/design-set.schema.json:18-42` 允许设计集只有 `module` 文件，不强制存在 `system` 文件；`design-set.py:163-168` 只要求 `type=module` 时 `module` 必填。
  - V2 `templates/design-module.md` 当前没有“模块术语表”章节；`templates/design-system.md` 当前没有“术语表”章节；`templates/design-contract.md:11-15` 的交接内容只有文字输入输出，没有“传递字段清单”。
  - V2 没有 V3 的 `check-field-conservation.py` 和 `check-contract-sync.py`；但确实有 `context-runtime-check.py` 这类只读检查脚本，不能泛化为“V2 没有只读检查器”。
  - V2 `references/data-definition-rules.md:132-136` 只在第四档“周期结算”和包含复杂分步运算的第三档要求正常例/边界例；`skills/spm-design/SKILL.md:147` 只写普通单步查询和简单只读展示不被强制展开复杂异常，没有 V3 的“临时脚本真跑”机制。
  - V2 `references/align-writing.md:42-50` 只要求一次问一个最影响方案的问题；`skills/spm-align/SKILL.md:78` 明确“不追求固定轮次、问题数量或字数”。
  - V2 Design Review 契约明确“固定标题、八列表、十列表、状态机表不再是所有新 Design 的默认硬门槛”（`contracts/design-review-checklist.md:7`、`skills/spm-design-review/SKILL.md:18`）；`skills/spm-design/SKILL.md:226` 要求复杂页面用详细表、简单页面用紧凑表达；`references/design-quality-rubric.md:37`、`:136-141` 要求简单模式不生成无关章节。
  - V2 `contracts/context-loading.manifest.json` 已按阶段和 pack 装载；`design-mode-full` 映射到 `references/design-analysis-protocol.md` 的 `design-mode-full` marker，`design-state-example`、`design-card-state`、`design-state-snapshot` 映射到 `references/design-state-format.md` 的对应 marker（来源：`contracts/context-loading.manifest.json:52-74`、`:190-273`）。
  - V2 `test-context-loading.py` 已有预算测试：`--max-tokens 1 --dry-run` 必须返回 `within_budget: false`（来源：`scripts/python/test-context-loading.py:246-255`）。
  - V2 现有 13 个 `scripts/python/test-*.py` 回归脚本：`test-anti-hallucination.py`、`test-context-loading.py`、`test-context-runtime.py`、`test-design-index.py`、`test-design-set.py`、`test-phase7-scenarios.py`、`test-prd-consistency-semantics.py`、`test-prd-simplification.py`、`test-prd-style-lint.py`、`test-prototype-consistency-check.py`、`test-prototype-mark-notes.py`、`test-resource-integrity.py`、`test-shitpm-regression.py`。
  - `test-resource-integrity.py` 当前基线失败：`references/prototype-mark-injection.md` 的链接锚点 `prototype-writing.md#四类-dom-锚点契约唯一权威定义` 不存在；检查逻辑在 `scripts/python/test-resource-integrity.py:66-69`。该失败是已知基线，不得静默忽略。
  - 执行时基线快照 `D:/work/tmp/shitpm-v2-0.2.1.1-exec/baseline-tests.txt` 实测 3 项既有失败：`test-prototype-mark-notes.py`、`test-resource-integrity.py`、`test-shitpm-regression.py`。本计划正文中只点名 `test-resource-integrity.py` 的旧表述以该快照为准，执行报告按 3 项记录。
  - 旧六列文本真实分布在 `references/design-state-format.md:5`、`:19`、`:48`、`:68-88`、`:112`、`:116`、`:130`，`references/design-writing.md:228`，`templates/design-module.md:54`。只搜“固定六列|固定 6 列”会得到 0 命中，是假验收。
  - V2 确实没有版本历史文件；`docs/iterations/` 目录已存在，但只有本轮计划，不是“目录不存在”。

- **当前已观察到的表象**：
  - 六列状态表把状态定义和状态迁移压在一张表里，无法单独表达所属对象、生命周期类型、初始入口、可编辑性和终态。
  - 同一模块存在多个对象时，状态名容易重名；旧表没有“所属对象”列，脚本只能按最近标题归并。
  - 失败与逆向只在“限制条件”文字里散写，没有统一的 `「状态名」` 引用，脚本无法确定失败路径指向哪个状态。
  - 原型 `workflow.js` 的状态键和 Design 中文状态名只做集合匹配，没有强制“状态键 = 英文键”“动作标签 = 流转表动作名”。
  - `workflow.js` 的流程键与 Design 对象之间没有显式映射，同一对象多个状态机、多个对象共用流程时无法确定对比集合。
  - 字段加工规则只有来源、取值默认、校验反馈等通用列，缺少“取哪条、何时定值、怎么出结果”的强制回答；原生回显字段容易被展开成宽表。
  - 术语只有中文词条，没有禁用别名列；单模块项目没有术语表落点，PRD 侧无法定位别名。
  - 跨模块约定只有文字输入输出，没有固定“传递字段清单”，上下游字段单侧缺失只能人工比对。

- **本轮已无需要主人再拍板的事项**：D-1～D-5 已在第 5 节记录为“已决策：选 A（2026-12-07 主人确认）”。执行中出现新的高影响未知时，按第 8 节停止并请求主人决策，不静默补全。

- **本轮目标**：
  - 在不拆除 V2 材料索引、设计索引、按阶段规则包、PRD 风格与一致性脚本、机械抽取 Mark 的前提下，把 V3 已验证有效的建模增强规则有界合入 V2。
  - 用确定性 Python 脚本和回归测试证明新规则能被稳定识别，旧六列夹具不产生新增误报，8+7 新夹具能通过严格校验。
  - 建立 V2 自己的版本治理目录和版本历史，与 V3 的 `0.3.x.1` 版本线并行隔离。

### 1.2 执行边界

- **本轮范围**：
  - 版本治理：新建 `docs/iterations/version-history.md`、`docs/iterations/README.md`、`templates/iteration-note.md`；复用 `docs/iteration-plan-template.md`，不新建 `docs/iterations/plan-template.md`；在 `docs/README.md` 补一句指向 `docs/iterations/`；在 V2 `AGENTS.md` 只补一句指向 `docs/iterations/README.md`。
  - 规范层：修改 `skills/spm-align/SKILL.md`、`skills/spm-design/SKILL.md`、`skills/spm-design-review/SKILL.md`、`skills/spm-prototype/SKILL.md`、`references/align-writing.md`、`references/design-state-format.md`、`references/design-writing.md`、`references/data-definition-rules.md`、`references/design-analysis-protocol.md`、`references/design-quality-rubric.md`、`references/prototype-writing.md`、`templates/design-module.md`、`templates/design-system.md`、`templates/design-contract.md`、`templates/prototype/src/workflow.js`（只改注释与示例，不改运行时逻辑）、`contracts/design-review-checklist.md`、`contracts/context-loading.manifest.json`。
  - 实现层：修改 `scripts/python/design-index.py`、`scripts/python/prototype-consistency-check.py`、`scripts/python/prd-style-lint.py`、`scripts/python/shared_md.py`（只增加解析辅助）、`scripts/python/stage-prep.py`（只增加 8+7 显式拒绝）。
  - 测试层：补充 `scripts/python/test-design-index.py`、`scripts/python/test-prototype-consistency-check.py`、`scripts/python/test-prd-style-lint.py`、`scripts/python/test-phase7-scenarios.py`；新增 `scripts/python/test-modeling-defects.py`；运行全部 13 个 `test-*.py`。
- **本轮不修改**：
  - 不拆碎 `templates/design-module.md`；保留 V2 模块设计作为 `design-index.py`、`prd-consistency-check.py`、`prototype-mark-notes.py` 的唯一解析输入。
  - 不改 `scripts/python/design-set.py` 的事务协议、`scripts/python/prd-consistency-check.py` 的结构判定、`scripts/python/prototype-mark-notes.py` 的抽取逻辑、`scripts/python/source-index.py` 与材料哈希链路。
  - 不新增 `design-index.py` 或 `prototype-consistency-check.py` 的 `--legacy` 参数；旧六列自动降级兼容，新 8+7 默认严格。
  - 不新建 V3 风格的 `output/facts/` 兼容层；跨模块字段校验只用 `设计集清单.json` + `design-index.py` 字段索引。
  - 不改 V3 仓库任何文件；本计划只在 V2 落地。
  - 不执行 `git commit`、`git push`、分支切换或合并。
- **允许修改的层**：规范层、实现层、测试层；产物层只做本地静态夹具验证，不跑全量 LLM 业务项目。
- **执行前置条件**：
  - 主人确认本计划，计划状态从 `待确认` 改为执行状态后才动工。
  - 当前 `prototype-shadcn` 分支工作区基线为 3 个未跟踪 `HANDOFF-*.md` 加 `?? docs/iterations/`；除这 4 项外无未提交改动。
  - 执行前保存 13 个 `test-*.py` 的退出码与输出摘要，单独记录 `test-resource-integrity.py` 的已知基线失败。
- **不可逆动作**：无。所有改动都在工作区，可用 `git diff` 回看，未提交前可回退。

## 2. 表象 → 根因映射

| ID | 表象 | 级别 | 根因 ID | 根因所在层 | 复现证据 | 同根因的其他表象 | 当前判断 |
|---|---|---|---|---|---|---|---|
| P-1 | 同一模块两个对象都有“草稿”状态时，状态机表无法区分归属 | P1 | RC-1 | 规范层 | `references/design-state-format.md:5`；六列表头无“所属对象” | P-2、P-12 | 已确认 |
| P-2 | 循环型业务（如停车位）没有终态时，可能被脚本按“非终态无出边”误报 | P1 | RC-1 | 规范层 + 实现层 | `design-index.py:811` 只是终态判定的一个候选点；`stage-prep.py:458-468` 的初始态推断也可能参与 | P-1 | 待验证（先用停车夹具复现，不能把单一函数当已证实根因） |
| P-3 | 原型状态键写成 `draft`、Design 写 `bs_draft` 时，脚本只报“未定义”，不提示逐字复用 | P1 | RC-2 | 实现层 | `prototype-consistency-check.py:596-607` | P-4 | 已确认 |
| P-4 | 动作标签写成“提交”，Design 动作名是“提交确认”时，脚本按操作集合匹配，可能不报或报错位置不准 | P1 | RC-2 | 实现层 | `prototype-consistency-check.py:609-633` | P-3 | 待验证（需构造近名夹具） |
| P-5 | 字段“应收金额”只写“系统计算”，研发追问取哪条、何时定值、怎么舍入 | P1 | RC-3 | 规范层 | `references/data-definition-rules.md` 只有四档责任，没有三项必答短句；`templates/design-module.md:88-94` 字段表无强制问句 | P-6 | 已确认 |
| P-6 | 创建人、创建时间等原生回显字段被展开成多列描述，字段表越写越厚 | P2 | RC-3 | 规范层 | `templates/design-module.md:88-94` 八列字段表对所有字段一视同仁 | P-5 | 已确认 |
| P-7 | 同一概念在 Design 叫“服务区”、PRD 叫“片区”、原型叫“区域”，脚本不拦截；单模块项目没有术语表落点 | P2 | RC-4 | 规范层 + 实现层 | `references/prd-glossary-format.md` 只有术语定义；`templates/design-module.md` 无术语表；`templates/design-system.md` 无术语表；`prd-style-lint.py` 无别名检查 | P-8 | 已确认 |
| P-8 | 跨模块约定只写“传递订单信息”，上下游字段各写各的，单侧缺失无人发现 | P1 | RC-4 | 规范层 + 实现层 | `templates/design-contract.md:11-15` 只有文字输入输出，无字段清单 | P-7 | 已确认 |
| P-9 | 需求盘问没有轮次上限，AI 反复追问低影响细节，PM 被拖住 | P2 | RC-5 | 规范层 | `references/align-writing.md:42-50` 只写一次一个最影响问题，无 3 轮上限和固定格式 | P-10 | 已确认 |
| P-10 | 计划把 V3 的“异常样例脚本验真”误写成 V2 现状，容易把纯 CRUD 台账也拖入高成本验证 | P2 | RC-5 | 规范层 | `references/data-definition-rules.md:132-136` 只对第四档和复杂第三档要求正常例/边界例；`skills/spm-design/SKILL.md:147` 没有临时脚本真跑机制 | P-9 | 已确认（V2 现状与计划原表述不符，本轮按条件引入） |
| P-11 | V2 有 `docs/iterations/` 目录和本轮计划，但没有版本历史、迭代说明模板和治理说明 | P2 | RC-6 | 治理层 | `docs/iterations/` 只有 `0.2.1.1/plan-0.2.1.1.md`；`version-history.md`、`templates/iteration-note.md` 不存在 | 无 | 已确认 |
| P-12 | 新 8+7 表走 `prd-consistency-check.py --legacy` 时，`stage-prep.py` 解析不到状态，`design_deliverable_states` 为空，PRD 状态对比假通过 | P0 | RC-1 | 实现层 | `stage-prep.py:374-399`；`prd-consistency-check.py:2464-2499`、`:2675-2678` | P-1、P-2 | 已确认 |

## 3. 根因证据

### RC-1｜状态机把“状态定义”和“状态迁移”压成一张旧表，legacy 路径无法承接 8+7

- **根因描述**：V2 规范只定义一张六列表，把状态含义、操作人、触发动作、下一状态和限制条件混在同一行；没有“所属对象”“生命周期类型”“初始状态”“是否终态”等独立列。`design-index.py` 能识别列数可变的旧表，但不认识 8+7 新表；`stage-prep.py` 只认六列，遇到 8+7 会直接跳过，造成 legacy 路径状态为空。
- **复现步骤**：
  1. 打开 `references/design-state-format.md`，查看第 5、19 行。
  2. 打开 `scripts/python/design-index.py`，查看第 716～772 行的旧表识别条件。
  3. 打开 `scripts/python/stage-prep.py`，查看第 374～399 行；再用一张 8 列表做输入，观察它不提取任何状态。
- **复现结果**：`design-index.py` 的 `find_col(["状态"])`、`find_col(["下一状态"])`、`find_col(["触发动作", "动作"])` 能匹配旧表；没有 `所属对象`、`生命周期类型`、`初始状态`、`是否终态` 的读取位置。`stage-prep.py` 缺任一旧列直接 `continue`。
- **为什么不是表象级补丁**：只补脚本一列，规范和模板仍不要求写；必须同时改规范、模板、解析器和测试。legacy 路径还必须显式拒绝 8+7，否则空状态会被当成通过。
- **现有机制为什么没解决**：`design-index.py` 只做结构索引，不做状态模型前置校验；`prd-consistency-check.py` 的 legacy 路径依赖 `stage-prep.py` 的六列提取；`stage-prep.py` 的初始态推断只适用于旧六列。
- **证据边界**：
  - **已证明**：V2 规范、模板、`stage-prep.py` 都是六列模型；`design-index.py` 不识别 8+7；legacy 路径会因空状态假通过。
  - **仅推断**：重名状态会在真实项目中造成误报；需要用停车或设备租赁夹具复现后才能写成已确认。
  - **待验证**：循环型零终态是否会被 `design-index.py:811` 或 `stage-prep.py:458-468` 误判；用停车位夹具验证，不预设单一根因。

### RC-2｜原型状态键、动作标签和流程键只做集合匹配，没有逐字来源校验

- **根因描述**：`prototype-consistency-check.py` 把 `workflow.js` 的 `states[].label` 和 `actions[].label` 当普通字符串，与 Design 状态、操作集合比较；集合里有同名项就通过。它既不读 Design 的“英文键”，也不区分流转表动作和通用界面动作；`workflow.js` 的流程键与 Design 对象之间也没有映射规则。
- **复现步骤**：
  1. 复制 `templates/prototype/src/workflow.js` 到临时夹具。
  2. 把 `states.draft` 改成 `states.draft_v2`，`label` 仍是“草稿”。
  3. 运行 `python scripts/python/prototype-consistency-check.py --project-root <夹具根>`。
- **复现结果**：脚本只检查 `label` 是否在 Design 状态集合中；`draft_v2` 不会触发“键必须逐字复用英文键”，因为 V2 没有英文键概念。流程键 `bill` 与 Design 对象之间也没有映射校验。
- **为什么不是表象级补丁**：只改正则不够；必须先让 Design 状态表提供英文键，再让脚本按对象读取该键，并逐字比较 `workflow.js` 的 states 键和流转表动作名；同时定义 flow key/label 到 Design 对象的映射。
- **现有机制为什么没解决**：`design-index.py` 索引里没有 `state_key` 字段；`_expected_sets` 只收集状态名和操作名；`workflow.js` 模板的 `label` 是唯一稳定的对象名来源。
- **证据边界**：
  - **已证明**：V2 脚本只做集合匹配，不读英文键；`workflow.js` 的 flow 键与 Design 实体没有显式映射。
  - **仅推断**：动作标签近名在真实项目中会造成误报或漏报；需要构造夹具验证。
  - **待验证**：历史项目是否所有 `workflow.js` 都有 `label`；当前模板有，历史项目可能没有。

### RC-3｜字段加工规则缺少三项必答，原生回显字段没有一档免除

- **根因描述**：V2 字段表是通用八列，所有字段用同一套列头；`data-definition-rules.md` 有四档数据责任，但没有把“取哪条 / 何时定值 / 怎么出结果”压缩成每个加工字段必须回答的三问，也没有明确创建人、创建时间、更新时间等原生回显字段可以一行带过。
- **复现步骤**：
  1. 打开 `templates/design-module.md` 第 88～94 行字段表。
  2. 在“应收金额”行写“系统计算”。
  3. 按现有 Skill 自检，找不到强制追问“取哪条、何时定值、怎么出结果”的条目。
- **复现结果**：字段表可以通过结构检查，但研发仍不知道金额取哪条记录、按下单时还是结算时定值、尾差怎么处理。
- **为什么不是表象级补丁**：只在模板加一句提示，不改变 Skill 的生成动作和自检清单；必须把三问写入 `data-definition-rules.md` 的权威定义，并在 `spm-design` 写作自检里引用。
- **现有机制为什么没解决**：`design-index.py` 只检查字段是否存在、是否有页面落点；`prd-consistency-check.py` 只做确定性对比，不补业务口径。
- **证据边界**：
  - **已证明**：V2 字段表和规则卡没有三项必答表述。
  - **仅推断**：缺少三问会导致研发追问和返工；需要用一个含金额或汇总的夹具验证字段口径确实无法唯一落代码。
  - **待验证**：一档免除的边界是否足够覆盖原生回显字段；用现有 Design 夹具回读。

### RC-4｜术语没有禁用别名和单模块落点，跨模块没有传递字段清单

- **根因描述**：V2 的术语定义只在 PRD 模板出现；系统级基线和模块模板都没有术语表章节；`prd-style-lint.py` 只检查术语章节是否存在，不扫描别名，也没有 `--project-root` 去定位 Design。跨模块契约模板只有文字输入输出，没有固定“传递字段清单”列。
- **复现步骤**：
  1. 打开 `templates/design-system.md`，确认没有术语表章节。
  2. 打开 `templates/design-module.md`，确认没有模块术语表章节。
  3. 打开 `templates/design-contract.md` 第 11～15 行，确认只有文字输入输出。
  4. 打开 `scripts/python/prd-style-lint.py`，确认没有别名扫描和项目根参数。
- **复现结果**：同一概念可以同时在 Design、PRD、原型使用不同叫法；单模块项目没有术语表落点；跨模块字段单侧缺失时，没有脚本能稳定报出。
- **为什么不是表象级补丁**：只在 PRD 模板加一列，Design 不会记录禁用别名；只在契约模板加一句话，脚本没有固定列可解析。必须同时改模板、规则卡和脚本。
- **现有机制为什么没解决**：V2 没有 `check-contract-sync.py`；`prd-style-lint.py` 的 STYLE 规则只覆盖重复编号、死链、机读 ID、AI 痕迹、空占位、编号层级和术语章节缺失；`shared_md.py` 没有 `load_facts_bundle`。
- **证据边界**：
  - **已证明**：V2 模板和脚本都没有禁用别名列、模块术语表和传递字段清单。
  - **仅推断**：别名混用和单侧字段缺失在真实项目中会造成下游返工；需要用夹具注入验证。
  - **待验证**：`设计集清单.json` 的 `module` 字段与契约上下游模块名的映射是否足够覆盖真实项目；用双模块夹具验证。

### RC-5｜需求盘问没有轮次上限，异常样例没有按条件触发

- **根因描述**：V2 `align-writing.md` 要求一次只问一个最影响方案的问题，但没有规定“最多 3 轮未回答的高影响前沿提问”；`spm-align` 还明确不追求固定轮次。异常样例在 V2 只对第四档和复杂第三档要求正常例/边界例，没有 V3 的临时脚本真跑机制；计划原先把 V3 规则写成 V2 现状缺陷，是事实误差。
- **复现步骤**：
  1. 打开 `references/align-writing.md`，检索“3 轮”“❓Q”“➡️ 推荐”。
  2. 打开 `skills/spm-align/SKILL.md:78`，查看“不追求固定轮次”。
  3. 打开 `references/data-definition-rules.md:132-136`，查看正常例/边界例的适用条件。
- **复现结果**：V2 没有 3 轮上限和固定格式；正常例/边界例只对第四档和复杂第三档要求；没有“30～50 行临时脚本真跑”的普遍要求。
- **为什么不是表象级补丁**：只加一句“最多 3 轮”不会改变 Skill 的提问动作；必须把轮次上限、固定格式、材料版本优先链写进 `align-writing.md` 和 `spm-align`，并明确 3 轮上限只约束“未回答的高影响前沿提问”，不与“不追求固定轮次”冲突。
- **现有机制为什么没解决**：Align 的完成判据是“目标、范围和边界已足够”，没有可观察的轮次上限；异常样例的触发条件只写数据档位，没有排除纯 CRUD。
- **证据边界**：
  - **已证明**：V2 没有 3 轮上限和固定格式；V2 没有 V3 的临时脚本机制。
  - **仅推断**：无上限会增加 PM 等待时间；需要用一次 Align 夹具模拟多轮追问，确认新规则能截断。
  - **待验证**：纯 CRUD 台账的判定边界；用现有简单项目夹具回读，确认不会误豁免含金额或状态联动的模块。

### RC-6｜V2 有迭代目录但没有完整版本治理文件

- **根因描述**：V2 的 `docs/` 有历史 `plans/reports/wiki`，`docs/iterations/` 目录和本轮计划已存在，但没有 `version-history.md`、`iteration-note.md` 模板和治理说明；`docs/README.md` 没有指向 `docs/iterations/`。每次规则调整没有统一版本号、计划基线、执行报告和状态回填位置。
- **复现步骤**：
  1. 列出 `docs/iterations/`，确认只有 `0.2.1.1/plan-0.2.1.1.md`。
  2. 检查 `docs/iteration-plan-template.md`，确认 10 节模板已存在。
  3. 检查 `docs/iterations/version-history.md`、`templates/iteration-note.md`，确认不存在。
- **复现结果**：目录存在但治理文件不完整；模板在 `docs/iteration-plan-template.md`，不在 `docs/iterations/plan-template.md`。
- **为什么不是表象级补丁**：只新建一份计划，下一次迭代仍没有版本号和归档位置；必须建立版本历史、迭代说明模板和仓库维护说明，并明确复用既有模板。
- **现有机制为什么没解决**：V2 `AGENTS.md` 只写仓库维护原则，没有迭代治理章节；`docs/README.md` 只说明历史目录，不提供版本号规则。
- **证据边界**：
  - **已证明**：V2 有 `docs/iterations/` 目录和本轮计划；没有版本历史、迭代说明模板；10 节模板已存在。
  - **仅推断**：没有版本历史会导致迭代不可追溯；这是流程事实，不需要真实项目复现。
  - **待验证**：`docs/iterations/` 与 `docs/plans/` 的 README 导航是否冲突；T-0 只补一句指向，不改历史目录。

## 4. 三层归属

| 根因/改动 ID | 根因或改动 | 修复层 | 规范层依赖 | 实现层依赖 | 产物层证据 | 不替代的验收 |
|---|---|---|---|---|---|---|
| RC-1 / F-1 | 状态清单 8 列、流转表 7 列，限定完整模式且有状态流转的对象 | 规范层 | `references/design-state-format.md`、`templates/design-module.md`、`references/design-writing.md` | `design-index.py` 解析 8+7；`stage-prep.py` 显式拒绝 8+7 | 静态夹具状态机表可读 | 不能替代原型 `workflow.js` 逐字一致 |
| RC-2 / F-2 | 状态键、动作名、流程键映射 | 实现层 | F-1 的英文键、动作名、flow.label 约定 | `prototype-consistency-check.py`、`design-index.py` | 缺陷注入夹具命中 | 不能替代真实原型浏览器巡检 |
| RC-3 / F-3 | 三项必答 + 一档免除 + 按条件验真 | 规范层 | `references/data-definition-rules.md`、`skills/spm-design/SKILL.md` | 无新增脚本 | 金额夹具能唯一落公式 | 不能替代研发试读 |
| RC-4 / F-4 | 禁用别名、模块术语表、传递字段清单 | 规范层 + 实现层 | `templates/design-system.md`、`templates/design-module.md`、`templates/design-contract.md`、`references/design-writing.md` | `prd-style-lint.py`、`design-index.py` 薄校验函数、`shared_md.py` | 别名与单侧缺失夹具命中 | 不能替代全产物术语人工通读 |
| RC-5 / F-5 | 有界盘问 + 五类卡点 + 三级成本 | 规范层 | `references/align-writing.md`、`skills/spm-align/SKILL.md`、`references/design-analysis-protocol.md` | 无新增脚本 | Align 夹具最多 3 轮未回答 | 不能替代 PM 真实确认 |
| RC-6 / F-6 | V2 版本治理文件 | 治理层 | `docs/iterations/README.md`、`docs/iteration-plan-template.md` | 无 | 目录与版本历史存在 | 不能替代计划确认 |
| RC-1 / F-7 | legacy 路径 8+7 显式拒绝 | 实现层 | F-1 表头 | `stage-prep.py`、`test-phase7-scenarios.py` | 8+7 输入报错、旧六列通过 | 不能替代 8+7 主路径解析 |

### 4.1 规范层

- **权威文件**：
  - `skills/spm-align/SKILL.md`
  - `skills/spm-design/SKILL.md`
  - `skills/spm-design-review/SKILL.md`
  - `skills/spm-prototype/SKILL.md`
  - `references/align-writing.md`
  - `references/design-state-format.md`
  - `references/design-writing.md`
  - `references/data-definition-rules.md`
  - `references/design-analysis-protocol.md`
  - `references/design-quality-rubric.md`
  - `references/prototype-writing.md`
  - `templates/design-module.md`
  - `templates/design-system.md`
  - `templates/design-contract.md`
  - `templates/prototype/src/workflow.js`
  - `contracts/design-review-checklist.md`
  - `contracts/context-loading.manifest.json`
- **本轮修复的规则**：
  - 有界盘问：材料版本优先链、最多 3 轮未回答的高影响前沿提问、`❓Q / ➡️ 推荐` 格式；3 轮后停止提问并记录未决，不与“不追求固定轮次”冲突。
  - 状态清单 8 列与流转表 7 列；只对完整模式且有状态流转的对象强制；简单模式和仅枚举对象允许紧凑表达。
  - 生命周期：`单向 / 循环 / 仅枚举`；只有 `循环` 允许没有终态，`单向` 必须有终态，`仅枚举` 不参与流转；只有 `是否终态=是` 的状态豁免出边检查。
  - `初始状态` 只取 `是 / 否`，允许同一对象多个 `是`；非初始态不可达才报 `non_initial_state_unreachable`，多初始入口本身合法。
  - `可编辑性` 只取 `可编辑 / 只读 / 部分可编辑`，约束该状态下的业务对象。
  - 英文键只允许小写字母、数字、下划线，同一对象唯一；创建后不改。
  - 失败与逆向引用状态统一写 `「状态名」`，解析正则只接受中文直角引号；其他引号不进入结构检查。
  - 终态只写在状态清单的 `是否终态=是`；流转表只写合法流转行，不为终态强制写空占位行；旧六列“终态占行写—”作为 legacy 格式保留说明。
  - 字段三项必答：第二～四档加工字段必须回答“取哪条 / 何时定值 / 怎么出结果”；创建人、创建时间、更新时间等原生回显字段一档免除，一行带过，禁建宽表。
  - 权限三项必答：行级可见范围、动作执行守卫、少数例外与变动兜底。
  - 按条件触发的异常样例：仅模块含金额、计费、周期结算、汇总比例或复杂状态联动时，强制 1 组 4～5 条异常样例 + 30～50 行临时脚本真跑；纯 CRUD 台账豁免。该机制是“按条件引入”，不是 V2 既有要求。
  - 五类流程卡点、三级成本分级、10 秒确认短表，4 列表头为 `流程卡点类别 | 具体场景 | 默认成本 | 升级条件`；只挂进 `design-mode-full`，不放进 `design-mode-simple`。
  - 术语：`templates/design-system.md` 增加系统级术语表 `规范词 | 一句话定义 | 禁用别名`；`templates/design-module.md` 增加可选“模块术语表”，列头相同；跨模块契约 7 列含“传递字段清单”。
  - 原型映射：`workflow.js` 的流程定义用 `label` 表示 Design 的 `所属对象`；同名对象跨模块时用可选 `module` 字段消歧；新 8+7 项目必须写 `module` 或保证 `label` 在项目内唯一。
  - Design Review 契约同步：`contracts/design-review-checklist.md`、`skills/spm-design-review/SKILL.md`、`references/design-quality-rubric.md` 明确“完整模式有状态流转对象必须 8+7；简单模式和仅枚举允许紧凑表达；不因未用宽表自动判错”。
- **规则不负责的内容**：
  - 不替 PM 决定业务事实；不写数据库字段、接口实现、SQL 或英文库表字段。
  - 不改变 V2 的按阶段装载机制，不新增全量规则包，不把所有规则塞进 `align-core`。
  - 不拆碎 `design-module.md`，不新建第二套状态机文件。
- **规范层完成条件**：
  - 新增规则在权威文件中有唯一位置，下游 Skill 只引用不复述判据。
  - `contracts/context-loading.manifest.json` 的卡片锚点与新增章节一一对应，`test-context-loading.py` 通过。
  - 8+7 适用范围在 Design 写作、Design Review、质量标准三处口径一致，不存在“所有场景默认强制”的旧表述。

### 4.2 实现层

- **权威实现或真实消费者**：
  - `scripts/python/design-index.py`
  - `scripts/python/prototype-consistency-check.py`
  - `scripts/python/prd-style-lint.py`
  - `scripts/python/shared_md.py`
  - `scripts/python/stage-prep.py`（只增加 8+7 显式拒绝）
  - `scripts/python/prd-consistency-check.py`（只作为消费者回归，不改判定逻辑）
  - `scripts/python/prototype-mark-notes.py`（只作为字段/操作表回归，不涉及状态机）
- **本轮修复的机制**：
  - `design-index.py`：解析 8 列状态清单与 7 列流转表；建立按对象的 `state_key`、`lifecycle`、`initial`、`terminal`、`editable` 索引；补状态机模型前置校验、结构闭环校验、失败引用合法性校验；旧六列自动降级并输出升级提示。
  - `prototype-consistency-check.py`：用 `flow.label` 映射 Design 对象；按对象读取英文键，逐字核对 `workflow.js` 的 states 键；按流转表读取动作名，逐字核对 `actions[].label`；通用界面动作白名单不参与逐字校验；旧六列只保留集合匹配；不新增 `--legacy` 参数。
  - `prd-style-lint.py`：增加可选 `--project-root`，通过 `shared_md.load_design_manifest` 读取所有已登记的系统基线与模块文件术语表；扫描 PRD 时排除术语定义节、禁用别名单元格、代码块和引用块；命中禁用别名报 `STYLE017`（error，退出码 1）；同别名指向多个规范词报 `avoid_alias_conflict`。
  - `shared_md.py`：只增加术语表解析辅助，不新建检查器、不写文件。
  - `stage-prep.py`：遇到 8+7 表头时显式报错，提示改走主路径而非 `--legacy`；旧初始态推断只用于旧六列 legacy。
  - `design-index.py` 或薄校验函数：读取跨模块契约的“传递字段清单”，用 `设计集清单.json` 筛 `type=module` 文件，按 `design-index.py` 的 `fields` 和 `source_file_id` 分组；契约的 `上游模块`/`下游模块` 先按 manifest 的 `module` 值精确匹配，找不到时再按 manifest 的 `path` 文件名（去 `.md`）精确匹配；仍找不到报 `contract_module_unknown`。校验上下游模块字段双侧同名；单模块无 contract 时跳过。
- **实现层不承担的判断**：
  - 不判断业务语义是否正确；不判断状态名是否符合业务；不判断角色是否合理。
  - 不补写产品事实；不从结构结果推断缺失字段或状态。
  - 不替代 Review、人工试读和真实原型巡检。
- **实现层完成条件**：
  - 新旧夹具都能解析；旧六列不产生新增 error，只输出升级提示；新 8+7 按严格校验。
  - 缺陷注入单测覆盖承诺的错误码，旧夹具 0 新增误报。
  - 既有 `test-*.py` 的基线结果单独记录；除执行时基线快照的 3 项既有失败（`test-prototype-mark-notes.py`、`test-resource-integrity.py`、`test-shitpm-regression.py`）外 0 fail，`test-context-loading.py` 的 token 预算测试保持通过。

### 4.3 产物层

- **目标产物**：
  - 静态夹具：`output/design/模块设计/<模块>.md`、`output/design/系统级基线/<系统>.md`、`output/design/跨模块契约/<契约>.md`、`output/prototype/src/workflow.js`。
  - 版本治理产物：`docs/iterations/version-history.md`、`iteration-note-0.2.1.1.md`、`execution-report.md`。
- **本轮要证明的结果**：
  - 新规则能让 Design 状态机、字段口径、术语别名、跨模块字段在结构上可解析、可核对。
  - 旧项目不被新脚本直接打断；新项目按 8+7 严格校验；legacy 路径遇到 8+7 不再静默假通过。
- **产物层不接受的替代证据**：
  - 只跑脚本 exit 0、只看单测通过、只看 `git diff`，都不能证明业务产物有效。
  - 不跑全量 LLM 业务项目实测，不用 A/B 对比实验替代静态夹具验证。
- **产物层完成条件**：
  - 静态夹具的事实无损对照完成：同一份夹具在旧脚本和新脚本下的差异可解释。
  - 本地静态夹具可读、可解析；不要求浏览器巡检，不要求真实项目全量重跑。
  - 未决事实没有被静默补全；D-1～D-5 已在第 5 节记录，不存在未记录的高影响未知。

## 5. 用户必须决策的事项

| ID | 决策问题 | 为什么必须现在拍板 | 选项及取舍 | 影响层 | 影响范围 | 当前状态 |
|---|---|---|---|---|---|---|
| D-1 | V2 版本号起点与计划模板来源 | 决定版本历史第一行、计划表头、后续迭代编号；不拍板无法写版本历史，也无法和 V3 的 `0.3.x.1` 并行隔离 | A：从 `0.2.1.1` 起，历史基线 `0.2.0` 对应当前 `64ac038`；直接复用 V2 既有 `docs/iteration-plan-template.md`，不新建第二份重复模板（推荐）；B：从 `0.3.1` 起，与 V3 同号段（会让两条版本线混淆） | 治理层 | `docs/iterations/version-history.md`、本计划表头、后续所有 V2 迭代 | 已决策：选 A（2026-12-07 主人确认） |
| D-2 | 本轮工作分支 | 决定执行基线和 `git status` 判据；不拍板无法确认改动落在哪个分支，也无法保证 T-4 的版本历史与代码一致 | A：继续在当前 `prototype-shadcn` 迭代，不合并、不切回落后 2 个提交的 `main`（推荐）；B：先合并或切回 `main` 再开迭代（需要额外合并策略，且本轮不授权合并） | 治理层 + 实现层 | 当前分支、所有修改文件、版本历史 | 已决策：选 A（2026-12-07 主人确认） |
| D-3 | 8+7 列适用范围与旧六列兼容 | 决定 Design 写作、Design Review 和脚本是否打架，也决定历史项目会不会被打断 | A：仅“完整模式且有状态流转的对象”强制 8+7；简单模式和“仅枚举”对象允许紧凑表达；历史六列自动降级兼容并输出升级提示，不执行 8 列前置校验报错，不新增 `--legacy` 参数（推荐）；B：所有对象一律 8+7（会强制简单对象写宽表，和现有 Review 契约冲突） | 规范层 + 实现层 | `design-state-format.md`、`design-module.md`、`design-writing.md`、`design-review-checklist.md`、`spm-design-review`、`design-quality-rubric.md`、`design-index.py`、`prototype-consistency-check.py` | 已决策：选 A（2026-12-07 主人确认） |
| D-4 | 单模块禁用别名术语表落点与读取 | 不拍板 `prd-style-lint.py` 无法扫描，P-7 无法解决；单模块又是 V2 常见形态 | A：`templates/design-module.md` 增加可选“模块术语表”，列头为 `规范词 / 一句话定义 / 禁用别名`；系统级基线也有术语表；给 `prd-style-lint.py` 增加可选 `--project-root`，通过 `shared_md.load_design_manifest` 读取所有已登记的系统基线与模块文件术语表；扫描 PRD 时排除术语定义节、禁用别名单元格、代码块和引用块；无 `--project-root` 或无术语表时安全跳过不报错；同别名指向多个规范词时报错（推荐）；B：允许单模块创建空系统基线（会制造没有业务内容的文件）；C：单模块不做别名检查，P-7 降级为人工 Review（不解决 P-7） | 规范层 + 实现层 | `templates/design-module.md`、`templates/design-system.md`、`prd-style-lint.py`、`shared_md.py`、`test-prd-style-lint.py` | 已决策：选 A（2026-12-07 主人确认） |
| D-5 | 跨模块传递字段校验数据源 | V2 没有 `output/facts/`，不定义来源就无法实现“双侧同名” | A：用 V2 现有 `设计集清单.json` + `design-index.py` 字段索引，按 `module` 分组校验；不另造 V3 风格 `output/facts/` 兼容层；单模块无 contract 时跳过（推荐）；B：新增 V2 版 `shared_md.load_facts_bundle` 兼容层（重复造事实源）；C：本轮不做跨模块字段自动校验（不解决 P-8） | 实现层 | `design-index.py`、`shared_md.py`、`templates/design-contract.md`、`test-modeling-defects.py` | 已决策：选 A（2026-12-07 主人确认） |

**决策后的执行约束**：

- D-1 已选 A：T-0 不新建 `docs/iterations/plan-template.md`，只在 `docs/iterations/README.md` 指向 `docs/iteration-plan-template.md`。
- D-2 已选 A：所有改动在当前 `prototype-shadcn` 工作区完成，不执行分支切换、合并、`git commit` 或 `git push`。
- D-3 已选 A：8+7 只约束完整模式且有状态流转的对象；旧六列自动降级；不新增 `--legacy` 参数；`stage-prep.py` 遇到 8+7 显式拒绝。
- D-4 已选 A：系统基线和模块文件都可放术语表；`prd-style-lint.py` 保留原位置参数，`--project-root` 可选；无术语表安全跳过；别名冲突报错。
- D-5 已选 A：跨模块字段校验只用 `设计集清单.json` + `design-index.py` 字段索引；不新建 `output/facts/`。

## 6. 执行顺序

| 步骤 | 前置条件 | 层级 | 动作 | 修改范围 | 交付物 | 完成判据 | 失败后的动作 |
|---|---|---|---|---|---|---|---|
| T-0 | D-1、D-2 已决策 | 治理 | 建立 V2 版本治理框架：确认并补齐已有 `docs/iterations/`；新建 `version-history.md`（含 `0.2.0` 基线行与 `0.2.1.1` 行）、`templates/iteration-note.md`、`docs/iterations/README.md`；复用 `docs/iteration-plan-template.md`；在 `docs/README.md` 补一句指向 `docs/iterations/`；在 V2 `AGENTS.md` 只补一句指向 `docs/iterations/README.md` | `docs/iterations/`、`templates/iteration-note.md`、`docs/README.md`、`AGENTS.md` | 3 份治理文件 + README 指向 | 3 份文件存在；`version-history.md` 有 `0.2.0` 与 `0.2.1.1` 两行；`docs/README.md` 出现 `docs/iterations/`；`git status --short` 只出现基线白名单和本轮新增文件 | 停止，请求 D-1/D-2 复核 |
| T-1 | T-0 完成 | 规范 | 合入有界盘问、8+7 状态机、三项必答、一档免除、按条件验真、权限三项、五类卡点/三级成本/10 秒短表、禁用别名、模块术语表、契约 7 列；同步 Design Review 契约与 `context-loading.manifest.json` 卡片锚点 | 第 4.1 节列出的 17 份文件（16 份规范文件 + `contracts/context-loading.manifest.json`） | 规范 diff、锚点对照表、旧六列清理清单 | 新增章节在权威文件唯一；`manifest.json` 可解析；`test-context-loading.py` 通过；用 `rg` 检索六个旧词（六列、6 列、状态明细表、迁移规则、不分拆）并逐行处置 | 保留证据，停止修改，请求决策 |
| T-2 | T-1 完成、D-3/D-4/D-5 已决策 | 实现 | 扩展 `design-index.py`、`prototype-consistency-check.py`、`prd-style-lint.py`、`shared_md.py`、`stage-prep.py`：解析 8+7、旧六列降级、状态键与动作名逐字校验、flow.label 映射、禁用别名扫描、跨模块传递字段双侧同名、legacy 路径 8+7 显式拒绝 | 第 4.2 节列出的 5 个脚本 | 脚本 diff、单测夹具、兼容输出、错误码表 | 新夹具解析成功；旧夹具不报新错并出现升级提示；`--help` 与既有调用参数不变；无 `--fix`；错误码与第 7.1 节 T-2 表一致 | 停止，回到 T-1 修规范或请求 D-3/D-4/D-5 复核 |
| T-3 | T-2 完成 | 测试 | 运行 V2 全套 13 个 `scripts/python/test-*.py`；新增确定性缺陷注入单测，覆盖生命周期违规、仅枚举误入流转、循环型零终态、多初始入口、失败引用非法状态、`workflow.js` 改名漂移、禁用别名混用、跨模块字段单侧缺失；校验 manifest 装载与 token 预算 | `scripts/python/test-*.py` | 全量测试输出、注入用例清单、13 个测试分类表 | 除执行时基线快照的 3 项既有失败外，其余测试 0 fail，且 3 项退出码与失败原文与基线一致；注入用例至少命中预期错误码；旧六列夹具 0 新增误报；`test-context-loading.py` 预算测试通过 | 标记部分完成，列出失败项，不改验收口径 |
| T-4 | T-3 完成 | 收口 | 写 `iteration-note-0.2.1.1.md`（双读者）、`execution-report.md`（三层验收），回填 `docs/iterations/version-history.md` 状态 | `docs/iterations/0.2.1.1/`、`docs/iterations/version-history.md` | 迭代说明、执行报告、版本历史行 | 版本号、状态、链接四处一致；执行报告分层写规范/实现/产物结论；`git status --short` 只包含本轮允许文件 | 停止，保留部分完成状态，不宣布完成 |

## 7. 每步完成判据

### 7.1 步骤判据

#### T-0｜建立 V2 版本治理框架

- **输入**：`docs/iteration-plan-template.md`、`docs/iterations/0.2.1.1/plan-0.2.1.1.md`、当前 `git status --short` 基线、D-1/D-2 决策。
- **动作**：
  1. 确认 `docs/iterations/` 已存在；不删除、不重建已有 `0.2.1.1/plan-0.2.1.1.md`。
  2. 新建 `docs/iterations/version-history.md`：第一行 `0.2.0` 为历史基线，日期 `2026-12-07`，状态「已完成（历史基线）」，计划/说明/报告列写「无（基线前无版本治理）」；第二行 `0.2.1.1`，类型「迭代」，状态「待确认」，链接指向 `0.2.1.1/plan-0.2.1.1.md`。
  3. 新建 `templates/iteration-note.md`，采用双读者结构：第一部分面向使用者，第二部分面向研发团队；不复制 `docs/iteration-plan-template.md` 的 10 节结构。
  4. 新建 `docs/iterations/README.md`：说明这是仓库维护记录、不是运行时规则；版本号规则与 V3 隔离；计划模板复用 `docs/iteration-plan-template.md`，不另建第二份。
  5. 在 `docs/README.md` 的目录说明中补一句「迭代记录见 `docs/iterations/`」。
  6. 在 V2 `AGENTS.md` 的「历史执行记录」段后补一句「迭代记录见 `docs/iterations/README.md`」，不改运行时规则段。
- **必须留下的证据**：`git status --short`；3 份治理文件存在性；`version-history.md` 两行内容；`rg -n "docs/iterations" docs/README.md AGENTS.md`；`docs/iterations/` 目录枚举。
- **完成判据**：
  - `docs/iterations/version-history.md` 存在，且有 `0.2.0` 与 `0.2.1.1` 两行。
  - `docs/iterations/README.md` 明确写「仓库维护记录，不属于运行时规则」，并指向 `docs/iteration-plan-template.md`。
  - `templates/iteration-note.md` 有「第一部分：面向使用者」「第二部分：面向研发团队」两个一级结构。
  - `docs/README.md` 出现 `docs/iterations/` 指向；V2 `AGENTS.md` 只新增 1 句指向，不复制版本号规则。
  - `git status --short` 的基线仍是 3 个 `HANDOFF-*.md` 加 `docs/iterations/`；不得把基线误报为“非本轮改动”。
- **不能据此宣布的结论**：不能据此宣布 V2 已经完成版本治理；只有 T-4 回填版本历史后才算收口。

#### T-1｜规范层：建模与盘问增强

- **输入**：T-0 治理文件、V3 `references/domain-modeling.md`、`references/codable-specs.md`、`references/grill.md`、V2 现有 Skill 与模板、独立审查报告 P0-2/P0-5/P1-13/P1-15/P2-6/P2-7/P2-8/P2-9/P2-10/P2-11/P2-12。
- **动作**：
  1. **有界盘问**：在 `references/align-writing.md` 的「二、问答写法」后增加「材料版本优先链」与「最多 3 轮未回答的高影响前沿提问」；固定格式 `❓ Q1：...`、`➡️ 推荐：...`；在 `skills/spm-align/SKILL.md` 第 4 步只引用该规则，不复制判据。3 轮后停止提问并记录未决，不写成“必须 3 轮”，与 `skills/spm-align/SKILL.md:78` 的“不追求固定轮次”并存。
  2. **状态机 8+7 列**：改 `references/design-state-format.md`、`templates/design-module.md`、`references/design-writing.md`：
     - 状态清单 8 列：`状态名 | 英文键 | 所属对象 | 生命周期类型 | 初始状态 | 业务含义 | 可编辑性 | 是否终态`。
     - 流转表 7 列：`动作名 | 所属对象 | 前置状态 | 目标状态 | 执行角色 | 前置条件与副作用 | 失败与逆向`。
     - 8+7 只对完整模式且有状态流转的对象强制；简单模式和 `仅枚举` 对象允许紧凑表达；`contracts/design-review-checklist.md`、`skills/spm-design-review/SKILL.md`、`references/design-quality-rubric.md` 同步这一口径，删除“所有场景默认硬门槛”的冲突表述。
     - `生命周期类型` 只取 `单向 / 循环 / 仅枚举`；只有 `循环` 允许没有终态，`单向` 必须有终态，`仅枚举` 不参与流转；只有 `是否终态=是` 的状态豁免出边检查。
     - `初始状态` 只取 `是 / 否`，允许同一对象多个 `是`；非初始态不可达才报 `non_initial_state_unreachable`。
     - `可编辑性` 只取 `可编辑 / 只读 / 部分可编辑`，约束该状态下的业务对象。
     - 英文键只允许小写字母、数字、下划线，同一对象唯一，创建后不改。
     - 失败与逆向引用统一写 `「状态名」`；解析只接受中文直角引号，其他引号不进入结构检查。
     - 终态只在状态清单写 `是否终态=是`；流转表只写合法流转行，不为终态强制写空占位行。旧六列“终态占行写—”保留为 legacy 说明，不再作为新模板要求。
     - 在 `templates/design-module.md` 的对象卡说明里只写“状态迁移见状态机表”，不复制判据。
  3. **字段与权限收口**：在 `references/data-definition-rules.md` 增加「三项必答」和「一档免除」；在 `skills/spm-design/SKILL.md` 的写作自检里引用；在 `templates/design-module.md` 字段表注释里写「加工字段必须回答三问；原生回显字段一行带过」。权限三项继续按原计划写入 `references/design-writing.md` 或对应权限规则卡，保持唯一权威。
  4. **按条件验真**：在 `skills/spm-design/SKILL.md` 的复杂规则触发段写「仅金额/计费/周期结算/汇总比例/复杂状态联动强制异常样例 + 30～50 行临时脚本；纯 CRUD 台账豁免」；在 `references/data-definition-rules.md` 只保留异常样例的权威定义，Skill 只引用。必须写明这是本轮按条件引入，不写成 V2 既有要求。
  5. **防过度设计与别名**：在 `references/design-analysis-protocol.md` 的 `design-mode-full` marker 内增加「五类流程卡点」「三级成本分级」「10 秒确认短表」；10 秒短表列头为 `流程卡点类别 | 具体场景 | 默认成本 | 升级条件`。不放进 `design-mode-simple`。在 `templates/design-system.md` 增加术语表 `规范词 | 一句话定义 | 禁用别名`；在 `templates/design-module.md` 的「模块职责与边界」后增加可选「模块术语表」，列头相同；在 `templates/design-contract.md` 把交接内容改为 7 列，含 `传递字段清单`。
  6. **原型映射约定**：在 `references/prototype-writing.md` 写清 `workflow.js` 的 `label` 等于 Design `所属对象`；同名对象跨模块时用可选 `module` 字段消歧；新 8+7 项目必须保证 `label` 在项目内唯一或有 `module`；同一对象多个状态机合并比较；一个 flow 只能映射一个对象，多个对象共用流程时拆成多个 flow。`templates/prototype/src/workflow.js` 只补注释/示例，不改运行时逻辑。
  7. **旧六列清理**：逐条处理 `rg -n "六列|6 列|状态明细表|迁移规则|不分拆" references templates skills contracts` 的命中行。`references/design-state-format.md:68-88` 的 3 个六列反例必须改为 8+7，或加 `legacy 兼容示例，不得作为新 Design 模板` 标注；不能保留未标注的六列反例。
  8. **manifest 同步**：在 `contracts/context-loading.manifest.json` 的对应 `sections` 与 `packs` 中补新增章节锚点；不改既有 pack 名称和 pass 结构；`design-mode-full` 只增加完整模式章节，`design-mode-simple` 不装载五类卡点/三级成本。
- **必须留下的证据**：16 份规范文件的 `git diff` + `contracts/context-loading.manifest.json` 的 diff；8 列/7 列表头逐字对照；8+7 适用范围三处对照；`manifest.json` 可解析；`test-context-loading.py` 输出；旧六列 `rg` 命中逐行处置表。
- **完成判据**：
  - 8 列表头在 `design-state-format.md`、`design-module.md`、`design-writing.md` 三处逐字一致。
  - 7 列流转表头在三处逐字一致。
  - `rg -n "六列|6 列|状态明细表|迁移规则|不分拆" references templates skills contracts` 的每一行都有处置：改为 8+7、删除、或明确标为 legacy 兼容；不得用“0 命中”作为判据。
  - 8+7 适用范围在 `design-state-format.md`、`contracts/design-review-checklist.md`、`skills/spm-design-review/SKILL.md`、`references/design-quality-rubric.md` 四处一致：完整模式有状态流转对象强制，简单模式和仅枚举允许紧凑表达。
  - 三项必答「取哪条 / 何时定值 / 怎么出结果」只在 `data-definition-rules.md` 完整定义一次，Skill 与模板只引用。
  - 禁用别名和「传递字段清单」在模板中只出现一次权威表头；模块术语表在 `design-module.md` 只出现一次。
  - 10 秒短表 4 列表头完整，且只在 `design-mode-full` 装载。
  - `manifest.json` 的每个新增 section 都能被 `context-pack.py` 的 marker 读取；`test-context-loading.py` 通过。
- **不能据此宣布的结论**：不能据此宣布现有 Design 已经按新规则写对；只能宣布规范可定位、可装载、旧口径已逐条处置。

#### T-2｜实现层：扩展确定性检查脚本

- **输入**：T-1 新表头、D-3/D-4/D-5 决策、V2 `design-index.py`、`prototype-consistency-check.py`、`prd-style-lint.py`、`shared_md.py`、`stage-prep.py`。
- **动作**：
  1. `stage-prep.py`：
     - 在 `_extract_states_from_tables` 增加 8+7 表头检测：表头含 `英文键` + `所属对象` + `生命周期类型` + `是否终态`，或含 `动作名` + `前置状态` + `目标状态` + `失败与逆向`。
     - 检测到 8+7 时抛出 `ValueError("unsupported_legacy_state_format: 检测到 8+7 列状态表，--legacy 旧路径不支持，请改走主路径 design-index")`，不得静默 `continue`。
     - 旧六列解析和初始态推断保持不变；初始态推断只用于旧六列 legacy，不覆盖 8+7 多初始入口语义。
     - 验证现有 `prd-consistency-check.py --legacy` 调用链：`_load_design_entities_from_md` 已捕获 `stage-prep` 异常并返回错误信息，主入口以非零退出（现有为退出 2）并打印该错误；本轮不改判定逻辑，只补断言证明它不再静默空状态通过。
  2. `design-index.py`：
     - 在 `_extract_state_machines` 增加 8 列状态清单解析：`状态名`、`英文键`、`所属对象`、`生命周期类型`、`初始状态`、`业务含义`、`可编辑性`、`是否终态`。
     - 增加 7 列流转表解析：`动作名`、`所属对象`、`前置状态`、`目标状态`、`执行角色`、`前置条件与副作用`、`失败与逆向`。
     - 旧六列仍可解析，给对应状态机设置 `legacy_state_table=True`，在 `diagnostics` 输出「建议升级到 8+7 列」；不把升级提示写入 `errors`。
     - 8+7 分支执行状态机模型前置校验：缺 `所属对象` 列、`生命周期类型` 非法、`初始状态` 非 `是/否`、`可编辑性` 非法、英文键非法/重复、同一对象生命周期类型不一致。
     - 8+7 分支执行结构闭环校验：非终态无出边、终态出边、非初始态不可达、失败与逆向引用非法状态、仅枚举对象出现在流转表。
     - 旧六列分支跳过 8 列模型前置校验，不报“缺所属对象”，只输出升级提示；旧六列不新增 error。
     - 跨模块契约校验：解析契约文件的 7 列表。`上游模块`/`下游模块` 先按 `设计集清单.json` 的 `module` 值精确匹配；找不到时按 manifest `path` 的文件名（去 `.md`）精确匹配；仍找不到报 `contract_module_unknown`。`传递字段清单` 按 `、`/`,`/`，` 拆分；字段必须同时存在于上下游模块的 `fields` 集合。单模块无 contract 时跳过；旧契约没有 `传递字段清单` 列时输出 `legacy_contract_table=True` 诊断，不报新增 error。
  3. `prototype-consistency-check.py`：
     - 读取每个 flow 的 `label`，按 `label` 匹配 Design `所属对象`；同名对象跨模块时用 flow 的可选 `module` 字段消歧；新 8+7 项目缺少 `label` 或无法唯一匹配时报 `workflow_object_unmapped` / `workflow_object_ambiguous`。
     - 同一对象的多个状态机合并成一个比较集合；一个 flow 只能映射一个对象，多对象共用流程时报 `workflow_object_ambiguous`。
     - `workflow.js` 的 `states` 键必须逐字等于该对象的英文键；不匹配报 `state_key_mismatch`。
     - 只对带 `next` 的状态流转动作校验 `actions[].label`：`label` 必须逐字等于该对象流转表的动作名；不匹配报 `action_label_mismatch`。
     - 通用界面动作白名单：`查询`、`重置`、`返回`、`取消`、`保存`、`查看`、`新建`、`编辑`、`导出`。`label` 或 `operation` 命中白名单时跳过逐字校验。
     - 旧六列兼容模式跳过英文键和动作名逐字校验，只保留现有集合匹配；不新增 `--legacy` 参数。
  4. `prd-style-lint.py`：
     - 保留位置参数 `prd_file`；新增可选 `--project-root`，默认 `None`，不破坏现有只传 PRD 的调用方。
     - `--project-root` 存在时，通过 `shared_md.load_design_manifest` 读取所有 `type=system` 与 `type=module` 的登记文件；从这些文件解析 `规范词 | 一句话定义 | 禁用别名` 表。
     - 无 `--project-root`、manifest 不存在、登记文件没有术语表时安全跳过，不产生 error，退出码不受影响。
     - 扫描 PRD 时排除：术语定义章节、禁用别名单元格、fenced code block、引用块（以 `>` 开头的行）。
     - 命中禁用别名报 `STYLE017`，`severity="error"`，退出码 1；同别名指向多个规范词报 `avoid_alias_conflict`，同为 error。
     - 只读，不写文件，不提供 `--fix`。
  5. `shared_md.py`：只增加术语表解析辅助（表头识别、行解析、别名映射），不新建检查器、不写文件、不改变 `load_design_manifest` 返回结构。
  6. 所有新增检查只输出只读结果，不提供 `--fix`，不补写产品事实。
- **必须留下的证据**：5 个脚本的 `git diff`；新旧夹具解析输出；`--help` 参数对照；`rg` 确认无 `--fix`；错误码命中清单。
- **T-2 确定性错误码表**：

| 错误码 | 触发条件 | 输出位置 | 关键字段 | 退出影响 |
|---|---|---|---|---|
| `missing_state_object_column` | 8+7 状态清单缺 `所属对象` 列 | `design-index.py` 的 `errors` | `file_id`、`line`、`object` | compile/check 退出 1 |
| `invalid_lifecycle_type` | `生命周期类型` 不是 `单向/循环/仅枚举` | `design-index.py` 的 `errors` | `file_id`、`line`、`object`、`value` | compile/check 退出 1 |
| `invalid_initial_flag` | `初始状态` 不是 `是/否` | `design-index.py` 的 `errors` | `file_id`、`line`、`object`、`state`、`value` | compile/check 退出 1 |
| `invalid_editable_value` | `可编辑性` 不是 `可编辑/只读/部分可编辑` | `design-index.py` 的 `errors` | `file_id`、`line`、`object`、`state`、`value` | compile/check 退出 1 |
| `invalid_state_key` | 英文键含大写、空格、连字符或中文，或同对象重复 | `design-index.py` 的 `errors` | `file_id`、`line`、`object`、`state`、`key` | compile/check 退出 1 |
| `inconsistent_object_lifecycle` | 同一对象的多个状态写了不同 `生命周期类型` | `design-index.py` 的 `errors` | `file_id`、`line`、`object`、`values` | compile/check 退出 1 |
| `missing_terminal_for_oneway` | `单向` 对象没有任何 `是否终态=是` | `design-index.py` 的 `errors` | `file_id`、`line`、`object` | compile/check 退出 1 |
| `non_terminal_without_outgoing` | 非终态状态没有出边；`循环` 也不豁免，只有 `是否终态=是` 豁免 | `design-index.py` 的 `errors` | `file_id`、`line`、`object`、`state` | compile/check 退出 1 |
| `terminal_with_outgoing` | `是否终态=是` 的状态仍有出边 | `design-index.py` 的 `errors` | `file_id`、`line`、`object`、`state` | compile/check 退出 1 |
| `non_initial_state_unreachable` | 非初始状态没有任何入边；多初始入口合法 | `design-index.py` 的 `errors` | `file_id`、`line`、`object`、`state` | compile/check 退出 1 |
| `invalid_failure_reference` | `失败与逆向` 的 `「状态名」` 不在该对象状态清单 | `design-index.py` 的 `errors` | `file_id`、`line`、`object`、`state` | compile/check 退出 1 |
| `enum_object_in_transition` | `仅枚举` 对象出现在流转表的前置状态或目标状态 | `design-index.py` 的 `errors` | `file_id`、`line`、`object`、`state` | compile/check 退出 1 |
| `contract_field_missing` | 契约 `传递字段清单` 的字段只在单侧模块存在 | `design-index.py` 的 `errors` | `contract_file`、`field`、`missing_side`（`上游`/`下游`/`两侧`） | compile/check 退出 1 |
| `contract_module_unknown` | 契约 `上游模块`/`下游模块` 既不在 `设计集清单.json` 的 `module` 值中，也不等于任一 manifest `path` 的文件名（去 `.md`） | `design-index.py` 的 `errors` | `contract_file`、`module`、`side` | compile/check 退出 1 |
| `unsupported_legacy_state_format` | `stage-prep.py` 在 legacy 路径检测到 8+7 表 | `stage-prep.py` 抛出的 `ValueError`；`prd-consistency-check.py` 输出错误 | `message`、`line` | 非零退出，不得假通过 |
| `state_key_mismatch` | `workflow.js` 的 states 键不等于 Design 英文键 | `prototype-consistency-check.py` 的 `classification.deterministic_conflicts` | `flow`、`state_key`、`expected_key` | 退出 1 |
| `action_label_mismatch` | 流转动作的 `actions[].label` 不等于 Design 动作名 | `prototype-consistency-check.py` 的 `classification.deterministic_conflicts` | `flow`、`action_key`、`label`、`expected_label` | 退出 1 |
| `workflow_object_unmapped` | 新 8+7 flow 缺少 `label` 或找不到 Design 对象 | `prototype-consistency-check.py` 的 `classification.deterministic_conflicts` | `flow`、`label` | 退出 1 |
| `workflow_object_ambiguous` | 同一 `label` 匹配多个 Design 对象，或一个 flow 映射多个对象 | `prototype-consistency-check.py` 的 `classification.deterministic_conflicts` | `flow`、`label`、`candidates` | 退出 1 |
| `STYLE017` | PRD 正文命中术语表禁用别名 | `prd-style-lint.py` 的 `issues` | `code`、`severity="error"`、`line`、`alias`、`canonical` | 退出 1 |
| `avoid_alias_conflict` | 同一别名指向多个规范词，或别名等于另一个规范词 | `prd-style-lint.py` 的 `issues` | `code`、`severity="error"`、`alias`、`canonicals` | 退出 1 |

- **完成判据**：
  - 8+7 列夹具解析后，`design-index.json` 的 `state_machines[].states[]` 含 `key`、`object`、`lifecycle`、`initial`、`terminal`、`editable`。
  - 6 列旧夹具解析成功，对应状态机 `legacy_state_table=True`，且不产生新增 error；升级提示只出现在 `diagnostics`。
  - `workflow.js` 状态键改一个字后，`prototype-consistency-check.py` 报 `state_key_mismatch`，退出码 1。
  - 流转动作 `actions[].label` 改成近名后，报 `action_label_mismatch`，退出码 1；通用界面动作白名单不报。
  - PRD 正文出现禁用别名后，`prd-style-lint.py` 报 `STYLE017`，`severity=error`，退出码 1；术语定义节、禁用别名单元格、代码块、引用块不误报。
  - 同名别名指向两个规范词时，报 `avoid_alias_conflict`，退出码 1。
  - 跨模块字段单侧缺失时，`design-index.py check` 报 `contract_field_missing`，含契约、字段、缺失侧；单模块无 contract 时跳过，退出码 0。
  - `stage-prep.py` 遇到 8+7 表时抛 `unsupported_legacy_state_format`；`prd-consistency-check.py --legacy` 非零退出并输出该错误；旧六列仍通过。
  - `--help` 显示 `prd-style-lint.py` 保留位置参数并新增可选 `--project-root`；`design-index.py`、`prototype-consistency-check.py` 没有新增 `--legacy`；现有 `prd-consistency-check.py --legacy` 保持不变。
- **不能据此宣布的结论**：不能据此宣布业务状态机正确；只能宣布结构关系、逐字来源、术语别名和跨模块字段可确定检查。

#### T-3｜确定性回归与缺陷注入验证

- **输入**：T-2 脚本、V2 全部 13 个 `test-*.py`、静态夹具、T-0 基线记录。
- **动作**：
  1. 运行 V2 全套 13 个 `scripts/python/test-*.py`，保存每个脚本的退出码与输出摘要。
  2. 按下面「13 个测试文件受影响分类」逐项处理：升级 8+7、保留 legacy、回归不受影响。
  3. 新增 `scripts/python/test-modeling-defects.py`，构造以下缺陷夹具：
     - 状态机模型违规：同一对象生命周期类型不一致 → `inconsistent_object_lifecycle`。
     - 仅枚举误入流转：`仅枚举` 对象的状态出现在流转表前置状态 → `enum_object_in_transition`。
     - 单向无终态：`单向` 对象没有任何 `是否终态=是` → `missing_terminal_for_oneway`。
     - 循环型零终态：`循环` 对象没有终态但每个非终态都有出边 → 0 新增 error（合法）。
     - 多初始入口：同一对象两个 `初始状态=是`，其中一个不可达 → `non_initial_state_unreachable`；两个都可达时 0 error。
     - 失败引用非法状态：`失败与逆向` 写 `「已作废」`，但状态清单没有该状态 → `invalid_failure_reference`。
     - `workflow.js` 改名漂移：`states` 键从 `bs_draft` 改成 `draft` → `state_key_mismatch`。
     - 通用动作白名单：`actions[].label` 为 `查询`，不在流转表动作名中 → 0 error。
     - 禁用别名混用：PRD 用「片区」代替「服务区」→ `STYLE017`。
     - 别名冲突：同一别名指向两个规范词 → `avoid_alias_conflict`。
     - 跨模块字段单侧缺失：契约写「订单编号」，下游模块字段字典没有 → `contract_field_missing`。
  4. 每个夹具只注入一处，运行对应脚本，断言退出码与错误码；同时记录是否伴随其他错误码。
  5. 恢复后再跑旧六列夹具和简单项目夹具，断言 0 新增误报。
  6. 运行 `test-context-loading.py`，确认 manifest 装载与 token 预算测试通过。
- **13 个测试文件受影响分类**：

| 测试文件 | 受影响类型 | 处理动作 |
|---|---|---|
| `test-anti-hallucination.py` | 保留 legacy | 旧六列夹具继续通过；若新增错误码影响既有断言，只更新断言，不改夹具业务事实 |
| `test-context-loading.py` | 升级 8+7 | 补新增 marker/章节锚点；保留 `--max-tokens 1 --dry-run` 预算测试 |
| `test-context-runtime.py` | 回归不受影响 | 只跑回归，不改 |
| `test-design-index.py` | 升级 8+7 + 保留 legacy | 保留旧 3 列/6 列夹具；新增 8+7 解析、循环型零终态、错误码断言 |
| `test-design-set.py` | 回归不受影响 | 只跑回归，不改 |
| `test-phase7-scenarios.py` | 升级 8+7 + 保留 legacy | 保留旧六列场景；新增 8+7 输入走 `stage-prep` 报 `unsupported_legacy_state_format` 的断言 |
| `test-prd-consistency-semantics.py` | 保留 legacy | 旧六列表继续通过；不新增 8+7 严格断言 |
| `test-prd-simplification.py` | 升级 8+7 | 检查 manifest/SKILL 规模断言是否因新增章节变化，必要时只更新预期文本 |
| `test-prd-style-lint.py` | 升级 8+7 | 新增 `--project-root`、`STYLE017`、`avoid_alias_conflict`、排除规则和退出码断言 |
| `test-prototype-consistency-check.py` | 升级 8+7 + 保留 legacy | 保留旧集合匹配夹具；新增 `state_key_mismatch`、`action_label_mismatch`、通用动作白名单、flow.label 映射断言 |
| `test-prototype-mark-notes.py` | 回归不受影响 | 只跑字段/操作表回归；不涉及状态机 |
| `test-resource-integrity.py` | 升级 8+7 + 已知基线失败 | 先记录基线失败；T-1 若改锚点则同步修复；修复前不得把该失败算本轮新增 |
| `test-shitpm-regression.py` | 升级 8+7 | 检查保留工具清单和直接回归脚本列表；不新增已废弃工具 |

- **必须留下的证据**：13 个测试的原始输出；注入用例的输入、命令、退出码、错误码；旧夹具基线输出；`test-resource-integrity.py` 基线失败原文。
- **完成判据**：
  - 13 个 `test-*.py` 中，除执行时基线快照的 3 项既有失败外，其余 0 fail；3 项既有失败的退出码与失败原文必须与 `baseline-tests.txt` 一致。
  - 每个注入夹具至少命中预期错误码；若伴随其他错误码，必须在执行报告中逐条列出并解释确由同一缺陷引发，不得静默忽略；解释不成立则修夹具或修校验。
  - 循环型零终态夹具 0 新增 error；多初始入口合法夹具 0 新增 error。
  - 旧六列夹具与现有简单项目夹具 0 新增误报。
  - `test-context-loading.py` 通过，`--max-tokens 1 --dry-run` 仍返回 `within_budget: false`。
- **不能据此宣布的结论**：不能据此宣布真实业务项目零缺陷；只证明本轮承诺的结构和确定性规则可检出。

#### T-4｜版本收口交付

- **输入**：T-0～T-3 全部证据。
- **动作**：
  1. 写 `iteration-note-0.2.1.1.md`，第一部分面向使用者，第二部分面向研发团队；第一部分不写代码路径和代码层调整。
  2. 写 `execution-report.md`，按规范层、实现层、产物层三层记录结论、证据、基线失败与本轮失败；单独列 `test-resource-integrity.py` 基线失败。
  3. 回填 `docs/iterations/version-history.md` 的 `0.2.1.1` 行状态，从「待确认」改为实际状态；实际状态只能是「已完成」「部分完成」「阻塞」三者之一，并有 T-3 证据支撑。
  4. 运行 `git status --short`，确认只包含本轮允许文件；基线 3 个 `HANDOFF-*.md` 和 `docs/iterations/` 不误报。
- **必须留下的证据**：两份文件、版本历史行、`git status --short`、相对链接检查。
- **完成判据**：
  - 计划、迭代说明、执行报告、版本历史四处版本号均为 `0.2.1.1`。
  - 迭代说明双读者结构完整，第一部分不出现文件路径和代码层调整。
  - 执行报告三层结论齐全；未完成项单独列出；基线失败与本轮失败分开。
  - 版本历史行包含计划、迭代说明、执行报告三个相对链接且可达。
  - 仓库内没有本轮产生的临时验证文件。
- **不能据此宣布的结论**：治理文件齐全不构成质量证明；质量以 T-3 测试和 T-2 脚本行为为准。

### 7.2 每项改动卡

#### F-1｜状态机 8 列清单 + 7 列流转表

- **表象**：P-1、P-2、P-12。
- **根因**：RC-1。
- **根因证据**：`references/design-state-format.md:5`、`:19`；`scripts/python/design-index.py:716-772`；`templates/design-module.md:54`；`scripts/python/stage-prep.py:374-399`。
- **修复层**：规范层 + 实现层。
- **修改内容**：状态清单 8 列、流转表 7 列、三种生命周期、多初始入口、失败与逆向 `「状态名」` 引用、英文键字符集、可编辑性取值、终态不强制占行；`design-module.md`、`design-writing.md`、`design-state-format.md` 三处逐字一致；`stage-prep.py` 对 8+7 显式拒绝。
- **不修改哪一层**：不改 `design-set.py` 的事务协议；不拆 `design-module.md`；不新建状态机文件；不新增 `--legacy` 参数。
- **最终产物证据**：静态夹具的 8 列表和 7 列表可被 `design-index.py` 解析；旧六列夹具仍可解析且不新增 error；8+7 输入走 legacy 时 `stage-prep.py` 报 `unsupported_legacy_state_format`。
- **仅有哪种证据时仍不能宣布完成**：只有表头改对、脚本能解析，不能宣布状态机业务闭环正确；还需要 T-3 的结构检查、循环型夹具和人工回读。

#### F-2｜原型状态键、动作名与流程键映射

- **表象**：P-3、P-4。
- **根因**：RC-2。
- **根因证据**：`scripts/python/prototype-consistency-check.py:468-496`、`:586-644`；`templates/prototype/src/workflow.js:2-31`；`references/prototype-writing.md:13`。
- **修复层**：实现层。
- **修改内容**：`prototype-consistency-check.py` 用 `flow.label` 映射 Design `所属对象`，可选 `module` 消歧；`workflow.js` 的 `states` 键逐字等于英文键；只对带 `next` 的流转动作校验 `actions[].label`；通用动作白名单跳过；旧六列跳过逐字校验。
- **不修改哪一层**：不改 `workflow.js` 运行时逻辑；不改 `FlowActions` 组件；不改原型路由。
- **最终产物证据**：缺陷注入夹具在改名后报 `state_key_mismatch`，在动作近名后报 `action_label_mismatch`；通用动作白名单 0 error。
- **仅有哪种证据时仍不能宣布完成**：只有单测通过，不能宣布真实原型无漂移；还需要至少一份本地静态原型夹具跑通。

#### F-3｜字段三项必答、一档免除、按条件验真

- **表象**：P-5、P-6、P-10。
- **根因**：RC-3、RC-5。
- **根因证据**：`references/data-definition-rules.md:132-136`；`templates/design-module.md:88-94`；`skills/spm-design/SKILL.md:147`。
- **修复层**：规范层。
- **修改内容**：第二～四档加工字段必须回答「取哪条 / 何时定值 / 怎么出结果」；创建人、创建时间、更新时间等原生回显字段一档免除，一行带过；仅金额/计费/周期结算/汇总比例/复杂状态联动强制异常样例 + 30～50 行临时脚本，纯 CRUD 台账豁免；写明这是本轮按条件引入，不冒充 V2 既有要求。
- **不修改哪一层**：不新增字段检查脚本；不改 `design-index.py` 的字段存在性检查；不要求所有字段都写示例。
- **最终产物证据**：金额夹具的字段表能唯一落出公式、时点和舍入；纯 CRUD 夹具没有异常样例脚本要求。
- **仅有哪种证据时仍不能宣布完成**：只有规则文本，不能宣布字段口径已闭合；需要 T-3 的夹具回读和人工试读。

#### F-4｜禁用别名、模块术语表与跨模块传递字段清单

- **表象**：P-7、P-8。
- **根因**：RC-4。
- **根因证据**：`templates/design-system.md` 无术语表；`templates/design-module.md` 无模块术语表；`templates/design-contract.md:11-15` 无字段清单；`scripts/python/prd-style-lint.py:341-374` 无别名检查；`scripts/python/shared_md.py:24-35` 只有 manifest 加载。
- **修复层**：规范层 + 实现层。
- **修改内容**：`design-system.md` 增加系统术语表；`design-module.md` 增加可选模块术语表；`design-contract.md` 交接内容改 7 列含 `传递字段清单`；`prd-style-lint.py` 增加可选 `--project-root`、`STYLE017`、`avoid_alias_conflict`、排除规则；`design-index.py` 用 manifest + fields 做跨模块字段双侧校验。
- **不修改哪一层**：不新建独立检查器文件；不改 `prd-consistency-check.py` 的结构判定；不改 `prototype-mark-notes.py`；不新建 `output/facts/`。
- **最终产物证据**：别名夹具报 `STYLE017`；单侧字段缺失夹具报 `contract_field_missing`；单模块有模块术语表时能命中别名；单模块无 contract 时跳过。
- **仅有哪种证据时仍不能宣布完成**：只有脚本命中，不能宣布术语全库统一；还需要人工通读关键术语。

#### F-5｜有界盘问与防过度设计

- **表象**：P-9、P-10。
- **根因**：RC-5。
- **根因证据**：`references/align-writing.md:42-50` 无 3 轮上限；`skills/spm-align/SKILL.md:78` 明确不追求固定轮次；`references/design-analysis-protocol.md` 当前无五类卡点/三级成本章节。
- **修复层**：规范层。
- **修改内容**：`align-writing.md` 增加材料版本优先链、最多 3 轮未回答的高影响前沿提问、`❓Q / ➡️ 推荐` 格式；`spm-align` 引用；`design-analysis-protocol.md` 的 `design-mode-full` 增加五类流程卡点、三级成本分级、10 秒确认短表（4 列表头）。
- **不修改哪一层**：不新增提问脚本；不改 Align 的产物结构；不改 `align-notes.schema.json` 的必填字段。
- **最终产物证据**：Align 夹具在 3 轮未回答后停止前沿提问并记录未决；10 秒短表只列未确认防御场景，不直接建高成本对象；`design-mode-simple` 不装载该章节。
- **仅有哪种证据时仍不能宣布完成**：只有规则文本，不能宣布 PM 不再被追问；需要一次 Align 夹具演练。

#### F-6｜V2 版本治理框架

- **表象**：P-11。
- **根因**：RC-6。
- **根因证据**：`docs/iterations/` 只有 `0.2.1.1/plan-0.2.1.1.md`；`docs/iteration-plan-template.md` 已存在；`version-history.md`、`templates/iteration-note.md` 不存在。
- **修复层**：治理层。
- **修改内容**：新建 `docs/iterations/version-history.md`、`templates/iteration-note.md`、`docs/iterations/README.md`；复用 `docs/iteration-plan-template.md`；`docs/README.md` 补指向；V2 `AGENTS.md` 只补一句指向。
- **不修改哪一层**：不改运行时 Skill、references、templates 的业务规则；不把版本治理写进用户项目上下文；不新建 `docs/iterations/plan-template.md`。
- **最终产物证据**：3 份治理文件存在；版本历史有基线行和本轮行；`AGENTS.md` 只新增 1 句；`docs/README.md` 出现 `docs/iterations/`。
- **仅有哪种证据时仍不能宣布完成**：只有目录存在，不能宣布版本治理完成；需要 T-4 回填状态和链接检查。

#### F-7｜legacy 路径 8+7 显式拒绝

- **表象**：P-12、P-1、P-2。
- **根因**：RC-1。
- **根因证据**：`scripts/python/stage-prep.py:374-399`；`scripts/python/prd-consistency-check.py:2464-2499`、`:2675-2678`；`scripts/python/test-phase7-scenarios.py:384-387`、`:441-465`。
- **修复层**：实现层。
- **修改内容**：`stage-prep.py` 检测 8+7 表头并抛出 `unsupported_legacy_state_format`；`prd-consistency-check.py --legacy` 非零退出并输出错误；`test-phase7-scenarios.py` 增加 8+7 拒绝断言；旧六列仍通过。
- **不修改哪一层**：不新增 `--legacy` 参数；不改 `prd-consistency-check.py` 的结构判定；不把 8+7 解析塞进 `stage-prep.py`。
- **最终产物证据**：8+7 输入走 `stage-prep` 报错；旧六列输出状态与终态不变；`prd-consistency-check.py --legacy` 不返回空状态假通过。
- **仅有哪种证据时仍不能宣布完成**：只有单测通过，不能宣布所有历史项目都不受影响；还需要旧六列夹具全量回归。

## 8. 失败/停止条件

| 触发条件 | 说明 | 处理动作 | 是否允许继续 |
|---|---|---|---|
| 出现 D-1～D-5 之外的新高影响未知 | 可能改变核心流程、角色权限、数据范围、状态、集成或验收 | 停止，写清问题、影响和 2～3 个选项，请求主人决策 | 否 |
| `prototype-shadcn` 工作区出现基线之外的新改动 | 无法区分本轮改动与既有改动，`git status` 判据失效 | 停止，保留现场，请求主人处理 | 否 |
| 8+7 列表头在三处不一致 | 规范层不唯一，脚本会按不同列名解析 | 保留 diff，停止修改，回到 T-1 统一表头 | 否 |
| 8+7 适用范围四处口径不一致 | Design 写作、Review、质量标准互相打架 | 停止，回到 T-1 统一“完整模式有状态流转对象强制”的表述 | 否 |
| 旧六列夹具在新脚本下出现新增 error | 兼容策略失败，历史项目会被打断 | 停止，回到 T-2 修 legacy 分支；不得把新增 error 改成 warning 混过去 | 否 |
| `stage-prep.py` 遇到 8+7 仍静默返回空状态 | legacy 假通过，PRD 状态对比会错 | 停止，修 `stage-prep.py` 显式拒绝；不得用空状态继续 | 否 |
| 禁用别名扫描把术语表、禁用别名单元格、代码块或引用块误报 | 别名集合构建或排除规则错误 | 停止，保留误报样例，修解析/排除规则 | 否 |
| `test-context-loading.py` 失败 | manifest 锚点或 token 预算被破坏 | 停止，回到 T-1 修 manifest，不跳过测试 | 否 |
| 注入夹具未命中预期错误码 | 检查器没有覆盖承诺的缺陷类型 | 标记部分完成，列出未命中项，不宣布完成 | 否 |
| 注入夹具命中预期错误码但伴随未解释的其他错误码 | 可能是同一缺陷引发，也可能是夹具设计问题 | 记录全部错误码，逐条解释；解释不成立则修夹具或修校验 | 否 |
| `test-resource-integrity.py` 基线失败未记录 | 会把既有失败混进本轮新增失败，或静默忽略 | 停止，补记录基线失败原文和影响范围 | 否 |
| 只有单测通过、静态夹具未回读 | 不能证明产物可读、可解析 | 标记部分完成，补夹具回读 | 否 |

## 9. 最终验收

### 9.1 规范是否正确

- **权威文件**：第 4.1 节列出的 17 份文件（16 份规范文件 + `contracts/context-loading.manifest.json`）。
- **规则一致性证据**：8 列/7 列表头三处逐字一致；8+7 适用范围四处一致；三项必答只在 `data-definition-rules.md` 完整定义一次；禁用别名与传递字段清单只在模板各出现一次权威表头；10 秒短表 4 列表头完整且只在 `design-mode-full`。
- **旧六列清理证据**：`rg -n "六列|6 列|状态明细表|迁移规则|不分拆" references templates skills contracts` 的每一行都有改、删或 legacy 标注；`design-state-format.md:68-88` 的 3 个反例已改 8+7 或明确标 legacy。
- **冲突表述检查**：`design-state-format.md`、`design-writing.md`、`design-module.md` 不再出现未标注的“固定六列”；`contracts/design-review-checklist.md`、`skills/spm-design-review/SKILL.md`、`references/design-quality-rubric.md` 不再把 8+7 当所有场景默认门槛；`spm-design` 与 `data-definition-rules.md` 不出现两套异常样例触发条件。
- **高影响未决事项**：D-1～D-5 已记录为“已决策：选 A（2026-12-07 主人确认）”；执行中无新的未记录高影响未知。
- **结论判定**：以上全部满足才可写「规范层通过」；任一不满足写「规范层未通过」并列出具体文件与行。

### 9.2 实现是否正确

- **修改文件**：`design-index.py`、`prototype-consistency-check.py`、`prd-style-lint.py`、`shared_md.py`、`stage-prep.py`。
- **确定性行为证据**：8+7 列夹具解析输出；旧六列兼容输出；T-2 错误码表的命中清单；`STYLE017` 与 `avoid_alias_conflict` 输出；`contract_field_missing` 输出；`unsupported_legacy_state_format` 输出。
- **消费者/回归证据**：13 个 `test-*.py` 中除执行时基线快照的 3 项既有失败外 0 fail；`test-context-loading.py` 通过；`prd-consistency-check.py` 与 `prototype-mark-notes.py` 的既有测试不回归。
- **基线失败与本轮失败**：执行前保存 13 个测试基线；3 项既有失败单独记录，不计入本轮新增失败，但必须列出并确认不影响本轮。
- **结论判定**：以上全部满足才可写「实现层通过」；任一不满足写「实现层未通过」并列出失败脚本、错误码和复现命令。

### 9.3 产物是否有效

- **目标产物**：静态夹具的 Design 模块、系统级基线、跨模块契约、原型 `workflow.js`；版本治理 3 份文件。
- **事实对照证据**：同一份夹具在旧脚本和新脚本下的差异可解释；8+7 列字段与状态可逐项回读；禁用别名与传递字段清单可定位；模块术语表在单模块夹具中可命中。
- **真实场景/浏览器/研发没参与的人读一遍证据**：本轮不跑全量 LLM 业务项目，不做 A/B 对比；只做本地静态夹具和人工回读。真实项目回归留待后续迭代。
- **用户可见或可操作结果**：PM 能在 Design 中看到状态清单、流转表、字段三问、术语别名和跨模块字段清单；研发能据此写出唯一查询条件和状态迁移。
- **仍未验证的内容**：真实复杂模块的全链路生成、原型浏览器巡检、研发试读；这些不在本轮验收口径内。
- **结论判定**：以上全部满足才可写「产物层通过」；任一不满足写「产物层未通过」并列出缺失证据。

### 9.4 总结结论

- **规范层**：通过。8 列/7 列表头三处逐字一致；8+7 适用范围四处一致；禁用别名与传递字段清单表头各一处；D-1～D-5 均已决策；`test-context-loading.py` exit 0。
- **实现层**：通过。5 个脚本扩展完成；21 个错误码全部命中；14 项测试中 11 项 exit 0，3 项为既有基线失败。
- **产物层**：部分通过。本地静态夹具可解析、旧六列与简单项目 0 新增误报；本轮未跑全量 LLM 业务项目实测，不能宣布真实项目零缺陷。
- **本轮总状态**：`部分完成`。判据未全部达成，原因是 3 项既有基线失败仍未修复且未跑全量 LLM 实测；不得写「已完成」。
- **不得省略的负面结论**：本轮不跑全量 LLM 业务项目实测，不证明真实项目零缺陷；只证明本轮承诺的确定性缺陷可检出、旧六列不新增误报、规范可装载。`test-resource-integrity.py` 的锚点失败是既有基线，不是本轮新增，但不得静默忽略。

## 10. 不在本计划中的问题

| ID | 问题 | 发现证据 | 为什么不纳入本轮 | 后续建议 | 是否需要用户决策 |
|---|---|---|---|---|---|
| O-1 | 原型 AntD 6 底座与 13 类页面库迁移 | V2 当前原型模板仍是零构建 React 19 + shadcn/Radix；V3 已有 AntD 6 底座与 13 类页面库 | 范围过大，和建模增强不是同一层；本轮只改规范与确定性检查 | 候选 `0.2.2.1`，单独立项 | 是（版本号与范围） |
| O-2 | `design-set.py` 手动 `staged` 事务简化 | V3 迭代记录提到事务操作成本 | 会改 Design 写入协议，风险和本轮建模增强无关 | 后续单独评估，先收集真实操作耗时 | 是（是否值得改） |
| O-3 | `prototype-mark-notes.py` 锚点分池校验 | V2 当前 Mark 抽取按名称匹配，未做分池校验 | 会改 Mark 抽取链路，和本轮状态机/字段规则不同层 | 后续迭代做锚点分池与碰撞校验 | 否（技术方案可先讨论） |
| O-4 | V2 工作区 3 个未跟踪 `HANDOFF-*.md` 文件 | `git status --short` 显示 `HANDOFF-architecture-rethink.md`、`HANDOFF-v0.3.1-blueprint.md`、`HANDOFF-v0.3.1-plan-and-acceptance.md` | 不属于本轮代码或规范；删除或归档需要主人确认 | 由主人决定删除、归档到 `docs/` 或保留 | 是 |
| O-5 | 不重跑烧 token 的全量 LLM 业务实测 | 主人 2026-12-07 明确禁止在验收里写全量 LLM 业务实测或 A/B 对比 | 本轮验收只用规范一致性、确定性脚本、缺陷注入单测、既有回归和本地静态夹具 | 真实项目回归留到后续迭代，按需单独立项 | 否（已明确边界） |
