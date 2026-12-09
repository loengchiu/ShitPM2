# 2.4.0 重型 Skill 分段加载瘦身与省时高价值小件迭代计划

> 版本号：2.4.0
> 日期：2026-12-09
> 状态：已完成
> 决策人：梁超（主人）
> 执行人：Codex 协作者（主人 2026-12-09 授权执行 T-0～T-8）
> 依据：主人路线 A 指令；基线 `prototype-shadcn` / `de3d97b` / `v2.3.0`；本轮只读实测 15 项测试、`context-pack.py --dry-run`、目标文件字符数；外部盲审 11 项（2 P0、4 P1、5 P2）
> 关联执行报告：[execution-report.md](./execution-report.md)

## 修订记录

- 第 1 轮：按独立盲审报告修订，闭合 3 项 P0、15 项 P1、8 项 P2。
- 第 2 轮：按独立复审报告修订，闭合 2 项 P0、5 项 P1、8 项 P2。
- 第 3 轮：按独立复审报告修订，闭合 2 项 P1、5 项 P2；D-1～D-4 经主人拍板全部按 A 落盘。
- 第 4 轮：按外部盲审 11 项（2 P0、4 P1、5 P2）修订。统一计划状态为 `已确认`，待主人正式开工；删除全部未选分支；补全 `design-analysis-protocol.md` 并重算 D-4 门禁；补入默认直读删除断言、Fix 回建模语义、原型独立预算与盲抽降级、自动化夹具和字段定义唯一权威；计划压回紧凑可执行篇幅。
- 第 5 轮（完工）：T-0～T-8 全部执行完毕；17/17 测试退出码 0，全部字符门禁与 §9.1 静态断言通过；状态更新为 `已完成`。

### 本轮盲审项闭合表

| 盲审项 | 回查证据 | 本轮闭合位置 |
|---|---|---|
| P0-1 | `skills/spm-design-review/SKILL.md:31` 直读 6 文件；`skills/spm-prd-review/SKILL.md:23` 直读 4 文件；`skills/spm-fix/SKILL.md:27` 把完整传播规则列为默认输入 | T-4、T-6、§9.1 |
| P0-2 | `contracts/design-review-checklist.md:21` 等 8 处引用 `design-analysis-protocol.md`；实测 6,551 字符 | §1.1、§5、§5.1、§9.2 |
| P1-1 | `skills/spm-fix/SKILL.md:34` 的六项分诊与回建模语义 | T-1、T-4、T-6 |
| P1-2 | `skills/spm-prototype-review/SKILL.md` 3,293 字符，步骤 4 在 `:35` 直读清单 | T-1、T-3、T-4、T-6、§9.2 |
| P1-3 | 原 §9.3 的 Design/PRD 夹具无生产步骤；F-3 原有样例报告要求无生产步骤，已删除 | T-6、§9.3 |
| P1-4 | 原计划头部、§1.1、§1.2、§5、§9.4 状态不一致 | 头部、§1.1、§1.2、§5、§9.4 |
| P2-1 | 原计划 952 行、151,143 字节，含大量未选分支 | 全篇 |
| P2-2 | `references/data-definition-rules.md:150` 当前只有 `## 5.`，未定义其他 5.x 子节 | T-2、§9.1 |
| P2-3 | `contracts/review-checklist.md:68`、`references/design-quality-rubric.md:159`、三份 Review Skill 重复字段契约 | T-1、T-4、§9.1 |
| P2-4 | `scripts/python/shitpm-host.py:17-28` 只有当前 10 个 Skill；不应引入空名单 | §5 D-3、T-5、T-6、F-8 |
| P2-5 | `contracts/review-checklist.md:21` 反模式行措辞自相矛盾 | T-1、T-6、§9.1 |

## 1. 当前状态与执行边界

### 1.1 当前状态

- **计划状态**：`已完成`。D-1～D-4 已按 A 落盘；T-0～T-8 已执行并验收。
- **基线**：`prototype-shadcn` 分支、HEAD `de3d97b`、标签 `v2.3.0`；工作区只有 3 个既存未跟踪 `HANDOFF-*.md` 和未跟踪的 `docs/iterations/2.4.0/` 计划目录。
- **基线测试**：2026-12-09 复跑 15 个 `scripts/python/test-*.py`，15/15 全绿，总耗时约 129 秒。
- **Design 基线**：简单 `analysis` 9,551；完整 `analysis` 13,259；简单 `writing` 26,393；完整 `writing` 30,101；完整 `writing + permissions` 31,771；完整 `writing + fields` 31,175。
- **PRD 基线**：`--pass writing` 10,407；`--pass module` 11,077；每模块固定重复 `prd-writing-sample` 5,600；`--example page` 当前无效。
- **Skill 基线**：`spm-design` 11,273；`spm-design-review` 4,454；`spm-prd-review` 2,566；`spm-prototype-review` 3,293；`spm-fix` 4,798；`spm-align` 4,064；`spm-prd` 5,475。
- **Review 直读基线**：Design 默认 23,776；PRD 默认 14,740；PRD 命中数据结果 21,519；Fix 完整传播规则 5,992。
- **完整规则权威包（仅含核心规则文件，不含 `templates/*` 模板与 `references/guidelines/*` 视觉体验指南）**：Design 核心规则文件共 10 份，合计 64,895。原九份合计 58,344；补入漏列的 `references/design-analysis-protocol.md` 6,551 后为 64,895。
- **旧结论语义**：`contracts/review-checklist.md:53-58`、`:68`；`references/design-quality-rubric.md:49`、`:64`、`:146`；`skills/spm-design-review/SKILL.md:46`；`skills/spm-prototype-review/SKILL.md:14` 仍要求三档结论或“无高风险通过”。
- **安装器现状**：`scripts/python/shitpm-host.py:74-86` 用路径子串判断归属，会把 `D:\work\ShitPM-v3` 误认成 V2；`remove_path` 对真实目录会调用 `shutil.rmtree`；`safe_remove_junction` 对真实目录会抛错。
- **20 分钟红线**：外部业务目标，本轮只用确定性代理指标验收：Design 主链路新增必经步骤 0、新增硬停顿 0、最大澄清轮次 ≤3、`writing` 常驻包实测下降；不跑全量 LLM 实验。

- **本轮目标**：
  - Design 完整 `writing` ≤23,600；简单 `writing` ≤20,800；简单 `analysis` 不增长；完整 `analysis` ≤12,450；`spm-design/SKILL.md` ≤9,300。
  - Design Review 默认 ≤7,500；PRD Review 默认 ≤5,500；Prototype Review 独立预算 ≤5,300；Fix 默认 ≤3,000。
  - Design 完整规则权威包 ≤70,500；PRD 完整规则权威包 ≤27,200。
  - PRD 模块默认 ≤5,600；样板只在首模块或显式 `--example page` 时装载。
  - 补 3 条省回合/防废话规则、3 条 Review/Fix 提质规则和 3 项确定性脚本缺口；全部只读、无 `--fix`、不新增用户工作流阶段或硬停顿。

### 1.2 执行边界

- **规范层**：`contracts/review-protocol.md`（新建）、`contracts/review-checklist.md`、`contracts/design-review-checklist.md`、`contracts/prd-review-checklist.md`、`contracts/fix-propagation-rules.md`、`references/fix-core.md`（新建）、`references/design-writing.md`、`references/design-analysis-protocol.md`、`references/design-writing-economy.md`（新建）、`references/design-quality-rubric.md`、`references/align-writing.md`、`references/data-definition-rules.md`、`references/verification-and-oracle.md`、`references/prototype-mark-injection.md`。
- **Skill 路由**：`skills/spm-design/SKILL.md`、`skills/spm-prd/SKILL.md`、`skills/spm-design-review/SKILL.md`、`skills/spm-prd-review/SKILL.md`、`skills/spm-prototype-review/SKILL.md`、`skills/spm-fix/SKILL.md`、`USAGE.md`。
- **装载层**：`contracts/context-loading.manifest.json`、`scripts/python/context-pack.py`；`review`/`fix` 只是按需装载阶段，不是新的用户工作流阶段。
- **脚本层**：`scripts/python/design-index.py`、`scripts/python/prototype-mark-check.py`（新建）、`scripts/python/shitpm-host.py`（`install`/`verify`/`remove` 新增可选 `--host-dir`）、`scripts/python/stage-context.py`（仅同步 review/fix/prototype-review 最小读取集）。
- **测试层（7 个既有 + 2 个新增 = 9 个测试文件）**：`test-context-loading.py`、`test-resource-integrity.py`、`test-shitpm-regression.py`、`test-modeling-defects.py`、`test-prd-simplification.py`、`test-phase7-scenarios.py`、`test-design-index.py`、`test-prototype-mark-check.py`（新建）、`test-host-install.py`（新建）。
- **收口**：`docs/iterations/2.4.0/iteration-note-2.4.0.md`、`docs/iterations/2.4.0/execution-report.md`、`docs/iterations/version-history.md`。

- **明确不做**：不另造 YAML 底稿；不引入 V3 的 `output/facts/`、6 Skill 拓扑或重仪式门禁；不引入 30～50 行临时脚本；不取消原生/留痕字段一档免除；不加核心页 3 方案硬停顿；不把 Review 变成强制阻塞门禁；不跑全量 LLM 对照实验；不修改 `templates/`、`schemas/`、`design-set.py`、原型运行时和任何业务项目产物；不触碰 `D:/work/ShitPM-v3`；不执行 `git add`、`git commit`、`git push`。
- **不可逆动作**：无；全部脚本只读或无 `--fix`，安装器只在临时测试宿主删除精确指向 V2 的 junction，不触碰真实用户 Skill。
- **执行前置条件（已满足）**：计划状态曾为 `已确认` 并收到主人正式开工指令；D-1～D-4 已记录为 A；基线 15 项测试全绿；HEAD、标签、分支与 `de3d97b` / `v2.3.0` / `prototype-shadcn` 一致。

## 2. 表象与根因

| ID | 表象 | 级别 | 根因 | 证据 |
|---|---|---|---|---|
| P-1 | Design 完整写作常驻 30,101 字符，含写作阶段不需要的分析核心 | P1 | RC-1 | `context-loading.manifest.json:35-39`；section 字符实测 |
| P-2 | `spm-design` 路由 11,273 字符，与 references 重复 | P1 | RC-2 | `skills/spm-design/SKILL.md:97-129`、`:250-255` |
| P-3 | 三份 Review 默认直读；Design 23,776、PRD 14,740；完整规则包 64,895 | P1 | RC-3 | 三个 Review Skill 的直读步骤；文件字符实测 |
| P-4 | Fix 每次读完整 5,992 字符传播规则 | P1 | RC-4 | `skills/spm-fix/SKILL.md:22-30` |
| P-5 | PRD 每模块重复装载 5,600 字符样板 | P1 | RC-5 | `context-loading.manifest.json:251-255` |
| P-6 | 澄清规则缺 6 类白名单、依赖前沿一次给齐、材料来源等级，且保留临时脚本强制项 | P1 | RC-6 | `align-writing.md:49-85`；`data-definition-rules.md:120-129`、`:150-160` |
| P-7 | 跨模块字段误报、Mark 无独立校验、安装器子串误判和真实目录风险 | P1 | RC-7 | `design-index.py:1416-1513`；`prototype-mark-notes.py:508-542`；`shitpm-host.py:74-86` |
| P-8 | Review 没有零通过、两轮熔断、盲抽验真；现有三档结论与路线 A 冲突 | P1 | RC-8 | `review-checklist.md:53-58`、`:68`；`design-quality-rubric.md:49`、`:64`、`:146` |

## 3. 根因证据

### RC-1｜Design writing pass 把分析核心和材料格式一起常驻

- **证据**：`stages.design.passes.writing`（`context-loading.manifest.json:35-39`）固定选择 `design-core`、`design-mode`、`design-cards`、`design-writing`、`design-output`。`design-core` 的 6 个 section 共 9,196 字符，其中 `design-analysis-core` 770、`design-data-field-entry` 189、`design-methodology-boundary` 210、`design-fact-contract` 2,212 属于分析或材料准备职责，写作阶段不需要再次全文装载。
- **复现**：`python scripts/python/context-pack.py --stage design --mode full --pass writing --dry-run` 输出 `characters=30101`、`section_count=20`；按 section 求和 30,101。
- **判断**：这是 pass 组成问题；拆出后完整 `writing` 预计约 23,268，简单 `writing` 预计约 20,532；最终以 T-3 dry-run 回填。

### RC-2｜`spm-design` 路由与 references 重复

- **证据**：`skills/spm-design/SKILL.md:97-129` 的分析路径详述与 `references/design-analysis-protocol.md:70-160` 重复；`:250-255` 的自检长句与 `references/design-writing.md:288-320` 重复。
- **复现**：§4 全文 1,404 字符，§7 全文 1,018 字符；保留主图、自检入口和命令后净删不足 2,273，旧 9,000 目标不成立。
- **判断**：SKILL 只做路由、必经动作、停止条件和命令，目标 ≤9,300。

### RC-3｜Review 没有按阶段装载，结论语义仍是“通过/评分”

- **证据**：`skills/spm-design-review/SKILL.md:31` 默认直读 6 个规则文件；`skills/spm-prd-review/SKILL.md:23` 默认直读 4 个文件；`skills/spm-fix/SKILL.md:27` 把完整传播规则作为默认输入。
- **复现**：Design 默认 3,674 + 10,442 + 450 + 741 + 5,721 + 2,748 = 23,776；完整规则权威包 64,895。PRD 默认 3,674 + 4,825 + 5,666 + 575 = 14,740；完整 21,519。
- **叠加风险**：若保留旧直读又加新包，Design 约 23,776 + 6,300 = 30,076，PRD 约 14,740 + 4,800 = 19,540；静态断言和实际字符门禁必须同时禁止叠加。
- **判断**：默认只走 `context-pack.py` 薄核心包；专项走单卡；完整走独立 `design-authorities` / `prd-authorities` pass。

### RC-4｜Fix 没有薄常驻

- **证据**：`fix-propagation-rules.md` 5,992 字符；六项模型信号在第 16 条（`:71`），检查脚本映射散落在 `spm-fix/SKILL.md` 第 8 步。
- **复现**：`spm-fix/SKILL.md:22-30` 的输入事实源第 4 项要求完整读取传播规则。
- **判断**：新建 `fix-core.md` 薄常驻；默认只读 `fix-core`，完整传播细则只在 `--card propagation` 时读。六项分诊完整判断句必须留在 `fix-core-signals`。

### RC-5｜PRD 样板用固定 sections

- **证据**：`context-loading.manifest.json:251-255` 的 `prd-writing-examples` 使用 `sections: ["prd-writing-sample"]`；`example_sections` 分支没有接上。
- **复现**：`--pass module` 与 `--pass module --example page` 都是 11,077。
- **判断**：改 `example_sections: {"page": ["prd-writing-sample"]}`；首模块带样板，后续模块默认不带。

### RC-6｜澄清规则只完成一半，且与“不造临时脚本”冲突

- **证据**：`align-writing.md:62-85` 有“最多 3 轮”但没有同一依赖前沿一次给齐；材料冲突链没有“先排除作废、再按来源等级”；6 类展示细节没有唯一权威白名单；`data-definition-rules.md:120-129` 仍强制 30～50 行临时脚本。
- **复现**：`data-definition-rules.md:150` 当前只有 `## 5.`，未定义其他 5.x 子节；计划只新增 `## 5.1`。
- **判断**：6 类白名单只在 `data-definition-rules.md` §5.1 定义一次；2.6 删除临时脚本强制项，保留正常例、边界例和异常样例。

### RC-7｜三个确定性脚本缺口

- **证据**：`design-index.py:1416-1513` 只在模块字段被解析到 `merged["fields"]` 时比对，紧凑字段会误报 `contract_field_missing`；`prototype-mark-notes.py` 只生成不校验；`shitpm-host.py:17-28` 只有当前 10 个 `SKILL_NAMES`，`:74-86` 用路径子串判断归属。
- **复现**：两模块夹具中下游用紧凑字段表达；Mark 标题格式错误、编号重复或页面名不存在；临时宿主放 `D:\work\ShitPM-v3\skills\spm-fact` 路径字符串会被误判为 V2。
- **判断**：设计字段证据四态、Mark 独立只读校验、安装器精确 ownership 与安全 junction unlink；不引入空退役名单。

### RC-8｜Review 提质规则没有编码

- **证据**：`review-checklist.md:53-58` 定义三档结论，`:68` 要求正文写审查结论；`design-quality-rubric.md:49`、`:64`、`:146` 仍写三档；`spm-design-review/SKILL.md:46` 仍写“结论符合三档门槛”；`spm-prototype-review/SKILL.md:14` 仍定义“无高风险通过”。
- **复现**：三份 Review 都没有零通过、两轮熔断、3+2 盲抽验真的可执行文本；`spm-prototype-review` 3,293 字符，步骤 4 直读规则文件。
- **判断**：零通过、两轮熔断、盲抽验真写入 `review-protocol`；原型 Review 只装 core/fusion，改用核心状态路径与角色权限显隐核对。

## 4. 三层归属

| 根因/改动 | 根因或改动 | 修复层 | 规范层依赖 | 实现层依赖 | 产物层证据 | 不替代的验收 |
|---|---|---|---|---|---|---|
| RC-1 / F-1 | Design writing 三段式瘦身 | 规范 + 实现 | `design-writing.md`、`design-analysis-protocol.md`、新建经济性卡 | `context-loading.manifest.json`、`context-pack.py` | 字符门禁、两个模块索引夹具 | 不能替代真实 Design 业务语义审查 |
| RC-2 / F-1 | `spm-design` 路由瘦身 | 规范 | `skills/spm-design/SKILL.md` | 无 | `SKILL.md` ≤9,300；被删段落均有 references 落点 | 不能证明所有模型都会按路由执行 |
| RC-3 / F-3 | Review 薄常驻 + 按需卡 | 规范 + 实现 | 新建 `review-protocol.md`、三份 checklist 拆分 | 新 review 阶段、`context-pack.py` | 默认/完整字符数、三份 SKILL 引用 | 不能替代真实业务审查质量 |
| RC-4 / F-4 | Fix 薄常驻 + 检查映射 | 规范 + 实现 | 新建 `fix-core.md`、`fix-propagation-rules.md` 指针 | 新 fix 阶段、`spm-fix` 路由 | fix 默认字符数、core+propagation 字符数、回建模静态断言 | 不能替代真实跨模块传播 |
| RC-5 / F-2 | PRD 样板按需 | 实现 | `spm-prd/SKILL.md` | `prd-writing-examples` 改 `example_sections` | 三模块调用夹具 | 不能证明样板适用于所有页面类型 |
| RC-6 / F-5 | 澄清与写作经济性 | 规范 | `align-writing.md`、`data-definition-rules.md`、`spm-design/SKILL.md` | 无 | 5 个规则断言；2.6 无临时脚本残留 | 不能证明真实项目不再追问 |
| RC-7 / F-6 | 跨模块字段假阳性 | 实现 | `design-writing.md` 紧凑字段规则（已存在，不改） | `design-index.py` | 六组正反例 | 不能替代契约语义审查 |
| RC-7 / F-7 | Mark 独立校验 | 实现 | `prototype-mark-injection.md`（T-5 同步 `:75`） | 新建 `prototype-mark-check.py` | 8 组正反例、无 notes 跳过、动态锚点跳过 | 不能替代浏览器角标视觉验收 |
| RC-7 / F-8 | 安装器精确归属与安全清理 | 实现 | 无 | `shitpm-host.py` | 临时宿主 6 组用例、真实目录和外部链接不删 | 不能证明所有宿主环境 |
| RC-8 / F-3、F-4 | Review/Fix 提质规则 | 规范 | 新建 `review-protocol.md`、`fix-core.md` | 三份 Review SKILL、`spm-fix` | 零通过、两轮熔断、盲抽降级、逐号核销表 | 不能替代人工裁决 |

- **规范层完成条件**：新规则在唯一文件、唯一 marker 内可定位；无相反表述；每条被移出常驻包的规则都有“迁往哪张卡”或“已被哪条规则覆盖”的去向；不出现 YAML 底稿、V3 `output/facts/`、强制阻塞门禁的表述。
- **实现层完成条件**：所有字符门禁可由 `context-pack.py --dry-run` 或 Python `len()` 复算；17 项 `test-*.py` 全绿；新增脚本无 `--fix`/`--write`；既有消费者未被静默破坏。
- **产物层完成条件**：每个新错误码/诊断至少有 1 个正例和 1 个反例；两个模块和三模块 PRD 的字符数有原始 JSON；未跑真实项目和 LLM 实测时明确写“未验证”，不把静态夹具写成真实产物通过。

## 5. 已确认决策

本节 D-1～D-4 的状态统一为 `已确认`。

| ID | 决策问题 | 结论 | 影响层 | 当前状态 |
|---|---|---|---|---|
| D-1 | Design 完整模式 `writing` 常驻包硬门禁取多少 | A：≤23,600 字符，拆出分析核心/材料格式；预计 30,101→约 23,268 | 规范 + 实现 | 已确认 |
| D-2 | Review/Fix 在 manifest 中怎么建阶段 | A：一个 `review` 阶段 + `design`/`prd`/`prototype` 三个按需 pass + 一个 `fix` 阶段 + `core` pass | 实现 | 已确认 |
| D-3 | 安装器遇到同名真实目录怎么处理 | A：真实目录、目标未知的断链、外部链接、权限不足都保留并 warning，安装继续；只删除精确指向 V2 的 junction | 实现 | 已确认 |
| D-4 | 完整 Review 的“完整”指什么 | A：默认薄核心 + 单专项卡 + 完整规则权威包；权威包只含 10 份核心规则文件，不含 `templates/*` 模板与 `references/guidelines/*` 视觉体验指南 | 规范 + 实现 | 已确认 |
| 备选 B | 保留部分读取却称完整或引入空退役名单 | 放弃：不能根治本轮缺陷 | — | 已放弃 |

- **D-4 门禁调整**：原九份合计 58,344；补入漏列的 `design-analysis-protocol.md` 6,551 后旧基线为 64,895；T-1 净增 3,600 后为 68,495；新门禁由 63,500 调整为 70,500，余量 2,005。此项因补全漏列文件而调整，便于主人复核。
- **D-4 漏列证据**：`contracts/design-review-checklist.md` 共 8 处引用 `references/design-analysis-protocol.md`：检查项 6（`:21`）1 处，检查项 20–28 内 7 处；旧权威包未列该文件。本次已补入第 10 份核心规则文件。
- **D-3 收窄**：本轮只做精确 ownership 判定、安全 junction unlink、`--host-dir` 临时宿主隔离；真实目录冲突默认警告保留、安装继续。退役名单待未来出现真实 V2 退役 Skill 时再按需新增，本轮不造空壳代码路径。
- **D-2 说明**：`review` 阶段内 `design`/`prd`/`prototype` 是装载 pass，不是用户工作流阶段；Prototype Review 只装 `review-protocol-core` + `review-protocol-fusion`，不装盲抽与分级块。

### 5.1 Review 装载与门禁明细（D-4 A）

**默认路径与按需卡（以下为实际装载命令，字符门禁核对时在末尾加 `--dry-run`；在项目根执行，`$BUNDLE` 指当前 ShitPM bundle）**

- Design 默认：`python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage review --pass design`。
- PRD 默认：`python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage review --pass prd`；只用于不含数据结果的模块。命中数据结果时改用 `--pass prd-authorities`，不叠加默认包。
- Prototype 默认：`python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage review --pass prototype`。
- Design 单专项深查：加 `--card design-items` 或 `--card design-cross-cutting`，一次只加一张。
- PRD 单专项深查：加 `--card prd-readers` 或 `--card prd-content`，一次只加一张。
- Design 完整规则权威包：`python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage review --pass design-authorities`。
- PRD 完整规则权威包：`python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage review --pass prd-authorities`。

**完整规则权威包（仅含核心规则文件，不含 `templates/*` 模板与 `references/guidelines/*` 视觉体验指南）映射（10 份核心规则文件，whole file）**

| section | 文件 | 字符 |
|---|---|---:|
| `design-review-authorities-review-checklist` | `contracts/review-checklist.md` | 3,674 |
| `design-review-authorities-design-checklist` | `contracts/design-review-checklist.md` | 10,442 |
| `design-review-authorities-business-closure` | `references/design-business-closure.md` | 5,721 |
| `design-review-authorities-writing` | `references/design-writing.md` | 13,444 |
| `design-review-authorities-rubric` | `references/design-quality-rubric.md` | 5,508 |
| `design-review-authorities-state` | `references/design-state-format.md` | 6,740 |
| `design-review-authorities-flow` | `references/design-flow-format.md` | 1,053 |
| `design-review-authorities-verification` | `references/verification-and-oracle.md` | 4,983 |
| `design-review-authorities-data` | `references/data-definition-rules.md` | 6,779 |
| `design-review-authorities-analysis` | `references/design-analysis-protocol.md` | 6,551 |
| **合计** | **10 份核心规则文件** | **64,895** |

- 权威包只含上表核心规则文件；`templates/*` 模板与 `references/guidelines/*` 视觉体验指南不在包内，避免把模板字数算成规则负担。
- `prd-review-authorities` 固定五项：`review-checklist.md` 3,674、`prd-review-checklist.md` 4,825、`prd-writing-rules.md` 5,666、`contracts/prd-writing.profile.json` 575、`data-definition-rules.md` 6,779，合计 21,519。
- 完整 pass 只选 `review-protocol` + 一个权威包，不选默认 `design-review`/`prd-review`，不通过 `--card` 叠加；不同时装载默认 core/output 和整文件中的同一段文字。
- `needs_upstream_sync` 和 `affected_objects` 的字段定义与格式只在 `review-grading` 唯一权威定义；其他文件只短引用，不重复字段契约。

**块预算**

| 块 | 预算上限 | 说明 |
|---|---:|---|
| `review-protocol-core` | 1,200 | 零通过/零打分、缺陷表字段与输出顺序 |
| `review-protocol-fusion` | 700 | 两轮熔断 |
| `review-protocol-blind-check` | 900 | 最多 3 个加工字段 + 2 个核心操作盲抽，含不足 3 个/2 个的全量抽检降级和 0 个“不适用” |
| `review-grading` | 600 | P0/P1/P2、覆盖摘要、`needs_upstream_sync`、`affected_objects` 的唯一字段定义 |
| `design-review-core` | 2,000 | 10 条默认局部审查短问句 |
| `design-review-output` | 900 | 输出要求 |
| **Design 默认合计** | **6,300** | 门禁 7,500，余量 1,200 |
| `prd-review-core` | 1,400 | 8 条默认局部审查短问句 |
| **PRD 默认合计** | **4,800** | 门禁 5,500，余量 700 |
| `review-protocol-core` + `review-protocol-fusion` | 1,900 | Prototype 专用，不装 blind-check/grading |
| **Prototype 默认合计** | **5,193** | SKILL 3,293 + protocol 1,900；门禁 5,300，余量 107 |

- 预算按原始文本长度（含末尾换行）保守计；T-3 用 `context-pack.py --dry-run` 的 `characters` 实测回填，以实测为准。任一块超预算即停止，不抬高总门禁。

**完整规则权威包基线、T-1 净增与门禁**

| 口径 | 输入集 | 旧基线 | T-1 净增 | 合计 | 门禁 | 余量 |
|---|---|---:|---:|---:|---:|---:|
| Design 权威包 | 10 份核心规则文件（`--pass design-authorities`） | 64,895 | 3,600 | 68,495 | 70,500 | 2,005 |
| PRD 权威包 | 固定五项（含数据规则，`--pass prd-authorities`） | 21,519 | 4,100 | 25,619 | 27,200 | 1,581 |
| Design 默认 | protocol 四块 + core + output | 23,776（不同输入集） | 6,300 | 6,300 | 7,500 | 1,200 |
| PRD 默认 | protocol 四块 + core | 14,740（不同输入集） | 4,800 | 4,800 | 5,500 | 700 |

- 完整路径 Design 净增 3,600 = `review-protocol` 四块 3,400 + 文件内净增 200（marker/目录/唯一字段定义等 1,200 − 既有删重 1,000）；不再单独加 `design-review-core`/`design-review-output`，因为这两段已在 `design-review-checklist.md` 整文件内。
- 完整路径 PRD 净增 4,100 = `review-protocol` 四块 3,400 + 文件内净增 700；不再单独加 `prd-review-core`。
- T-1 完成时用 `len()` 与 `context-pack.py --dry-run` 实测回填；实测超预算时先压缩 T-1 新增内容或按 §8 停止，不得把门禁抬高。

## 6. 执行顺序

| 批次 | 步骤 | 本批目标测试文件名 | 中间态处理 |
|---|---|---|---|
| 批次 1 | T-1、T-2 | `test-resource-integrity.py`、`test-phase7-scenarios.py`、`test-prd-simplification.py` | 不跑 `test-context-loading.py`；T-2 只用 dry-run 校验字符变化 |
| 批次 2 | T-3、T-4 | `test-context-loading.py`、`test-resource-integrity.py` | T-3 同步更新 4 个旧字符门禁和三个 PRD module 用例，使本批命令可 100% 通过 |
| 批次 3 | T-5、T-6 | `test-modeling-defects.py`、`test-prototype-mark-check.py`、`test-host-install.py`、`test-shitpm-regression.py`、`test-prd-simplification.py`、`test-context-loading.py`、`test-resource-integrity.py`、`test-design-index.py` | 新增/更新测试与脚本同批完成，每个新码至少 1 正例 1 反例 |
| 批次 4 | T-7、T-8 | 全部 17 个 `test-*.py` | 跑全量、全部 dry-run、`--fix` 扫描、JSON 解析和 `git status`；只回填文档，不再改行为 |

| 步骤 | 前置条件 | 层级 | 动作 | 主要修改范围 | 完成判据 | 失败后的动作 |
|---|---|---|---|---|---|---|
| T-0 | 收到主人正式开工指令 | 证据 | 冻结分支、HEAD、标签、15 项测试、全部 dry-run、Review 基线和工区状态 | 无（只读） | 与 §1.1 基线一致；15/15 绿 | 停止，不修无关问题 |
| T-1 | T-0 完成 | 规范 | 新建 review-protocol/fix-core；改写 review-checklist、rubric、两个 Review Skill | 7 个 contracts/references + 2 个 Skill | 零通过、熔断、盲抽降级、字段唯一权威、逐号核销表有唯一落点 | 停止，不复制到多文件 |
| T-2 | T-0 完成 | 规范 | Design 写作拆卡、`spm-design` 路由瘦身、Align/数据规则修订 | 5 个 references + 1 个 Skill | 每条迁出规则有落点；2.6 无临时脚本；`spm-design` ≤9,300 | 停止，不丢删除内容 |
| T-3 | T-1、T-2 完成 | 实现 | manifest 新增 writing-core、review、fix 和权威包；context-pack 扩展 stage；PRD 样板改 example_sections | manifest、context-pack、test-context-loading | 新 section 有 marker；无孤立 section；全部门禁达标 | 停止，不放宽门禁 |
| T-4 | T-3 完成 | 规范/实现 | 改 6 个 Skill、stage-context 和 USAGE；删除三个 Skill 的默认整文件直读 | 6 个 Skill、stage-context、USAGE | 默认只走薄核心包；完整只走权威包；命令可复跑 | 停止，不新增用户阶段 |
| T-5 | T-3、T-4 完成 | 实现 | 改 design-index、prototype-mark-check、shitpm-host | 3 个脚本 | 三个脚本有正反例；无 `--fix`；精确 ownership；安全 unlink | 停止，不对真实目录做删除 |
| T-6 | T-5 完成 | 实现（测试） | 更新 7 个既有测试，新增 2 个测试；覆盖静态断言和自动化夹具 | 9 个测试文件 | 17/17 绿；每个新码 1 正例 1 反例 | 停止，不扩大到真实项目 |
| T-7 | T-1～T-6 完成 | 产物/验证 | 跑 17 项、全部 dry-run、`--fix` 扫描、JSON 解析、§9.1 断言、`git status` | 无（只读） | §9 全部确定性门禁通过 | 停止，按 §8 处理 |
| T-8 | T-7 完成 | 文档/版本治理 | 写迭代说明、执行报告，更新版本历史和候选行 | 三份收口文档 | 版本号/状态/链接一致；双读者结构完整 | 停止，只修文档一致性 |

## 7. 步骤与改动卡

### 7.1 步骤明细

#### T-0｜基线冻结

- 记录 `git branch --show-current`、`git rev-parse --short HEAD`、`git describe --tags --always`、`git status --porcelain`；复跑 15 项测试；复跑 §9.2 全部 dry-run。
- 必须留下分支/HEAD/标签原始输出、15 项测试汇总、全部 `characters` 数值、Review 默认与完整基线、工作区未跟踪文件清单。
- 完成判据：`prototype-shadcn` / `de3d97b` / `v2.3.0` 一致；15/15 绿；工作区只有 3 个既存 `HANDOFF-*.md` 和本计划文件。

#### T-1｜Review/Fix 规范拆分

- 新建 `contracts/review-protocol.md`，用四个 marker：`review-protocol-core`（零通过/零打分、缺陷表输出）、`review-protocol-fusion`（两轮熔断）、`review-protocol-blind-check`（最多 3+2 盲抽、降级口径）、`review-grading`（P0/P1/P2、覆盖摘要、`needs_upstream_sync` 和 `affected_objects` 的唯一字段定义）。四个 marker 各只出现一次；文件超过 100 行时加 `## 目录` 并链接四个 section 标题。
- 盲抽块写全降级口径：实际加工字段不足 3 个时按实际数量全量抽检（1 个抽 1 个、2 个抽 2 个）；核心操作不足 2 个时按实际数量全量抽检（1 个抽 1 个）；加工字段为 0 时记「不适用（无加工字段）」；核心操作为 0 时记「不适用（无核心操作）」。不得用空抽检宣布覆盖完成。
- 改写 `contracts/review-checklist.md`：`:13` 改为“Review 缺少缺陷表或覆盖摘要，PM 无法判断是否放行”；`:18` 改为“正式审查只输出缺陷表与覆盖摘要，字段定义见 `review-protocol` 的 `review-grading`”；`:21` 保留为反模式禁止项，措辞改为“review 输出后自动推进阶段（禁止；正确行为为输出后停止，由 PM 手动触发）”，首选修复列保持“输出后停止，由 PM 手动触发下一步”；`:34` 改为“P0 未修 → 写入缺陷表并标 P0，不输出结论等级”；`:35` 改为“是否需要回上游 → 按 `review-protocol` 的 `review-grading` 输出”；`:53` 标题改为 `### 缺陷表与覆盖摘要门槛`；`:55-57` 删除三档门槛，改为“P0/P1/P2 均写入 issues，P0 先输出；覆盖摘要写明范围和未覆盖项”；`:58` 改为“P2 写入 issues，但不阻断；覆盖摘要记录 P2 数量”；`:68` 删除三档结论和字段展开，改为“正文包含缺陷表、覆盖摘要；上游同步字段按 `review-protocol` 的 `review-grading` 输出”；`:73-74` 保留不自动 Fix、不自动推进，`:74` 改为“不把 Review 输出当成 Design confirmation”；本文件不再定义 `review-grading` marker，避免完整 pass 与 protocol 重复。
- 在 `contracts/design-review-checklist.md` 插入 `design-review-core`、`design-review-items`、`design-review-cross-cutting`、`design-review-output` 四个 marker；`design-review-core` 写 10 条默认局部审查短问句并注明对应原 1–37 项编号；保留全部 37 行和 X1–X9；把“第二轮新增问题数”与“通过条件”改为“第二轮只增量复审、最多 1 次；覆盖摘要记录增量”；文件超过 100 行，开头加 `## 目录` 并链接四个现有二级标题。
- 在 `contracts/prd-review-checklist.md` 插入 `prd-review-core`、`prd-review-readers`、`prd-review-content` 三个 marker；`prd-review-core` 写 8 条默认局部审查短问句；`prd-review-readers` 保留 §1–2，`prd-review-content` 保留 §3–6；原检查项不得删除，尤其保留 `读者任务试读`、`后端任务`、`前端任务`、`测试任务`、`单一归属抽查`、`模块公共规则`、`页面节`、`不写规则 ID`、`未评估`。
- 新建 `references/fix-core.md`，四个 marker：`fix-core-signals` 写六项模型信号（记录归属、唯一键、对象划分、实体与视图、列表一行含义、角色可见范围）并原样写入完整判断句“六项模型信号中任一项变化或无法判断时，禁止局部补丁，必须回到 `spm-design` 重建受影响对象与流程”；`fix-core-scope` 写三类同步；`fix-core-checks` 写检查映射，至少含“只改 PRD 文字→`prd-style-lint.py`；改 PRD 表格/枚举→`prd-consistency-check.py`；改 Design 结构→`design-set.py check`；改跨模块契约→`design-index.py compile`；改 Prototype 源码/交互→`prototype-consistency-check.py` + 浏览器巡检；改 Mark→`prototype-mark-check.py`”；`fix-core-ledger` 写逐号核销表和停止条件，表头为 `缺陷号 | 级别 | 处置方式 | 修改位置 | 闭合说明`。把 `fix-propagation-rules.md` 第 16 条（`:71`）改为只留 `fix-core-signals` 指针，移动即从 detail 删除，不复制；文件超过 100 行时加 `## 目录` 并链接四个 marker 标题。
- 清理 `references/design-quality-rubric.md`：`:49` 删除“三档审查结论（通过 / 有问题需修改 / 阻塞）”，保留“取消独立 Review 强制输出 L0–L3 评分”；`:64` 改为“正式审查以 P0/P1/P2 问题与覆盖摘要为准，字段定义见 `review-protocol` 的 `review-grading`”；`:146` 改为“按 `review-protocol` 输出缺陷表与覆盖摘要”；`:159` 改为“缺陷表与覆盖摘要；上游同步信号按 `review-protocol` 的 `review-grading` 输出”。保留 `test-phase7-scenarios.py:499-502` 所需字符串，T-6 同步改 `:502` 的 case/evidence。
- 把 `skills/spm-design-review/SKILL.md:46` 的“结论符合三档门槛”改为“缺陷表与覆盖摘要符合 review-protocol”；把 `skills/spm-prototype-review/SKILL.md:14` 的“有高风险需阻断 / 无高风险通过”改为“高风险项写入缺陷表并标 P0；未覆盖范围写入覆盖摘要”。
- 必须留下新文件全文、每份文件 marker 起止行、三档结论零残留 `rg`、六项模型信号只在 fix-core 定义的 `rg`、37 行 + X1–X9 与 PRD §1–6 的逐号落点表、`design-review-checklist.md` 目录链接通过 `test-resource-integrity.py`。

#### T-2｜Design/Align 规范拆分

- `references/design-analysis-protocol.md`：把 §4.4 正文（约 1,052 字符，含标题与尾随空行，T-2 实测回填）移入新 section `design-card-exception-cost`，放在 `design-mode-full` 结束标记之后；原位置保留同编号标题和一句“异常成本按需卡见 --card exception-cost”（约 80 字符）。
- 新建 `references/design-writing-economy.md`，用 `design-card-writing-economy` marker 只写普通/留痕字段一行带过和异常防御低→中→高成本两段，引用 2.5/4.4 的权威定义，不复述判据。
- `design-writing-common-errors` 的 markdown 内容与 marker 保持原位；T-2 只确认唯一定义处，manifest 切换放到 T-3。
- `skills/spm-design/SKILL.md` 按 F-1 迁移表瘦身：§4 只保留 simple/full 主图和一句“详细分析路径见 design-analysis-protocol”；§7 只保留自检入口和 `design-set.py check` 命令；§5.5 示例枚举改为对 `data-definition-rules.md` §5.1 的短引用；目标 ≤9,300 字符；仍调用 `--pass writing`，`design-writing-core` 是 pack 名，不是 pass 名。
- `references/align-writing.md` 二、问答写法：改为“同一依赖前沿最多 3 个高影响决策单元；1 个数据决策簇算 1 个单元，不拆散；整个 Align 最多 3 轮未回答，不叠加成 3×3”；补一个简短依赖前沿示例；材料冲突改显式优先级表：① 作废材料先排除；② 用户当前明确指令或回答最高；③ 当前有效版本材料，同级内定稿 > ADR > 补充确认书 > 纪要 > 转写；④ 历史版本仅追溯；⑤ 模型推测最低且禁入已确认事实；6 类白名单只写一句引用 `data-definition-rules.md` §5.1。
- `references/data-definition-rules.md`：在现有 `## 5.` 下新建 `## 5.1` 及 `data-definition-low-impact-whitelist` marker，建 6 类白名单唯一权威表：截断提示、默认排序、默认分页、日期时间格式、金额与百分比小数位、无歧义空值占位；吸收 `:150-160` 原有四项，保留高影响未知清单。计划只引用 `§5` 与新增 `§5.1`，不另建 5.x 子节。
- `references/design-writing.md:322-334` 删除自己的枚举，只留写作要求和对 §5.1 的短引用，并原样保留“默认值、标签/颜色/展示格式、界面层超时/重试提示、低影响交互措辞等不属于 6 类白名单的低影响细节，仍按本节低影响推断原则处理”；`align-writing.md` 和 `spm-design/SKILL.md:184-191` 只写短引用，不复制清单。
- `data-definition-rules.md` 2.6 删除“30～50 行临时脚本真跑”强制项，保留复杂规则下的正常例、边界例和异常样例，改成写清一组具体输入与预期，不要求另写验算脚本；2.6 全文不得再出现“临时脚本”字样；同步目录行、标题、§6 和 `design-analysis-protocol.md:52`、`spm-design/SKILL.md:158` 的标题与引用，2.6 标题改为“按条件引入的异常样例”。
- 必须留下移动前后 section 字符数、`spm-design/SKILL.md` 字符数、逐段迁移表、2.6 全文、`rg -n '临时脚本|30～50|30~50' contracts/ references/ skills/` 零命中、`rg -n '^## 5' references/data-definition-rules.md` 只允许 `## 5.` 与 `## 5.1`。

#### T-3｜Manifest 与 context-pack

- 新增 `design-writing-core` pack：固定 `design-business-closure`、`design-analysis-boundary`；用 `mode_sections` 按 `--mode` 二选一装载 `design-mode-simple` 或 `design-mode-full` + `design-card-cross-layer`；给复用 section 补 `shared: true` 和 `reuse_note`，否则 `test-context-loading.py` 会按“多 pack 复用未声明 shared”失败。
- `writing` pass 改为 `design-writing-core`、`design-cards`、`design-writing`、`design-output`；pass 名仍叫 `writing`，不新增 `writing-core` pass。
- `design-cards` 增加 `exception-cost`、`writing-economy`、`writing-errors` 三个键；对应 section 为 `design-card-exception-cost`、`design-card-writing-economy`、`design-writing-common-errors`；同时从 `design-writing` pack 固定 `sections` 删除 `design-writing-common-errors`，只保留在 `writing-errors` 卡。
- 增加 `review` 阶段。pass：`design` 选 `review-protocol` + `design-review`；`prd` 选 `review-protocol` + `prd-review`；`prototype` 选 `review-protocol-basic`；`design-authorities` 选 `review-protocol` + `design-review-authorities`；`prd-authorities` 选 `review-protocol` + `prd-review-authorities`。
- pack：`review-protocol` 含 `review-protocol-core`、`review-protocol-fusion`、`review-protocol-blind-check`、`review-grading`；`review-protocol-basic` 只含 `review-protocol-core`、`review-protocol-fusion`；`design-review` 含 `design-review-core`、`design-review-output`；`prd-review` 含 `prd-review-core`；`design-review-authorities` 含 §5.1 表内 10 个 whole section；`prd-review-authorities` 含 `prd-review-authorities-review-checklist`、`prd-review-authorities-prd-checklist`、`prd-review-authorities-writing-rules`、`prd-review-authorities-profile`、`prd-review-authorities-data` 五个 whole section。core/fusion 被两个 protocol pack 复用时补 `shared: true` 和 `reuse_note`。
- 给 `design-review` 增加 `card_sections.design-items` → `design-review-items`、`card_sections.design-cross-cutting` → `design-review-cross-cutting`；给 `prd-review` 增加 `card_sections.prd-readers` → `prd-review-readers`、`card_sections.prd-content` → `prd-review-content`；`review-protocol-basic` 不增加 card。
- 完整权威 pack 不增加 card，不叠加 `design-review`/`prd-review`；完整 pass 的 section ID 与 §5.1 表逐项一致。
- 增加 `fix` 阶段：pack `fix-core` 含四个 fix-core section；`card_sections.propagation` 指向 `fix-propagation-detail`；`fix.core` pass 默认选 `fix-core`，只有显式 `--card propagation` 才装载传播全文。
- `context-pack.py:427` 的 `choices` 增加 `review`、`fix`；不改 `--mode`、`--pack`、`--card`、`--example`、`--module`、`--verify-run`、`--max-tokens` 语义。
- `prd-writing-examples` 从 `sections` 改为 `example_sections: {"page": ["prd-writing-sample"]}`。
- 同步更新 `test-context-loading.py:119-122` 的 4 个旧门禁值：简单 `analysis` 9,551 不变；完整 `writing` 30,101→≤23,600；`permissions` 旧上限 31,777→25,300；`fields` 旧上限 31,197→24,700。`:206` 的 module case 改为默认，并新增 `--card scenes` 与 `--example page` 两个 case；`:214-223` 拆成三个独立断言。
- 确认 `review`/`fix` 只是按需装载阶段，不新增用户工作流阶段、`spm-design` 主链路步骤或硬停顿。
- 必须留下 manifest 新旧 diff、`--list-packs` 输出、全部 dry-run JSON、`test-context-loading.py` 通过输出。

#### T-4｜Skill 路由与 USAGE

- `skills/spm-design/SKILL.md` 保持 `--pass writing`，不写 `--pass writing-core`；卡列表增加 `exception-cost`、`writing-economy`、`writing-errors`；确认完整 `writing` ≤23,600。
- `skills/spm-prd/SKILL.md` 阶段 C：首模块加 `--example page`，后续模块不加；把“模块 pass 固定装载一个真实样板”改成“首模块装载样板，后续模块默认不装载”；PRD 前置写作阶段保持 `--pass writing`。
- **P0-1 精确改法**：把 `skills/spm-design-review/SKILL.md:31` 整段替换为“运行 `python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage review --pass design` 生成薄核心包并只读取该包；专项深查才加一张 `--card design-items` 或 `--card design-cross-cutting`；用户明确要求完整规则包时改用 `--pass design-authorities`；字符门禁核对另用 `--dry-run`”。默认步骤不再列任何规则文件路径，删除旧六文件直读清单：`review-checklist.md`、`design-review-checklist.md`、`design-quality-rubric.md` 独立 Review 段、`design-business-closure.md`、`design-writing.md` 未决事项段、`verification-and-oracle.md`；步骤 8 改为输出缺陷表 + 覆盖摘要 + 上游同步短引用（字段定义见 `review-protocol` 的 `review-grading`）；`:46` 改为“缺陷表与覆盖摘要符合 review-protocol”。非默认的完整包说明保留 `contracts/design-review-checklist.md` 路径，供 `test-resource-integrity.py` 的消费者定位，不放进默认步骤。
- **P0-1 精确改法**：把 `skills/spm-prd-review/SKILL.md:23` 整段替换为“运行 `python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage review --pass prd` 生成薄核心包并只读取该包；专项深查才加 `--card prd-readers` 或 `--card prd-content`；命中数据结果或用户明确要求完整规则包时改用 `--pass prd-authorities`；字符门禁核对另用 `--dry-run`”。默认步骤不再列旧四文件直读清单：`prd-review-checklist.md`、`prd-writing-rules.md`、`contracts/prd-writing.profile.json`、`data-definition-rules.md`（命中数据结果时）；输出改为缺陷表 + 覆盖摘要 + 上游同步短引用（字段定义见 `review-protocol` 的 `review-grading`）。非默认的完整包说明保留 `contracts/prd-review-checklist.md` 路径，供 `test-resource-integrity.py` 的消费者定位，不放进默认步骤。
- `skills/spm-prototype-review/SKILL.md`：步骤 4 改为“运行 `python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage review --pass prototype` 获得 `review-protocol-core` + `review-protocol-fusion`；公共 `review-checklist.md` 与 `prototype-review-checklist.md`、prototype-writing、page-types、mark-injection 仍按文件读取；上游同步字段只写短引用名，不在本 Skill 重复定义，格式以 `review-protocol` 的 `review-grading` 为准”；删除“无高风险通过”；不装 blind-check/grading，不套用 3+2 加工字段盲抽，改用核心状态路径与角色权限显隐核对并写入覆盖摘要；SKILL 自身 ≤3,400。
- **P0-1 精确改法**：`skills/spm-fix/SKILL.md:27` 的输入事实源第 4 项改为 `$BUNDLE/references/fix-core.md`（默认薄常驻；完整传播细则仅在 `--card propagation` 时读），不再把 `fix-propagation-rules.md` 列为默认输入；默认命令改为 `python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage fix --pass core`，只读取生成的 `fix-core` 包，字符门禁核对另用 `--dry-run`；第 34 行改为“按 `fix-core-signals` 先做六项分诊；六项模型信号中任一项变化或无法判断时，禁止局部补丁，必须回到 `spm-design` 重建受影响对象与流程”；第 37 行改为“默认读 `fix-core`；仅当 Design 语义变化或无法判断归属/模型信号时才加 `--card propagation`，不默认整读传播细则”；第 38 行的影响面枚举只在已加 `--card propagation` 的分支读取 `fix-propagation-rules.md` 第四节，默认分支按 `fix-core-scope` 判定三类同步；补逐号核销表和检查映射。
- `scripts/python/stage-context.py` 的 `MINIMAL_READ_SET`：`design-review`、`prd-review` 删除 checklist 固定读取项，只保留 manifest、context-pack 和项目产物路径；`prototype-review` 保留其专项 checklist 并增加 context-pack（protocol 默认走 basic pack）；`fix` 只保留 manifest、context-pack、Align/Design 输入；不再推荐任何规则全文直读。
- `USAGE.md` 同步 Design/PRD/Review/Fix 命令、新脚本、stage-context 读取集和 review/fix 语义；明确 review/fix 是按需装载阶段，不是新的用户工作流阶段；不复制计划正文。
- 必须留下：6 个 Skill 的可复跑命令、三份 Review 都引用 `review-protocol` 的 `rg`、`spm-design` 仍使用 `--pass writing` 且不复述分析路径详述的 `rg`、`--pass writing-core` 零命中、默认段无旧直读的静态检查输出、`--pass design-authorities`/`prd-authorities` 各一条、USAGE diff。

#### T-5｜三个确定性脚本

- `design-index.py`：新增模块字段证据解析，返回 `structured`、`compact_parsed`、`compact_unparsed`、`missing` 四种状态。`compact_parsed` 必须解析成独立字段集合并参与逐字段比对；`compact_unparsed` 必须同时存在至少 1 个非空字段数据行或至少 1 个非空字段名候选，才输出 `contract_field_unverifiable` warning、退出 0；空字段表、只有表头/分隔行、空 `### 字段`、没有任何字段表/清单/段落均归 `missing`，输出 `module_fields_unparsed` 到 `errors`，退出 1；下游真实漏字段仍报 `contract_field_missing` 并退出 1；单模块/无契约跳过。
- 新建 `prototype-mark-check.py`：输入 `output/prototype/mark/notes.md`、`src/routes.js`、`src/pages/**/*.js`、`src/workflow.js`、`src/app.js`；输出 JSON（`ok/skipped/errors/warnings/stats`）；无 notes 时 `skipped=true` 退出 0；无 `--fix`/`--write`。标题接受 3 段或 4 段；编号全局唯一；五类顺序为口径、权限、流转、校验、结果；页面名只从 `routes.js` 的 `title` 建立，排除 404 通配项和 403/404 结果页；四类锚点严格按 DOM 标签和属性拆分，`field`/`input`/`action`/`page` 不串类。动态锚点按 notes 条目 + 页面 + `[data-mark-scope]` 局部判定，无法归属时 warning，同页静态缺失仍 error；识别只认模板字符串、JS 变量/表达式写属性、显式动态标记，不把任意 `+` 当动态。
- `shitpm-host.py`：**不引入任何退役名单变量或空名单代码路径**。增加 `--host-dir`：默认 `None` 时按 `USER_HOME` 推导；传入时宿主根改为该目录，只读写临时宿主，不触碰真实用户目录。增加 `_exists_or_link`、`_read_link_target`、`_is_shitpm_target`；`_is_shitpm_target` 只接受解析后精确等于 `REPO_ROOT` 或 `REPO_ROOT/skills/<name>` 的目标，Windows 下大小写不敏感，禁止路径子串。`remove_bundle_mapping`、`write_skill_mappings`/`ensure_junction`、`remove_skill_mappings` 全部改用精确目标判断，不得再按路径子串或断链名字回退；所有删除旧链接的路径只走 `_read_link_target → _is_shitpm_target → unlink`，严禁经过 `remove_path`、`shutil.rmtree` 或 `safe_remove_junction`。真实目录、目标未知的断链、外部链接、权限不足都保留并 warning，安装继续；只有 junction/symlink 且精确指向 V2 才删除并重建。
- 必须留下三个脚本的 `--help`；字段四态六组夹具；Mark 正反例；临时宿主目录状态；`--host-dir` 显式与默认回退两条路径；`_is_shitpm_target` 对 `D:\work\ShitPM-v3\skills\spm-design` 路径字符串单测（只传路径，不创建或读取真实 V3 链接）。

#### T-6｜测试与夹具

- `test-context-loading.py`：复核 4 个旧门禁值与三个 PRD module 用例；增加 writing-core、review、fix、PRD example 的选择与字符断言；断言 Design 默认 ≤7,500、PRD 默认 ≤5,500、Prototype 默认 ≤5,300、Fix 默认 ≤3,000；断言 `review --pass prototype` 的 section 恰好 `{review-protocol-core, review-protocol-fusion}` 且 ≤1,900；断言 `design-authorities` 含 10 份核心规则 section，字符 ≤70,500；断言 `prd-authorities` ≤27,200；断言完整 pass 不含 `design-review-core`/`design-review-output`/`prd-review-core`。
- `test-context-loading.py` 增加**三模块 PRD 调用夹具**：在 `tempfile.TemporaryDirectory()` 项目根内依次调用 `context-pack.py --stage prd --pass module --example page`（首模块，11,077，含样板），再调用两次 `--stage prd --pass module`（后两模块，5,477，均不含 `prd-writing-sample`）；消费方是 `context-pack.py`。该夹具只证明装载选择，不证明真实 PRD 写作质量。
- `test-resource-integrity.py`：新增 **P0-1 静态断言**：抽取 `spm-design-review` 的 `## 执行流程` 第 3 步、`spm-prd-review` 的 `## 执行流程` 第 4 步、`spm-fix` 的 `## 输入事实源` 第 4 项与 `## 执行流程` 第 4 步（仅这些默认读取段），断言包含 `context-pack.py` 装载命令、不含旧六文件/旧四文件/`fix-propagation-rules.md` 的整读指令；同时保留 marker、链接、锚点、超过 100 行目录检查。
- `test-resource-integrity.py` 增加 **P1-1 语义断言**：`fix-core-signals` 必须原样包含“六项模型信号中任一项变化或无法判断时，禁止局部补丁，必须回到 `spm-design` 重建受影响对象与流程”；`spm-fix` 第 34 行必须指向 `fix-core-signals` 且保留回建模语义；`fix-propagation-rules.md` 只留指针，不复制整句。
- `test-resource-integrity.py` 增加 **P1-2 规则断言**：`review-protocol-blind-check` 必须包含“不足 3 个按实际数量全量抽检（1 个抽 1 个、2 个抽 2 个）”“不足 2 个按实际数量全量抽检（1 个抽 1 个）”“不适用（无加工字段）”“不适用（无核心操作）”；`spm-prototype-review` 不得出现 3+2 强制盲抽或 5 条试写要求，必须出现“核心状态路径”和“角色权限显隐”。
- `test-resource-integrity.py` 增加 **P2-3 唯一权威断言**：`needs_upstream_sync` 和 `affected_objects` 的字段定义与格式只在 `contracts/review-protocol.md` 的 `review-grading` 内；`review-checklist.md`、`design-quality-rubric.md`、三份 Review Skill 只允许短引用，不得重复定义字段形状。
- `test-resource-integrity.py` 增加 **P2-5 反模式断言**：`contracts/review-checklist.md:21` 同时包含“禁止”和“输出后停止，由 PM 手动触发”，不得出现“自动推进正确”或“改为自动推进”的正向表述。
- `test-design-index.py` 增加**两模块 Design 索引夹具**：在 `tempfile.TemporaryDirectory()` 内写 `output/design/模块设计/仓储入库/入库管理.md`（字段表）和 `output/design/模块设计/请假审批/请假申请.md`（可解析紧凑字段），生成设计集清单后调用 `design-index.py compile` 和 `check`；断言两模块均被索引、紧凑字段被解析、跨模块契约缺字段仍报错；消费方是 `design-index.py`。该夹具只证明索引和字段解析，不证明真实写作质量。
- 更新 `test-shitpm-regression.py` 保留工具清单，加入 `prototype-mark-check.py`；更新 `test-modeling-defects.py` 六组字段夹具：结构化漏字段、紧凑可解析且字段存在、紧凑可解析但下游漏字段、空字段表/只有表头、非空紧凑描述但无法解析、单模块/无契约跳过，分别断言 `errors`/`diagnostics`/退出码；更新 `test-prd-simplification.py:36` 为 `example_sections == {"page": ["prd-writing-sample"]}`；更新 `test-phase7-scenarios.py:502` 为缺陷表/覆盖摘要、无三档结论、无强制 L0-L3 评分。
- 新建 `test-prototype-mark-check.py`：至少 8 组正反例（格式、编号、类别、页面、scope、锚点、动态锚点、无 notes），另加合法三段夹具、同一 `data-field` 在 `th` 与 `input` 的正反例、`data-operation`→`action` 映射例、`routes.js` 标题一致/不一致例、403/404 结果页不误报例、同页 1 个动态 + 1 个静态缺失反例。
- 新建 `test-host-install.py`：至少 6 组（当前 V2 Skill junction 刷新、同名真实目录保留并 warning、外部临时 V3 junction 保留、`D:\work\ShitPM-v3\skills\spm-design` 路径字符串不被识别为 V2、断链 junction 目标未知保留、权限不足保留）。另加 `--host-dir` 两例：显式传入临时宿主时 `install`/`verify`/`remove` 只改动该目录；默认不传时用 monkeypatch 替换 `USER_HOME` 断言路径推导，不写真实用户目录。
- 跑 `test-resource-integrity.py`，确认拆分后的全部 Markdown 链接、锚点和超过 100 行的目录都通过。
- 完成判据：17/17 全绿；每个新错误码/诊断至少 1 正例 1 反例；两模块 Design 索引夹具与三模块 PRD 调用夹具均通过；后两模块不含 `prd-writing-sample`，默认 module 不含 `prd-verification-scenes`。

#### T-7｜确定性验收

- 跑 17 项测试；跑 §9.2 全部 dry-run；扫描 `--fix`/`--write`；校验 JSON；跑 §9.1 `rg` 断言；检查 `git status`。
- 必须留下 17 项输出、全部 `characters`、`--fix` 无匹配、JSON 可解析、`rg` 输出、`git status --porcelain`。
- 完成判据：§9.2 全部门禁通过；工作区只有本轮预期文件和 3 个既存 HANDOFF。

#### T-8｜版本收口

- 写 `iteration-note-2.4.0.md` 和 `execution-report.md`；在 `version-history.md` 新增 2.4.0 行；更新候选下一版本。
- 迭代说明含“面向使用者”和“面向研发团队”两部分；执行报告按规范层、实现层、产物层分别给结论；根因写稳定机制和证据位置。
- 完成判据：版本号、状态词、相对链接在计划/迭代说明/执行报告/版本历史四处一致。

### 7.2 改动卡

| ID | 根因 | 修改内容 | 最终产物证据 | 仅有哪种证据时仍不能宣布完成 |
|---|---|---|---|---|
| F-1 | RC-1、RC-2 | 新增 `design-writing-core`；common-errors 移入 writing-errors 卡；§4.4 移入 exception-cost 卡；新增 writing-economy；`spm-design` 瘦身 | 完整 `writing` ≤23,600；简单 ≤20,800；`spm-design` ≤9,300；两模块索引夹具 | 只有字符数、没有两模块索引夹具 |
| F-2 | RC-5 | `prd-writing-examples` 改 `example_sections`；首模块 `--example page`，后续不加 | 三模块调用 11,077/5,477/5,477；后两模块不含样板 | 只有单模块 dry-run |
| F-3 | RC-3、RC-8 | 新建 review-protocol；review-checklist 逐行改写；checklist 拆 core/items/readers/content；rubric 清三档；三份 Review Skill 引用协议 | 默认 ≤7,500/≤5,500/≤5,300；权威包 ≤70,500/≤27,200；协议 marker | 只有协议文件、没有三份 Skill 引用和字符门禁 |
| F-4 | RC-4 | 新建 fix-core；`fix-core-signals` 原样写入“六项模型信号中任一项变化或无法判断时，禁止局部补丁，必须回到 `spm-design` 重建受影响对象与流程”；`fix-propagation-rules` 第 16 条留指针；`spm-fix` 第 34 行直指 signals；补核销表和映射 | fix 默认 ≤3,000；core+propagation ≤6,500；fix-core markers 与回建模断言 | 只有 fix-core 文件、没有回建模断言 |
| F-5 | RC-6 | data-definition §5.1 建 6 类白名单；align 补依赖前沿和来源等级；2.6 删除临时脚本 | 5 个规则断言；2.6 无临时脚本；`analysis` 不增长 | 只有文字写入、没有 `analysis` 不增长证据 |
| F-6 | RC-7 | design-index 四态字段证据解析与阻断诊断 | 六组 JSON；真实漏字段仍退出 1 | 只有紧凑字段不报错、没有整体缺失和真实漏字段反例 |
| F-7 | RC-7 | 新建 prototype-mark-check；动态锚点局部判定；补 `:75` 运行时写入说明 | 8 组正反例；合法三段通过；无 notes 跳过 | 只有格式错误命中、没有合法夹具和无 notes 跳过 |
| F-8 | RC-7 | shitpm-host 精确 ownership、安全 unlink、`--host-dir`；不引入退役名单 | 临时宿主 6 组；真实目录/外部链接不删；路径字符串不误判 | 只有删除成功、没有误删保护反例 |
| F-9 | 全部 | 更新 7 个既有测试、新增 2 个测试；静态断言和自动化夹具 | 17 项输出；每个新码正反例；§9.2 文件清单 | 只有 17 项全绿、没有字符数和夹具证据 |
| F-10 | 文档滞后 | 更新 USAGE 的 Design/PRD/Review/Fix 命令、安装说明和门禁说明；新增版本行 | USAGE diff；版本历史 diff；四处一致 | 只有版本行、没有 USAGE 命令更新 |

**F-1 的 `spm-design` 逐段迁移表（估算，T-2 实测回填）**

| 段落 | 原行号 | 原字符 | 处理 | 保留字符 | 净删 | 去向 |
|---|---:|---:|---|---:|---:|---|
| §4 执行主图 | 97-129 | 1,404 | 保留 simple/full 两行主图和一句分析路径指针 | 330 | 1,074 | `design-analysis-protocol.md` §4、`design-business-closure.md` 2.1 |
| §7 写作动作内自检 | 250-255 | 1,018 | 保留自检入口和 `design-set.py check` 命令 | 300 | 718 | `design-writing.md` §八、`design-business-closure.md` 3.6、`design-state-format.md`、`data-definition-rules.md` 2.5 |
| §5.5 可推断值示例 | 184-191 | 398 | 删示例枚举，留判断原则和白名单引用 | 220 | 178 | `data-definition-rules.md` §5.1 |
| §6 第 4 条重复 references | 239 | 149 | 合并重复引用为一句 | 109 | 40 | `design-writing.md`、`design-methodology.md` |
| 合计 | — | 2,969 | — | 959 | 2,010 | 11,273−2,010≈9,263，门禁 ≤9,300 |

**F-4 的 fix-core 迁移账（估算，T-1 实测回填）**

| 原行号 | 原字符 | 去向 | 处理 |
|---|---:|---|---|
| 1-16 标题+目录 | 335 | `fix-propagation-detail` | 保留 335 |
| 17-34 常见错误 | 1,446 | `fix-core-ledger` 350 + detail 1,096 | 移 350，留 1,096 |
| 35-52 传播方向 | 1,061 | `fix-core-scope` 650 + detail 411 | 移 650，留 411 |
| 53-74 传播原则 | 1,706 | `fix-core-signals` 500 + detail 1,206 | 移 500，留 1,206 |
| 75-106 处理流程 | 1,200 | `fix-core-checks` 450 + detail 750 | 移 450，留 750 |
| 107-119 review 建议 | 244 | `fix-core-ledger` 244 | 全部移入 |
| 新增回建模判断句/核销表头/检查映射 | +306 | `fix-core-signals` +100、ledger +106、checks +100 | 新增 |
| **合计** | **6,298** | **fix-core 约 2,500 + detail 3,798** | **≤6,500** |

## 8. 停止条件

| 触发条件 | 处理动作 | 是否允许继续 |
|---|---|---|
| 基线测试不全绿 | 记录失败原文和退出码，停止本轮，不修无关问题 | 否 |
| D-1～D-4 未按 A 落盘 | 停止，请主人拍板 | 否 |
| 迁移规则找不到去向 | 停止，恢复原文并补去向 | 否 |
| 新 review/fix 阶段破坏旧命令 | 停止，回滚 manifest/CLI 改动 | 否 |
| 字符门禁未达标 | 停止，定位超限 section，不提高门禁 | 否 |
| 完整 Review 口径混用 | 停止，按 §5.1 的 64,895 + 3,600 = 68,495 和 21,519 + 4,100 = 25,619 重算；不得把默认薄核心当同一输入集 | 否 |
| 旧直读仍留在默认步骤 | 停止，按 T-4 精确改法删除；不得用新包叠加旧直读 | 否 |
| 新错误码误伤结构化字段 | 停止，保留旧错误路径 | 否 |
| 字段表整体缺失被降级 | 停止，改为 `module_fields_unparsed` 退出 1；`compact_unparsed` 必须有非空数据行或非空字段名候选 | 否 |
| Mark 校验误报动态锚点 | 停止，改为按 notes 条目 + 页面 + `[data-mark-scope]` 局部判定；静态缺失仍报 error | 否 |
| 安装器删除真实目录 | 立即停止，保留现场，人工恢复 | 否 |
| 17 项测试出现新失败 | 停止，按失败项修复；同一问题修 3 次仍失败则点名存疑假设 | 否 |
| 仅测试通过但字符数/夹具缺失 | 标记部分完成，不宣布完成 | 否 |

## 9. 最终验收

### 9.1 规范是否正确

- **权威文件**：`contracts/review-protocol.md`、`references/fix-core.md`、`references/design-writing-economy.md`、`references/design-writing.md`、`references/design-analysis-protocol.md`、`references/design-quality-rubric.md`、`references/align-writing.md`、`references/data-definition-rules.md`、`references/verification-and-oracle.md`、三份 review checklist。
- **一致性证据**：
  - 零通过、两轮熔断、盲抽验真只在 review-protocol 定义一次；三份 Review Skill 只引用。
  - 六项模型信号、三类同步、检查映射、逐号核销表只在 fix-core 定义一次；fix-propagation 只引用。
  - `fix-core-signals` 原样包含“六项模型信号中任一项变化或无法判断时，禁止局部补丁，必须回到 `spm-design` 重建受影响对象与流程”。
  - 加工字段三问只在 `data-definition-rules.md` 2.5 定义；异常成本只在 `design-analysis-protocol.md` 4.4 定义；写作经济性只引用，不复述。
  - 6 类默认推断白名单只在 `data-definition-rules.md` §5.1 定义一次；`design-writing.md`、`align-writing.md`、`spm-design/SKILL.md` 只引用；`data-definition-rules.md` 不另建其他 5.x 子节。
  - `needs_upstream_sync` 和 `affected_objects` 的字段定义与格式只在 `review-protocol` 的 `review-grading` 内；其他文件只短引用。
- **P0-1 静态与预算双断言**：`test-resource-integrity.py` 抽取三个 Skill 默认步骤段并断言无旧整文件直读；`test-context-loading.py` 断言实际字符 Design ≤7,500、PRD ≤5,500、Fix ≤3,000。若叠加旧直读，理论值 30,076/19,540，必须失败。
- **P1-2 独立预算断言**：`review --pass prototype` 只含 core/fusion 且 ≤1,900；Prototype Review 总计 ≤5,300；SKILL 不出现 3+2 强制盲抽或 5 条试写，出现“核心状态路径”和“角色权限显隐”。
- **P2-5 反模式断言**：`review-checklist.md:21` 保留反模式禁止项，措辞为“review 输出后自动推进阶段（禁止；正确行为为输出后停止，由 PM 手动触发）”，无“改为自动推进”正向表述。
- **冲突表述检查（只在 `contracts/ references/ skills/` 内执行，禁止在仓库根裸跑）**：
  - `rg -n '三档结论|结论三档|三档审查结论|三档门槛|审查结论门槛|正文必须包含审查结论|不计入审查结论|无高风险通过|有问题需修改|P0\s*未修.{0,8}阻塞' contracts/ references/ skills/` 必须 0 命中。
  - 不把单独动词“通过”作为禁词，避免误伤“不能宣布真实交互通过”这类合法句子；只检查“作为结论的通过”。
  - `rg -n '审查结论门槛' contracts/ references/ skills/` 必须 0 命中；`review-checklist.md:53` 已改为 `### 缺陷表与覆盖摘要门槛`。
  - `rg -n '记录归属（谁在哪个动作产生哪条记录）' contracts/ references/ skills/` 只允许命中 `references/fix-core.md`；`contracts/fix-propagation-rules.md` 只留指针。
  - `rg -n '截断提示|默认分页' references/data-definition-rules.md` 的命中行必须全部落在 §5.1 的 `data-definition-low-impact-whitelist` marker 内。
  - `rg -n '截断提示|默认分页' contracts/ references/ skills/ -g '!references/prd-writing-rules.md' -g '!references/prd-writing-examples.md' -g '!references/data-definition-rules.md'` 必须 0 命中。
  - `rg -n '30～50|30~50|临时脚本' contracts/ references/ skills/` 必须 0 命中。
  - `rg -n -- '--pass writing-core' skills/` 零命中；`rg -n -- '--pass writing' skills/spm-design/SKILL.md` 有命中。
  - `rg -n '^## 5' references/data-definition-rules.md` 只允许 `## 5.` 与 `## 5.1`；除这两个标题外不得出现其他 5.x 子节。
- **20 分钟红线的确定性代理指标**：Design 主链路新增必经步骤 0；新增硬停顿 0；最大澄清轮次 ≤3；完整 `writing` 30,101→≤23,600（预计约 23,268）；简单 `writing` 26,393→≤20,800（预计约 20,532）；`spm-design` 11,273→≤9,300（预计 9,263）。不跑全量 LLM 实验；若主人要求直接验证 20 分钟，单独授权真实项目实测。
- **高影响未决事项**：D-1～D-4 已记录为 A；未记录时不算规范层完成。
- **结论**：通过。

### 9.2 实现是否正确

| 指标 | 基线 | 门禁 | 预计 |
|---|---:|---:|---:|
| Design 简单 `analysis` | 9,551 | ≤9,551 | 9,551 |
| Design 完整 `analysis` | 13,259 | ≤12,450 | 12,287 |
| Design 简单 `writing` | 26,393 | ≤20,800 | 约 20,532 |
| Design 完整 `writing` | 30,101 | ≤23,600 | 约 23,268 |
| Design 完整 `writing + permissions` | 31,771 | ≤25,300 | 约 24,938 |
| Design 完整 `writing + fields` | 31,175 | ≤24,700 | 约 24,342 |
| `spm-design/SKILL.md` | 11,273 | ≤9,300 | 9,263 |
| PRD `--pass module` | 11,077 | ≤5,600 | 5,477 |
| PRD `--pass module --card scenes` | 12,036 | ≤6,600 | 约 6,438 |
| PRD `--pass module --example page` | 11,077 | ≤11,200 | 11,077 |
| Design Review 默认（protocol + core + output） | 23,776（不同输入集） | ≤7,500 | 6,300 |
| Design Review 权威包（`--pass design-authorities`，10 份核心规则） | 64,895 | ≤70,500 | 68,495 |
| PRD Review 默认（protocol + core） | 14,740（不同输入集） | ≤5,500 | 4,800 |
| PRD Review 权威包（`--pass prd-authorities`，固定五项含数据规则） | 21,519 | ≤27,200 | 25,619 |
| Prototype Review 默认（SKILL + protocol basic） | 3,293 | ≤5,300 | 5,193 |
| Fix 默认 core | 5,992（旧全文路径） | ≤3,000 | 约 2,500 |
| Fix core + propagation | 5,992（旧全文路径） | ≤6,500 | 约 6,298 |

> Review 默认是新设薄核心，基线列是改造前直读量，不是同一输入集；完整权威包才与 64,895/21,519 同一输入集。D-4 权威包门禁 70,500 = 64,895 + 3,600 净增 + 2,005 余量。Design 完整 `writing` 预计值已计入 4.4 节原位置约 80 字符指针；T-3 按 dry-run 实测回填。Fix 6,298 = fix-core 约 2,500 + detail 3,798，逐块账见 F-4，相对旧全文净增约 306。

- **17 个测试文件名**：`test-anti-hallucination.py`、`test-context-loading.py`、`test-context-runtime.py`、`test-design-index.py`、`test-design-set.py`、`test-modeling-defects.py`、`test-native-prototype.py`、`test-phase7-scenarios.py`、`test-prd-consistency-semantics.py`、`test-prd-simplification.py`、`test-prd-style-lint.py`、`test-prototype-consistency-check.py`、`test-prototype-mark-notes.py`、`test-resource-integrity.py`、`test-shitpm-regression.py`、`test-prototype-mark-check.py`（新建）、`test-host-install.py`（新建）。
- **确定性行为证据**：17/17 全绿；无基线失败；所有 JSON 可解析；所有新 marker 可被 `context-pack.py` 读取；三个脚本无 `--fix`/`--write`；`git status --porcelain` 只有本轮预期文件和 3 个既存 HANDOFF。
- **消费者/回归证据**：`context-pack.py --stage design/prd/prototype` 既有命令仍返回 0；`stage-context.py` 仍能读取 manifest；`test-resource-integrity.py` 的 checklist 引用、Markdown 链接、锚点和 100 行目录检查通过；`test-shitpm-regression.py` 保留工具清单包含新脚本；`test-prd-simplification.py:36` 已改为 `example_sections == {"page": ["prd-writing-sample"]}`；`test-context-loading.py:214-223` 已拆成默认 module、`--card scenes`、`--example page` 三个独立用例。
- **完整路径证据**：`--pass design-authorities`、`--pass prd-authorities` 各有可复跑 dry-run；记录 `characters` 和 section 列表，并确认不含默认 `design-review-core`/`design-review-output`/`prd-review-core`。
- **结论**：通过。

### 9.3 产物是否有效

- **自动化夹具与消费方**：
  - 两模块 Design 索引夹具归入 `scripts/python/test-design-index.py`，在 `tempfile.TemporaryDirectory()` 内写仓储入库、请假审批两个模块，消费方是 `design-index.py compile/check`；证明索引和字段解析，不证明真实写作质量。
  - 三模块 PRD 调用夹具归入 `scripts/python/test-context-loading.py`，在临时项目根依次调用 `context-pack.py` 三次，消费方是 `context-pack.py`；首模块 11,077、后两模块 5,477/5,477，后两模块不含样板。
  - Mark 正反例归入 `test-prototype-mark-check.py`；安装器与 `--host-dir` 归入 `test-host-install.py`。
- **事实对照证据**：
  - 两模块 Design 索引夹具通过 `design-index.py compile` 和 `check`；紧凑字段被解析为字段集合；真实漏字段仍退出 1。
  - 三模块 PRD 调用夹具字符数分别为 11,077、5,477、5,477；后两模块不含 `prd-writing-sample`，默认 module 不含 `prd-verification-scenes`。
  - Mark 合法夹具 `ok=true`，非法夹具命中对应错误码；无 notes `skipped=true`；动态锚点在同一 scope 记 skipped，无法归属到具体 notes 条目时记 warning，同页静态缺失仍报 error。
  - 安装器只删除精确指向 V2 的 junction；真实用户目录、外部临时链接、断链 V3 junction 均保留并 warning；`ShitPM-v3` 路径字符串不被识别为 V2；`--host-dir` 显式传入时只改动临时宿主，默认 `None` 时按 `USER_HOME` 推导，真实用户目录未被读写。
- **真实场景证据**：本轮不跑真实项目和全量 LLM 实测；浏览器只可选用现有 `prototype-inspect.mjs` 做 Mark 合法夹具的冒烟，不把截图当业务语义通过。
- **真实业务项目 Review 报告与全量 LLM 实测**：本轮按治理红线未跑全量 LLM，诚实标注「未验证」；不要求无生产步骤的 Review 样例报告。
- **用户可见结果**：PM 能看到更短的默认上下文、仍完整的 Design/PRD；Review 只给待修缺陷表和覆盖摘要；Fix 有逐号核销表；安装器不会误删自己的 Skill。
- **仍未验证的内容**：真实业务项目、真实模型在长上下文中的行为、真实浏览器视觉质量、20 分钟业务目标本身。
- **结论**：部分通过（限自动化夹具）。

### 9.4 总结结论

- **规范层**：通过。
- **实现层**：通过。
- **产物层**：部分通过（限自动化夹具）。
- **本轮总状态**：`已完成（产物层结论限自动化夹具）`。
- **不得省略的负面结论**：未跑真实项目全量 LLM 实测；Mark 校验只覆盖静态 DOM 字面量和可识别的动态锚点；安装器测试只覆盖临时宿主目录；20 分钟红线只用确定性代理指标。

## 10. 不在本计划中的问题

| ID | 问题 | 发现证据 | 为什么不纳入本轮 | 后续建议 | 是否需要用户决策 |
|---|---|---|---|---|---|
| O-1 | manifest 有 `align` 阶段，但 `context-pack.py --stage` 不接受 align | `context-loading.manifest.json:6-24`、`context-pack.py:427` | align 目前按文件直读，功能正常；本轮不强拆 align | 若未来 align 也要按卡装载，单独立修复 | 否 |
| O-2 | `design-writing-structure` 4,523 字符仍偏大 | `references/design-writing.md:21-180` | 命名、页面结构、字段/操作正式写法是每轮写作基础，强拆风险高 | 2.5.0 再按实际写作日志决定是否拆字段格式卡 | 否 |
| O-3 | `design-module-template` 3,432 字符含重复解释注释 | `templates/design-module.md` | 模板是写作骨架，压缩注释的收益低于本轮其他项 | 后续单独做模板注释清理，不影响本轮机制 | 否 |
| O-4 | 未来真实 V2 退役 Skill 的名单 | V3 `shitpm-host.py` 只作思路参考 | 当前 V2 没有真实退役 Skill，空名单没有消费者 | 出现真实退役 Skill 时再按需新增 | 否 |
| O-5 | 真实项目全量 LLM 对照实测 | 路线 A 明确不做 | 烧 token、不可确定性验收，违反仓规 | 主人单独授权后再做 | 是（未来） |

### 10.1 明确不做

- 不引入 30～50 行临时脚本手算验真，也不把“脚本跑通”当 Design/PRD 完成门禁。
- 不取消原生/留痕字段一档免除，不把创建人、创建时间、更新时间等字段展开成宽表。
- 不加核心页 3 方案硬停顿，不把“给 PM 三个方案”变成每页必经步骤。
- 不把 Review 变成强制阻塞门禁；Review 仍是按需第二意见，只输出待修缺陷表、覆盖摘要和上游同步信号。
- 不另造 YAML 底稿，不引入 V3 的 `output/facts/`、6 Skill 拓扑或重仪式证明。
- 不跑烧 token 的全量 LLM 对照实验；验收只用确定性脚本、静态夹具和 17 项测试。
