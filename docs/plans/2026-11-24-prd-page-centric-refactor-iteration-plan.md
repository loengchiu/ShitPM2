# PRD 页面合并重构、确定性检查改造迭代计划

> 日期：2026-11-24
> 状态：待确认（2026-11-24 已完成六轮评审修订，`D-1`~`D-9` 及全部复核项均已拍板，待确认开始执行）
> 决策人：梁超
> 执行人：待定（确认后执行）
> 依据：
> - `D:/work/ShitPM/docs/iteration-plan-template.md`
> - 能源数据监测测试反馈归因会话（`01a2070c-3adc-7bd3-a004-bbcf558f85fe`、`01a20717-05ca-7373-8dab-2cb11122ff69`）
> - 近期真实 PRD 与对应 Design 对照：
>   - `D:/work/交投软件中心/智慧服务区/能源数据监测/output/prd/prd.md`
>   - `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prd/prd.md`
>   - `D:/work/交投软件中心/审计系统/output/prd/审计整改与项目档案_迭代PRD.md`
> - 2026-11-24 用户确认方案（基础方案 + 6 项修正点全部同意，对应 `D-1`~`D-6`）
> - 2026-11-24 第一轮独立评审修订：修正权限锚点命名、模块公共规则必留锚点、字段表判据、文件计数、证据口径及模板去“与”命名（见附录 C `C-1`~`C-14`）
> - 2026-11-24 第二轮复核修订（用户已拍板）：统一 5 列只读 / 7 列录入字段表、明确 `角色权限` 属性表提取改写、将三条结构必填检查收口至 `prd-consistency-check.py`、放松非列表页四键、对齐 `垃圾费管理` 试跑判据并清零计划自身标题“与”字（见附录 C `C-15`~`C-21`）
> - 2026-11-24 第三轮补强（用户已拍板）：新增 `D-9` 决定不兼容旧结构、`--legacy` 不再豁免 PRD 结构评估、补列表页判定标准、`T-4` 拆为 `T-4a`/`T-4b`（见附录 C `C-22`~`C-24`）
> - 2026-11-24 第四轮独立源码核对修订（用户已拍板 P1/P2 全改）：消除 `D-9`/`--legacy` 口径矛盾并补齐 3 个必改测试夹具、修补 `extract_prd_pages` 兜底误吞菜单入口、补齐权限提取 3 处联动与 Design 脏角色清洗、拆分 `blocked` 与 `module_scope_error` 退出码语义、收口 `prd-object-unit-*` 分布/`prd-glossary-format.md`/`prd-versioning`/5 个未提交文件数、清理 `_PLACEHOLDER_EXCLUDED` 与全部动作标签词、扩展 `STYLE004` 覆盖 H3/H4 重复编号（见附录 C `C-25`~`C-31`）
> - 2026-11-24 第五轮复核收口（用户已拍板全改）：收回 `_split_design_roles` 长句尾噪启发式过滤并将 `全部适用角色` 改为比对期通配符、将 `所属对象：` 加入 `_PLACEHOLDER_ERROR_TERMS` 保持 `STYLE008` error 阻断、更正 `extract_prd_pages` 定义行号为 `:684`、显式注明 `prd-writing-glossary` 只改 `:170` `purpose` 不新增 section（见附录 C `C-32`~`C-35`）
> - 2026-11-24 第六轮完整复核修订（用户已授权代改）：`角色权限` 表去掉 `菜单入口` 列改固定 4 列（菜单挂载只留页面节 `菜单路径`）、整函数删除 `_extract_perm_pairs_from_table`（角色清单改用现成 `extract_prd_roles`）、`extract_prd_pages` 旧 `页面清单` 映射与全文扫表兜底整段删除（不再用加排除条件保留）、字段表型改为只按表头判定、模块下 H4 强制三段式编号 `^\d+\.\d+\.\d+\s+\S+`（不锁章节号）（见附录 C `C-36`~`C-44`）
> 关联执行报告：无（尚未执行）

<!--
本文件是执行基线，不是执行报告。
先填写事实和根因，再填写修复方案。不得把未确认的推断写成产品事实。
每项改动必须说明修复所在层，并说明哪一层没有被修改。
“规范正确”“实现正确”“产物有效”必须分别验收，任一项不能替代其他项。
-->

## 1. 当前状态、执行边界

### 1.1 当前状态

- **当前已确认事实**：
  - 面向研发与测试的真实交付组合只有 **【PRD + 带 Mark 的原型】**，不交付 Design（来源：2026-11-24 用户明确确认）。
  - 现行 PRD 规范采用五段双轨结构：`模块概览 → N 个对象单元 → 共用规则 → 页面功能 → 跨对象异常`，且只允许 4 类表、禁加粗/行首标签与连续键值句式（来源：`D:/work/ShitPM/references/prd-writing-rules.md:28`、`D:/work/ShitPM/references/prd-writing-rules.md:83`、`D:/work/ShitPM/contracts/prd-writing.profile.json:14`）。
  - 现行 `D:/work/ShitPM/scripts/python/prd-style-lint.py` 共 1006 行、16 条规则（`STYLE001`~`STYLE016`），将加粗标签、行首键值、表格主导、连续短步骤、页面元数据块、长句一并拦截为 error/warning，客观上迫使 PRD 把多按钮与多条件压缩成散文段。
  - 现行 `D:/work/ShitPM/scripts/python/prd-consistency-check.py` 共 3199 行，除第 `228~467` 行对象单元结构门禁外，提取页面（`:684`、`:718`、`:2390`）、状态迁移表（`:875`）、角色权限（`:1115`）均硬编码依赖旧标题名 `页面功能`/`状态迁移`/`角色与能力矩阵`；且存在 3 类高风险联动缺陷：① 新版删除 `页面清单` 后，`extract_prd_pages`（`:684`，`:730` 查「页面清单」）会跌入 `:750` 全文扫表兜底，该段把权限属性表等非字段表的其余列头统统当页面名扫入（`:754` 用 `any("页面" in h or "入口" in h)` 模糊挑列，任何含「入口」的表头都会被当成页面列），把菜单路径一类取值误抽为幻觉页面导致 exit 1；② `_extract_perm_pairs_from_table`（`:1132~1173`）会把 4 列属性型 `角色权限` 表头误作页面名，`extract_prd_permission_pages`（`:1013`）若不同步从页面节 `适用角色` 收集页面会导致 `:2974` 开启 `both_sides_extracted` 后返回空集并把全部页面判为 `permissions.missing`（`prd_permission_pages_count=0`），`extract_prd_permission_capabilities`（`:1070`）按「首列是角色就把其余表头当能力名」取值，会把 `核心能力`/`可见数据范围`/`隔离规则` 误输出为能力名；③ `_split_design_roles`（`:2142`）未剥离尾部中文句号 `。`（`垃圾费管理` Design 抽出 `'服务中心管理员。'`、`'服务区管理员。'` 会触发假 `hallucinated` 导致 exit 1），且操作行 `'全部适用角色'` 在比对期未作通配符处理（另 `:415` 句尾 `'均可在各自数据范围内新增和编辑。'` 仅落在 Design 侧 `possible_omission`/exit 0，留待 `T-5` 观察）。
  - 当前仓库 `git status -s` 已有 5 个与本轮无关的未提交文件（`references/prototype-mark-injection.md`、`scripts/python/prototype-mark-notes.py`、`skills/spm-prototype-mark/SKILL.md`、`templates/prototype/mark/mark.css`、`templates/prototype/mark/mark.js`），T-0 快照与回滚必须限定在本轮 27 个目标文件内，严禁整仓 `git checkout`。
  - `D:/work/ShitPM/references/data-definition-rules.md:140` 仍残留更早版本的“业务规则/功能说明/页面说明/验收标准”章节分工口径，与现行及新版 PRD 均不一致。
  - `D:/work/ShitPM/contracts/context-loading.manifest.json:143` 与测试套件共 9 个文件受本轮改动影响，分两类：**7 个需改夹具或断言**（`test-prd-consistency-semantics.py` 70 处、`test-prd-style-lint.py` 63 处、`test-prd-simplification.py` 16 处、`test-design-index.py` 含 `VALID_PRD` `:69` 与 `STANDARD_PRD` `:87`、`test-context-loading.py` 1 处，以及因 `D-9` 不再跳过 PRD 结构评估而须升级夹具的 `test-phase7-scenarios.py` Scenario A `:121`/Scenario C `:286` 与 `test-anti-hallucination.py` `verify()` 临时幻觉副本），**2 个间接消费者**（`test-shitpm-regression.py:116`、`test-resource-integrity.py:172`）。旧 `prd-object-unit-*` 标识出现在 `D:/work/ShitPM/scripts/python/test-context-loading.py:129`（1 处）及 `D:/work/ShitPM/scripts/python/test-prd-simplification.py:34`、`:36`、`:85`、`:101`（4 处）。
- **当前已观察到的表象**：
  - 能源数据监测 PRD 中 `油站日报汇总`、`油站月报汇总`、`修正记录` 的页面节存在但正文仅一句话，缺页面基础规则、区块字段表与验收场景；`规则 6：月度同比趋势`（吨÷10000 转万吨）无独立规则定义，全文仅 1 条验收（`:294` 展示 0.03 万吨、2 位小数）；导出仅写一句话（`:844`），丢掉 Design 已写的 10 张表导出列、草稿导出限制和未保存拦截（来源：`D:/work/交投软件中心/智慧服务区/能源数据监测/output/prd/prd.md:523`、`D:/work/交投软件中心/智慧服务区/能源数据监测/output/prd/prd.md:844`）。
  - 垃圾费管理 PRD（765 行）整篇丢失 Design 已定义的列表默认排序与分页：`排序` 0 处、`每页` 0 处（仅 1 处 `分页`），而 Design 有 5 处「每页 20 条」及各列表排序口径（`:359`、`:421`、`:480`、`:672`、`:751`）；`季度账单汇总`（PRD `:642`）虽有筛选区/汇总明细/合计行字段表，但缺默认排序、分页、导出文件名模板与验收场景；导出文件名在 Design 是精确模板（`:834`、`:846`、`:858`），PRD 只写「文件名包含年度、季度、区域范围和服务区范围」（`:670`、`:751`）；全篇仅 3 处验收场景（`:155`、`:226`、`:297`），汇总页与导出均无验收（来源：`D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prd/prd.md`，Design 见 `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/design/模块设计/垃圾费管理/垃圾费管理.md`）。
  - 审计整改与项目档案 PRD 前置拆出 16 个对象单元（含附庸记录），正文 1498 行，全文无分页/每页规则（仅 `:744`、`:1278`、`:1341` 散落 3 处列表排序），`整改详情（审计方）` 十余按钮挤成 3 段散文，`档案记录区` 4 个页签混成一张表、`修改申请` 页签漏字段表，且时间线排序与 Design 相反（来源：`D:/work/交投软件中心/审计系统/output/prd/审计整改与项目档案_迭代PRD.md:886`、`D:/work/交投软件中心/审计系统/output/prd/审计整改与项目档案_迭代PRD.md:1350`）。
  - 研发与测试因缺少菜单挂载、同页多人隔离、授权撤销/停用草稿边界而在群里追问，触发“PRD 缺口 → 口头临时拍板 → 未回写 → 规则漂移”。
- **当前尚未确认的事项**：
  - 是否直接从 `T-0` 开始执行，或再交另一 AI 做终审确认（六轮修订已完成，计划当前状态为 `待确认`）。
  - 原 `D-7`、`D-8`、`D-9` 已于 2026-11-24 拍板：`D-7` 选 A（重命名 manifest section ID），`D-8` 选 B（产物层首轮试跑 `垃圾费管理`），`D-9` 选 B（不兼容旧结构，存量项目改写另起一轮并由用户指令触发）。
- **本轮目标**：
  - 将 ShitPM 的 PRD 规范重构为“去套娃、页面平权立节、模块公共规则收口、工程规格完整可读”的新体系，严禁删减业务字段，清晰区分读写字段表与简/繁操作写法。
  - 将 `prd-style-lint.py` 瘦身为纯确定性硬检查，移除全部误伤工程排版的旧散文启发式规则。
  - 改造 `prd-consistency-check.py` 全部标题定位与提取锚点，使其在无对象单元旧壳的情况下稳定校验新结构下的页面、字段、状态、权限一致性。
  - 同步全套 Skill、契约、样板、文档与测试，并在真实项目模块上完成一次端到端产物试跑与研测任务试读验证。

### 1.2 执行边界

- **本轮范围**：
  - 规范层：`templates/prd.md`、`references/prd-writing-rules.md`、`references/prd-writing-examples.md`、`references/prd-scene-checklist.md`、`references/data-definition-rules.md`、`references/verification-and-oracle.md`、`references/prd-glossary-format.md`、`skills/spm-prd/SKILL.md`、`skills/spm-prd-review/SKILL.md`、`skills/spm-fix/SKILL.md`、`contracts/prd-review-checklist.md`、`contracts/prd-writing.profile.json`、`contracts/fix-propagation-rules.md`、`contracts/metadata-anchor-rules.md`、`USAGE.md`（共 15 个文件，与附录 B.1 一致）。
  - 实现层：`scripts/python/prd-style-lint.py`、`scripts/python/prd-consistency-check.py`、`contracts/context-loading.manifest.json`，以及受影响的 9 个 Python 测试文件。
  - 产物层：确认后在 1 个真实项目模块执行增量/重跑试写与研测试读验证（默认输出到临时对比文件或用户指定项目，不未经确认覆盖正式已评审稿）。
- **本轮不修改**：
  - Design 阶段规范与脚本（`skills/spm-design/`、`skills/spm-align/`、`scripts/python/design-index.py`、`scripts/python/design-set.py`）。
  - Prototype 与 Mark 阶段规范与模板（`skills/spm-prototype*`、`templates/prototype/`）。
  - 历史项目已交付 PRD 正式文件（除用户明确指定的产物层试跑目标外）。
  - `docs/reports/`、`docs/wiki/` 历史文档。
- **允许修改的层**：
  - 规范层、实现层、产物层（产物层仅针对用户指定的验证样板）。
- **执行前置条件**：
  - 用户明确回复确认开始执行（六轮修订及 `D-1`~`D-9` 均已拍板：`D-7` 选 A、`D-8` 选 B `垃圾费管理`、`D-9` 选 B 不兼容旧结构）。
  - 执行前记录当前仓库全部相关测试基线（`T-0`）。
- **不可逆动作**：
  - 无。本轮严禁 `git commit`、`git push` 或覆盖用户未授权的历史正式 PRD。

## 2. 表象 → 根因映射

| ID | 表象 | 级别 | 根因 ID | 根因所在层 | 复现证据 | 同根因的其他表象 | 当前判断 |
|---|---|---|---|---|---|---|---|
| P-1 | 日报汇总、月报汇总、季度账单汇总、经营分析等无状态页面无规则、无验收场景，连单位换算公式也写丢 | P1 | RC-1 | 规范层 | `D:/work/交投软件中心/智慧服务区/能源数据监测/output/prd/prd.md:157`、`D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prd/prd.md:642` | P-2 | 已确认 |
| P-2 | 附庸子记录（审核记录、关闭记录、确认记录等）被强拆成独立对象单元，导致前面叠四层套娃、后面页面功能信息被架空 | P1 | RC-1 | 规范层 | `D:/work/交投软件中心/审计系统/output/prd/审计整改与项目档案_迭代PRD.md:457`、`D:/work/交投软件中心/审计系统/output/prd/审计整改与项目档案_迭代PRD.md:932` | P-1 | 已确认 |
| P-3 | 列表默认排序、分页规则、导出完整列/文件名/草稿限制、独立弹窗字段、多页签独立字段表在 PRD 中大面积丢失或压成一句话 | P1 | RC-2 | 规范层 | `D:/work/交投软件中心/智慧服务区/能源数据监测/output/prd/prd.md:844`、`D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prd/prd.md:333`、`D:/work/交投软件中心/审计系统/output/prd/审计整改与项目档案_迭代PRD.md:1350` | P-4 | 已确认 |
| P-4 | 角色权限停留在抽象矩阵，缺菜单挂载、同页多人数据隔离、授权撤销/停用后草稿与历史展示边界，引发群内临时口头拍板 | P1 | RC-2 | 规范层 | `D:/work/交投软件中心/智慧服务区/能源数据监测/output/prd/prd.md:145`、会话 `01a20717-05ca-7373-8dab-2cb11122ff69` | P-3 | 已确认 |
| P-5 | 多按钮页面（如审计方整改详情十余操作）被挤成散文墙，研发和测试难以扫读条件、校验、成功刷新和失败保留 | P1 | RC-3 | 规范层 + 实现层 | `D:/work/交投软件中心/审计系统/output/prd/审计整改与项目档案_迭代PRD.md:886`、`D:/work/ShitPM/scripts/python/prd-style-lint.py:121` | P-3 | 已确认 |
| P-6 | 一旦合并“对象单元”与“页面功能”，现行一致性脚本全线报 `not_evaluated` 或抓空页面/状态/权限，规范与脚本死锁 | P1 | RC-4 | 实现层 | `D:/work/ShitPM/scripts/python/prd-consistency-check.py:228`、`D:/work/ShitPM/scripts/python/prd-consistency-check.py:718`、`D:/work/ShitPM/scripts/python/prd-consistency-check.py:2390` | 无 | 已确认 |

## 3. 根因证据

### RC-1｜对象单元准入门槛、“对象/页面双轨制”导致功能割裂

- **根因描述**：现行规范要求按“有独立起点、结果或终态的业务对象”建对象单元，并将“业务过程/状态迁移/对象规则/验收场景”只放对象单元，“页面功能”只准补入口与反馈。该机制天然排斥无状态页面（汇总、统计、趋势、配置、独立弹窗），同时诱使 AI 将无独立生命周期的附庸记录强行拔高为对象单元。
- **复现步骤**：
  1. 读取 `D:/work/ShitPM/references/prd-writing-rules.md:28` 和 `D:/work/ShitPM/references/prd-writing-rules.md:61`。
  2. 对照能源数据监测 Design（含 `油站日报汇总`、`油站月报汇总`、`修正记录`、`规则 6：月度同比趋势`）与生成后的 `D:/work/交投软件中心/智慧服务区/能源数据监测/output/prd/prd.md`。
  3. 对照审计系统 PRD 第 `4.6` 与 `4.9` 节的对象单元拆分数量与页面功能篇幅。
- **复现结果**：能源 PRD 只给 3 个有状态对象建单元，汇总页与趋势页全部缺少规则和验收槽；审计 PRD 拆出 16 个对象单元，看懂单个详情页需在 4~5 个小节间反复跳转。
- **为什么不是表象级补丁**：只要“对象单元 + 页面功能”双轨结构存在，换任何含统计报表或复杂单页的新项目，AI 仍会把无状态页面降格为简短字段表，把简单附庸表拆成冗长对象单元。
- **现有机制为什么没解决**：`D:/work/ShitPM/contracts/prd-review-checklist.md:78` 把两处写规则判为 P1，反向强化了 AI“在页面功能里能省则省”的倾向；`D:/work/ShitPM/skills/spm-prd/SKILL.md:80` 的 6 条自检全为抽象正向句，未检查无状态页面是否有规则与验收。
- **证据边界**：
  - **已证明**：三份近期真实项目 PRD 均出现同源缺陷。
  - **仅推断**：合并结构后可显著降低研发与测试的跨节跳读次数。
  - **待验证**：合并结构在双角色复杂流转页面（如审计整改）上的篇幅与可读性表现，需通过产物层试跑验证。

### RC-2｜缺少工程交付防漏槽位、公共默认分层机制

- **根因描述**：现行规范以“业务叙事”为中心，既未把研发与测试高频依赖的工程规格（菜单挂载、数据隔离、授权撤销/停用边界、默认排序、分页规则、多页签分表、完整导入导出规格、无页面后台任务）设为显式必检槽位，也未区分“全局默认工程约定”与“单页必写/例外规则”。
- **复现步骤**：
  1. 检查 `D:/work/ShitPM/templates/prd.md:107`（页面功能模板）与 `D:/work/ShitPM/skills/spm-prd/SKILL.md:80`。
  2. 用 `rg` 搜索垃圾费 PRD、审计 PRD 中的 `分页|排序|每页` 与能源 PRD 中的导出明细。
- **复现结果**：垃圾费 Design 已写明 5 个列表页默认排序与每页 20 条，但 PRD 全文丢失（`分页` 仅 1 处、`排序` 与 `每页` 为 0）；审计 PRD 全文 1498 行，无分页/每页规则，仅 3 处列表排序散落正文；能源 PRD 将 Design 10 张导出列与弹窗 6 字段压缩为一句话。
- **为什么不是表象级补丁**：仅补齐某个项目的导出列或分页，下一次生成新项目 PRD 时，AI 仍会在无显式槽位约束下省略同类细节。
- **现有机制为什么没解决**：`prd-consistency-check.py` 只核对结构化字段表与状态表，不核对排序、分页、导出列与数据隔离；`data-definition-rules.md:140` 仍使用更老一代的章节名，未与当前 PRD 模板对齐。
- **证据边界**：
  - **已证明**：Design 中明确存在的工程规则在写入 PRD 时确实发生系统性丢失；部分隔离与权限边界在 Design 中也常漏写。
  - **仅推断**：增设页面基础规则 + 导入导出专节 + 全局默认分层，能在不制造机械废话的前提下堵住绝大多数工程漏项。
  - **待验证**：当 Design 本身缺失高影响隔离规则 vs 低影响分页默认值时，AI 能否稳定区分“列待确认”与“复用全局默认”，需在试跑中验证。

### RC-3｜旧文风禁令、启发式 lint 打压结构化工程排版

- **根因描述**：`D:/work/ShitPM/contracts/prd-writing.profile.json:14` 与 `D:/work/ShitPM/scripts/python/prd-style-lint.py:10` 为推行纯散文写作，将“只允许四类表”、加粗/行首标签（`STYLE001`）、连续短步骤（`STYLE002`）、表格占比（`STYLE003`）、页面元数据块（`STYLE010`）、UI 动作标题（`STYLE011`）、连续键值句式（`STYLE012`）、段/项/句长硬上限（`STYLE013`/`STYLE016`）全部纳入报错或警告，直接封死了清晰扫读的工程化排版形态。
- **复现步骤**：
  1. 读取 `D:/work/ShitPM/contracts/prd-writing.profile.json:1` 和 `D:/work/ShitPM/scripts/python/prd-style-lint.py:10`。
  2. 尝试在页面功能中用固定键值列写页面基础规则，或用分点短标签写复杂写动作的校验/刷新/失败保留。
- **复现结果**：直接触发 `STYLE001`（error，退出码 1）、`STYLE010`、`STYLE012` 报错，迫使作者回退为大段密实散文。
- **为什么不是表象级补丁**：只改写作规范不删旧 lint 规则，生成阶段运行 `prd-style-lint.py` 会直接阻断交付。
- **现有机制为什么没解决**：`prd-style-lint.py` 作为最终检查门禁（`skills/spm-prd/SKILL.md:106`），返回 1 时强制 AI 改回旧散文形态。
- **证据边界**：
  - **已证明**：上述 8 条规则及对应 `forbidden_expressions` 均已在源码中核实。
  - **仅推断**：删除这 8 条启发式规则并保留纯确定性硬拦截后，不会引入空占位、机读 ID 泄漏或标题错级回归。
  - **待验证**：瘦身后的 lint 在新旧样例上误报率与漏报率需通过单测与真实施工产物验证。

### RC-4｜一致性检查脚本、上下文清单强绑定旧标题壳

- **根因描述**：`D:/work/ShitPM/scripts/python/prd-consistency-check.py` 在结构门禁（`:228~467`）和核心提取器（页面 `:718`/`:2390`、状态 `:875`、权限 `:1115`）全部强依赖 `模块概览`、`页面功能`、`对象单元三槽位`、`状态迁移`、`角色与能力矩阵`；同时 `contracts/context-loading.manifest.json:143` 与 `test-context-loading.py`/`test-prd-simplification.py`/`test-design-index.py` 硬编码旧 pack/section 名与旧夹具结构。
- **复现步骤**：
  1. 使用 `rg` 扫描 `scripts/python/prd-consistency-check.py` 中对 `页面功能|模块概览|状态迁移|角色与能力矩阵` 的引用。
  2. 使用 `rg` 扫描 `scripts/python/test-*.py` 中对 `prd-object-unit`、旧标题夹具及 `STYLE0` 的引用。
- **复现结果**：`prd-consistency-check.py` 多处核心提取硬编码；9 个测试文件中 7 个需改夹具或断言（含因 `D-9` 不再豁免 PRD 结构评估而须升级夹具的 `test-phase7-scenarios.py` 与 `test-anti-hallucination.py`）、仅 2 个为间接消费者（`test-shitpm-regression.py` 与 `test-resource-integrity.py`）。
- **为什么不是表象级补丁**：仅移除 `228~467` 行门禁而不改造后续提取函数，会导致页面/状态/权限抽取全面抓空，使一致性检查名存实亡。
- **现有机制为什么没解决**：旧结构把校验定位绑死在双轨标题名上，缺少面向“模块公共规则 + 平权页面节”的统一提取机制。
- **证据边界**：
  - **已证明**：全部引用行号与 9 个受影响测试文件已逐一实查定位，其中 7 个需改夹具或断言、2 个为间接消费者。
  - **已证明（有利前提）**：页面与字段的比对是**按名称**而非标题层级（`:2308` 注释、`:2312~2336`），因此把页面节从「页面功能」容器下移到模块下并列，不会打断字段比对逻辑。
  - **仅推断**：固定 `模块公共规则` 下 5 个简短子标题锚点（`业务主流程`/`角色权限`/`核心状态流转`/`跨页共用规则`/`跨页异常处理`）+ 模块内其余四级标题即页面节，可实现低误报确定性抽取；其中 `角色权限` 为必留锚点，其余 4 个子节在无内容时可省。
  - **待验证**：新提取器在单模块、多模块、含合并列表+详情页、无状态汇总页四种场景下的准确率，需由改造后的语义单测和真实项目检验。

## 4. 三层归属

| 根因/改动 ID | 根因或改动 | 修复层 | 规范层依赖 | 实现层依赖 | 产物层证据 | 不替代的验收 |
|---|---|---|---|---|---|---|
| RC-1 / F-1 | 重构 PRD 章节骨架与合并写作规范 | 规范层 | `templates/prd.md`、`references/prd-writing-rules.md`、`references/prd-writing-examples.md` | `contracts/context-loading.manifest.json`、`context-pack.py` 装载验证 | 试跑 PRD 章节结构与研测试读 | 规范写完不代表脚本可执行、不代表生成产物合格 |
| RC-2 / F-2 | 补齐工程防漏规格与全局默认分层，对齐数据口径/验证/传播契约 | 规范层 | `skills/spm-prd/SKILL.md`、`skills/spm-prd-review/SKILL.md`、`contracts/prd-review-checklist.md`、`references/prd-scene-checklist.md`、`references/data-definition-rules.md`、`references/verification-and-oracle.md`、`references/prd-glossary-format.md`、`contracts/fix-propagation-rules.md`、`USAGE.md` | `prd-consistency-check.py` | 试跑 PRD 的排序/分页/隔离/导出/公式对照表 | 规则清单完整不代表 AI 实际生成不丢项 |
| RC-3 / F-3 | 清理文风 profile 误伤项并瘦身 `prd-style-lint.py` | 规范层 + 实现层 | `contracts/prd-writing.profile.json`、`contracts/metadata-anchor-rules.md` | `scripts/python/prd-style-lint.py` | 试跑 PRD 通过 lint（exit 0）且无误报 | lint 通过不代表内容无歧义或符合 Design |
| RC-4 / F-4 | 改造 `prd-consistency-check.py` 结构评估与全提取锚点 | 实现层 | 新版 `templates/prd.md` 固定标题锚点 | `scripts/python/prd-consistency-check.py` | 试跑 PRD 跑通 consistency 且准确提取页面/字段/状态/权限 | consistency 退出码 0 不替代 Review 语义试读 |
| RC-4 / F-5 | 同步 `context-loading.manifest.json` 与全套 9 个受影响测试 | 实现层 | 新版 section/pack 命名与规范 | `contracts/context-loading.manifest.json`、`scripts/python/test-*.py` | 全部受影响测试通过 | 单测全绿不证明真实项目 PRD 好读、不漏需求 |
| 全部 / F-6 | 真实项目模块端到端试写与研测试读验收 | 产物层 | F-1~F-2 完成 | F-3~F-5 完成 | 试跑 PRD + Design 逐项对照 + 研测试读记录 | 单项目试跑通过不能替代全量历史项目迁移 |

### 4.1 规范层

- **权威文件**：
  - `D:/work/ShitPM/templates/prd.md`
  - `D:/work/ShitPM/references/prd-writing-rules.md`
  - `D:/work/ShitPM/references/prd-writing-examples.md`
  - `D:/work/ShitPM/references/prd-scene-checklist.md`
  - `D:/work/ShitPM/references/data-definition-rules.md`
  - `D:/work/ShitPM/references/verification-and-oracle.md`
  - `D:/work/ShitPM/references/prd-glossary-format.md`
  - `D:/work/ShitPM/skills/spm-prd/SKILL.md`
  - `D:/work/ShitPM/skills/spm-prd-review/SKILL.md`
  - `D:/work/ShitPM/skills/spm-fix/SKILL.md`
  - `D:/work/ShitPM/contracts/prd-review-checklist.md`
  - `D:/work/ShitPM/contracts/prd-writing.profile.json`
  - `D:/work/ShitPM/contracts/fix-propagation-rules.md`
  - `D:/work/ShitPM/contracts/metadata-anchor-rules.md`
  - `D:/work/ShitPM/USAGE.md`
- **本轮修复的规则**：
  - 废除“产品概述/总体说明/模块概览”叠层和“对象单元/页面功能”双轨，改为 `文档信息 → 总体说明 → 功能需求（每模块：模块公共规则 + 各平权页面节）`。
  - 建立页面拆合判据、无页面后台规则归属、全局默认与单页例外分层、读写分型字段表（5 列只读 / 7 列录入，全量保留字段且列头全为单词）、简单 4 列操作表 + 复杂写动作固定单键清单、`导入导出规格` 单节、无状态页面必配验收场景。
  - 章节名、模块名、页面名、状态名、环节名、固定键名与表头一律用单词，不得用“X 与 Y / X 及 Y / X 和 Y”拼成一个名字（正式产品名除外，如“审计整改与项目档案”）：先看能不能合并成一个词（“角色权限与数据范围”合并为 `角色权限`，“导入与导出规格”合并为 `导入导出规格`）；确实是两件事就拆成两节、两键或两列（如“角色与数据范围”拆成 `适用角色` 与 `可见数据范围`）；只是并列枚举时改用顿号（如“关闭检查与正式归档”写作“关闭检查、正式归档”，“整改跟踪与销号”写作“整改跟踪、销号”）。
  - 废除旧的“只允许四类表”与“禁写规则点名引用”，改为：跨页公共规则在 `模块公共规则` 完整定义一次，各页面使用处显式点名绑定规则名并写清本页展示精度/触发结果。
  - 明确“不写清单”白名单（仅豁免纯视觉样式、框架默认交互如骨架屏/无逻辑关窗、纯底层技术实现），取消模糊删减裁量权。
  - 定义三个**必留结构锚点**（由 `prd-consistency-check.py` 结构评估统一校验，缺一即阻断）：① 每个模块必须有 `模块公共规则`，且其中必须有 `角色权限` 表（固定 4 列：`角色`、`核心能力`、`可见数据范围`、`隔离规则`；菜单挂载只记在页面节 `菜单路径`）；② 每个页面节必须有 `页面基础规则`，且必须含 `菜单路径`、`适用角色`、`可见数据范围` 三个条目（`默认筛选`、`默认排序`、`分页`、`空状态` 仅列表/查询/汇总页必填，纯详情页或纯表单页不适用时省略）；③ 每个页面节必须有 `验收场景`，且验收表至少 1 行数据。其余子节（`字段规格`、`页面操作`、`导入导出规格`、`核心状态流转`、`跨页共用规则`、`跨页异常处理`）仍按“无内容即删”，不要求凑齐。
  - 缺锚点的输出契约：拆分 `prd-consistency-check.py:2694`——**仅**新版结构评估返回 `status="blocked"`（缺三条必留锚点或旧结构）时，输出带 `structure_evaluation`（含缺失锚点与标题行号）的 `evaluation_status: "blocked"` + `exit_reason: "deterministic_conflict"` + `sys.exit(1)`（复用现有 `:2584` 阻断语义，不走 `build_structure_not_evaluated_report` 的退出码 0 路径，也不归入 `possible_omission`）；`module_scope_error`（`:2681`，受 `test-prd-consistency-semantics.py:1166` 断言约束）与 `unsupported_format`（`:2608`）继续返回 `not_evaluated` + `exit 0`。
- **规则不负责的内容**：
  - 不负责 Design 上游未建模的业务拍板；高影响缺失事实仍需回 Design 或列入待确认。
  - 不负责原型视觉排版、组件样式和前端代码实现细节。
- **规范层完成条件**：
  - 上述 15 个规范文件中不再残留旧“对象单元 / 页面功能 / 模块概览 / 只允许四类表”等相反表述（允许在版本说明或兼容说明中显式标注旧结构除外），且 `references/prd-glossary-format.md` H1 标题统一为「术语定义章节写法」。
  - `templates/prd.md`、`prd-writing-rules.md`、`prd-writing-examples.md`、`data-definition-rules.md`、`prd-review-checklist.md` 五处章节名、列结构、规则判据完全一致。
  - 三个必留结构锚点（`模块公共规则` 含 `角色权限` 表、`页面基础规则` 含三键、`验收场景` 含数据行）在模板注释中标为“必留”，并与 `prd-consistency-check.py` 新结构评估逐条对应，不得出现“模板允许删、脚本要求写”的冲突；`默认筛选`、`默认排序`、`分页`、`空状态` 明确标注仅列表/查询/汇总页必填。
  - 上下文标记 `<!-- context:...:start/end -->` 与 `contracts/context-loading.manifest.json` 一一对应。

### 4.2 实现层

- **权威实现或真实消费者**：
  - `D:/work/ShitPM/contracts/context-loading.manifest.json`
  - `D:/work/ShitPM/scripts/python/prd-style-lint.py`
  - `D:/work/ShitPM/scripts/python/prd-consistency-check.py`
  - `D:/work/ShitPM/scripts/python/test-prd-style-lint.py`
  - `D:/work/ShitPM/scripts/python/test-prd-consistency-semantics.py`
  - `D:/work/ShitPM/scripts/python/test-prd-simplification.py`
  - `D:/work/ShitPM/scripts/python/test-context-loading.py`
  - `D:/work/ShitPM/scripts/python/test-design-index.py`
  - `D:/work/ShitPM/scripts/python/test-resource-integrity.py`
  - `D:/work/ShitPM/scripts/python/test-anti-hallucination.py`
  - `D:/work/ShitPM/scripts/python/test-phase7-scenarios.py`
  - `D:/work/ShitPM/scripts/python/test-shitpm-regression.py`
- **本轮修复的机制**：
  - `prd-style-lint.py`：彻底保持轻薄的书面硬检查定位——直接删除 8 条旧散文启发式规则（`STYLE001`/`002`/`003`/`010`/`011`/`012`/`013`/`016`）、`_PLACEHOLDER_EXCLUDED`（`:104`）及对应冗余代码，并将 `所属对象：` 加入 `_PLACEHOLDER_ERROR_TERMS`（`:107`）保持 `STYLE008` error 阻断（exit 1，防静默降级为 warning）；保留 7 条确定性硬检查（`STYLE004` 除旧粗体/注释 ID 查重外扩展检查 `^#{3,4}\s+(\d+(?:\.\d+)+)\s+` 重复编号、`STYLE005` 跨节死链、`STYLE006` 机读 ID 泄漏、`STYLE007` AI 痕迹、`STYLE008` 空占位与模糊词、`STYLE014` 模块编号层级、`STYLE015` 标题跳级）；将 `STYLE009`（术语定义章节）降为 warning，不阻断单模块简单项目；**不新增** `STYLE017`~`STYLE019` 避免与一致性脚本重复解析章节树。
  - `prd-consistency-check.py`：把 `:228~467` 对象单元门禁替换为页面结构评估、拆分 `:2694` 的 blocked 与 not_evaluated 语义、重写页面/字段/状态/权限四处提取锚点，并整段删除旧结构兼容路径。**具体行号、判据与输出契约只在 §7.2 `F-4` 定义一处**，此处不复述——同一要求保留两份副本必然漂移，且没有检查能发现。
  - `context-loading.manifest.json`：按 `D-7` 选 A 将 `prd-core`、`prd-writing-examples` 的 section ID 更新为 `prd-writing-spec`、`prd-writing-sample`，同步将 `:170` `prd-writing-glossary` 的 `purpose` 改为 `PRD 术语定义格式`（该项已在 `:130`/`:299` 注册，只改 `purpose` 不新增 section），并同步全部 marker 与测试。
- **实现层不承担的判断**：
  - 脚本不做散文业务语义裁判，不替 AI 判断“无状态页面规则是否写全”“数据隔离是否覆盖全部越权路径”，这些交由 `spm-prd` 自检与 `spm-prd-review` 试读。
- **实现层完成条件**：
  - `context-pack.py` 装载 `writing` 与 `module` pass 均成功返回且 JSON 校验有效。
  - `prd-style-lint.py` 对新样板返回 0，对空占位/ID 泄漏/死链/跳级返回非 0，且不再误报合法工程键值块与表格。
  - `prd-consistency-check.py` 的新结构评估对模板自身与新版样板返回 `evaluated`，对三个缺锚点反例（缺 `模块公共规则`/`角色权限` 表、缺 `页面基础规则` 三键、缺 `验收场景` 数据行）分别返回结构未通过并指向具体标题行。
  - `prd-consistency-check.py` 对新结构夹具准确产出页面、字段、状态、权限比对结果，不把 4 列 `角色权限` 表的“核心能力/隔离规则”误提取为页面名，也不因无 `模块概览`/`页面功能`/`对象单元` 报 `not_evaluated`；表头不属于 7 列录入型或 5 列只读型的字段表、模块下不符合三段式编号的 H4，均返回 `blocked` 并报行号。
  - 全部 9 个相关测试脚本运行通过，且与 T-0 基线对比无新增回归。

### 4.3 产物层

- **目标产物**：
  - `D:/work/交投软件中心/智慧服务区/垃圾费管理` 模块（`D-8` 选 B）的试跑 PRD，写入 `output/prd/prd.v2-trial.md`，不直接覆盖正式稿 `output/prd/prd.md`。
- **本轮要证明的结果**：
  - 同一份上游 Design 输入下，新版 `垃圾费管理` PRD 能完整承接此前丢失的全部内容：5 个列表/记录页的默认排序与每页 20 条分页规则、`季度账单汇总` 完整规则与验收场景、3 份精确导出文件名模板与完整导出列规格、导出验收场景、菜单挂载与角色可见数据范围、独立弹窗字段表。
  - 复杂多操作页面扫读清晰，不再出现散文墙或超宽挤压表格。
  - 两份检查脚本在新产物上正常运行，无误报、无 `not_evaluated`、无提取抓空。
- **产物层不接受的替代证据**：
  - 不接受仅单元测试通过、仅 `prd-style-lint.py` 返回 0、仅 `prd-consistency-check.py` 返回 0 作为最终完成证据。
- **产物层完成条件**：
  - 形成“旧 PRD 缺口 ↔ 新试跑 PRD 落点 ↔ Design 依据”逐项对照清单，此前确认的漏项全部闭合（Design 本身未定义的项准确列入待确认，无静默脑补）。
  - 完成一次后端、前端、测试三视角独立任务试读（仅看试跑 PRD，不翻 Design），无“必须追问才能写代码/造数”的 P1 缺口。

## 5. 用户必须决策的事项

| ID | 决策问题 | 为什么阻塞 | 选项及取舍 | 影响层 | 影响范围 | 当前状态 |
|---|---|---|---|---|---|---|
| D-1 | 合并“对象单元”与“页面功能”，废除四层套娃，按“总体说明 + 模块公共规则 + 平权页面节”组织 | 决定整个 PRD 模板、写作规范与检查脚本的基础骨架 | A：按新结构合并（去套娃、无状态页平权）；B：维持旧双轨仅补清单（无法根治割裂与失权） | 规范 / 实现 / 产物 | 全部 PRD 规范与脚本 | 已决策：选 A（2026-11-24 用户确认） |
| D-2 | 字段表与操作表形态（5 列只读 / 7 列录入字段表 + 简单 4 列操作表 / 复杂写动作固定单键清单） | 决定 Markdown/Word 可读性、去“与”命名清洁度与 AI 是否因格子太窄或合列而漏写默认值/校验 | A：5 列只读 / 7 列录入纯单词列头字段表 + 简表/复杂动作固定单键清单（全量保留字段）；B：硬压 6 列（并列易漏默认值/来源）或统一 8 列宽表（挤爆列宽） | 规范 / 产物 | `templates/prd.md`、`prd-writing-rules.md`、`prd-writing-examples.md` | 已决策：选 A（2026-11-24 用户确认：保留 7 列单词表头） |
| D-3 | 页面立节拆合判据与无页面后台逻辑归属 | 防止复杂双视角详情合并过长穿透 H6，或定时任务/自动触发逻辑丢失 | A：默认 1 菜单页 1 节，弹窗随主页面，重交互/双视角详情独立成节；无页面定时/自动触发归入 `模块公共规则`；B：不限定判据 | 规范 / 实现 | `templates/prd.md`、`prd-writing-rules.md`、`prd-consistency-check.py` | 已决策：选 A（2026-11-24 用户确认） |
| D-4 | 列表分页/空态等低影响默认约定与单页必写项的分层 | 避免 15 个列表页机械抄同一套分页默认，也避免 Design 未写分页时刷屏待确认 | A：全局/模块公共规则写一次默认分页与通用空态，单页只强制写菜单路径、适用角色、可见数据范围、角色数据隔离、具体默认排序字段及偏离默认的例外分页/勾选；B：每页重复写全套分页与空态 | 规范 / 产物 | `templates/prd.md`、`prd-writing-rules.md`、`prd-review-checklist.md` | 已决策：选 A（2026-11-24 用户确认） |
| D-5 | `prd-style-lint.py` 改造与结构必填检查归属 | 符合本仓精简规则，决定两脚本是否重复解析章节树 | A：`prd-style-lint.py` 删除 8 条旧散文规则、`STYLE009` 降 warning、不新增 `STYLE017`~`STYLE019`；三条结构必填检查统一收口进 `prd-consistency-check.py` 结构评估；B：在 lint 新增 `STYLE017`~`STYLE019`（两脚本重复解析） | 规范 / 实现 | `prd-writing.profile.json`、`prd-style-lint.py`、`prd-consistency-check.py`、测试套件 | 已决策：选 A（2026-11-24 用户确认：收口进 consistency） |
| D-6 | `prd-consistency-check.py` 全面切换提取锚点（含改写属性型权限表解析），并同步清理 `data-definition-rules.md` 第 7 节 | 只删 228~467 行会抓空；不改写 `_extract_perm_pairs_from_table` 会把属性表头误当页面名；不改 `data-definition-rules.md` 会留旧口径冲突 | A：固定 `模块公共规则` 下 5 个子标题锚点（`业务主流程`/`角色权限`/`核心状态流转`/`跨页共用规则`/`跨页异常处理`），全量改造页面/状态/权限/字段提取器，同步更新 `data-definition-rules.md`；B：仅拆前置门禁 | 规范 / 实现 | `prd-consistency-check.py`、`data-definition-rules.md`、测试套件 | 已决策：选 A（2026-11-24 用户确认） |
| D-7 | `context-loading.manifest.json` 的 section ID 命名策略 | 影响 `context-pack.py`、`test-context-loading.py`、`test-prd-simplification.py` | A：重命名为准确语义名（`prd-writing-spec` / `prd-writing-sample`），同步改测试与引用；B：保留旧 ID `prd-object-unit-*` 仅改正文（易误导维护者） | 规范 / 实现 | `contracts/context-loading.manifest.json`、测试文件 | 已决策：选 A（2026-11-24 用户确认） |
| D-8 | 产物层首轮真实试跑验证目标模块 | 决定 T-5 产物层验收在哪个真实项目上生成对比稿 | A：能源数据监测 `油站经营数据`（含无状态汇总、趋势换算、10 表导出、多人隔离，覆盖全部痛点；已核实 Design 规则 9 有 10 条导出列规格、`:255` 模板下载只导已授权且启用的油站）；B：垃圾费管理 `垃圾费管理`（含多列表排序分页、导出模板、季度账单汇总）；C：两者各抽 1 份 | 产物 | 试跑输出文件（写入 `prd.v2-trial.md`，不覆盖原稿） | 已决策：选 B（2026-11-24 用户确认） |
| D-9 | 存量旧结构 PRD 是否设过渡兼容 | 决定 `--legacy` 是否继续豁免 PRD 结构评估，以及三个历史项目在 T-3 后是否直接报错 | A：旧结构降为 `not_evaluated` 设过渡期；B：不设兼容，旧结构一律 `deterministic_conflict` + 退出码 1，历史项目改写由用户指令另起一轮触发（改写前先按新 skill 处理兼容性） | 实现 / 产物 | `prd-consistency-check.py` 结构评估、`--legacy` 语义、三个历史项目 | 已决策：选 B（2026-11-24 用户确认：不兼容旧结构） |

## 6. 执行顺序

| 步骤 | 前置条件 | 层级 | 动作 | 修改范围 | 交付物 | 完成判据 | 失败后的动作 |
|---|---|---|---|---|---|---|---|
| T-0 | 用户确认本计划（`D-1`~`D-9` 均已拍板） | 证据 | 记录当前仓库基线：运行全部 9 个相关测试并记录现状退出码与用例数；记录 `git status --porcelain`、`git diff --stat`（隔离已有的 5 个 `spm-prototype-mark` 未提交文件）；把本轮 27 个目标文件复制到 `.tmp/plan-baseline-20261124/` 作回滚快照 | 只读源码；仅在 `.tmp/` 下写快照 | 基线测试原始输出记录 + 回滚快照目录 | 9 个测试当前状态全部记录完毕，区分已有失败与全绿项；27 文件快照可独立还原且不碰 5 个无关未提交文件 | 停止并报告环境问题 |
| T-1 | T-0 完成 | 规范层 | 重写核心 PRD 骨架、写作规范、真实样板与数据口径/验证/传播/审查契约 | 见附录 B.1 规范层 15 文件 | 新版规范与样板全文 | `rg` 校验旧双轨冲突词清零；骨架/规范/样板/审查清单/数据口径五处结构完全一致；5 列只读 / 7 列录入表头统一；三个必留锚点与非列表页四键省略规则标注清楚 | 停止，修正规范冲突后再继续 |
| T-2 | T-1 完成 | 实现层 | 更新 `contracts/prd-writing.profile.json` 与 `contracts/context-loading.manifest.json`，验证 `context-pack.py` 装载 | 上述 2 个 JSON 契约 | 合法 JSON 配置与 `context-pack` 输出 | JSON 可解析；`context-pack.py --bundle-root D:/work/ShitPM --project-root D:/work/交投软件中心/智慧服务区/垃圾费管理 --stage prd --pass writing` 与 `--pass module --module 垃圾费管理 --card scenes --card data` 均准确装载新 marker 段落 | 回退 JSON 语法或 marker 错误并重验 |
| T-3 | T-2 完成 | 实现层 | 瘦身 `prd-style-lint.py`（删除 8 条、保留 7 条、`STYLE009` 降 warning）；全面改造 `prd-consistency-check.py` 新结构评估（含三条必留锚点检查）及页面/字段/状态/权限提取器（含改写属性型 `角色权限` 表解析） | `scripts/python/prd-style-lint.py`、`scripts/python/prd-consistency-check.py` | 改造后的 2 个检查脚本 | 两脚本无语法错误；在附录 A 骨架与新样板上提取准确无误报；consistency 对三条缺锚点反例准确阻断并定位行号 | 停止并定位正则/标题定位缺陷 |
| T-4a | T-3 完成 | 实现层 | 改写 consistency 语义夹具（约 70 处旧结构断言），补三条必留锚点阻断、`module_scope_error`、不误报、4 列属性表三联动、尾句号剥离与 `全部适用角色` 通配符比对回归用例；同步升级 `test-phase7-scenarios.py`（Scenario A/C）与 `test-anti-hallucination.py`（`verify()` 临时副本），确认 2 个间接消费者不报错 | `test-prd-consistency-semantics.py`、`test-phase7-scenarios.py`、`test-anti-hallucination.py` 及 2 个间接消费测试 | 5 个测试脚本原始输出 | semantics、phase7、anti-hallucination 全绿；三条阻断用例退出 1、`module_scope_error` 与不误报用例退出 0；2 个间接消费者与基线一致 | 判定是提取器缺陷还是夹具问题，前者退回 T-3 |
| T-4b | T-4a 完成 | 实现层 | 改写 style-lint/simplification/design-index（含 `VALID_PRD` `:69` 与 `STANDARD_PRD` `:87`）/context-loading 的旧规则断言并跑全量 9 脚本回归 | 见附录 B 测试层 9 文件中的其余 4 个 | 全绿测试输出 | 9 个测试全部 PASS，覆盖新旧边界、误报排除、漏页/状态/权限/字段检出 | 逐条定位失败是脚本缺陷还是测试夹具过期 |
| T-5 | T-4b 完成 | 产物层 | 对 `垃圾费管理` 模块（`D-8` 选 B）按新版 `spm-prd` 生成试跑 PRD，运行两份脚本并执行研测三视角试读与 Design 对照 | `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prd/prd.v2-trial.md`（不覆盖原稿） | 试跑 PRD + 缺口闭合对照表 + 试读记录 | 既有漏项全部闭合、无静默脑补、两脚本正常评估且通过、研测试读零 P1 阻断 | 定位缺口属于规范漏写还是脚本问题，回到对应层修复 |

## 7. 每步完成判据

### 7.1 步骤判据

#### T-0｜记录测试基线

- **输入**：当前 `D:/work/ShitPM` 工作区、`scripts/python/test-*.py`。
- **动作**：逐个运行 9 个受影响测试脚本（注意 `test-design-index.py` 直接以 `python scripts/python/test-design-index.py` 运行），记录原始退出码与测试汇总；同时记录 `git status --porcelain`、`git diff --stat`（隔离既有 5 个 `spm-prototype-mark` 未提交文件），并把附录 B 的 27 个目标文件复制到 `.tmp/plan-baseline-20261124/` 作回滚快照。
- **必须留下的证据**：9 个脚本的原始命令行输出与退出码表。
- **完成判据**：
  - 明确区分修改前已经存在的基线状态与后续改动引起的变化。
- **不能据此宣布的结论**：不能据此证明现有规范满足真实项目需求。

#### T-1｜规范层全链路重写、口径收敛

- **输入**：本计划已确认决策（D-1~D-9）与附录 A 骨架。
- **动作**：按附录 B 逐文件重写模板、写作规则、真实样板、Skill、审查清单、数据口径第 7 节、验证/传播/锚点契约及 `USAGE.md`。
- **必须留下的证据**：`rg` 对全仓规范目录搜索旧双轨强制表述（如 `只允许四类表`、`对象单元`、`页面功能` 容器、`模块概览`）的检索结果，以及 5 份核心规范的标题/列结构一致性核对表。
- **完成判据**：
  - 附录 A 骨架完整落入 `templates/prd.md`，层级不超过 H6。
  - `prd-writing-examples.md` 改为 1 份完整的新结构真实样板，同时示范“有状态交互页 + 无状态汇总/导出页 + 模块公共规则”三种形态。
  - 15 个规范文件中无相互矛盾的章节名、表格列定义或删减规则。
- **不能据此宣布的结论**：不能据此宣布检查脚本已兼容，也不能宣布实际生成的 PRD 质量达标。

#### T-2｜契约 JSON、上下文装载同步

- **输入**：T-1 完成的规范文件（含 `<!-- context:...:start/end -->` 标记）。
- **动作**：更新 `contracts/prd-writing.profile.json`（清理误伤词条、移除废弃句长/项长阈值）与 `contracts/context-loading.manifest.json`（更新 PRD section/pack 定义）；运行 `context-pack.py` 验证 `writing` 与 `module` pass。
- **必须留下的证据**：JSON 解析校验输出、`context-pack.py` 两个 pass 的完整返回结果。
- **完成判据**：
  - 两个 JSON 文件均为合法 UTF-8 无 BOM JSON。
  - `python D:/work/ShitPM/scripts/python/context-pack.py --bundle-root D:/work/ShitPM --project-root D:/work/交投软件中心/智慧服务区/垃圾费管理 --stage prd --pass writing` 与 `--pass module --module 垃圾费管理 --card scenes --card data` 均成功返回新规范（`prd-writing-spec`）与新样板（`prd-writing-sample`），无缺失 marker 报错。
- **不能据此宣布的结论**：不能据此宣布 `prd-style-lint.py` 或 `prd-consistency-check.py` 行为正确。

#### T-3｜检查脚本瘦身、提取锚点重构

- **输入**：`scripts/python/prd-style-lint.py`、`scripts/python/prd-consistency-check.py` 及新版 profile/模板。
- **动作**：
  - 在 `prd-style-lint.py` 中移除 `STYLE001`/`002`/`003`/`010`/`011`/`012`/`013`/`016` 对应检查函数、常量、文档和 CLI 说明，同步删除 `_PLACEHOLDER_EXCLUDED`（`:104`）并将 `所属对象：` 加入 `_PLACEHOLDER_ERROR_TERMS`（`:107`）保持 `STYLE008` error 阻断（exit 1）；扩展 `STYLE004`（`:302`）补查 `^#{3,4}\s+(\d+(?:\.\d+)+)\s+` 重复编号；调整 `STYLE009` 为 warning；保留 `STYLE004`/`005`/`006`/`007`/`008`/`014`/`015`；不新增章节结构解析规则。
  - 在 `prd-consistency-check.py` 中替换 `evaluate_prd_object_structure` 为新结构评估函数，并拆分 `:2694`——仅 `status="blocked"`（缺三条必留锚点或旧结构）输出带 `structure_evaluation`（含缺失锚点与标题行号）的 `evaluation_status: "blocked"` + `exit_reason: "deterministic_conflict"` + `sys.exit(1)`，`module_scope_error`（`:2681`）与 `unsupported_format`（`:2608`）维持 `not_evaluated` + `exit 0`；改造 `extract_prd_pages`（`:684`，原 `:718` 容器与 `:730` 页面清单查找）与页面落点检查（`:2390`），新结构已从页面节提取到页面即直接 `return pages`，**删除**旧 `:728~:835` 的 `页面清单` 映射路径、`:750` 全文扫表兜底与 `:766~:835` 三条旧格式扫描（粗体块 `**N.N.N 页面名**`、`page-N`、`### N.N`）（`:768` 候选章节里的 `页面清单` 随整段删除一并消失；`D-9` 选 B 后不可达，不得以加排除条件的方式保留死代码），同步清理 `页面清单` 在黑名单 `:157`/`:240`/`:532`/`:700` 的残留；模块下除 `模块公共规则` 外的 H4 必须匹配三段式编号（正则 `^\d+\.\d+\.\d+\s+\S+`，不锁死章节号，与 `prd-style-lint.py` STYLE014 `:700`/STYLE015 `:744`「只约束编号层级」口径一致），不匹配即 `blocked` 并报行号；改造状态迁移表定位（`核心状态流转`）；完成权限提取 3 处联动与确定性尾句号剥离/通配符比对——**删除** `_extract_perm_pairs_from_table`（`:1132~1173`）与 `:1253` 唯一调用及「策略 1」整段（连同 `:1147` `is_row_role`、`:1148` `is_row_object` 两套旧矩阵分支），并删除 `compare_permission_role_pairs`（`:1344~1345`）失效的 `source != "page"` 分支（角色清单由 `extract_prd_roles` `:1280~1286` 承担，该函数同时删除 `:1287~1292` 旧矩阵方向分支与 `:1294~1317` 列表扫描段）、删除 `_extract_perm_pairs_from_list`（`:1195`）及其调用、页面级 `(page, role)` 从各页面节 `适用角色` 提取，`extract_prd_permission_pages`（`:1013`）删除 `:1036~1047` 策略 1 与 `:1049~1065` 策略 2 后改为从各页面节 `适用角色` 收集页面集合，`_find_prd_permission_ranges`（`:1113`）收敛为只匹配 `角色权限`，`extract_prd_permission_capabilities`（`:1070`）改从该表 `核心能力` 列逐行取值、不再把表头当能力名，`_split_design_roles`（`:2142`）只做确定性 `strip()` 剥离尾句号 `。` 与空白（不加长句启发式过滤），`全部适用角色` 保留原样供 `:3011` 标记并在比对期按通配符处理；按表头精确判型（不按列数、不用「含任一词」宽松判定）：在结构评估内只检查 `##### 字段规格` 下的表格，表头必须逐列精确等于两套标准之一——7 列录入型 `字段名/类型/必填/控件/默认值/来源/校验规则`、5 列只读型 `字段名/类型/来源/计算口径/展示规则`；5 列只读型无「必填」列，不判 `required_missing`（保持 `:663` `has_required_column` 语义）；缺列、混列、列序错一律 `blocked` 并报行号（缺 `必填` 列的 6 列表仍会命中 `控件` 而放行，`required_missing` 直接漏判）。`字段规格` 之外的表格不参与判型（`extract_prd_fields` `:584` 仍扫全文含「字段」的表，只作事实输出，不报 `blocked`）；`:588` 补入 `计算口径`/`展示规则` 列名映射。判型不得放进 `extract_prd_fields`（返回 `list`，签不出 `blocked`），结构评估函数（`:2692`，现签名 `:351` 只收 `headings`）需扩为接收 `tables`。
- **必须留下的证据**：`prd-style-lint.py` 行数瘦身前后对比、两脚本对新样板与构造反例的原始运行输出（JSON/text）。
- **完成判据**：
  - `prd-style-lint.py` 对新样板与模板自身返回 0；对注入的 `待定`/`TODO`/`所属对象：`/机读 ID/跨节死链/跳级标题准确报 error（exit 1）。
  - `prd-consistency-check.py` 新结构评估：对模板自身、新版样板、无导入导出或纯详情页（省略后四键）均返回 `evaluated` 不误报；对缺 `角色权限` 表、缺 `页面基础规则` 三键、缺 `验收场景` 数据行的三个反例分别阻断（退出码 1，`exit_reason: deterministic_conflict`，`evaluation_status: blocked`，附带 `structure_evaluation` 定位具体标题行）；`module_scope_error` 与 `unsupported_format` 维持 `not_evaluated` 且退出码 0。
  - `prd-consistency-check.py` 对新结构返回 `evaluation_status: evaluated`，页面、字段、状态、权限及 `prd_permission_pages_count`、`prd_roles_count` 均大于 0 且与输入一致；`extract_prd_pages` 已不再依赖旧 `页面清单`/全文扫表兜底（相关路径已删除，`grep 页面清单 scripts/python/prd-consistency-check.py` 返回 0 行），不把 4 列 `角色权限` 表的 `核心能力`/`隔离规则` 误提取为页面名，`extract_prd_permission_capabilities` 输出的是 `核心能力` 列取值而非表头，`_split_design_roles` 剥离尾句号且 `全部适用角色` 通配符比对不产出假 `missing`/`hallucinated`（长句尾噪不加启发式过滤，留待 `T-5` 观察）；故意漏页、改状态名、改枚举时准确产出 `deterministic_conflict` 或 `possible_omission`。
  - 5 列只读表不触发 `required_missing` 且能读取 `计算口径`/`展示规则`；7 列录入表缺失必填值时能准确报出（`required_missing` 相关断言走无 `design-index`/`--legacy` 路径，`:2786` `if indexed_active:` 分支不跑属性比对）；`字段规格` 下缺列、混列、列序错的字段表，模块下不符合三段式编号的 H4，均 `blocked` 并报行号；`字段规格` 之外的含「字段」表格不触发 `blocked`。
- **防反弹**：`prd-consistency-check.py` 改后总行数不得高于 T-0 基线（当前 3199 行），且新结构评估函数自身行数必须明显小于被替换的 `:228~467` 旧门禁（240 行）；若只能靠新增行数实现，先停下来复核是否又走了「加分支/加排除」的老路。`prd-style-lint.py` 同理记录瘦身前后行数。

#### T-4a｜consistency 语义夹具改写、新增能力用例

- **输入**：T-3 的 `prd-consistency-check.py` 改动 + 新结构样板。
- **动作**：改写 `test-prd-consistency-semantics.py` 的旧双轨夹具 PRD（`:114` 一带约 70 处旧结构断言）为新结构；补三条必留锚点各 1 个阻断用例（断言退出码 1、`exit_reason: deterministic_conflict`、`evaluation_status: blocked`）+ `module_scope_error` 仍返回 `not_evaluated`/exit 0 回归用例 + 1 个不误报用例（纯详情页省略后四键）+ 4 列属性型 `角色权限` 表三联动（`prd_roles_count > 0` 且角色名取自首列、`prd_permission_pages_count > 0`、能力输出取自 `核心能力` 列而非表头，且 `核心能力`/`隔离规则` 不被当页面名）+ 1 个结构错误用例（`字段规格` 下缺列/混列的字段表、不符合三段式编号的 H4 均 `blocked` 并报行号）+ `required_missing` 断言须走 `--legacy` 或无 `design-index` 路径（`:2786` `if indexed_active:` 分支不跑属性比对）+ `_split_design_roles` 尾句号剥离与 `全部适用角色` 通配符比对回归用例；同步将 `test-phase7-scenarios.py` Scenario A（`:121`）与 Scenario C（`:286`）内联旧 PRD 夹具改为新结构，并改造 `test-anti-hallucination.py`：`:66~69` 直接调提取器的夹具换成新结构副本，`prepare()` 与 `_inject_hallucinations()` 同步改写——幻觉页面由旧粗体块 `**5.99.1 幻觉页面Z**`（`:192~196`）改为模块下 H4 页面节，幻觉权限页由旧矩阵行 `幻觉权限页Y`（`:203~207`）改为页面节 `适用角色` 里的假角色（只套新结构外壳会让这两类幻觉都检不出）；确认 2 个间接消费者（`test-shitpm-regression.py:116`、`test-resource-integrity.py:172`）不因新结构报错。
- **必须留下的证据**：上述 5 个测试脚本的原始输出与用例数对比。
- **完成判据**：
  - `test-prd-consistency-semantics.py`、`test-phase7-scenarios.py`、`test-anti-hallucination.py` 全绿；2 个间接消费者（`test-shitpm-regression.py`、`test-resource-integrity.py`）退出码与 T-0 基线一致。
  - 三条阻断用例确实退出 1，`module_scope_error` 与不误报用例确实退出 0。
- **不能据此宣布的结论**：不能据此宣布 lint 与规范层已同步。

#### T-4b｜旧规则断言改写、全量回归

- **输入**：T-4a 完成 + T-1/T-3 全部改动。
- **动作**：改写 `test-prd-style-lint.py`（约 63 处 `STYLE` 断言，删除已移除的 8 条用例，`STYLE009` 断言改为 warning 不阻断，补 `STYLE004` H3/H4 重复编号与 `STYLE008` `所属对象：` error（exit 1）回归断言）、`test-prd-simplification.py`（16 处，含 `:34`、`:36`、`:85`、`:101` 共 4 处 `prd-object-unit-*` → `prd-writing-*`）、`test-design-index.py`（同时更新 `VALID_PRD` `:69`（用于 `:386`）与 `STANDARD_PRD` `:87` 起）、`test-context-loading.py`（含 `:129` 处 `prd-object-unit-*` → `prd-writing-*` 的 1 处）的夹具与断言；随后运行全部 9 个测试脚本。
- **必须留下的证据**：9 个测试脚本的完整原始输出与通过统计。
- **完成判据**：
  - 9 个测试脚本全部 exit 0，无跳过关键断言，无为保旧测试数量而保留废弃逻辑。
- **不能据此宣布的结论**：不能据此宣布真实复杂项目 PRD 已解决漏项与可读性问题。

#### T-5｜真实项目产物层试跑、研测试读验证

- **输入**：`垃圾费管理` 模块（`D-8` 选 B）的 Design 事实闭包 + 新版 `spm-prd` 规范与脚本。
- **动作**：在独立对比文件（如 `output/prd/prd.v2-trial.md`）生成目标模块新版 PRD；依次运行 `prd-style-lint.py`、`prd-consistency-check.py`；执行研发/前端/测试三视角任务试读并与旧 PRD、Design 逐项对照。
- **必须留下的证据**：试跑 PRD 绝对路径、两份脚本原始输出、旧 PRD 漏项逐条闭合对照表、研测试读记录。
- **完成判据**：
  - 此前盘点的 `垃圾费管理` 真实漏项（5 个列表默认排序与每页 20 条分页、`季度账单汇总` 完整规则与验收场景、3 份精确导出文件名模板与完整导出列、导出验收场景、菜单挂载与角色可见数据范围、独立弹窗字段表）全部闭合或准确进待确认；多页签分表、趋势分析页、双角色重交互详情等本样本不含的形态如实记入 §9.3 仍未验证项。
  - 两脚本正常运行且无 `not_evaluated`、无误报、无未解释冲突。
  - 研测试读零 P1 阻断问题。
- **不能据此宣布的结论**：不能据此声明全量历史项目 PRD 已自动同步。

### 7.2 每项改动卡

#### F-1｜重构 PRD 模板、写作规范、真实样板

- **表象**：P-1（无状态页失权）、P-2（四层套娃与附庸对象拆分）、P-5（多按钮散文墙）。
- **根因**：RC-1、RC-3。
- **根因证据**：`D:/work/ShitPM/references/prd-writing-rules.md:28`、`D:/work/ShitPM/references/prd-writing-rules.md:83`、`D:/work/ShitPM/templates/prd.md:38`。
- **修复层**：规范层。
- **修改内容**：
  - 重写 `D:/work/ShitPM/templates/prd.md` 为附录 A 骨架。
  - 重写 `D:/work/ShitPM/references/prd-writing-rules.md`：合并对象与页面、确立页面拆合判据、无页面后台逻辑归属、全局默认与单页例外分层、5 列只读 / 7 列录入纯单词列头字段表、简单 4 列操作表 + 复杂写动作固定单键清单、单节 `导入导出规格`、无状态页必配验收场景、非列表页可省筛选/排序/分页/空态四键、显式“不写清单”白名单，并把命名约束写成硬规则（章节名、模块名、页面名、状态名、环节名、固定键名与表头用单词，并列枚举用顿号，不用“与/及/和”拼名）。
  - 重写 `D:/work/ShitPM/references/prd-writing-examples.md`：提供 1 份新结构真实样板（包含 `模块公共规则` + 1 个复杂交互页 + 1 个无状态汇总导出页）。
- **不修改哪一层**：不修改实现层脚本（由 F-4、F-5 负责），不修改上游 Design 规范，不修改历史项目正式 PRD。
- **最终产物证据**：T-5 真实项目试跑 PRD 章节结构与研测试读记录。
- **仅有哪种证据时仍不能宣布完成**：仅文档改完但未通过 T-4a/T-4b 测试和 T-5 真实项目试跑验证。

#### F-2｜同步 Skill、审查清单、跨文件口径契约

- **表象**：P-3（工程细节丢项）、P-4（权限与数据隔离落地空白）、跨规范口径冲突。
- **根因**：RC-2、RC-1。
- **根因证据**：`D:/work/ShitPM/skills/spm-prd/SKILL.md:80`、`D:/work/ShitPM/contracts/prd-review-checklist.md:78`、`D:/work/ShitPM/references/data-definition-rules.md:140`、`D:/work/ShitPM/references/verification-and-oracle.md:162`。
- **修复层**：规范层。
- **修改内容**：
  - 更新 `D:/work/ShitPM/skills/spm-prd/SKILL.md`（description、阶段 B/C 写法与必检清单，明确检查 Design 已定义的排序/分页/导出列/弹窗字段/计算口径/可见范围是否无损承接）。
  - 更新 `D:/work/ShitPM/skills/spm-prd-review/SKILL.md` 与 `D:/work/ShitPM/contracts/prd-review-checklist.md`（废除对象单元双轨试读，改为按 `模块公共规则 + 各平权页面节` 做后端/前端/测试三视角试读，新增无状态页/导出/排序分页/多页签分表/数据隔离 P1 判定，取消对显式规则点名引用的误判；新增命名断言：章节、键名、状态名、环节名出现“X 与 Y”拼名即记一条待改）。
  - 更新 `D:/work/ShitPM/references/prd-scene-checklist.md`（补齐无状态汇总/导出/数据隔离/默认排序与分页例外自检条目）。
  - 更新 `D:/work/ShitPM/references/data-definition-rules.md` 第 7 节（将过时的“业务规则/功能说明/页面说明/验收标准”对齐为 `模块公共规则 / 字段规格 / 验收场景`）。
  - 更新 `D:/work/ShitPM/references/prd-glossary-format.md`（H1 标题由「名词说明章节写法」改为「术语定义章节写法」，对齐模板 `术语定义` 章节）。
  - 更新 `D:/work/ShitPM/references/verification-and-oracle.md:162`、`D:/work/ShitPM/contracts/fix-propagation-rules.md:50`、`D:/work/ShitPM/contracts/metadata-anchor-rules.md:126`、`D:/work/ShitPM/USAGE.md:129` 及 `:221`。
- **不修改哪一层**：不修改实现层 Python 脚本与任何真实项目正式产物。
- **最终产物证据**：全仓旧术语冲突检查清零 + T-5 试跑 PRD 按新 Review 清单完成试读。
- **仅有哪种证据时仍不能宣布完成**：仅规范同步但脚本与测试未适配。

#### F-3｜清理文风 profile 并瘦身 `prd-style-lint.py`

- **表象**：P-5（合法工程键值块、操作步骤、表格主导触发 lint 报错或警告）。
- **根因**：RC-3。
- **根因证据**：`D:/work/ShitPM/contracts/prd-writing.profile.json:14`、`D:/work/ShitPM/scripts/python/prd-style-lint.py:10`（1006 行）。
- **修复层**：规范层（profile）+ 实现层（lint 脚本）。
- **修改内容**：
  - 更新 `D:/work/ShitPM/contracts/prd-writing.profile.json`：profile 名升级为 `prd-page-centric-v3`；移除 `metrics` 中废弃的段/项/句/步长阈值（保留 `functional_requirements_scope_keywords`）；从 `forbidden_expressions` 移除**全部**正常动作标签词与加粗标签（`**页面目标：**`、`**关键动作：**`、`**状态变化：**`、`**异常提示：**`、`**关联功能点：**`、`触发：`、`输入：`、`处理：`、`结果：`、`来源：`、`成功结果：`、`后续去向：`、`失败结果：`、`失败与恢复：`），保留真正禁止的空占位/模糊词/追溯词（`待定`、`待补充`、`TBD`、`TODO`、`按配置`、`按规范`、`同常规`、`按业务规则`、`详见原型`、`具体数值见`、`规则 ID`、`验证包位置`、`所属对象：`、`只读承接`、`本节不重复` 等）。注意保持 `constraints` 仅含 `forbidden_expressions` 键以兼容 `test-resource-integrity.py:179`。
  - 瘦身 `D:/work/ShitPM/scripts/python/prd-style-lint.py`：直接删除 `STYLE001`/`002`/`003`/`010`/`011`/`012`/`013`/`016` 全部实现与常量，同步删除 `_PLACEHOLDER_EXCLUDED`（`:104`）并将 `所属对象：` 加入 `_PLACEHOLDER_ERROR_TERMS`（`:107`），确保 `所属对象：` 在 `STYLE008` 中保持 `severity="error"`（exit 1，避免静默降级为 warning）；保留 `STYLE004`、`STYLE005`、`STYLE006`、`STYLE007`、`STYLE008`、`STYLE014`、`STYLE015`，其中 `STYLE004`（`:302`）除保留旧粗体/注释 ID 查重外，补查 `^#{3,4}\s+(\d+(?:\.\d+)+)\s+` 重复编号（对应附录 A `:572`「编号连续不得重复」）；将 `STYLE009`（缺少术语定义章节）由 error 降为 warning。不新增 `STYLE017`~`STYLE019`，三条结构必填锚点检查统一收口至 F-4 `prd-consistency-check.py` 结构评估，避免两脚本重复解析章节树。
- **不修改哪一层**：不修改 `prd-consistency-check.py` 与上游 Design 规则，不修改历史项目正式 PRD。
- **最终产物证据**：瘦身后脚本在 T-4b 单测及 T-5 真实试跑 PRD 上的原始运行结果。
- **仅有哪种证据时仍不能宣布完成**：仅脚本退出码 0，但未验证负向用例（空占位/ID 泄漏/死链/跳级）能否稳定拦截。

#### F-4｜改造 `prd-consistency-check.py` 结构识别、全提取锚点

- **表象**：P-6（合并后脚本全线报 `not_evaluated` 或页面/状态/权限提取抓空）。
- **根因**：RC-4。
- **根因证据**：`D:/work/ShitPM/scripts/python/prd-consistency-check.py:228`、`:532`、`:588`、`:684`、`:718`、`:875`、`:1115`、`:1132`、`:2390`。
- **修复层**：实现层。
- **修改内容**：
  - 替换 `228~467` 行旧对象单元门禁并拆分 `:2694`：统一执行新结构评估与三条必留锚点检查——① 模块必须含 `模块公共规则` 且其中存在 4 列 `角色权限` 表（`角色`、`核心能力`、`可见数据范围`、`隔离规则`，菜单挂载只记在页面节 `菜单路径`，本表不设菜单列；无状态模块可省 `核心状态流转`）；② 模块下至少一个页面级节，每页必须含 `页面基础规则` 及 `菜单路径`、`适用角色`、`可见数据范围` 3 键（不强制详情/表单页写筛选/排序/分页/空态）；③ 每页必须含 `验收场景` 且验收表至少 1 行数据。**仅**新版结构评估返回 `status="blocked"`（缺任一必留锚点或旧结构）时阻断：输出带 `structure_evaluation`（含缺失锚点与具体标题行号）的 `evaluation_status: "blocked"`、`exit_reason: "deterministic_conflict"` 并 `sys.exit(1)`；`module_scope_error`（`:2681`，受 `test-prd-consistency-semantics.py:1166` 断言约束）与 `unsupported_format`（`:2608`）继续返回 `not_evaluated` + `exit 0`。
  - 改造页面提取 `extract_prd_pages`（`:684`，原 `:718` 容器与 `:730` 页面清单查找）与页面落点检查（`:2390`）：直接扫描模块下除 `模块公共规则` 外的四级页面节标题（支持“列表+详情合并”在标题或页面基础规则中识别覆盖）；当新结构已从页面节提取到页面即直接 `return pages`，并**删除**旧 `:728~:835` 的 `页面清单` 映射路径、`:750` 全文扫表兜底与 `:766~:835` 三条旧格式扫描（粗体块 `**N.N.N 页面名**`、`page-N`、`### N.N`）（`D-9` 选 B 后新模板无 `页面清单`；`:754` 命中「入口」把菜单路径误抽为幻觉页面的问题随整段删除一并消失，严禁改用加排除条件的方式保留死代码），同步清理 `页面清单` 在 `:157`/`:240`/`:532`/`:700` 的残留；模块下除 `模块公共规则` 外的 H4 必须匹配三段式编号 `^\d+\.\d+\.\d+\s+\S+`（不锁死章节号——`## 4. 功能需求 → #### 4.1.2 页面名` 必须通过），不匹配（如 `#### 待确认`）一律 `blocked` 并报行号。
  - 改造状态迁移表提取（`:875`）：定位 `核心状态流转`（兼容旧 `状态迁移` 标题；`:878~880` 的 `状态与规则`/`状态机`/`状态定义` 等旧标题回落必须保留——`:2520` 读旧 Design 状态机复用同一函数，PRD 侧只认 `核心状态流转` 与 `状态迁移`），同时识别标准状态迁移表头（`状态 | 动作 | 角色 | 条件 | 下一状态 | 失败保留`）。
  - 改造权限角色提取 3 处联动并补确定性尾句号剥离与通配符比对：① **删除** `_extract_perm_pairs_from_table`（`:1115` 调用点所在、`:1132~1173` 函数体）及其在 `:1253` 的唯一调用与「策略 1：从权限章节内的表格提取」整段，连同 `:1147` `is_row_role`、`:1148` `is_row_object` 两套旧 `角色与能力矩阵` 表头方向分支一并消失（`D-9` 选 B 后新 PRD 无 page×role 矩阵：角色清单由 `extract_prd_roles` `:1280~1286` 首列取 `row[0]` 覆盖，留着只会把 `核心能力`/`隔离规则` 误当页面名；`extract_prd_roles` 同时**删除** `:1287~1292` 旧矩阵方向分支与 `:1294~1317` 列表扫描段——后者会把附录 A `:550` 要求补写的 `- **多角色叠加**：…` 当成角色名，产出假 `hallucinated` 直接 exit 1，`_extract_perm_pairs_from_list`（`:1195`）随之删除）；并删除 `compare_permission_role_pairs`（`:1344~1345`）中已无用的 `source != "page"` 跳过分支；页面级 `(page, role)` 二元组由各页面节 `页面基础规则` 下的 `适用角色` 提取，数据范围由 `可见数据范围` 读取（唯一键名，不设旧合并键 `角色与数据范围` 兼容）；② `extract_prd_permission_pages`（`:1013`）**删除** `:1036~1047` 策略 1（`角色权限` 已是 H5，其下不可能再出现 H3/H4）与 `:1049~1065` 策略 2（旧 page×role 矩阵），改为从各页面节 `适用角色` 收集页面集合，`_find_prd_permission_ranges`（`:1113`）收敛为只匹配 `角色权限`，避免 `:2974` 开启 `both_sides_extracted` 后因返回空集把全部页面标为 `permissions.missing` 且 `prd_permission_pages_count=0`；③ `extract_prd_permission_capabilities`（`:1070`）改从 4 列属性表的 `核心能力` 列逐行取值输出，不再把表头（`核心能力`/`可见数据范围`/`隔离规则`）当能力名（表格策略删除后这是能力事实的唯一来源）；④ `_split_design_roles`（`:2142`）仅做确定性 `strip()` 剥离尾部中文句号 `。` 与空白（遵守其「确定性切分，不做语义清洗」契约）；`全部适用角色` 保留原样让 `:3011` `design_suspicious_roles` 照常标记，在权限与角色比对期（`compare_permission_role_pairs` 与 `role_result`）按通配符处理（最小确定集合 `{"全部适用角色", "所有管理员", "全部角色", "所有角色"}`——实测 `D:/work/交投软件中心/智慧服务区/能源数据监测/output/design/模块设计/充电桩运行状态监测/充电桩运行状态监测.md:238~240` 的 Design 动作角色就写 `所有管理员`；不产生假 `missing`/`hallucinated`）；页面节 `适用角色` 的切分与 Design 侧同一规则（`_split_design_roles` `:2142`：先剥括号，再按 `、`/`，` 切分，只去尾句号）；`垃圾费管理.md:415` 句尾碎片仅落在 Design 侧 `possible_omission`（exit 0），不加长度阈值启发式过滤，留待 `T-5` 试跑暴露后再按证据决定。两处名称以附录 A 为准，实现与模板逐字一致。
  - 按表头精确判型（**不按列数**、不用「含任一词」宽松判定）：只检查 `##### 字段规格` 下的表格，表头逐列精确等于两套标准之一——7 列录入表（字段名/类型/必填/控件/默认值/来源/校验规则，全量提取 7 列属性）、5 列只读表（字段名/类型/来源/计算口径/展示规则，提取 5 列属性，无「必填」列不判 `required_missing`，保持 `:663` `has_required_column` 语义并补测试）；缺列、混列、列序错一律 `blocked` 并报行号（缺 `必填` 列的 6 列表仍会命中 `控件` 被放行，`required_missing` 直接漏判）。`字段规格` 之外的表格不参与判型（4 列操作表、验收场景表、导出表都不判 `blocked`）。判型放在结构评估函数内（`:2692`；现签名 `:351` 只收 `headings`，需扩为接收 `tables`），`extract_prd_fields` 保持纯提取器；`:588` 补入 `计算口径`/`展示规则` 列名映射。另注意 `:2786` `if indexed_active:` 分支下 `field_result`/`page_result` 全空、`:2798` `compare_field_attributes` 只在非索引路径执行，`required_missing` 相关断言必须走 `--legacy`/无 `design-index` 路径或直接单元测试。
  - 保留 `--allow-no-prd`、`--module` 与 verified `design-index` 消费契约不变。`--legacy` 仅保留为「未结构化 Design 的历史项目诊断」开关（`:2532` 的 `not manifest_path.exists()` 分支不变），**仍走 `prd-consistency-check.py:2665` 读取旧版 Design 实体并比对，但不再豁免 PRD 结构评估**（移除 `:2672~2680` 的旧结构跳过分支）：旧结构 PRD 在该模式下同样产出 `evaluation_status: "blocked"` + `exit_reason: "deterministic_conflict"` + 退出码 1（`D-9` 选 B，不设旧结构兼容）。
- **不修改哪一层**：不修改 `design-index.py` 的输出格式，不修改 Prototype 检查脚本，不修改规范层文本。
- **最终产物证据**：T-4a 语义单测全绿 + T-5 真实试跑 PRD 的 consistency JSON 详细抽取计数与零未解释冲突。
- **仅有哪种证据时仍不能宣布完成**：仅退出码 0 但 `extracted.prd_pages_count` / `prd_fields_count` / `prd_states_count` / `prd_roles_count` 为 0。

#### F-5｜同步 `context-loading.manifest.json`、9 个受影响测试文件

- **表象**：P-6（旧 manifest section ID 与旧夹具测试在结构重构后失效）。
- **根因**：RC-4。
- **根因证据**：`D:/work/ShitPM/contracts/context-loading.manifest.json:140`、`scripts/python/test-*.py` 共 9 处实测匹配。
- **修复层**：实现层。
- **修改内容**：
  - 更新 `D:/work/ShitPM/contracts/context-loading.manifest.json` 中 `prd-core` 与 `prd-writing-examples` 的描述及 section ID（按 `D-7` 选 A：`prd-object-unit-spec` → `prd-writing-spec`，`prd-object-unit-sample` → `prd-writing-sample`），并同步将 `:170` `prd-writing-glossary` 的 `purpose` 改为 `PRD 术语定义格式`（`:130` pack 与 `:299` section 已注册，只改 `purpose`，严禁新增第二个 section 导致重复注册）。
  - 同步改造并精简/补强 9 个测试文件（具体对应见附录 B），删除验证已废弃散文规则和旧双轨结构的过时测试，新增验证新骨架、读写分型表、无状态页落点、瘦身 lint 硬拦截的测试。
- **不修改哪一层**：不修改规范正文规则，不修改真实项目产物。
- **最终产物证据**：9 个测试脚本全部通过的原始日志。
- **仅有哪种证据时仍不能宣布完成**：仅单测全绿，但 T-5 真实项目产物未验证。

#### F-6｜真实项目产物层试点试写、研测试读验证

- **表象**：P-1~P-5 在真实复杂项目中的综合验证。
- **根因**：RC-1~RC-4 综合修复效果验证。
- **根因证据**：`垃圾费管理` 项目的旧 PRD 缺陷记录（`D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prd/prd.md`）与对应 Design 文件。
- **修复层**：产物层（验证试跑，不覆盖正式已交付稿）。
- **修改内容**：按新版 `spm-prd` 流程对 `垃圾费管理` 模块（`D-8` 选 B）生成 `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prd/prd.v2-trial.md`，运行两脚本并按新版 `spm-prd-review` 完成研测三视角试读与 Design 对照。
- **不修改哪一层**：不修改目标项目的 Design 文件与历史正式 `prd.md`。
- **最终产物证据**：`output/prd/prd.v2-trial.md` + 缺口闭合对照表 + 脚本原始输出 + 研测试读记录。
- **仅有哪种证据时仍不能宣布完成**：仅脚本通过但未做 Design 逐项核对与三视角试读。

## 8. 失败/停止条件

| 触发条件 | 说明 | 处理动作 | 是否允许继续 |
|---|---|---|---|
| 另一 AI 提出尚未拍板的结构分歧 | 骨架或锚点定义未定 | 停在 `待确认`，继续讨论并更新本计划 | 否 |
| 规范层修改后仍检出不同文件对章节名/表结构定义冲突 | 规范双源漂移 | 保留检索证据，先收敛规范冲突再动脚本 | 否 |
| `prd-consistency-check.py` 改造后对新结构出现提取抓空（pages/fields/states/roles 任一应有项为 0） | 新锚点定位失效 | 停止进入 T-5，先修复提取器与单测 | 否 |
| `test-design-index.py`、`test-phase7-scenarios.py` 或 `test-anti-hallucination.py` 在完成 T-4a/T-4b 计划内夹具升级后仍出现非预期回归失败 | 下游消费者契约或提取器逻辑被破坏（区别于 `D-9` 引发的计划内旧夹具升级） | 定位契约破坏点并修复，不得绕过或删有效断言 | 否 |
| `prd-consistency-check.py` 新结构必填评估在模板自身、新版样板或纯详情页上误报 | 结构评估与页面节/容器定义不一致 | 先修结构评估的层级与键名识别，不得放宽成“出现关键词即通过”，也不得靠给详情页堆空键绕过 | 否 |
| T-3/T-4a 连续两轮仍出现抓空或误报，无法在新锚点上收敛 | 新锚点定义本身不成立 | 仅用 T-0 的 `.tmp/plan-baseline-20261124/` 快照还原本轮 27 个目标文件（严禁整仓 `git checkout` 误伤既有 5 个 `spm-prototype-mark` 未提交文件），回到规范层重定锚点后再重做 | 否 |
| T-5 真实试跑 PRD 仍丢弃 Design 已写的排序/分页/导出列/无状态页规则，或出现静默脑补 | 新规范未能阻止核心缺陷 | 回到规范层补强模板/自检后再重跑，不宣布完成 | 否 |
| 仅完成 T-1~T-4b（规范+实现+单测全绿）但未执行 T-5 产物试跑 | 产物层证据缺失 | 只能标记 `部分完成`，严禁宣布完成 | 否 |

## 9. 最终验收

### 9.1 规范是否正确

- **权威文件**：待执行后填写附录 B.1 规范层 15 文件清单与核对结果。
- **规则一致性证据**：待执行后记录 `rg` 冲突扫描与 5 份核心文档一致性核对。
- **冲突表述检查**：待执行后记录。
- **高影响未决事项**：无。`D-1`~`D-9` 及前六轮全部评审修订均已拍板，待确认是否直接从 `T-0` 执行。
- **结论**：未通过（尚未开始执行）

### 9.2 实现是否正确

- **修改文件**：待执行后填写。
- **确定性行为证据**：待执行后记录 `context-pack.py`、`prd-style-lint.py`、`prd-consistency-check.py` 原始输出，以及 consistency 新结构评估对三个缺锚点反例与 4 列属性型 `角色权限` 表的实测输出。
- **消费者/回归证据**：待执行后记录 9 个测试脚本原始输出。
- **基线失败与本轮失败**：待 T-0 与 T-4a/T-4b 对照填写。
- **结论**：未通过（尚未开始执行）

### 9.3 产物是否有效

- **目标产物**：`D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prd/prd.v2-trial.md`（T-5 执行后填写实测路径与行数）。
- **事实对照证据**：待执行后填写“旧 PRD 缺口 ↔ 新试跑 PRD ↔ Design”对照表。
- **真实场景/浏览器/研发试读证据**：待执行后填写后端/前端/测试三视角试读结果。
- **用户可见或可操作结果**：待执行后填写。
- **仍未验证的内容**：执行后如实核实并保留以下本样本未涵盖形态——多页签（Tab）独立字段表、趋势换算分析页、双角色重交互详情页（`垃圾费管理` 不含此三类页面，留待后续审计系统或能源数据监测试跑验证），以及未覆盖的其他历史项目。
- **结论**：未通过（尚未开始执行）

### 9.4 总结结论

- **规范层**：未开始
- **实现层**：未开始
- **产物层**：未开始
- **本轮总状态**：待确认（计划阶段）
- **不得省略的负面结论**：当前仅完成根因核实与迭代计划起草，尚未修改任何仓库代码、规范或真实项目产物。

## 10. 不在本计划中的问题

| ID | 问题 | 发现证据 | 为什么不纳入本轮 | 后续建议 | 是否需要用户决策 |
|---|---|---|---|---|---|
| O-1 | 上游 Design 本身偶发漏写多人同页隔离、撤销授权草稿保留、默认排序或导出规则 | 会话 `01a20717-05ca-7373-8dab-2cb11122ff69` | 属于 Design 建模阶段责任，本轮聚焦 PRD 规范与检查脚本改造，避免一次改两套阶段引发归因混杂 | 本轮 PRD 防漏槽位先通过待确认倒逼暴露缺口；后续视试跑结果再决定是否补强 `spm-design` 模板 | 否（后续按需） |
| O-2 | `spm-prototype-mark` 旁挂标注改造 | `D:/work/ShitPM/docs/plans/2026-11-23-prototype-mark-sidecar-plan.md` | 已有独立迭代计划，且 PRD 与 Prototype 互不作为前置 | 按独立计划推进 | 否 |
| O-3 | 历史项目（能源数据监测、垃圾费管理、审计系统）正式 PRD 全量重写 | 三份历史正式 PRD | 本轮只做 1 个模块的隔离试跑验证，避免未经逐项目确认改动已评审交付稿 | 本轮验收通过后，由用户决定哪些项目需要按新版重出 PRD；因 `D-9` 选 B（不兼容旧结构），这些项目在新脚本下默认报 `deterministic_conflict`，改写前需先由用户指令让 AI 按新 skill 处理兼容性，再动正文 | 是（后续单独立项） |
| O-4 | `prd-consistency-check.py` 3199 行整体架构大瘦身 | `D:/work/ShitPM/scripts/python/prd-consistency-check.py` | 本轮聚焦让既有确定性提取器适配新结构并保持稳定，避免同时重写 3000 行带来额外回归风险 | 新结构稳定运行 2~3 个真实项目后，再评估哪些低价值提取分支可删除 | 否 |

---

## 附录 A：新版 `templates/prd.md` 完整骨架预览

> 供评审讨论使用；确认后直接作为 `D:/work/ShitPM/templates/prd.md` 正式内容落盘。

~~~~markdown
<!-- context:prd-template:start -->
# [项目名称] PRD

## 1. 文档信息

| 版本 | 日期 | 修订人 | 修订说明 | 状态 |
|---|---|---|---|---|
| v1.0 | YYYY-MM-DD | [修订人，按 prd-versioning 填写] | 首次生成，基于 Design 事实闭包展开 | 评审稿 |

## 2. 总体说明

### 2.1 产品目标

[简明写清核心业务目标与服务对象，不超过 3 句。]

### 2.2 本期范围

[列出本期交付的功能模块与边界。]

### 2.3 非本期范围

[明确本期不做或延后的能力与外部系统边界。]

### 2.4 跨模块公共规则

<!-- 仅存在多模块共用规则或全系统默认工程约定时保留；单模块项目可省，将默认分页/空态等收口到 3.1.1。禁止在这里提前抄写模块内角色权限矩阵、对象关系和全量页面清单。 -->

- **默认分页**：[例如：除页面节另有说明外，列表默认每页 20 条，支持切换 10/20/50 条；翻页保留当前筛选条件，不跨页保留行勾选。]
- **默认空状态**：[例如：无数据时展示空状态提示“暂无数据”，有创建入口时同时给出入口。]
- **全局通用规则**：[按需列出跨模块共用的附件格式与大小上限、审批待办推送、数据权限通用口径等。]

### 2.5 术语定义

<!-- 按需保留，只收录角色术语、业务专有名词、易误解状态和系统特有概念；无专有术语时可省略。 -->

| 术语 | 定义 |
|---|---|
| [术语名] | [一句话定义，不超过 50 字，只说明是什么。] |

## 3. 功能需求

<!-- 每个业务模块统一按“模块公共规则 + 各平权页面节”组织，不再拆“模块概览 / 对象单元 / 页面功能 / 跨对象异常”。不建立空标题；标题最深至 H6。 -->

### 3.1 [模块名称]

#### 3.1.1 模块公共规则

<!-- 本子节必留。仅放跨页面共享、写进单页会重复的事实，以及无独立页面的定时/自动触发规则；无内容的子标题直接删除，但 `角色权限` 必须保留（哪怕只有一行角色），否则权限提取会抓空。`核心状态流转` 在无状态模块可整节删除。 -->

##### 业务主流程

[连续写清本模块的业务起点、跨页面推进顺序、角色交接与最终业务结果；环节名与状态名用单词或顿号并列（如“关闭检查、正式归档”），不用“与”拼名。命中流程图适用条件时，正文后嵌入 `output/prd/diagrams/<图名>.drawio` 导出的同名 PNG。纯查询或单页简单配置模块不强制绘图。]

##### 角色权限

<!-- 本子节必留，固定 4 列。能力与数据边界分列写：能做什么进核心能力列，能看到什么进可见数据范围列，同页隔离与授权撤销/停用边界进隔离规则列，不得压成一句。菜单挂载只写在页面节 `菜单路径`，本表不设菜单列——同一事实写两处必然漂移，且没有脚本能发现。 -->

| 角色 | 核心能力 | 可见数据范围 | 隔离规则 |
|---|---|---|---|
| [角色 1] | [允许的核心业务动作] | [本组织 / 本人创建 / 全部] | [同页多账号隔离；授权撤销或停用后在办草稿与历史记录的可见及操作边界] |

[补充多角色叠加、越权直访处理。]

##### 核心状态流转

<!-- 只保留真正跨页面共享的主对象状态迁移表（如整改事项、季度账单）。状态名与动作名同样不得用“与”拼名，并列时用顿号（如“关闭检查、正式归档”）。严禁为审核记录、关闭记录、更正记录等附庸子对象建独立对象章节；无状态模块删除本子节。 -->

| 状态 | 动作 | 角色 | 条件 | 下一状态 | 失败保留 |
|---|---|---|---|---|---|
| [状态 1] | [动作 1] | [角色 1] | [前置与校验条件] | [状态 2] | [失败后保留的字段、状态与可重试动作] |

##### 跨页共用规则

<!-- 仅放 2 个及以上页面共用的计算公式、尾差、快照锁定、无独立页面的定时任务，以及单模块项目的默认分页与空态约定。每条规则起明确名称，供页面节显式点名绑定；具体复算数值放对应页面验收场景，不在这里重复。无则删除本子节。 -->

- **[公共规则名称]**：[完整定义公式、时间口径、纳入排除、过程精度、尾差吸收、历史快照锁定与适用页面。]
- **[定时任务名称]**：[触发时机、筛选范围、执行结果、写入状态与失败重试或兜底规则。]

##### 跨页异常处理

<!-- 仅放涉及多页面或多对象联动的并发、事务与部分失败恢复；单动作失败写在页面操作里。无则删除本子节。 -->

- **[异常名称]**：[并发拦截、事务边界、部分失败保留状态与恢复方式。]

#### 3.1.2 [页面名称]

<!-- 立节判据：
1. 页面名称逐字采用 Design 名称；所有菜单功能（含汇总页、统计分析页、配置页、独立公共弹窗）一律平权立节，不因无状态机降格。
2. 默认 1 菜单页面 1 节，其专属弹窗/抽屉合并在本页节内；简单查看/编辑详情可与列表合并，重交互或分角色双视角详情（如审计方详情 vs 被审计方详情）独立成节。多个页面依次编号 `3.1.2`、`3.1.3`……，编号连续不得重复。
3. 严禁删减任何业务字段；仅豁免纯视觉样式、框架默认交互（如加载态骨架屏、无特殊逻辑的点击取消关窗）和底层技术实现。 -->

##### 页面基础规则

<!-- 本子节必留。`菜单路径`、`适用角色`、`可见数据范围` 三项所有页面必留（供 `prd-consistency-check.py` 结构评估与权限提取逐字定位）；`默认筛选`、`默认排序`、`分页`、`空状态` 四项仅列表、查询、汇总页必填，纯详情页或纯表单页不适用时直接省略，不得写无意义的“无”。判定标准：本页存在列表、表格、汇总合计行、统计图或可分页的批量结果，即视为列表/查询/汇总页，四项全写；只有单条信息展示或纯录入表单且无批量结果的，才可全部省略。 -->

- **菜单路径**：[菜单路径、进入入口与返回去向]
- **适用角色**：[本页允许进入的角色]
- **可见数据范围**：[本页可见数据范围、多人或跨组织隔离、越权直访表现]
- **默认筛选**：[列表/查询/汇总页必填：默认筛选条件，如默认当前月或当前季；纯详情/表单页省略]
- **默认排序**：[列表/查询/汇总页必填：默认排序字段与升降序、是否允许调整；纯详情/表单页省略]
- **分页**：[列表/查询/汇总页必填：遵循 2.4/3.1.1 全局默认分页，或写清特殊分页/不分页/跨页勾选；纯详情/表单页省略]
- **空状态**：[列表/查询/汇总页必填：遵循 2.4/3.1.1 全局默认空状态，或写清专属空状态文案；纯详情/表单页省略]

##### 字段规格

<!-- 按区块、页签、弹窗分别独立建表，不得多个页签混成一张表，不得漏掉任一页签或弹窗。字段全量保留；引用公共公式时在来源或计算口径列点名绑定规则名称，并写清本页展示精度。 -->

###### [区块名称（录入类，7 列）]

| 字段名 | 类型 | 必填 | 控件 | 默认值 | 来源 | 校验规则 |
|---|---|---|---|---|---|---|
| [字段名] | [文本≤50字 / 数值2位小数 / 枚举：A、B] | 是/否 | [下拉单选 / 新增可编、编辑只读] | [默认当前月 / 留空为不限] | [人工录入 / 字典 / 上游字段] | [联动与校验规则；空值处理] |

###### [区块名称（只读类，5 列）]

| 字段名 | 类型 | 来源 | 计算口径 | 展示规则 |
|---|---|---|---|---|
| [字段名] | [金额，2位小数，元] | [上游字段 / 公共规则名称] | [点名绑定公共规则，或写本页公式] | [千分位；空值显示“-”；条件显隐、跳转、排序说明] |

[若本页包含独有派生计算（如趋势图吨÷10000 转万吨、同比差值），在表下写清公式、分子分母、零分母与空值处理。]

##### 页面操作

<!-- 简单操作用 4 列简表；含多条校验、多状态分支、并发控制或跨对象回写的复杂写操作，每个操作独立 H6 小标题 + 固定单键清单，不得写成散文墙。 -->

| 操作名称 | 适用角色 | 校验 | 执行结果 |
|---|---|---|---|
| [查询 / 重置 / 查看 / 删除等] | [角色，以及显示或置灰的状态条件] | [校验规则；是否二次确认及文案要点] | [列表刷新、状态变化、提示与跳转去向] |

###### [复杂写操作名称，如：提交审核]

- **适用角色**：[允许的角色、业务状态、按钮显示或置灰条件]
- **输入**：[需填写的表单或弹窗字段清单]
- **校验**：[全部业务校验规则；含未保存离开提示时写清]
- **二次确认**：[是否弹窗确认及核心提示；无则写“无”]
- **成功结果**：[写入对象、目标状态、联动更新、本页与关联页刷新范围]
- **失败保留**：[校验失败或并发冲突时保留用户输入、保持原状态及提示要点]
- **后续去向**：[关闭弹窗 / 返回列表 / 停留本页，以及下一处理角色与环节]

##### 导入导出规格

<!-- 仅本页包含导入或导出时保留，无则整节删除；只有导入或只有导出时，只保留对应小块，不写无意义的“无”。存在导入或导出必须写全，禁止一句话带过。 -->

**导入**

- **工作表**：[Sheet 名称]
- **列顺序**：[完整列名顺序]
- **校验规则**：[必填、格式、唯一键、枚举校验]
- **更新策略**：[全量覆盖还是差异更新；部分失败允许成功行入库还是整批拦截回滚；错误清单返回方式]

**导出**

- **文件名**：[文件名模板，如 `门店季度账单_{服务区名称}_{年季}_{门店编号}`]
- **格式**：[文件格式，如 xlsx]
- **表头**：[表头结构；多表头或汇总行在此说明]
- **列顺序**：[按顺序列全全部导出列]
- **行排序**：[导出行排序规则]
- **精度**：[数值精度与单位]
- **空值**：[空值占位，留空或“-”]
- **导出范围**：[当前筛选全量还是当前页、条数上限]
- **状态限制**：[草稿状态或存在未保存修改时是否允许导出及拦截提示]

##### 验收场景

<!-- 本子节必留，验收表至少 1 行数据；不复述单动作已写明的普通失败。汇总页、图表页、导出、权限隔离同样必配验收场景。 -->

- **边界情形**：[列出本页特有的并发、空数据、零分母、越权直访、历史数据变更联动，以及各自兜底。]

| 场景 | 输入 | 预期输出 | 精度或判定 |
|---|---|---|---|
| [正常例 / 边界例 / 隔离例 / 导出例] | [带具体角色、状态或数值的输入] | [可复算的数值结果、导出内容或精确状态变化] | [小数精度、舍入方式或判定标准] |

- **待确认（按需，无则删除）**：
  1. 问题为[尚未闭合的高影响问题]。方案 A 为[A]，会影响[页面、状态、金额或测试预期]；方案 B 为[B]，会影响[对应结果]。当前未决时采用[保守行为]。
<!-- context:prd-template:end -->
~~~~

---

## 附录 B：逐文件改动清单（总计 27 个文件）

### B.1 规范层（15 个文件）

| # | 文件绝对路径 | 核心改动摘要 |
|---|---|---|
| 1 | `D:/work/ShitPM/templates/prd.md` | 替换为附录 A 新版无套娃骨架（`文档信息 → 总体说明 → 功能需求（模块公共规则 + 平权页面节）`） |
| 2 | `D:/work/ShitPM/references/prd-writing-rules.md` | 重写为合并结构写作规范：立节拆合判据、无页面后台规则落点、全局默认与单页例外分层、5 列只读 / 7 列录入纯单词列头字段表、简单 4 列操作表 + 复杂写动作固定单键清单、单节 `导入导出规格`、非列表页可省四键、显式点名绑定公共规则、不写清单白名单、无状态页必配验收、禁止“与/及/和”拼名硬规则 |
| 3 | `D:/work/ShitPM/references/prd-writing-examples.md` | 重写为 1 份新结构真实样板（含 `模块公共规则` + 1 个有状态复杂交互页 + 1 个无状态汇总导出页），同步更新 context marker |
| 4 | `D:/work/ShitPM/references/prd-scene-checklist.md` | 补齐无状态汇总/分析页、列表默认排序与例外分页、导入导出完整规格、多页签分表、账号隔离与授权撤销边界的自检项 |
| 5 | `D:/work/ShitPM/references/data-definition-rules.md` | 更新第 7 节（`:140`）章节分工表与表述规范，从过时“业务规则/功能说明/页面说明/验收标准”对齐到新结构 |
| 6 | `D:/work/ShitPM/references/verification-and-oracle.md` | 更新 `:162` 处“对象单元的验收场景”表述为对应页面节的验收场景 |
| 7 | `D:/work/ShitPM/skills/spm-prd/SKILL.md` | 更新 description、阶段 B/C 写作步骤与固定自检，加入“Design 已定义排序/分页/导出列/弹窗字段/计算口径/隔离边界零丢失”核对 |
| 8 | `D:/work/ShitPM/skills/spm-prd-review/SKILL.md` | 切换试读入口为 `模块公共规则 + 各平权页面节`，更新固定 P1/P2 判定（覆盖无状态页、导入导出、多页签混表、删减业务字段、数据隔离） |
| 9 | `D:/work/ShitPM/contracts/prd-review-checklist.md` | 重写读者任务试读与内容完整性检查表，废除旧对象单元槽位核对与对公共规则点名绑定的误判 |
| 10 | `D:/work/ShitPM/contracts/prd-writing.profile.json` | 升级为 `prd-page-centric-v3`，移除废弃句长/项长 metrics，清理 `forbidden_expressions` 中全部正常动作标签词（含 `成功结果：`、`后续去向：`、`失败结果：`、`失败与恢复：`）及加粗标签，保留空占位/模糊词/追溯词（含 `所属对象：`） |
| 11 | `D:/work/ShitPM/contracts/fix-propagation-rules.md` | 更新 `:50`“受影响对象单元的验收场景”表述为受影响模块公共规则及页面节验收场景 |
| 12 | `D:/work/ShitPM/contracts/metadata-anchor-rules.md` | 更新 `:126~136` 对 `prd-style-lint.py`（确定性硬检查）与 `prd-consistency-check.py`（新结构锚点）的职责描述 |
| 13 | `D:/work/ShitPM/USAGE.md` | 更新 `:129`、`:221~222`、`:314` 对 PRD 章节组织与两份检查脚本的说明 |
| 14 | `D:/work/ShitPM/skills/spm-fix/SKILL.md` | 更新 `:39`「并同步受影响对象单元的验收场景」为受影响模块公共规则与页面节验收场景（原计划漏列此消费者） |
| 15 | `D:/work/ShitPM/references/prd-glossary-format.md` | 将 H1 标题由「名词说明章节写法」改为「术语定义章节写法」，对齐模板 `2.5 术语定义` 章节命名 |

### B.2 实现层（2 个脚本 + 1 个清单 + 9 个测试，共 12 个文件）

| # | 文件绝对路径 | 核心改动摘要 |
|---|---|---|
| 16 | `D:/work/ShitPM/contracts/context-loading.manifest.json` | 更新 `prd-core`、`prd-writing-examples` 的 purpose 与 section ID（按 `D-7` 选 A 重命名为 `prd-writing-spec` / `prd-writing-sample`）及 marker 引用；`:130`/`:299` 已注册 `prd-writing-glossary`，仅改 `:170` purpose 为 `PRD 术语定义格式`、不新增 section |
| 17 | `D:/work/ShitPM/scripts/python/prd-style-lint.py` | 删除 `STYLE001/002/003/010/011/012/013/016` 并同步删除 `_PLACEHOLDER_EXCLUDED`（`:104`），将 `所属对象：` 加入 `_PLACEHOLDER_ERROR_TERMS`（`:107`）保持 `STYLE008` error 阻断（exit 1）；`STYLE004`（`:302`）补查 `^#{3,4}\s+(\d+(?:\.\d+)+)\s+` 重复编号；保留 `STYLE004/005/006/007/008/014/015`；`STYLE009` 降级为 warning；不新增 `STYLE017`~`STYLE019` |
| 18 | `D:/work/ShitPM/scripts/python/prd-consistency-check.py` | 替换 `:228~467` 结构评估并拆分 `:2694`（仅 `status="blocked"` 输出带 `structure_evaluation` 的 `blocked` + `deterministic_conflict` + exit 1，`module_scope_error` `:2681` 与 `unsupported_format` `:2608` 维持 `not_evaluated` + exit 0）；`--legacy` 仍走 `:2665` 读旧版 Design 实体并比对但不再豁免 PRD 结构评估；`extract_prd_pages`（`:684`，原 `:718`/`:730`/`:750`、`:2390`）新结构提取到页面即直接 `return pages` 并**整段删除 `:728~:835`**（旧 `页面清单` 映射路径、`:750` 全文扫表兜底、`:766~:835` 三条旧格式扫描，含 `:157`/`:240`/`:532`/`:700` 黑名单残留）；模块下 H4 必须匹配三段式编号 `^\d+\.\d+\.\d+\s+\S+` 否则 `blocked` 报行号；状态表提取（`:875`）；权限提取三联动（**删除** `_extract_perm_pairs_from_table` `:1132~1173`、`:1253` 调用、「策略 1」整段、`_extract_perm_pairs_from_list` `:1195`、`extract_prd_roles` 的 `:1287~1317` 旧矩阵方向与列表扫描段、`compare_permission_role_pairs` `:1344~1345` 失效的 `source != "page"` 分支；`extract_prd_permission_pages` `:1013` 删策略 1/2 改取页面节 `适用角色`、`extract_prd_permission_capabilities` `:1070` 改取 `核心能力` 列）+ `_split_design_roles`（`:2142`）只做确定性尾句号/空白剥离 + `全部适用角色` 比对期通配符处理；`:588` 增补 `计算口径`/`展示规则` 映射；字段表型判型放进结构评估函数（只查 `##### 字段规格` 下表格，表头逐列精确等于 7 列录入或 5 列只读全列，缺列/混列/列序错 `blocked` 报行号），`extract_prd_fields` 保持纯提取器 |
| 19 | `D:/work/ShitPM/scripts/python/test-prd-style-lint.py` | 移除已删除 8 条规则的旧用例，补充新结构单键清单/操作表不误报用例、剩余 7 条硬拦截回归用例，以及 `STYLE004` H3/H4 重复编号与 `STYLE008` `所属对象：` error（exit 1）断言 |
| 20 | `D:/work/ShitPM/scripts/python/test-prd-consistency-semantics.py` | 替换旧双轨夹具 PRD 为新结构夹具，验证模块公共规则 + 平权页面节 + 无状态汇总页 + 4 列属性型 `角色权限` 表三联动（`prd_roles_count > 0` 且角色名取自首列、`prd_permission_pages_count > 0`、能力输出取自 `核心能力` 列而非表头，且 `核心能力`/`隔离规则` 不被当页面名）+ 表头非录入非只读的字段表与不符三段式编号 `^\d+\.\d+\.\d+\s+\S+` 的 H4 均 `blocked` 报行号 + `_split_design_roles` 尾句号剥离与 `全部适用角色` 通配符比对 + 三条必留锚点各 1 个阻断 + `module_scope_error` 仍 `not_evaluated`/exit 0 + 1 个不误报用例 |
| 21 | `D:/work/ShitPM/scripts/python/test-prd-simplification.py` | 切换断言从旧对象单元规范到新合并规范（含 `:34`、`:36`、`:85`、`:101` 共 4 处 `prd-object-unit-*` → `prd-writing-*`、模板顺序、读写分型表、公共规则锚点、无状态页平权、一致性新结构识别） |
| 22 | `D:/work/ShitPM/scripts/python/test-context-loading.py` | 同步 `:129` 处 `prd-object-unit-*` → `prd-writing-*` 与装载断言 |
| 23 | `D:/work/ShitPM/scripts/python/test-design-index.py` | 同时更新 `VALID_PRD`（`:69`，用于 `:386`）与 `STANDARD_PRD`（`:87` 起）夹具 PRD 为新结构并验证与 `design-index` 对接无回归 |
| 24 | `D:/work/ShitPM/scripts/python/test-resource-integrity.py` | 间接消费者：核对 `:173` 对新版 `prd-writing.profile.json` 校验仍通过，必要时补充新结构完整性检查 |
| 25 | `D:/work/ShitPM/scripts/python/test-anti-hallucination.py` | 在 `T-4a` 同步改写 `prepare()` 与 `_inject_hallucinations()`（临时副本升为新结构，不动真实历史项目）——幻觉页面改为在模块下注入 H4 页面节、假角色改为注入页面节 `适用角色`，确保删掉旧粗体/旧矩阵提取路径后仍能准确检出 4 类预期幻觉 |
| 26 | `D:/work/ShitPM/scripts/python/test-phase7-scenarios.py` | 在 `T-4a` 将 Scenario A（`:121`）与 Scenario C（`:286`）内联旧 PRD 夹具改为新结构并验证端到端回归 exit 0 |
| 27 | `D:/work/ShitPM/scripts/python/test-shitpm-regression.py` | 间接消费者：运行全仓回归，验证脚本清单与一致性检查调用无回归 |

---

## 附录 C：2026-11-24 独立评审修订记录

> 本节记录评审后对计划文本的修改，供后续评审人对照。`D-7`（选 A）、`D-8`（选 B：`垃圾费管理`）已于 2026-11-24 由用户拍板，正文对应条目已从 `待确认` 改为 `已决策`。

| # | 原表述 | 问题 | 修订 |
|---|---|---|---|
| C-1 | 页面级权限锚点写作 `适用角色与可见数据范围` | 附录 A 实际写的是 `角色与数据范围`，提取器会抓空并复现 `P-6`；且两个锚点被拼进一个键名 | 拆为 `适用角色`、`可见数据范围` 两个条目。**本条原写的「旧名作为兼容别名」已被 `D-9` 取代，不得按此实现**：新结构只有 `适用角色`/`可见数据范围` 两个唯一键名，`角色与数据范围` 旧合并键不设兼容 |
| C-2 | `模块公共规则`「可选但推荐」 | 状态/权限锚点都在该子节内，删除后无回退锚点 | 改为必留，`角色权限` 表必须存在；仅 `核心状态流转` 等允许删除 |
| C-3 | F-4 判据要求 5/6 列表都抽「必填与枚举」 | 5 列只读表没有「必填」列，判据不可达（`prd-consistency-check.py:663`） | 改为按表型分条件，5 列不判必填 |
| C-4 | 删除 8 条规则后页面结构无任何确定性校验 | RC-1 的复发路径未关闭 | 新增 `STYLE017`~`STYLE019` 三条结构必填检查，只判标题/键存在与表行数（**后被 `C-17` 改为收口进 `prd-consistency-check.py`，本条只作历史记录，不得按此实现**） |
| C-5 | 附录 B「总计 24 个文件」「净增 11」 | 与实际清单不符 | 改为 26 个文件（B.1 14 + B.2 12） |
| C-6 | manifest 被同时列入规范层与实现层 | 三层归属不一致 | 统一归实现层（上下文装载契约），§1.2 从规范层移除 |
| C-7 | 测试影响写作「9 个直接引用」 | 只有 5 个直接、4 个间接；`prd-object-unit-*` 仅在 `test-context-loading.py:129` | 按直接/间接分别记录 |
| C-8 | 遗漏 `skills/spm-fix/SKILL.md:39` | 规范层消费者漏列 | 补入 B.1 第 14 项 |
| C-9 | 审计 PRD「1488 行零分页规则」 | 实为 1498 行，有 3 处列表排序但无分页/每页规则 | 按实测改写 |
| C-10 | 能源 PRD「漏写汇总页与规则 6」 | 页面节存在但正文仅一句话；规则 6 已有 1 条验收 | 改为「页面节存在但缺规则、字段表与验收」 |
| C-11 | `T-2` 命令缺项目根；`T-0` 无文件基线 | 判据不可执行、失败不可回滚 | 补 `--project-root`，T-0 增加快照与回滚步骤 |
| C-12 | 未说明区块层级调整对一致性脚本的影响 | 存在「一改层级就打断比对」的误判风险 | 补充已核实前提：页面/字段比对按名称而非层级（`:2308`） |
| C-13 | 章节、键名与表头允许用「X 与 Y」「X 及 Y」「X 和 Y」拼名 | 并列拼名把两件事压成一个名字，命名不稳定，锚点难以逐字引用（如「关闭检查与正式归档」「整改跟踪与销号」） | 章节名、模块名、页面名、状态名、环节名、固定键名与表头一律单词，按三步处理：能合并成一个词就合并（`角色权限与数据范围` → `角色权限`；`导入与导出规格` → `导入导出规格`；`菜单路径与入口` → `菜单路径`）；是两件事就拆成两节/两键/两列（`角色与数据范围` → `适用角色` + `可见数据范围`；`共用规则与跨页异常` → `跨页共用规则` + `跨页异常处理`）；只是并列枚举就用顿号（「关闭检查、正式归档」「整改跟踪、销号」） |
| C-14 | `D-7`、`D-8` 标注为待确认，正文多处写「待 D-8 拍板」「按 D-7 决策执行」 | 未决项阻塞 T-0 与 T-5，判据无具体目标 | `D-7` 定 A（manifest section ID 改为 `prd-writing-spec` / `prd-writing-sample`）；`D-8` 定 B（`D:/work/交投软件中心/智慧服务区/垃圾费管理`，试跑稿 `output/prd/prd.v2-trial.md`）；T-2/T-5/§9.3 的占位符全部替换为具体路径 |
| C-15 | 新版 `角色权限` 属性表仅修改标题锚点未改写表解析器 | `prd-consistency-check.py:1132~1173` 会把属性列表头（`核心能力`/`可见数据范围`/`隔离规则`）误当页面名生成假权限对 | F-4/T-3 明确处理 `_extract_perm_pairs_from_table`：**整函数删除**（详见 `C-37`），角色清单改用现成 `extract_prd_roles`，页面级 `(page, role)` 从各页面节 `适用角色` 提取。**本条原写的「模块 5 列属性表抽菜单入口」「保留旧矩阵表兼容」已被 `C-36`/`C-37` 取代，不得按此实现** |
| C-16 | 附录 A 录入表已拆为 7 列，正文多处仍写 `5~6 列 / 6 列录入表` 及旧含“与”表头 | 前后口径打架，执行者无所适从 | 经用户确认保留 7 列单词表头，全篇统一改为 `5 列只读 / 7 列录入` 并同步真实列头；F-4 补 `:588` `计算口径`/`展示规则` 列映射 |
| C-17 | 新增 `STYLE017`~`STYLE019` 到 lint，且附录 A 强制 `页面基础规则` 七键全写 | 与 `prd-consistency-check.py` 重复解析章节树；纯详情/表单页被迫刷 4 行无意义的“无” | 经用户确认取消 `STYLE017`~`STYLE019`，三条必留锚点统一收口至 `prd-consistency-check.py` 新结构评估；附录 A 改为仅强制 3 键，筛选/排序/分页/空状态仅列表/查询/汇总页必填 |
| C-18 | 计划自身 H1~H4 标题残留 15 处 `XX与XX`，且 `:137`/`D-6` 仍写“4 个子标题锚点” | 违背禁用“与/及/和”拼名约定，拆出 `跨页异常处理` 后子标题实际为 5 个 | 清除本计划所有 H1~H6 标题中的“与/及/和”，同步将模块公共规则子标题锚点更正为 5 个 |
| C-19 | T-5 判据写“多页签独立字段表、分析页” | `D-8` 选定的 `垃圾费管理` 不含这两类页面，判据不可达 | T-5 判据对齐 `垃圾费管理` 真实漏项，将多页签/分析页/双角色重交互详情预设为 §9.3 仍未验证项 |
| C-20 | `T-2` 验证命令缺参数；附录 A `导入导出规格` 要求缺项写“无” | `context-pack.py --pass module` 未给 `--module` 会装载失败（`--bundle-root` 本身有默认值 `ROOT`，显式写出只为可移植）；“导入：无”制造空壳 | 补全 `T-2` 完整命令参数；附录 A 改为只有一项时只保留对应小块 |
| C-21 | `:144` manifest 仍在规范层列、`:202` 留 D-7 犹豫口吻、附录 B `#25` 合并 2 文件、未注明工作区既有未提交文件 | 小口径未收口且回滚存在误伤风险 | 清理三处前后不一致并将附录 B 拆齐至 `#26`；T-0 与 §8 显式注明隔离工作区已有的 4 个 `spm-prototype-mark` 未提交文件 |
| C-22 | 存量三份旧结构 PRD 在 T-3 后会默认命中 `deterministic_conflict` + 退出码 1，且 `--legacy` 现状（`:2675`）会跳过结构检查 | 计划同时写「保留 `--legacy` 消费契约不变」与 §10 `O-3` 不动历史 PRD，两者冲突；三个项目一跑检查即报错 | 新增 `D-9` 选 B（不设旧结构兼容）：`--legacy` 只保留「未结构化 Design 诊断」用途，不再豁免 PRD 结构评估；`O-3` 补注改写前先按新 skill 处理兼容性 |
| C-23 | 附录 A 只说「列表/查询/汇总页必填四项」但未给判定标准 | 作者自行认定纯详情页即省略，省掉的正是 P-3 丢掉的分页与排序 | 附录 A 注释补判定：存在列表、表格、汇总合计行、统计图或可分页批量结果即视为列表/查询/汇总页 |
| C-24 | `T-4` 同时承担 consistency 夹具（约 70 处）与 lint/simplification 断言（约 80 处），是全计划最重且最易混因的一步 | 失败时无法判断是提取器缺陷还是测试预期过时，容易整体返工 | 拆为 `T-4a`（consistency 语义夹具与新增能力用例，失败退回 T-3）与 `T-4b`（其余旧断言改写与全量 9 脚本回归） |
| C-25 | `:205` 仍写「保留 `--legacy` 模式与 `--allow-no-prd` 契约不变」，`:391` 误写「改为跳过 Design 侧结构比对」；`test-design-index.py` 漏改 `VALID_PRD`（`:69`），`test-phase7-scenarios.py` 与 `test-anti-hallucination.py` 误归为免改间接消费者 | 与 `D-9` 矛盾，且 `T-4a`/`T-4b` 实跑时 3 个测试会直接失败并误触发 `:427` 停机条件 | 更正 `:205`/`:391` 为「`--legacy` 仍走 `:2665` 读取旧版 Design 实体并比对，但不再豁免 PRD 结构评估」；9 个测试改标为 7 个需改夹具或断言 + 2 个间接消费者；在 `T-4a`/`T-4b`/§8/附录 B 补齐 3 个测试改造方案并区分计划内夹具升级与非预期回归 |
| C-26 | 新版删掉 `页面清单` 后，`extract_prd_pages`（`:730`）跌入 `:750` 全文扫表兜底 | `:754` 命中属性表 `菜单入口` 列的「入口」，把全部菜单路径误抽为幻觉页面导致 exit 1 | 在 §1.1/§4.2/`T-3`/`F-4`/附录 B 明确：新结构已从页面节提取到页面即直接 `return pages`。**本条原写的「在旧兜底排除 5 列属性表」已由 `C-38` 取代**——`D-9` 选 B 后该段不可达，整段删除，不得用加排除条件的方式保留死代码 |
| C-27 | 权限提取漏改 3 处联动及 Design 脏角色清洗（`extract_prd_permission_pages` `:1013`、`extract_prd_permission_capabilities` `:1070`、`_split_design_roles` `:2142`） | `:2974` 开启 `both_sides_extracted` 后会因 `prd_perm_pages` 空集把全页判为 `permissions.missing`（`prd_permission_pages_count=0`）；能力列表混入 5 列属性表头；`垃圾费管理` Design 脏角色（尾句号、`全部适用角色`、长句尾噪）在 `T-5` 引爆假冲突 | 在 §1.1/§4.2/`T-3`/`T-4a`/`F-4`/附录 B 补全 3 处函数联动、Design 脏角色清洗规则与对应回归用例 |
| C-28 | `prd-consistency-check.py:2694` 统一走 `build_structure_not_evaluated_report`（exit 0），未拆开 `blocked` 与 `module_scope_error`/`unsupported_format` | 整支改 exit 1 会破坏 `module_scope_error`（`:2681`，受 `test-prd-consistency-semantics.py:1166` 断言约束）与 `unsupported_format`（`:2608`） | 在 §4.1/§4.2/`T-3`/`T-4a`/`F-4`/附录 B 明确拆分 `:2694`：仅 `status="blocked"` 输出带 `structure_evaluation` 的 `blocked` + `deterministic_conflict` + exit 1，其余两类维持 `not_evaluated` + exit 0 |
| C-29 | 三处事实与配套规范未收口：`prd-object-unit-*` 另在 `test-prd-simplification.py:34`/`:36`/`:85`/`:101` 有 4 处；附录 A `:491` 写 `（生成人）` 与 `prd-versioning.md:21` 不一致且漏同步 `references/prd-glossary-format.md` 与 `manifest:170`；工作区无关未提交文件实为 5 个（漏 `scripts/python/prototype-mark-notes.py`） | 计数、路径与 `writing` pass 配套规范失真 | 更正 `prd-object-unit-*` 分布；附录 A `:491` 改为 `[修订人，按 prd-versioning 填写]`；`references/prd-glossary-format.md` 纳入附录 B.1 第 15 项并同步 `manifest:170`；全篇规范文件数更新为 15、总文件数更新为 27（B.2 重编为 `#16`~`#27`）；工作区无关未提交文件数更新为 5 个 |
| C-30 | `F-3` 删除 `STYLE001` 时未清理 `_PLACEHOLDER_EXCLUDED`（`:104`），且 `prd-writing.profile.json` 动作标签词清理清单漏列 `成功结果：`、`后续去向：`、`失败结果：`、`失败与恢复：` | 残留排除集合或残留动作标签词会导致 `STYLE008` 行为漂移或误伤复杂写操作清单 | 在 `T-3`/`F-3`/附录 B 明确移除全部正常动作标签词并同步删除 `_PLACEHOLDER_EXCLUDED`，保留 `所属对象：` 在 `STYLE008` 生效 |
| C-31 | 附录 A `:572` 规定页面编号连续不得重复，但 `STYLE004`（`:302`）只查粗体与 HTML 注释 ID，未覆盖 H3/H4 标题编号 | H3/H4 重复编号缺少确定性检查 | 在 §4.2/`T-3`/`T-4b`/`F-3`/附录 B 补明 `STYLE004` 扩展查重 `^#{3,4}\s+(\d+(?:\.\d+)+)\s+` 重复编号 |
| C-32 | `C-27` 在 `_split_design_roles`（`:2142`）引入「过滤『全部适用角色』与长句尾噪」 | 与函数「确定性切分，不做语义清洗」契约及本仓删启发式方向相悖；`全部适用角色` 属 Design 通配语义且已有 `:3011` `design_suspicious_roles` 标记；`垃圾费管理.md:415` 长句碎片只落在 Design 侧 `possible_omission`（exit 0） | 收回长句启发式过滤（留待 `T-5` 试跑按证据决定）；`_split_design_roles` 仅做确定性 `strip()` 去空白与尾句号 `。`；`全部适用角色` 保留原样并在权限/角色比对期按通配符处理 |
| C-33 | `C-30` 删除 `STYLE001` 与 `_PLACEHOLDER_EXCLUDED`（`:104`）后未把 `所属对象：` 加入 `_PLACEHOLDER_ERROR_TERMS`（`:107`） | `所属对象：` 落入 `STYLE008` 后会由原本的 `STYLE001` error（exit 1）静默降级为 warning（exit 0） | 在 §4.2/`T-3`/`T-4b`/`F-3`/附录 B 明确将 `所属对象：` 加入 `_PLACEHOLDER_ERROR_TERMS`（`:107`），并在 `test-prd-style-lint.py` 断言其报 `STYLE008` error（exit 1） |
| C-34 | 正文与附录多处写作 `extract_prd_pages（:730）` | 函数定义实际在 `:684`，`:730` 是「页面清单」章节范围查找行 | 统一更正为 `extract_prd_pages（:684）`，并明确标注 `:730` 为页面清单查找行、`:750` 为旧兜底行 |
| C-35 | `F-5` 与附录 B `#16` 未显式注明 `prd-writing-glossary` 已在 `manifest` 注册 | 执行时可能误在 `manifest` 新增第二个 glossary section 导致重复注册 | 明确注明 `:130` pack 与 `:299` section 已注册 `prd-writing-glossary`，仅改 `:170` `purpose` 为 `PRD 术语定义格式`、不新增 section |
| C-36 | 新版 `角色权限` 表设了 `菜单入口` 列，与页面节 `菜单路径` 重复表达同一事实 | 同一菜单挂载写两处必然漂移，且 `prd-consistency-check.py` 对 `菜单`/`可见数据范围`/`核心能力`/`隔离规则` 四个表头 0 个消费者（`grep` 实测），列再多也无人校验，属新造空槽位 | 表改为固定 4 列 `角色/核心能力/可见数据范围/隔离规则`；菜单挂载只写在页面节 `菜单路径`；同步 §4.1 锚点①、§4.2、`T-3`、`F-4`、附录 A/B |
| C-37 | `_extract_perm_pairs_from_table` 保留 `:1147` `is_row_role`、`:1148` `is_row_object` 两套旧二维矩阵分支 | `D-9` 选 B 已定不兼容旧结构，保留两套表头方向等于把永不触发的分支留在权限提取最热路径上，后续改动谁都不敢删；且 4 列属性表本就没有 page×role 矩阵，该函数的输出在 `compare_permission_role_pairs`（`:1344~1345`）里早被 `source != "page"` 过滤掉，属纯事实噪声 | 整函数删除（`:1132~1173`）+ 删除 `:1253` 唯一调用与「策略 1」整段 + 删除 `:1344~1345` 失效分支；角色清单由现成的 `extract_prd_roles`（`:1280~1286` 首列取 `row[0]`）承担，能力由 `extract_prd_permission_capabilities`（`:1070`）改取 `核心能力` 列承担，页面级 `(page, role)` 由页面节 `适用角色` 承担——净删约 45 行，不新增函数 |
| C-38 | `extract_prd_pages` 对旧 `:728~:764` 只加「排除 5 列属性表」条件 | `D-9` 选 B 后新模板无 `页面清单` 章节，该映射路径与 `:750` 全文扫表兜底永不可达；用加排除条件的方式留住即长期死代码，且 `:754` 的「入口」匹配逻辑继续潜藏 | **本条删除范围已被 `C-43` 取代**：`extract_prd_pages` 整段删到 `:835`（含 `:766~:835` 三条旧格式扫描与 `:768` 的 `页面清单` 候选章节），同步清理 `页面清单` 在章节黑名单 `:157`/`:240`/`:532`/`:700` 的残留；`T-3` 判据要求 `grep 页面清单` 返回 0 行 |
| C-39 | 字段表按列数判型（5 列只读 / 7 列录入），且模块下 H4 无编号约束 | 列数判型会把缺一列的 7 列录入表静默降级成 5 列只读，`required_missing` 直接漏判；无编号约束时 `#### 待确认` 一类误写标题会被当成页面抽进比对 | 字段表型判型见 `C-42`（本条原写的「含任一词」宽松判型已被取代，不得按此实现，判据只保留 `C-42` 一处）；模块下除 `模块公共规则` 外的 H4 必须匹配三段式编号 `^\d+\.\d+\.\d+\s+\S+`，否则 `blocked` 报行号 |
| C-41 | `extract_prd_roles`（`:1261`）保留 `:1287~1292` 旧矩阵方向分支与 `:1294~1317` 列表扫描段，权限提取只删了表格函数 | 新结构 `角色权限` 是 H5 固定 4 列表、页面级角色在页面节 `适用角色`；`D-9` 选 B 后旧矩阵分支永不命中，而列表扫描会把附录 A `:550` 要求补写的「多角色叠加、越权直访」说明（写成 `- **多角色叠加**：…`）当作角色名 → 假 `hallucinated` → exit 1 | `extract_prd_roles` 只保留 4 列属性表首列取 `row[0]`；`_extract_perm_pairs_from_list`（`:1195`）及其调用一并删除；`extract_prd_permission_pages`（`:1013`）删除 `:1036~1047` 策略 1 与 `:1049~1065` 策略 2，改为从页面节 `适用角色` 收集；`_find_prd_permission_ranges`（`:1113`）收敛为只匹配 `角色权限`。净再删约 85 行 |
| C-42 | `C-39` 写「表头含 `必填`/`控件`/`校验规则` 任一即 7 列录入型」 | 缺 `必填` 列的 6 列表（字段名/类型/控件/默认值/来源/校验规则）仍命中 `控件` 被放行，`required_missing` 静默漏判；`extract_prd_fields`（`:578`/`:584`）扫全文所有含「字段」的表且返回 `list`，无法签出 `blocked`（`evaluate_prd_object_structure` `:351` 只收 `headings`） | 判型移入结构评估、只查 `##### 字段规格` 下表格，表头逐列精确等于两套标准之一，缺列/混列/列序错一律 `blocked` 报行号；评估函数签名扩为接收 `tables`；`extract_prd_fields` 保持纯提取器 |
| C-43 | `C-38` 只删到 `:764` | `extract_prd_pages` 的 `:766~835` 仍是旧格式扫描（`:768` 候选章节含 `页面清单`、`:771` 粗体块、`:774` `page-N`、`:775` `### N.N`、`:810` 终端标识猜测），`D-9` 选 B 后全不可达，且 `:768` 会让 `T-3` 自己的 `grep 页面清单` 判据失败；`test-anti-hallucination.py` `:66~69` 直接调提取器、`:192~196` 注入粗体块幻觉页面、`:203~207` 注入矩阵行幻觉权限页，只套新外壳会检不出 | `extract_prd_pages` 从 `:728` 整段删到 `:835`（函数缩到约 25 行）；`T-4a` 同步改 `prepare()` 与 `_inject_hallucinations()`：夹具换新结构副本，幻觉页面改注入模块下 H4 页面节，幻觉权限页改注入页面节 `适用角色` 的假角色 |
| C-44 | `C-39` 要求模块下 H4 匹配 `3.N.M 页面名` | 硬编码 `3.` 与仓库既有口径冲突：`prd-style-lint.py` STYLE014（`:700`）/STYLE015（`:744`）docstring 明写「只约束编号层级，不依赖具体章节号」「任意合法章节号均可」，`## 4. 功能需求 → #### 4.1.2 页面名` 会被误 `blocked` | 改为校验三段式编号 `^\d+\.\d+\.\d+\s+\S+` 并排除 `模块公共规则`，不锁死章节号 |
| C-40 | 删除矩阵提取后，新结构 PRD 侧不再有「禁止/允许」极性来源 | `compare_permission_polarity`（`:1770`）对 PRD 只拿得到 `适用角色` 推出的隐式「允许」，矩阵单元格里的禁止标记不存在了，越权禁止类冲突失去确定性证据 | 记为 `D-1` 选 A 的显式代价，不改脚本：极性比对在新结构下只覆盖列表格式条目，越权边界交 `spm-prd` 自检与 `spm-prd-review` 试读；若 `T-5` 试跑出现越权漏判，再评估是否在 `隔离规则` 列引入固定标记 |

评审同时核实、无需修改的两点：
- `prd-style-lint.py` 只在有 `error` 时 `sys.exit(1)`（`:1000~1002`），`STYLE009` 降 warning 不影响「lint 退出 0」判据。
- `D-8` 候选 A 的证据成立（能源 `油站经营数据` Design 规则 9 有 10 条导出列规格，`:255` 规定模板下载只导已授权且启用的油站），但用户 2026-11-24 选 B（`垃圾费管理`），A 保留为后续抽检备选。

记录一处保留判断：删除 `STYLE013`/`STYLE016` 后不再有任何段长上限，散文墙复发只靠模板结构与 `spm-prd-review` 试读兜底。若后续真实产物仍出现长段落堆积，再单独评估是否恢复一条宽松的段长上限。

记录第二处保留判断：`C-17` 把闸门收到三个锚点后，列表页的 `默认筛选`/`默认排序`/`分页`/`空状态` 四项不再有任何确定性检查，只剩模板提示与 `spm-prd-review` 试读。这类漏写（P-3 的复发形态）由 `T-5` 在 `垃圾费管理` 的 5 个列表页上实测暴露，脚本本身不拦。若试跑仍漏，再评估是否把「列表页缺四项」降级记为 `possible_omission`（不阻断）。
