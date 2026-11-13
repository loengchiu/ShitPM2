# ShitPM 确定层与语义层职责边界重构迭代计划

> 日期：2026-11-01
> 状态：待执行
> 决策人：产品负责人（梁超）
> 执行人：用户另行指定的 AI（新开会话执行与验收）
> 依据：用户指令（评估 `https://github.com/weibaohui/skills/tree/main` 代码整洁与重构规则在 ShitPM 中的适用性并制定优化计划）；旁支会话 `01a196d0-d190-7c91-b4ed-fbe45276c8e2` 独立审阅意见；`D:/work/ShitPM/AGENTS.md`；`D:/work/ShitPM/USAGE.md`；`D:/work/ShitPM/docs/iteration-plan-template.md`；2026-11-01 对 `D:/work/ShitPM`（HEAD `bcc3cf5`）的实测取证；用户 2026-11-01 确认采用推荐方案（`D-1=A`、`D-2=A`）
> 关联执行报告：`D:/work/ShitPM/docs/reports/2026-11-01-deterministic-semantic-boundary-cleanup-acceptance.md`（执行时新建，计划与执行记录分开保存）

本文件是执行基线，不是执行报告。ShitPM 是由确定层（Python 脚本、JSON Schema、文件指纹、退出码）与语义层（Skill、Reference、Contract 由 LLM 执行）共同组成的双层程序。本轮借鉴《代码整洁之道》与《重构》的目标是切清两层职责边界、降低执行方差与误报噪声，而不是追求形式化的类拆分、设计模式套用或目录搬家。

## 1. 当前状态与执行边界

### 1.1 当前状态

- **当前已确认事实**：
  - 仓库 `D:/work/ShitPM` 当前位于 `main` 分支，HEAD 为 `bcc3cf5`（`feat(bundle): design 建模与 PRD 对象单元重构、align 写作及上下文装载同步`），`git status --short` 为空（来源：2026-11-01 命令实测）。
  - 全量测试 `pytest scripts/python -q` 实测结果为 **87 passed, 1 failed**（36.46s）；唯一基线失败为 `D:/work/ShitPM/scripts/python/test-anti-hallucination.py:319`（预期检出 4 类注入幻觉，实测检出 `0/4`，退出码 1）（来源：2026-11-01 命令实测）。
  - `D:/work/ShitPM/scripts/python/prd-consistency-check.py` 当前共 **3120 行**、72 个顶层函数，其中 `main()` 单函数达 **666 行**（第 2451 至 3116 行），同时承载 verified `design-index` 主路径与 `legacy-stage-prep` 回退路径（来源：AST 与行号实测）。
  - `D:/work/ShitPM/scripts/python/stage-prep.py` 共 **1120 行**，文件头标注 `legacy compatibility`；检索全量 10 个 `D:/work/ShitPM/skills/*/SKILL.md` 的主动调用次数为 **0**，但在 `prd-consistency-check.py:2408`、`test-shitpm-regression.py:98`、`test-prd-consistency-semantics.py`、`test-phase7-scenarios.py`、`test-anti-hallucination.py` 中仍存在物理或测试耦合（来源：`rg` 与 AST 依赖扫描）。
  - 现行 PRD 权威规范 `D:/work/ShitPM/references/prd-writing-rules.md`（第 45、53、66 至 70 行）已明确规定对象单元使用六列“状态迁移表”（状态、动作、角色、条件、下一状态、失败保留）表达状态，但 `prd-consistency-check.py`（第 53 至 68、952 至 983 行）仍写死旧版假设“PRD 写作规则禁止把状态表写进正文，要求状态用自然语言表达”。
  - `D:/work/ShitPM/skills/spm-fix/SKILL.md` 第 16 行内联复述 PRD 格式时写为“页面用 `###### 页面名称`”，与权威模板 `D:/work/ShitPM/templates/prd.md` 第 123 至 127 行（`#### 4.1.4 页面功能` → `##### 页面名称` → `###### 区块名称`）直接冲突。
  - `D:/work/ShitPM/scripts/python/stage-context.py`（500 行）实测为纯只读查询；`D:/work/ShitPM/scripts/python/context-pack.py`（531 行）写入 `.workflow/runtime/context/` 运行记录属于其显式命令契约，不存在 CQS 缺陷。
- **当前已观察到的表象**：
  - 基线防幻觉回归 `test-anti-hallucination.py` 已处于红灯失效状态（检出 `0/4`）。
  - 对智慧停车区对象单元试点稿 `D:/work/ShitPM/.tmp/prd-object-unit/parking/pilot.md` 运行 `prd-consistency-check.py`，正式字段 `上/下行` 被切碎为 `上` 与 `下行` 两条伪变体告警。
  - 对租金清分对象单元试点稿 `D:/work/ShitPM/.tmp/prd-object-unit/rent/pilot.md` 运行 `prd-consistency-check.py`，15 个已匹配状态全部来自结构化表，散文状态正则（`state_via_prose`）有效贡献为 0，但全文箭头回退扫描与双字公共子串启发式仍在制造误拦或漏放隐患。
  - 若按 `spm-fix/SKILL.md` 第 16 行修补 PRD 页面，会直接触发标题跳级（H4→H6）并导致页面从一致性检查提取结果中消失。
- **当前尚未确认的事项**：
  - 无阻塞决策项（`D-1=A`、`D-2=A` 已于 2026-11-01 由用户确认，详见 §5）。
  - 待执行验证项：收紧未知字段通用后缀豁免规则后，在真实试点稿上的变体识别与幻觉检出表现需在 T-4 与 T-7 实测核对。
- **本轮目标**：
  - 让确定层脚本只对结构化确定事实负责（同输入同输出、主路径零 `stage-prep.py` 依赖、消除散文猜测误报与基线防幻觉失效），让语义层判断归位至 `spm-prd-review`，收敛已发生冲突的跨文件规则源，并在接口稳定后拆解 `prd-consistency-check.py` 的超长过程式入口。

### 1.2 执行边界

- **本轮范围**：
  - 规范与文档：`D:/work/ShitPM/skills/spm-fix/SKILL.md`、`D:/work/ShitPM/skills/spm-prd-review/SKILL.md`、`D:/work/ShitPM/contracts/prd-review-checklist.md`、`D:/work/ShitPM/USAGE.md`。
  - 确定性脚本：`D:/work/ShitPM/scripts/python/prd-consistency-check.py`、`D:/work/ShitPM/scripts/python/shared_md.py`。
  - 回归测试：`D:/work/ShitPM/scripts/python/test-anti-hallucination.py`、`D:/work/ShitPM/scripts/python/test-prd-consistency-semantics.py`、`D:/work/ShitPM/scripts/python/test-phase7-scenarios.py`、`D:/work/ShitPM/scripts/python/test-shitpm-regression.py`。
- **本轮不修改**：
  - 任何真实业务项目目录（包括但不限于 `D:/work/交投软件中心/智慧服务区/租金清分`、`D:/work/交投软件中心/智慧服务区/智慧停车区`、`D:/work/交投软件中心/设备租赁`、`D:/work/交投软件中心/审计系统`、`D:/work/交投软件中心/养护平台`）；真实项目材料仅允许只读读取或复制到 `D:/work/ShitPM/.tmp/` 隔离目录回放。
  - 不新增面向用户的检查脚本、不新增 JSON Schema、不新建多文件 Python 包目录。
  - 不修改 `stage-context.py`、`context-pack.py`、`design-set.py`、`shitpm-host.py`、`prototype-shared-guard.py`、`prototype-source-check.py`；不删除 `stage-prep.py` 与 `contracts/metadata-anchor-rules.md`（按 `D-1=A` 冻结为仅 `--legacy` 显式兼容资产）。
  - 不将 `weibaohui/skills` 的 `code-refactor` 或 `design-patterns` 安装进 ShitPM 运行时资源。
- **允许修改的层**：
  - 规范层、实现层；产物层仅在 `D:/work/ShitPM/.tmp/` 隔离目录生成回放对照证据与 `D:/work/ShitPM/docs/reports/` 验收报告，不改写业务项目正式产物。
- **执行前置条件**：
  - 执行前运行 `git -C D:/work/ShitPM status --short` 核对工作树状态；若存在非本计划未提交改动，先记录路径与哈希，严禁覆盖或重置。
  - `D-1=A`、`D-2=A` 已获用户确认，可直接从 T-0 连续执行至 T-7。
- **不可逆动作**：
  - 无。严禁在未获用户另行明确指令前执行 `git commit` 或 `git push`。

## 2. 表象 → 根因映射

| ID | 表象 | 级别 | 根因 ID | 根因所在层 | 复现证据 | 同根因的其他表象 | 当前判断 |
|---|---|---|---|---|---|---|---|
| P-1 | `pytest scripts/python/test-anti-hallucination.py` 基线失败，4 类注入幻觉检出数为 `0/4` | P0 | RC-1 | 实现层 | `D:/work/ShitPM/scripts/python/test-anti-hallucination.py:239,319`；`prd-consistency-check.py:2504,2614-2629` | P-2 | 已确认 |
| P-2 | 未传 `--legacy` 时，`prd-consistency-check.py` 遇到 `_is_unsupported_format` 仍静默回退调用 `stage-prep.py`，且在 `indexed_active=True` 时仍重读全项目全部原始 Design Markdown | P1 | RC-1 | 实现层 | `D:/work/ShitPM/scripts/python/prd-consistency-check.py:1988-1996,2414-2429,2568-2577,2762` | P-1 | 已确认 |
| P-3 | `prd-consistency-check.py` 仍按已废止的“PRD 禁放状态表”假设维护散文状态正则，且无状态表时全文逐行扫 `→`/`->` 直接送入 `deterministic_conflicts`（退出码 1） | P1 | RC-2 | 实现层 | `D:/work/ShitPM/scripts/python/prd-consistency-check.py:53-68,831-983,2753-2814`；对照 `references/prd-writing-rules.md:45,53,66-70` | P-4 | 已确认 |
| P-4 | 智慧停车区试点稿正式字段 `上/下行` 被拆碎为 `上`、`下行` 伪变体；同时双字公共子串（bigram）规则把含“时间/名称/状态/金额”的未知幻觉字段一律免除硬阻断 | P1 | RC-2 | 实现层 | `D:/work/ShitPM/scripts/python/prd-consistency-check.py:49,95,2269-2290`；`parking/pilot.md` 实测输出 | P-3 | 已确认 |
| P-5 | `stage-prep.py`（1120 行）在 10 个 Skill 中零调用，但主检查脚本与 4 个测试套件仍耦合其内部函数或旧表格式夹具 | P1 | RC-3 | 实现层 | `D:/work/ShitPM/scripts/python/stage-prep.py:1-25`；`test-prd-consistency-semantics.py:35-56`；`test-shitpm-regression.py:98` | P-1, P-2 | 已确认 |
| P-6 | `skills/spm-fix/SKILL.md` 第 16 行要求页面标题用 `###### 页面名称` 并附终端后缀规则，与 `templates/prd.md`（`##### 页面名称`）和 `prd-writing-rules.md`（逐字采用 Design 名称）相反 | P1 | RC-4 | 规范层 | `D:/work/ShitPM/skills/spm-fix/SKILL.md:16`；`templates/prd.md:123-127`；`references/prd-writing-rules.md:77`；`prd-consistency-check.py:697` | P-7 | 已确认 |
| P-7 | `spm-fix/SKILL.md` 与 `USAGE.md` 中 `prd-consistency-check.py` 调用参数及输出分类描述与脚本现行契约不一致 | P2 | RC-4 | 规范层 | `D:/work/ShitPM/skills/spm-fix/SKILL.md:38`；`D:/work/ShitPM/USAGE.md:271,306` | P-6 | 已确认 |
| P-8 | `prd-consistency-check.py` 单文件 3120 行、`main()` 666 行，代码块剥离、标题区间切片与空占位归一化在多脚本重复维护 | P2 | RC-5 | 实现层 | `D:/work/ShitPM/scripts/python/prd-consistency-check.py:2451-3116`；`shared_md.py`；`design-index.py` | — | 已确认 |

## 3. 根因证据

### RC-1｜确定层主路径与旧版兼容路径在单一过程式入口内交织，缺少统一 `DesignFacts` 事实边界

- **根因描述**：`prd-consistency-check.py` 的 `main()`（第 2451 至 3116 行）未把“Design 事实加载”抽象为统一内存结构，而是在同一长流程中穿插 `indexed_active`、`is_explicit_legacy`、`module_scope_error`、`evaluate_prd_object_structure` 四个正交条件分支，导致新旧门禁互相串扰、模块过滤边界失效。
- **复现步骤**：
  1. 在 `D:/work/ShitPM` 执行 `python scripts/python/test-anti-hallucination.py`。
  2. 检查 `D:/work/ShitPM/scripts/python/prd-consistency-check.py` 第 2504 行、第 2568 至 2577 行、第 2614 至 2629 行、第 2762 行。
- **复现结果**：
  - `test-anti-hallucination.py:239` 传入 `--legacy` 检查 10 模块历史审计 PRD，但 `prd-consistency-check.py:2504` 先命中 `len(module_ranges) > 1` 置 `module_scope_error`，并在第 2615 行因 `structure_evaluation["status"] != "evaluated"` 直接输出 `not_evaluated` 并 `sys.exit(0)`，4 类预期幻觉检出 `0/4`。
  - 未传 `--legacy` 时，第 2568 行遇到 `_is_unsupported_format` 静默切回 `legacy-stage-prep`；即使 `indexed_active=True`，第 2762 行仍调用 `_design_enum_state_values(project_root)` → `_read_design_set_text(project_root)`，忽略 `--module` 参数重读全仓所有正式 Design Markdown。
- **为什么不是表象级补丁**：如果不建立统一 `DesignFacts` 接口并切断主路径对原始 Design 文本和 `stage-prep.py` 的旁路读取，单独修一个 `if not is_explicit_legacy` 仍会在枚举状态、模块边界和格式异常时再次串路。
- **现有机制为什么没解决**：`test-prd-consistency-semantics.py` 的内联 `DESIGN` 夹具（第 35 至 56 行）实际是无四级页面标题的旧表格式，长期走第 2568 行静默降级分支通过测试；而 `test-shitpm-regression.py` 的 `DIRECT_REGRESSION_SCRIPTS`（第 30 至 35 行）未纳入 `test-anti-hallucination.py`。
- **证据边界**：
  - **已证明**：`--legacy` 被新对象单元结构检查短路，且 `indexed_active` 主路径存在 `_read_design_set_text` 跨模块旁路读取。
  - **仅推断**：无。
  - **待验证**：统一为 `DesignFacts` 后，所有现有当前格式与 legacy 用例的字段输出兼容性（在 T-3 验证）。

### RC-2｜确定性脚本内嵌已废止的 PRD 规则假设，并用脆弱正则/启发式越界替代语义审查

- **根因描述**：脚本层未随 `bcc3cf5` 的 PRD 对象单元重构同步更新状态载体假设，继续用散文句式正则、全文箭头扫描、无条件斜杠切词和全模块双字公共子串（bigram）猜测业务语义，违反 ShitPM“程序只处理确定性问题，不得替代业务判断”的仓库原则。
- **复现步骤**：
  1. 对照 `D:/work/ShitPM/references/prd-writing-rules.md` 第 45、53、66 至 70 行与 `D:/work/ShitPM/scripts/python/prd-consistency-check.py` 第 49、53 至 68、831 至 983、2269 至 2290 行。
  2. 将 `D:/work/ShitPM/.tmp/prd-object-unit/rent/pilot.md` 与 `parking/pilot.md` 经 stdin 输入 `prd-consistency-check.py` 观察 JSON 输出。
- **复现结果**：
  - `rent/pilot.md` 中 `matched_count=15` 全部来自结构化表，`state_via_prose=[]`；而一旦某对象无状态表但正文中出现 `订单提交 → 扣减库存` 或 `分 -> 元`，`extract_prd_states` 第 934 至 948 行全文箭头扫描会将其提取为确定性状态并触发 `deterministic_conflict`（退出码 1）。
  - `parking/pilot.md` 中正式字段 `上/下行` 被 `_FIELD_SPLIT_RE` 拆成 `上` 和 `下行`；同时第 2269 至 2284 行只要未知字段与模块内任一字段共享任意 2 字子串（如“时间”“名称”“金额”），就一律归入 `name_variant`（退出码 0），吞掉真实幻觉字段。
- **为什么不是表象级补丁**：靠追加 `_NL_STATE_PAREN_EXCLUDE` 或 UI 动词黑名单无法穷举中文自然语言表达；每补一个排除词都会制造新的漏报或误报。
- **现有机制为什么没解决**：缺少“确定性硬错误 / 可能遗漏提示 / 交 `spm-prd-review` 语义试读”的三级准入标尺，脚本试图独自兜底自然语言一致性。
- **证据边界**：
  - **已证明**：现行合规 PRD 已使用状态迁移表与字段表承载确定性状态/字段，`parking/pilot.md` 与 `rent/pilot.md` 已复现切词噪声与散文正则零收益。
  - **仅推断**：无。
  - **待验证**：收紧字段变体判据后，在真实试点稿上是否既能保留合法命名微调提示，又能检出带通用后缀的注入幻觉字段（在 T-2、T-4、T-7 验证）。

### RC-3｜`stage-prep.py` 的废弃声明未落实到依赖隔离与测试分层

- **根因描述**：`stage-prep.py` 在架构上已退出主流程，但既未封装为唯一显式兼容入口，也未从主测试夹具剥离，导致 1120 行旧代码继续充当 `prd-consistency-check.py` 与语义测试套件的隐式底座。
- **复现步骤**：
  1. 执行 `rg -n "stage-prep|stage_prep" D:/work/ShitPM/skills D:/work/ShitPM/contracts D:/work/ShitPM/scripts/python`。
  2. 检查 `D:/work/ShitPM/scripts/python/test-prd-consistency-semantics.py` 第 35 至 56 行 `DESIGN` 常量结构。
- **复现结果**：`skills/` 命中 0 处；`prd-consistency-check.py:2408` 仍通过 `load_sibling("stage-prep.py", "stage_prep")` 调用；`test-prd-consistency-semantics.py` 的 `DESIGN` 因无 `#### 页面：` 等索引标题，测试全程实际运行在 `legacy-stage-prep` 回退分支上，而非当前主路径 `design-index` 上。
- **为什么不是表象级补丁**：不把主语义测试迁移到 `design-index` 当前格式夹具，主路径的任何改动都缺乏真实单测保护，而旧代码也永远不敢隔离或清理。
- **现有机制为什么没解决**：过往迭代只给 `stage-prep.py` 加了文档注释和条件分支，没有同步升级 `test-prd-consistency-semantics.py` 的默认 Design 夹具。
- **证据边界**：
  - **已证明**：10 个 Skill 零调用 `stage-prep.py`，且 `test-prd-consistency-semantics.py` 默认夹具命中旧格式降级分支。
  - **仅推断**：无。
  - **待验证**：按 `D-1=A` 切断主路径静默降级并将 `test-prd-consistency-semantics.py` 默认夹具升级为当前格式后，主路径与 `--legacy` 路径各自独立全绿（在 T-5 验证）。

### RC-4｜局部 Skill 与使用文档复述权威格式/命令契约时产生失步漂移

- **根因描述**：`templates/prd.md` 与 `references/prd-writing-rules.md` 升级为对象单元结构后，`skills/spm-fix/SKILL.md` 仍保留了旧版内联格式口诀，`USAGE.md` 仍保留旧版 CLI 参数与输出字段描述，形成同一事实两套口径。
- **复现步骤**：
  1. 对比 `D:/work/ShitPM/skills/spm-fix/SKILL.md` 第 16、38 行与 `D:/work/ShitPM/templates/prd.md` 第 123 至 127 行、`D:/work/ShitPM/references/prd-writing-rules.md` 第 77 行、`D:/work/ShitPM/skills/spm-prd/SKILL.md` 第 99 行。
  2. 对比 `D:/work/ShitPM/USAGE.md` 第 271、306 行与 `prd-consistency-check.py` 第 2453 至 2466、2941 至 2975 行。
- **复现结果**：
  - `spm-fix/SKILL.md:16` 写“页面用 `###### 页面名称`……PC 页面不加（管理端）（PC端）后缀，特殊终端保留终端标识”；而 `templates/prd.md:125` 页面是五级标题 `##### 页面名称`（六级标题 `######` 是区块名称），且 `prd-consistency-check.py:697` 只提取 `page_function_level + 1`（即五级标题）为页面。
  - `spm-fix/SKILL.md:38` 与 `USAGE.md:271` 漏写 `--project-root .`；`USAGE.md:306` 未体现现行三分类输出结构。
- **为什么不是表象级补丁**：符合 `AGENTS.md` §2 第 14 条“同一规则只保留一处权威定义，下游只写引用”；若保留内联复述口诀，下次模板微调仍会再次失步。
- **现有机制为什么没解决**：`test-resource-integrity.py` 只检查路径引用存在性，不检查 Skill 正文内联复述的 Markdown 标题井号数与模板是否一致。
- **证据边界**：
  - **已证明**：`spm-fix/SKILL.md:16` 与 `templates/prd.md:125` 存在确定性标题层级与命名口径冲突。
  - **仅推断**：无。
  - **待验证**：收敛为单源引用后，`context-pack.py` 与 `test-resource-integrity.py` 装载完整性保持通过（在 T-1 验证）。

### RC-5｜基础 Markdown 解析原语散落重复与超长入口函数耦合，放大改动面

- **根因描述**：围栏代码块剔除、按标题名取行区间、空占位符判空在 `shared_md.py`、`prd-consistency-check.py`、`design-index.py`、`prd-style-lint.py` 各自实现；`prd-consistency-check.py` 将 CLI 解析、输入裁剪、索引加载、实体提取、集合比较、分类汇总、退出码控制全部堆叠在 666 行的 `main()` 中。
- **复现步骤**：
  1. 扫描 `D:/work/ShitPM/scripts/python/` 下各脚本顶层函数定义与行数。
- **复现结果**：`prd-consistency-check.py` 共 3120 行、72 个顶层函数，`main()` 占 666 行；同类代码块过滤与标题区间函数存在多份细微差异实现。
- **为什么不是表象级补丁**：在 RC-1 至 RC-3 清理完接口与死分支后，按“加载事实 → 提取 PRD → 纯函数比较 → 分类报告”真实接缝收敛长函数与共享原语，才能防止后续维护再次退化回多分支堆叠；先立接口后拆结构，避免把混乱直接搬家到多个新文件。
- **现有机制为什么没解决**：此前历次修复均以追加补丁函数与 `if/else` 分支完成，未做出口收敛。
- **证据边界**：
  - **已证明**：单函数长度与重复辅助函数位置均已由 AST 实测确认。
  - **仅推断**：无。
  - **待验证**：重构后 CLI JSON 输出契约与退出码完全保持兼容（在 T-6 验证）。

## 4. 三层归属

| 根因/改动 ID | 根因或改动 | 修复层 | 规范层依赖 | 实现层依赖 | 产物层证据 | 不替代的验收 |
|---|---|---|---|---|---|---|
| RC-4 / F-1 | 收敛 `spm-fix`、`spm-prd-review`、`prd-review-checklist`、`USAGE.md` 中的冲突复述与检查契约说明 | 规范层 | `D:/work/ShitPM/templates/prd.md`、`D:/work/ShitPM/references/prd-writing-rules.md` | `D:/work/ShitPM/scripts/python/prd-consistency-check.py` | 规范差异核对记录与上下文装载校验输出 | 规范文字一致不能替代脚本误报下降 |
| RC-1, RC-2, RC-3 / F-2 | 建立当前格式（`design-index` + 对象单元 PRD）与 `--legacy` 的金样回归测试基线 | 实现层 | `D:/work/ShitPM/references/prd-writing-rules.md` | `D:/work/ShitPM/scripts/python/test-prd-consistency-semantics.py`、`test-anti-hallucination.py` | 红绿测试运行原始日志 | 单测绿灯不能替代真实试点稿回放 |
| RC-1 / F-3 | 在 `prd-consistency-check.py` 内建立统一 `DesignFacts` / `PrdFacts` 接口，消除主路径跨模块重读原始 Design 文本 | 实现层 | `D:/work/ShitPM/USAGE.md` | `D:/work/ShitPM/scripts/python/prd-consistency-check.py`、`design-index.py` | 模块级隔离断言与 JSON 输出对照 | 接口重构通过不能证明误报已消除 |
| RC-2 / F-4 | 移除主路径散文状态猜测与全文箭头回退扫描，修复带 `/` 正式字段误拆与双字子串漏放幻觉字段 | 实现层 | `D:/work/ShitPM/references/prd-writing-rules.md`、`contracts/prd-review-checklist.md` | `D:/work/ShitPM/scripts/python/prd-consistency-check.py` | `D:/work/ShitPM/.tmp/` 试点稿与注入幻觉对照输出 | 脚本退出码正确不能替代 Review 任务试读 |
| RC-1, RC-3 / F-5 | 按 `D-1=A` 切断主路径与 `stage-prep.py` 耦合、保留 `--legacy` 薄适配器，修复 `test-anti-hallucination.py` 基线失败并升级主语义测试夹具 | 实现层 | `D:/work/ShitPM/USAGE.md` | `D:/work/ShitPM/scripts/python/prd-consistency-check.py` 及关联测试 | `pytest scripts/python` 全量 0 失败记录 | 0 失败不能替代真实项目回放验证 |
| RC-5 / F-6 | 将通用 Markdown 无状态原语收敛至 `shared_md.py`，按管线接缝拆解 `prd-consistency-check.py` 的 666 行 `main()` | 实现层 | 无 | `D:/work/ShitPM/scripts/python/shared_md.py`、`prd-consistency-check.py` | 重构前后金样 CLI 输出一致性 diff 与行数统计 | 代码精简不能替代规范与产物层验收 |

### 4.1 规范层

- **权威文件**：
  - PRD 结构与页面层级唯一权威：`D:/work/ShitPM/templates/prd.md`、`D:/work/ShitPM/references/prd-writing-rules.md`
  - PRD 审查职责与确定性/语义分工权威：`D:/work/ShitPM/contracts/prd-review-checklist.md`、`D:/work/ShitPM/skills/spm-prd-review/SKILL.md`
  - Fix 传播与局部修补指令：`D:/work/ShitPM/skills/spm-fix/SKILL.md`、`D:/work/ShitPM/contracts/fix-propagation-rules.md`
  - 用户侧工具说明：`D:/work/ShitPM/USAGE.md`
- **本轮修复的规则**：
  - 删除 `spm-fix/SKILL.md` 第 16 行中错误的 `###### 页面名称` 及自造终端后缀口诀，改为直接引用 `templates/prd.md` 与 `references/prd-writing-rules.md` §5（页面名称逐字采用 Design 名称，`页面功能` 下一级标题为页面、再下一级为区块）。
  - 统一 `spm-fix/SKILL.md` 与 `USAGE.md` 中 `prd-consistency-check.py` 的调用命令（补齐 `--project-root .`）与输出三分类口径。
  - 在 `contracts/prd-review-checklist.md` §4.4 / §5 明确：正文自然语言叙述中的状态流转与动作承接完整性属于 Review 读者任务试读与 Design 一致性核对责任，不由确定性脚本用散文正则代判。
- **规则不负责的内容**：
  - 具体正则表达式、Python 内部函数签名、业务项目的具体字段与状态定义。
- **规范层完成条件**：
  - 同一格式规则只在权威文件完整定义一次，引用方无相反井号层级或命名口径。
  - `test-resource-integrity.py` 与 `test-context-loading.py` 全部通过。
  - `D-1`、`D-2` 决策结论已如实写回本计划与关联报告。

### 4.2 实现层

- **权威实现或真实消费者**：
  - `D:/work/ShitPM/scripts/python/prd-consistency-check.py`
  - `D:/work/ShitPM/scripts/python/shared_md.py`
  - `D:/work/ShitPM/scripts/python/stage-prep.py`（按 `D-1=A` 冻结，仅由 `prd-consistency-check.py --legacy` 薄适配器显式调用）
  - 真实调用方：`D:/work/ShitPM/skills/spm-prd/SKILL.md`、`D:/work/ShitPM/skills/spm-prd-review/SKILL.md`、`D:/work/ShitPM/skills/spm-fix/SKILL.md`
- **本轮修复的机制**：
  - 抽象统一内存事实结构 `DesignFacts`（`pages`、`fields`、`operations`、`states`、`state_enums`、`permissions`、`roles`、`source_meta`）与 `PrdFacts`；当前格式完全从已按 `--module` 过滤的 verified `design-index` 构建 `DesignFacts`，不再重读原始 Design Markdown、不再隐式调用 `stage-prep.py`。
  - 按 `D-2=A` 分级状态与字段提取：状态确定性比对只消费 PRD 结构化表（`状态迁移` 表 + 字段表状态枚举）与 `DesignFacts`，移除全文箭头扫描降级与散文括号状态正则；字段提取保留 Design 已登记的带 `/` 完整字段名（如 `上/下行`）不拆碎；去掉“时间/名称/状态/金额/编号/类型/结果/说明/日期/数量/原因/备注”等通用后缀后仍有有效词干重合或完整包含才归 `name_variant`（退出码 0），其余未知字段归 `deterministic_conflict`（退出码 1）。
  - 按 `D-1=A` 隔离 `stage-prep.py` 与 `--legacy`：移除非 `--legacy` 模式下的静默降级，仅在显式传入 `--legacy` 时经独立薄适配器调用 `stage-prep.py` 并跳过当前格式专属对象单元结构门禁，修复 `test-anti-hallucination.py` 基线红灯，并将 `test-prd-consistency-semantics.py` 默认夹具升级为当前 `design-index` + 对象单元 PRD 主路径。
  - 收敛重复 Markdown 原语至 `shared_md.py`，将 `prd-consistency-check.py` 的 `main()` 拆分为职责单一的管线函数。
- **实现层不承担的判断**：
  - 自然语言段落中的状态语义完整性、页面合并是否损失业务结果、操作与动作重组后的业务等价性、角色 × 业务能力矩阵与页面权限的跨粒度映射。
- **实现层完成条件**：
  - `pytest scripts/python` 全量通过（消除原有的 1 项基线失败且零新增失败）。
  - 同一输入连续运行两次 `prd-consistency-check.py`，stdout JSON 逐字节一致且工作树零新增/修改文件。
  - 当前格式主路径下禁止导入或执行 `stage-prep.py`（通过单元测试断言 `sys.modules` 未加载 `stage_prep` 验证）。

### 4.3 产物层

- **目标产物**：
  - 隔离验证工作区 `D:/work/ShitPM/.tmp/boundary-cleanup-verify/` 下的真实试点回放结果（输入源只读取自 `D:/work/ShitPM/.tmp/prd-object-unit/rent/pilot.md`、`D:/work/ShitPM/.tmp/prd-object-unit/parking/pilot.md` 及对应项目的只读 Design 集合，外加 `D:/work/交投软件中心/养护平台` 的 `--allow-no-prd` 场景；收尾清理临时拷贝，最终结论固化至 `D:/work/ShitPM/docs/reports/2026-11-01-deterministic-semantic-boundary-cleanup-acceptance.md`）。
- **本轮要证明的结果**：
  - 智慧停车区试点稿中 `上/下行` 伪变体碎片消失，已知页面/字段差异分类准确。
  - 租金清分试点稿中已承接的 15 个状态匹配无退化；向正文中注入非状态箭头句（如 `账单生成 → 扣减多缴余额`）不再触发退出码 1 假阳性冲突；向字段表中注入带通用后缀的未定义字段（如 `商户复核时间`）能稳定触发确定性冲突（退出码 1）。
  - 模拟按更新后的 `spm-fix` 规则修补一个 PRD 页面片段时，页面标题层级（`##### 页面名称`）同时通过 `prd-style-lint.py`（零 `STYLE012`）与 `prd-consistency-check.py` 页面提取。
- **产物层不接受的替代证据**：
  - 仅 `pytest` 全绿、仅脚本行数下降、仅合成单测字符串通过，均不能替代真实复杂试点稿（租金清分、智慧停车区）上的误报/漏报前后对照表。
- **产物层完成条件**：
  - 真实试点稿修改前后 CLI 输出逐项对照表已完成，每一项变化均标明属于“消除假阳性”“检出真冲突”或“移交 Review 语义判断”。
  - 所有被只读引用的真实业务项目目录 `git status` 或文件哈希前后完全未变。

## 5. 用户必须决策的事项

| ID | 决策问题 | 为什么阻塞 | 选项及取舍 | 影响层 | 影响范围 | 当前状态 |
|---|---|---|---|---|---|---|
| D-1 | 旧版兼容脚本 `stage-prep.py`（1120 行）及 `prd-consistency-check.py` 的旧格式回退路径如何处置？ | 直接决定是否修改 `USAGE.md` 对旧项目的兼容诊断承诺、是否删除 `stage-prep.py` 与 `contracts/metadata-anchor-rules.md`，以及 4 个回归测试文件的改写方式 | **A（推荐）**：主路径零回退（不传 `--legacy` 只消费 verified `design-index`，遇旧格式直接返回明确 `not_evaluated` 诊断，绝不静默调 `stage-prep.py`）；保留显式 `--legacy` 薄适配器供旧项目诊断，修复 `--legacy` 下 `test-anti-hallucination.py` 短路失败，并将 `test-prd-consistency-semantics.py` 主夹具升级为当前格式。<br>**B**：彻底删除 `stage-prep.py`、`contracts/metadata-anchor-rules.md` 及 `--legacy` 参数，同步更新 `USAGE.md` 与全部旧格式测试为纯当前格式（一次性减少约 1500 行代码，但放弃未迁移旧单文件 Design 的命令行兼容诊断） | 规范层、实现层 | `USAGE.md`、`contracts/metadata-anchor-rules.md`、`scripts/python/stage-prep.py`、`prd-consistency-check.py` 及 4 个测试文件 | 已决策：A（2026-11-01 用户确认） |
| D-2 | `prd-consistency-check.py` 对 PRD 字段名差异与状态提取的硬阻断（退出码 1）边界如何设定？ | 直接改变 `spm-prd`、`spm-prd-review`、`spm-fix` 三个核心工作流的退出码阻断行为 | **A（推荐）**：状态只从结构化表（`状态迁移` 表 + 字段表状态枚举）做确定性比对，删除散文括号状态正则与全文 `→`/`->` 回退扫描；字段保留 Design 已登记的带 `/` 整体名称不拆碎，收紧双字 bigram 豁免（去掉“时间/名称/状态/金额/编号/类型/结果/说明”等通用后缀后仍有有效词干重合或完整包含才归 `name_variant` 退出码 0，其余未知字段归 `deterministic_conflict` 退出码 1）。<br>**B**：状态同 A，但所有未匹配字段名一律降为 `needs_semantic_judgment`（退出码 0），仅字段枚举冲突与显式权限反转返回退出码 1（零字段误拦，但生成阶段失去未知幻觉字段硬拦截） | 规范层、实现层、产物层 | `scripts/python/prd-consistency-check.py`、`contracts/prd-review-checklist.md`、`test-prd-consistency-semantics.py`、`test-anti-hallucination.py` | 已决策：A（2026-11-01 用户确认） |

## 6. 执行顺序

| 步骤 | 前置条件 | 层级 | 动作 | 修改范围 | 交付物 | 完成判据 | 失败后的动作 |
|---|---|---|---|---|---|---|---|
| T-0 | 无 | 证据层 | 盘点检查脚本契约清单并冻结当前测试与真实试点稿基线快照 | 只读扫描 `D:/work/ShitPM`，快照写入 `D:/work/ShitPM/.tmp/boundary-cleanup-verify/baseline/` | 脚本契约矩阵、基线 `pytest` 日志、`rent/pilot.md` 与 `parking/pilot.md` 原始输出 JSON | 契约清单覆盖全部调用方/输入/退出码/副作用；基线 `87 passed, 1 failed` 与两份试点 JSON 已落盘 | 若工作树非预期变脏，停止并报告差异 |
| T-1 | T-0 完成 | 规范层 | 执行 F-1：修复 `spm-fix` 页面标题层级冲突，统一 `USAGE.md` 与 `prd-review-checklist.md` 口径 | `D:/work/ShitPM/skills/spm-fix/SKILL.md`、`skills/spm-prd-review/SKILL.md`、`contracts/prd-review-checklist.md`、`USAGE.md` | 规范层修改 diff 与资源完整性检查记录 | 零标题层级冲突；`test-resource-integrity.py` 与 `test-context-loading.py` 全部通过 | 若发现新的跨文件冲突口径，先列清单不静默拍板 |
| T-2 | T-1 完成 | 实现层 | 执行 F-2：按 TDD 先写入当前格式金样用例（抗散文箭头误报、带 `/` 字段、后缀幻觉字段、模块隔离）与防幻觉回归断言 | `D:/work/ShitPM/scripts/python/test-prd-consistency-semantics.py`、`test-anti-hallucination.py` | 新增失败（红灯）测试用例及红灯日志 | 新增用例准确复现 P-1 至 P-4 的缺陷并呈预期红灯，既有无关用例保持绿灯 | 若用例未能复现目标根因，修正测试夹具后再进入 T-3 |
| T-3 | T-2 完成 | 实现层 | 执行 F-3：建立统一 `DesignFacts` / `PrdFacts` 接口，消除主路径 `_read_design_set_text` 跨模块重读 | `D:/work/ShitPM/scripts/python/prd-consistency-check.py`（必要时小幅扩展 `design-index.py` 字段枚举导出） | 统一事实接口实现 | 主路径比较函数只接收 `DesignFacts` 与 `PrdFacts`；`--module` 下零跨模块文件读取 | 若 `design-index` 缺少必要确定性属性，只补确定性字段，不回退读全文 |
| T-4 | T-3 完成 | 实现层 | 执行 F-4：按 `D-2=A` 完成状态与字段正则分级，删除散文状态猜测与全文箭头降级，修复 `/` 切词与通用后缀幻觉漏放 | `D:/work/ShitPM/scripts/python/prd-consistency-check.py` | 正则分级与精确匹配实现 | T-2 中针对 P-3、P-4 的红灯用例全部转绿；状态表与字段枚举匹配零退化 | 若引发既有合法变体误判，记录具体词例调整词干规则，不恢复无差别 bigram |
| T-5 | T-4 完成 | 实现层 | 执行 F-5：按 `D-1=A` 切断主路径与 `stage-prep.py` 耦合、保留显式 `--legacy` 薄适配器，修复 `--legacy` 短路并升级默认测试夹具 | `D:/work/ShitPM/scripts/python/prd-consistency-check.py`、`test-anti-hallucination.py`、`test-prd-consistency-semantics.py`、`test-phase7-scenarios.py`、`test-shitpm-regression.py` | Legacy 边界收敛与全绿测试套件 | 主路径 `sys.modules` 不含 `stage_prep`；`test-anti-hallucination.py` 4/4 检出通过；`pytest scripts/python` 0 failed | 若旧夹具存在未预期的格式依赖，停止核对，不静默删断言 |
| T-6 | T-5 完成 | 实现层 | 执行 F-6：抽取无状态 Markdown 公共原语至 `shared_md.py`，将 `prd-consistency-check.py` 的 `main()` 按管线接缝拆分为短函数 | `D:/work/ShitPM/scripts/python/shared_md.py`、`prd-consistency-check.py` | 结构收敛后的脚本代码 | `main()` ≤ 120 行；重构前后对同一组金样输入的 JSON 输出与退出码 100% 一致；`pytest scripts/python` 全绿 | 若输出 JSON 出现任何非预期字段变化，立即回退该步拆解 |
| T-7 | T-6 完成 | 产物层 | 在 `.tmp/` 隔离环境对真实项目试点稿与故障注入副本回放验证，清理临时文件并出具分层验收报告 | `D:/work/ShitPM/docs/reports/2026-11-01-deterministic-semantic-boundary-cleanup-acceptance.md`（验证后清理 `D:/work/ShitPM/.tmp/boundary-cleanup-verify/`） | 独立验收报告（含前后对照表、幂等性与只读哈希证明） | 真实试点稿前后对照完成；外部业务项目哈希零变化；临时拷贝已清理 | 任一层未达标则如实标记“部分完成”，不得宣布“已完成” |

## 7. 每步完成判据

### 7.1 步骤判据

#### T-0｜盘点检查脚本契约与冻结基线快照

- **输入**：`D:/work/ShitPM/scripts/python/*.py`、`D:/work/ShitPM/skills/*/SKILL.md`、`D:/work/ShitPM/contracts/*.md`、`D:/work/ShitPM/.tmp/prd-object-unit/rent/pilot.md`、`D:/work/ShitPM/.tmp/prd-object-unit/parking/pilot.md`。
- **动作**：生成 `prd-consistency-check.py`、`design-index.py`、`prd-style-lint.py`、`prototype-consistency-check.py`、`stage-prep.py` 的契约表（调用方、参数、输出顶层键、退出码 `0/1/2`、写盘副作用）；保存重构前 `pytest` 结果、两份真实试点稿 JSON 输出以及外部只读项目清单文件的 SHA-256。
- **必须留下的证据**：契约表摘要、基线失败栈回溯、两份试点稿重构前 JSON 摘要、外部项目只读文件基线哈希表。
- **完成判据**：
  - 5 个目标脚本的真实消费者与退出码边界均已逐一核实并记录，无“待查”。
  - 重构前基线数据已完整保存，可供 T-6 与 T-7 逐项 diff。
- **不能据此宣布的结论**：不能据此宣布任何缺陷已修复。

#### T-1｜规范层单源收敛与契约同步（F-1）

- **输入**：`D:/work/ShitPM/templates/prd.md`、`D:/work/ShitPM/references/prd-writing-rules.md`、`D:/work/ShitPM/skills/spm-fix/SKILL.md`、`D:/work/ShitPM/skills/spm-prd-review/SKILL.md`、`D:/work/ShitPM/contracts/prd-review-checklist.md`、`D:/work/ShitPM/USAGE.md`。
- **动作**：修正 `spm-fix/SKILL.md:16,38` 的错误标题井号数与残缺命令；在 `prd-review-checklist.md` 与 `spm-prd-review/SKILL.md` 写明散文状态与动作承接归属语义审查；更新 `USAGE.md:271,306,310`（写明主路径零回退，`--legacy` 仅在显式传参时调用旧版兼容诊断）。
- **必须留下的证据**：修改文件的 `git diff`、`python scripts/python/test-resource-integrity.py` 与 `python scripts/python/test-context-loading.py` 原始通过输出。
- **完成判据**：
  - `rg -n "###### 页面名称" D:/work/ShitPM/skills D:/work/ShitPM/contracts D:/work/ShitPM/references` 结果为 0。
  - 所有 Skill 与 Contract 中调用 `prd-consistency-check.py` 的命令行参数格式一致。
  - 资源完整性与上下文装载测试退出码均为 0。
- **不能据此宣布的结论**：不能据此宣布脚本层实现已正确或真实产物误报已下降。

#### T-2｜补齐代表性金样与防幻觉红绿基线用例（F-2）

- **输入**：`D:/work/ShitPM/scripts/python/test-prd-consistency-semantics.py`、`D:/work/ShitPM/scripts/python/test-anti-hallucination.py`。
- **动作**：在修改 `prd-consistency-check.py` 之前，新增基于当前格式（四级页面/五级区块/六级字段与操作的 Design + 对象单元 PRD）的 5 组 CLI 回归用例：（1）合规对象单元基线 `ok`；（2）正文含 `订单提交 → 扣减库存` 与 `筛选状态（全部、启用）` 不误报状态冲突；（3）Design 含 `上/下行` 时 PRD 字段表写 `上/下行` 精确匹配、零碎片告警；（4）注入未定义字段 `商户复核时间` 按 `D-2=A` 触发 `deterministic_conflict`（退出码 1）；（5）多模块 Design 指定 `--module A` 时模块 B 的枚举状态不串入模块 A。
- **必须留下的证据**：未改实现前的红灯测试运行输出（证明新用例能抓到现有缺陷）。
- **完成判据**：
  - 5 组新格式用例均通过真实 CLI 子进程或入口函数验证 JSON 分类与退出码。
  - 在未合入 T-3/T-4 修复前，至少用例（2）（3）（4）及 `test-anti-hallucination.py` 稳定复现红灯。
- **不能据此宣布的结论**：不能据此宣布实现已完成。

#### T-3｜建立统一 `DesignFacts` / `PrdFacts` 接口并切断主路径旁路读取（F-3）

- **输入**：`D:/work/ShitPM/scripts/python/prd-consistency-check.py`、`D:/work/ShitPM/scripts/python/design-index.py`。
- **动作**：定义结构清晰的 `DesignFacts` 与 `PrdFacts` 字典/记录契约；实现 `load_indexed_design_facts(project_root, module_name)`，从已按模块过滤的 verified `design-index` 一次性提取页面、字段、状态机状态、状态类字段枚举值与角色权限，删除 `indexed_active=True` 路径下对 `_design_enum_state_values(project_root)` / `_read_design_set_text(project_root)` 的调用。
- **必须留下的证据**：多模块隔离测试通过记录、代码 diff。
- **完成判据**：
  - `indexed_active=True` 时，不再执行 `_read_design_set_text`，`--module` 过滤对结构、状态、状态枚举、权限四类事实同时生效。
  - 下游比较逻辑不出现 `if indexed_active:` 与 `design_data.get(...)` 混写分支。
- **不能据此宣布的结论**：不能据此宣布语义正则噪声已清理。

#### T-4｜语义正则分级与字段/状态判定收敛（F-4）

- **输入**：`D:/work/ShitPM/scripts/python/prd-consistency-check.py`。
- **动作**：（1）更新第 53 至 68、831 至 983 行过期注释与逻辑：主路径状态提取只读取结构化状态迁移表与字段表状态枚举，移除全文 `→`/`->` 扫描降级（第 933 至 948 行）与散文状态猜测 `extract_prd_prose_states`（`_NL_STATE_ENUM_RE`、`_NL_STATE_PAREN_RE`、`_NL_STATE_PAREN_EXCLUDE`）；（2）修改字段名提取：先与 `DesignFacts` 归一化字段全集精确匹配，命中整体名称（如 `上/下行`）时禁止按 `/` 拆分；（3）按 `D-2=A` 替换无差别 2 字 bigram 豁免逻辑：剥离“时间/名称/状态/金额/编号/类型/结果/说明/日期/数量/原因/备注”等通用后缀后，仅当剩余有效词干与 Design 字段存在包含或重合关系时归入 `name_variant`（退出码 0），其余未知字段一律归入 `field_hallucinated`（`deterministic_conflict`，退出码 1）。
- **必须留下的证据**：T-2 全部新增用例由红转绿的运行输出。
- **完成判据**：
  - `_NL_STATE_ENUM_RE`、`_NL_STATE_PAREN_RE` 及全文无章节箭头回退扫描已从主路径移除。
  - `上/下行` 不再产生 `上`、`下行` 变体噪声；注入 `商户复核时间` 等带通用后缀幻觉字段稳定返回 `deterministic_conflict`（退出码 1）。
- **不能据此宣布的结论**：不能据此宣布旧兼容债务已隔离或基线 `test-anti-hallucination.py` 已修复。

#### T-5｜切断主路径 `stage-prep.py` 耦合与修复 `--legacy` 薄适配器（F-5）

- **输入**：`D:/work/ShitPM/scripts/python/prd-consistency-check.py`、`test-anti-hallucination.py`、`test-prd-consistency-semantics.py`、`test-phase7-scenarios.py`、`test-shitpm-regression.py`。
- **动作**：移除未传 `--legacy` 时 `_is_unsupported_format` 对 `stage-prep.py` 的静默降级（改为返回明确的 `not_evaluated` 及修复提示，绝不隐式加载 `stage-prep.py`）；仅在 `--legacy` 显式开启时调用独立的 `_load_legacy_design_facts` 薄适配器，并在 `--legacy` 模式下跳过当前格式专属的 `evaluate_prd_object_structure` 与单模块强制拦截，使 `test-anti-hallucination.py` 恢复 `4/4` 幻觉检出；将 `test-prd-consistency-semantics.py` 默认夹具升级为当前 `design-index` + 对象单元 PRD 格式，旧表格式用例显式加 `--legacy` 标注；将 `test-anti-hallucination.py` 加入 `test-shitpm-regression.py` 的 `DIRECT_REGRESSION_SCRIPTS`。
- **必须留下的证据**：`pytest scripts/python -v` 原始输出、主路径运行后 `"stage_prep" not in sys.modules` 断言输出。
- **完成判据**：
  - `pytest scripts/python` 全量 0 failed。
  - `python scripts/python/test-anti-hallucination.py` 退出码为 0，4 类注入幻觉 `4/4` 检出。
  - 当前格式主路径零 `stage-prep.py` 加载。
- **不能据此宣布的结论**：不能据此宣布 `main()` 结构已收敛或真实项目产物有效。

#### T-6｜公共原语去重与 `main()` 管线函数拆解（F-6）

- **输入**：`D:/work/ShitPM/scripts/python/shared_md.py`、`D:/work/ShitPM/scripts/python/prd-consistency-check.py`。
- **动作**：将围栏代码块剥离（`strip_fenced_code_blocks`）、按标题名查找行范围、空占位值判断提炼至 `shared_md.py` 并由 `prd-consistency-check.py` 复用；将 `prd-consistency-check.py` 的 `main()` 拆解为 `parse_args`、`resolve_prd_scope`、`load_design_facts`、`extract_prd_facts`、`compare_all_facts`、`build_report` 六个职责单一的内部函数，不新增 CLI 脚本文件。
- **必须留下的证据**：拆解前后金样 CLI JSON 输出 diff（应为空）、`prd-consistency-check.py` 总行数与 `main()` 行数统计、全量 `pytest` 输出。
- **完成判据**：
  - `prd-consistency-check.py` 中 `main()` 行数 ≤ 120 行，文件总行数较基线（3120 行）实质下降。
  - T-5 与 T-6 之间对同一批测试夹具的 JSON 输出与退出码零差异。
  - `pytest scripts/python` 全量通过。
- **不能据此宣布的结论**：不能据此宣布真实业务项目试点产物上的效果已验证。

#### T-7｜真实项目试点稿只读回放与独立验收报告

- **输入**：`D:/work/ShitPM/.tmp/prd-object-unit/rent/pilot.md`、`D:/work/ShitPM/.tmp/prd-object-unit/parking/pilot.md`、`D:/work/交投软件中心/智慧服务区/租金清分`（只读）、`D:/work/交投软件中心/智慧服务区/智慧停车区`（只读）、`D:/work/交投软件中心/养护平台`（只读，`--allow-no-prd`）。
- **动作**：在 `D:/work/ShitPM/.tmp/boundary-cleanup-verify/` 内执行：（1）`rent/pilot.md` 与 `parking/pilot.md` 重构前后输出逐项对比；（2）向两份试点稿临时副本分别注入散文箭头句、带通用后缀的幻觉字段、按更新后 `spm-fix` 规则编写的 `##### 页面名称` 片段，运行 `prd-style-lint.py` 与 `prd-consistency-check.py` 验证；（3）连续两次运行核对幂等性与外部真实项目 SHA-256 未变；（4）删除 `.tmp/boundary-cleanup-verify/` 临时拷贝，生成独立验收报告。
- **必须留下的证据**：`D:/work/ShitPM/docs/reports/2026-11-01-deterministic-semantic-boundary-cleanup-acceptance.md` 完整记录。
- **完成判据**：
  - §4.3 列出的三项产物层结果全部有原始命令输出支撑。
  - 外部真实业务项目文件 SHA-256 与 T-0 基线 100% 一致。
  - 本次新建的 `.tmp/boundary-cleanup-verify/` 临时目录已清理干净。
- **不能据此宣布的结论**：不能据此宣布未经对象单元重写的业务项目存量旧 `prd.md` 已自动合规，也不能替代具体业务模块的独立 `spm-prd-review` 任务试读。

### 7.2 每项改动卡

#### F-1｜收敛 `spm-fix`、Review 契约与 `USAGE.md` 的跨文件口径冲突

- **表象**：P-6、P-7。
- **根因**：RC-4。
- **根因证据**：`skills/spm-fix/SKILL.md:16` 写 `###### 页面名称`，与 `templates/prd.md:125`（`##### 页面名称`）和 `prd-consistency-check.py:697` 冲突；`spm-fix/SKILL.md:38` 与 `USAGE.md:271,306` 参数和输出描述滞后。
- **修复层**：规范层。
- **修改内容**：删除 `spm-fix/SKILL.md` 第 16 行内联标题井号与终端后缀口诀，改为引用 `templates/prd.md` 与 `references/prd-writing-rules.md` §5；补齐 `--project-root .`；在 `contracts/prd-review-checklist.md` 与 `USAGE.md` 明确确定性脚本三分类输出及散文状态归 Review 试读的边界。
- **不修改哪一层**：不修改 Python 脚本实现，不修改业务项目 PRD。
- **最终产物证据**：按修正后规则编写的 PRD 页面片段同时通过 `prd-style-lint.py` 与 `prd-consistency-check.py` 页面识别。
- **仅有哪种证据时仍不能宣布完成**：仅有 Markdown 文本 diff 或 `test-resource-integrity.py` 通过。

#### F-2｜补齐当前格式金样用例与防幻觉红绿回归基线

- **表象**：P-1、P-3、P-4、P-5。
- **根因**：RC-1、RC-2、RC-3。
- **根因证据**：`test-anti-hallucination.py` 基线 `0/4` 失败；`test-prd-consistency-semantics.py` 默认 `DESIGN` 夹具停留在旧表格式。
- **修复层**：实现层（测试基线）。
- **修改内容**：在 `test-prd-consistency-semantics.py` 新增当前格式 `design-index` + 对象单元 PRD 的 5 组代表性用例，核对 `test-anti-hallucination.py` 的 4 类幻觉断言。
- **不修改哪一层**：不修改规范文件与业务产物。
- **最终产物证据**：红→绿完整翻转记录，以及 T-7 真实试点稿注入实验与单测预期一致。
- **仅有哪种证据时仍不能宣布完成**：仅新增单测自身通过而未在真实试点稿上复核。

#### F-3｜建立统一 `DesignFacts` / `PrdFacts` 事实接口并修复模块隔离

- **表象**：P-2。
- **根因**：RC-1。
- **根因证据**：`prd-consistency-check.py:2762` 在 `indexed_active=True` 时仍调用 `_design_enum_state_values` → `_read_design_set_text` 无视 `--module` 读取全部原始 Design 文件。
- **修复层**：实现层。
- **修改内容**：由 verified `design-index`（按 `--module` 过滤后）统一构建 `DesignFacts`（含字段属性中的状态枚举值），主比较逻辑只消费 `DesignFacts` 与 `PrdFacts`。
- **不修改哪一层**：不修改 Design 与 PRD 规范定义。
- **最终产物证据**：多模块项目指定 `--module` 时，其他模块字段枚举与状态零串入。
- **仅有哪种证据时仍不能宣布完成**：仅代码结构重构完成但未跑多模块隔离验证。

#### F-4｜状态与字段语义正则分级（去散文猜测、保带斜杠字段、收紧幻觉豁免）

- **表象**：P-3、P-4。
- **根因**：RC-2。
- **根因证据**：`prd-consistency-check.py:53-68,933-983,2269-2290`；`parking/pilot.md` 中 `上/下行` 被拆碎为 `上`、`下行`；`rent/pilot.md` 中 `state_via_prose` 零有效贡献。
- **修复层**：实现层。
- **修改内容**：删除主路径 `_NL_STATE_ENUM_RE`、`_NL_STATE_PAREN_RE` 及全文 `→`/`->` 扫描回退；保留 Design 已知带 `/` 字段名不拆分；按 `D-2=A` 剥离通用后缀后再判定词干重合，杜绝带通用双字后缀的幻觉字段被免除硬阻断。
- **不修改哪一层**：不改写 `references/prd-writing-rules.md` 的六列状态迁移表规范。
- **最终产物证据**：`parking/pilot.md` 消除 `上`/`下行` 伪告警；`rent/pilot.md` 注入散文箭头零误报、注入带通用后缀幻觉字段稳定检出。
- **仅有哪种证据时仍不能宣布完成**：仅删除了正则代码，未验证状态迁移表匹配数未退化（`rent/pilot.md` 仍须保持 15 个已匹配状态不下降）。

#### F-5｜切断主路径与 `stage-prep.py` 耦合并修复 `--legacy` 基线红灯

- **表象**：P-1、P-2、P-5。
- **根因**：RC-1、RC-3。
- **根因证据**：`test-anti-hallucination.py:319` 基线失败；`prd-consistency-check.py:2408,2568` 隐式依赖 `stage-prep.py`。
- **修复层**：实现层。
- **修改内容**：按 `D-1=A` 切断非 `--legacy` 主路径与 `stage-prep.py` 的一切连接，将 `--legacy` 封装为独立薄适配器并解除对象单元门禁对 `--legacy` 的误短路；升级 `test-prd-consistency-semantics.py` 默认夹具为当前格式，并将 `test-anti-hallucination.py` 纳入 `test-shitpm-regression.py` 直接回归集。
- **不修改哪一层**：不修改任何活跃生成/审查 Skill 的业务分析步骤。
- **最终产物证据**：主路径运行时 `stage_prep` 零加载，`pytest scripts/python` 88+ 用例全绿，`test-anti-hallucination.py` 检出 `4/4`。
- **仅有哪种证据时仍不能宣布完成**：仅靠跳过或弱化 `test-anti-hallucination.py` 断言使测试变绿。

#### F-6｜共享 Markdown 原语收敛与 `main()` 管线化拆解

- **表象**：P-8。
- **根因**：RC-5。
- **根因证据**：`prd-consistency-check.py` 3120 行、`main()` 666 行，辅助函数与 `shared_md.py` 重复。
- **修复层**：实现层。
- **修改内容**：向 `shared_md.py` 归并无状态代码块剥离、标题范围查询与空值判空辅助函数；将 `prd-consistency-check.py` 的 `main()` 拆分为 ≤120 行的清晰管线编排函数。
- **不修改哪一层**：不修改规范层文档，不新增外部 CLI 脚本或 Schema。
- **最终产物证据**：重构前后 CLI 输出 JSON 完全等价且可维护性指标达标。
- **仅有哪种证据时仍不能宣布完成**：仅行数减少但破坏了任一既有 JSON 输出键名或退出码。

## 8. 失败/停止条件

| 触发条件 | 说明 | 处理动作 | 是否允许继续 |
|---|---|---|---|
| 工作树出现非本计划的未提交改动冲突 | 可能覆盖用户或其他会话正在进行的仓库修改 | 保留现场并报告冲突文件列表，请求用户确认 | 否 |
| 外部业务项目任意文件发生写入或哈希变化 | 违反“真实业务项目严格只读”红线 | 立即停止后续步骤，报告受影响路径并核对恢复方式 | 否 |
| 删除散文状态正则后，合规试点稿（如 `rent/pilot.md`）已匹配状态数下降 | 说明结构化状态迁移表或字段枚举提取存在漏读 | 停止提交 T-4，补齐结构化表列识别后再继续，严禁加回散文正则掩盖 | 否 |
| 为让 `pytest` 变绿而删改 `test-anti-hallucination.py` 的 4 类幻觉检出目标 | 属于伪造通过，掩盖防幻觉失效 | 撤回测试弱化改动，回到 `DesignFacts` / 模式分流修复 | 否 |
| 仅 `pytest` 通过，未完成 T-7 真实试点稿前后对照 | 缺少产物层有效证据 | 总状态只能标记“部分完成”，严禁报告“已完成” | 否 |

## 9. 最终验收

### 9.1 规范是否正确

- **权威文件**：`D:/work/ShitPM/templates/prd.md`、`D:/work/ShitPM/references/prd-writing-rules.md`、`D:/work/ShitPM/contracts/prd-review-checklist.md`、`D:/work/ShitPM/skills/spm-fix/SKILL.md`、`D:/work/ShitPM/skills/spm-prd-review/SKILL.md`、`D:/work/ShitPM/USAGE.md`。
- **规则一致性证据**：待执行后填写（须包含 `spm-fix` 标题层级修正 diff 与单源引用核对表）。
- **冲突表述检查**：待执行后填写（核对 `###### 页面名称` 零残留、CLI 参数全仓一致）。
- **高影响未决事项**：无（`D-1=A`、`D-2=A` 已由用户确认）。
- **结论**：待执行

### 9.2 实现是否正确

- **修改文件**：待执行后填写实际修改的绝对路径清单。
- **确定性行为证据**：待执行后填写（同一输入连续两次执行 JSON 零差异、主路径 `stage_prep` 零加载证明）。
- **消费者/回归证据**：待执行后填写（`pytest scripts/python` 全量结果、`test-anti-hallucination.py` `4/4` 检出输出）。
- **基线失败与本轮失败**：基线已知 1 项失败（`test-anti-hallucination.py:319`），本轮须将其修复至 0 失败，且本轮新增失败须为 0。
- **结论**：待执行

### 9.3 产物是否有效

- **目标产物**：`D:/work/ShitPM/docs/reports/2026-11-01-deterministic-semantic-boundary-cleanup-acceptance.md` 中固化的真实试点回放结果。
- **事实对照证据**：待执行后填写（`rent/pilot.md`、`parking/pilot.md`、养护平台 `--allow-no-prd` 及故障注入样本的重构前后输出对照表）。
- **真实场景/浏览器/研发试读证据**：本轮不涉及 Prototype 页面渲染；研发试读边界通过注入页面层级、散文箭头与幻觉字段的真实 PRD 切片检验。
- **用户可见或可操作结果**：待执行后填写（误报消除条目数、真幻觉检出条目数、退出码准确性）。
- **仍未验证的内容**：尚未迁移为对象单元结构的各业务项目存量正式 `output/prd/prd.md` 全文重写与独立 `spm-prd-review` 读者任务试读。
- **结论**：待执行

### 9.4 总结结论

- **规范层**：待执行
- **实现层**：待执行
- **产物层**：待执行
- **本轮总状态**：待执行
- **不得省略的负面结论**：本计划即使全部完成，也只保证确定性检查脚本不越界误报、不漏放结构化冲突且规范口径唯一；它不能替代 `spm-prd-review` 对自然语言业务规则与跨对象异常的读者任务试读，也不会自动升级业务项目仓库中的旧版 PRD 正文。

## 10. 不在本计划中的问题

| ID | 问题 | 发现证据 | 为什么不纳入本轮 | 后续建议 | 是否需要用户决策 |
|---|---|---|---|---|---|
| O-1 | 对 `stage-context.py` 与 `context-pack.py` 实施 CQS 改造 | 2026-11-01 核查 `stage-context.py`（500 行只读）与 `context-pack.py`（531 行写运行记录属本职命令） | 旁支审阅与主会话实测均确认不存在 CQS 缺陷，强改属过度设计 | 不处理 | 否 |
| O-2 | 将 `prd-consistency-check.py` 预先拆分为 4 个独立 Python 模块并引入全套 `dataclass` | `D:/work/ShitPM/AGENTS.md` §1 #9/#13 及旁支审阅意见 | 无独立外部消费者时拆成多文件只是把复杂度搬家；在内部建立清晰函数管线已足够 | 若未来其它脚本确需复用 PRD 提取器，再按真实消费者提取独立模块 | 否 |
| O-3 | 引入 `weibaohui/skills` 中的 `design-patterns`（62 种模式）或整套 `code-refactor` 到 ShitPM bundle | `https://github.com/weibaohui/skills/tree/main` 与 `AGENTS.md` §1 #4/#5 | 绝大多数面向对象/分布式模式与 ShitPM 双层协议无关，装入 bundle 只会稀释上下文 | 仅在维护仓库时借用其坏味道词汇做人工审视，不入运行时 | 否 |
| O-4 | 重写或大拆 `design-index.py`（1258 行）与 `prd-style-lint.py`（1006 行） | 2026-11-01 行数与测试扫描（对应测试当前全部通过） | 当前两脚本无实测错误表象，违反 `AGENTS.md` §5 “不重构未坏代码” | 仅在后续出现真实误报/漏报证据时按需单点治理 | 否 |
| O-5 | 租金清分与智慧停车区正式 `output/prd/prd.md` 仍为对象单元重构前旧结构（当前运行返回 `not_evaluated`） | 2026-11-01 对两项目正式 `prd.md` 实测输出 | 属于独立计划 `2026-11-01-prd-object-unit-restructure-iteration-plan.md` 中尚未执行的 T-9 范围，且不得在本仓库任务中改写业务项目 | 待本轮检查器收敛后，在对应业务项目会话中按用户指令执行重写 | 是 |
