# 2.3.0 状态机结构脚本补齐与权限字段按需短规则迭代计划

> 版本号：2.3.0
> 日期：2026-12-08
> 状态：已完成
> 决策人：梁超（主人）
> 执行人：Codex 协作者（主人 2026-12-08 授权执行）
> 依据：`D:/work/tmp/shitpm-v2-74-defects-triage/REPORT.md`（第 1、3、4、5 节）、`D:/work/tmp/shitpm-v2-74-defects-triage/inventory.csv`、`D:/work/tmp/shitpm-v2-2.3.0-plan-review/plan-review.md`（独立盲审）、`D:/work/ShitPM` 基线 `77f875d` / `v2.2.1`
> 关联执行报告：[execution-report.md](./execution-report.md)

## 1. 当前状态与执行边界

### 1.1 当前状态

- **当前已确认事实**：
  - 基线为 `prototype-shadcn` 分支、HEAD `77f875deded4a0c450ed9a7ec4af41d8a5f95bb2`、标签 `v2.2.1`；工作区只有 3 个既存未跟踪 `HANDOFF-*.md` 与本轮计划目录 `docs/iterations/2.3.0/`，其中 HANDOFF 不属于本迭代；2026-12-08 起草时复跑 15 个 `scripts/python/test-*.py`，15/15 全绿，无基线失败。
  - `scripts/python/design-index.py` 的阻断字段是 `errors`，非阻断告警通道只有 CLI 输出里的 `diagnostics`，没有 `warnings` 顶层字段；`compile` 在 `:1771` 以 `not errors` 判 `ok`、`:1780` 返回 0/1，`check` 在 `:1789` 以 `valid` 判 `ok`、`:1800` 返回 0/1。`diagnostics` 只出现在命令输出、不写入索引，见 `:1692-1695`。
  - `scripts/python/prototype-consistency-check.py` 只有 `deterministic_conflicts` 一个分类；存在任一冲突时 `:1074-1075` 固定退出 1，否则退出 0。现有动作循环 `:1038-1069` 只查未知操作和未定义前置状态；`_verbatim_action_label_conflicts` 在 `:853` 对没有 `next` 的动作直接跳过，不检查重名和角色。
  - `contracts/context-loading.manifest.json` 的 `fields` 卡指向 `:81-84` 的 `design-card-fields` 与 `design-card-fields-placement`，`permissions` 卡指向 `:85-88` 的 `design-card-permissions` 与 `design-writing-permissions-rules`；但 `design-writing-permissions-rules` 同时被常驻 `design-writing` pack 引用（`:103`），不能在本轮改动。
  - `context-pack.py --dry-run` 当前基线：`--stage design --mode simple --pass analysis` 为 9551 字符；`--stage design --mode full --pass writing` 为 30101 字符；加 `--card permissions` 为 31657 字符（增量 1556）；加 `--card fields` 为 31077 字符（增量 976）。`docs/iterations/version-history.md:26` 仍把 `2.3.0` 候选写成“原型 AntD 13 类页面库迁移”。

- **当前已观察到的表象**：
  - 同一对象、同一前置状态集合、同一目标状态集合的重复迁移；8+7 流转表执行角色为空；失败或逆向目标无法沿正向图回到回退前状态。这三类结构问题当前都不会被脚本报出。
  - `workflow.js` 同一流程内动作 `label` 或 `key` 重名，以及带 `next` 的动作 `roles` 缺失或为空数组，当前不会被报出；模板 `templates/prototype/src/workflow.js:62,77` 在角色缺失时会把动作视为所有角色可用，页面可能出现重复按钮或本应受角色限制的按钮对所有角色放行。
  - `permissions` 卡没有写清“所有两两互斥角色对”和“脱敏后显示值及列表、详情、排序、筛选、导出、汇总同一口径”；`fields` 卡没有写清“多来源取值优先级”和“明细行粒度及多行汇总”。
- V2 已在 2.2.0 切到零构建原生轻原型（`version-history.md:11`、`references/prototype-writing.md:29`），但 `2.3.0` 候选仍保留 AntD 页面库迁移，候选与实际架构不一致。

- **本轮执行前的待确认事项（现已决策）**：
  - D-1：原 `2.3.0` 的 AntD 候选是永久取消，还是顺延到 `2.4.0`。已决策 A：永久取消。
  - D-2：`REVERSE-EDGE-NO-FORWARD-PATH` 遇到失败目标是合法终态时，是直接跳过，还是报 INFO。已决策 A：跳过不报。
  - 真实业务项目是否仍有旧六列状态表依赖；本轮只通过夹具确认旧格式不新增错误，不遍历真实项目。

- **本轮目标**：
  - 在 `design-index.py` 补齐 3 个结构检查：`missing_transition_role`、`state_dup_transition`、`reverse_edge_no_forward_path`。
  - 在 `prototype-consistency-check.py` 补齐 `flow_action_invalid`。
  - 在两张按需卡内补 4 句短规则，常驻提示词零增长。
  - 用两个不相关业务模块的静态夹具和 15 项确定性测试验收，不跑 LLM 实测。

### 1.2 执行边界

- **本轮范围**：
  - `scripts/python/design-index.py`：只扩现有状态机解析后的检查，不新建工具、不新增中间产物、不提供 `--fix`。
  - `scripts/python/prototype-consistency-check.py`：只扩现有 `workflow.js` 动作循环，不新建解析器。
  - 测试：只改 `test-modeling-defects.py`、`test-design-index.py`、`test-prototype-consistency-check.py`、`test-context-loading.py`。
  - 规范：只改 `references/design-writing.md` 的 `design-card-permissions` 与 `design-card-fields-placement` 两个 marker 内文字。
  - 收口：只新增 `iteration-note-2.3.0.md`、`execution-report.md`，并更新 `docs/iterations/version-history.md`。

- **本轮不修改**：
  - `references/design-writing.md:259-267` 的 `design-writing-permissions-rules`；它是常驻 `design-writing` pack 的一部分，改它会增加常驻提示词。
  - `references/design-methodology.md`、`contracts/design-review-checklist.md`、`contracts/context-loading.manifest.json`、任何 `SKILL.md`。
  - `D:/work/ShitPM-v3`、任何业务项目的 Design/PRD/Prototype 产物；不执行 `git add`、`git commit`、`git push`。

- **允许修改的层**：
  - 规范层：`references/design-writing.md` 两张按需卡。
  - 实现层：两个现有只读脚本与四个现有测试文件。
  - 产物层：只验证 CLI 输出、上下文装载字符数和跨模块静态夹具；不生成真实项目产物。

- **执行前置条件**：
  - 本计划通过独立盲审并经主人确认；状态从 `待确认` 改为 `待执行`。
  - D-1、D-2 已记录结论；未记录时 T-0 停止。
  - 基线 15 个测试仍全绿；HEAD、标签、分支与 `77f875d` / `v2.2.1` / `prototype-shadcn` 一致。

- **不可逆动作**：无；不执行 Git 写操作，不修改 V3，不生成或覆盖任何真实项目产物。

## 2. 表象 → 根因映射

| ID | 表象 | 级别 | 根因 ID | 根因所在层 | 复现证据 | 同根因的其他表象 | 当前判断 |
|---|---|---|---|---|---|---|---|
| P-1 | 重复迁移、空执行角色、回退后无正向出路不被 `design-index.py` 报出 | P1 | RC-1 | 实现 | `design-index.py:1039-1065` 只收集字段，`:1086-1144` 只查终态/入边/失败引用，`:1691-1746` 无状态图诊断 | S-2、S-3 只靠人工 Review | 已确认 |
| P-2 | `workflow.js` 重名动作和状态机动作空角色不被报出，页面可能出现重复按钮或本应受角色限制的按钮对所有角色放行 | P1 | RC-2 | 实现 | `prototype-consistency-check.py:1038-1069` 只查未知操作/前置状态；`:853` 跳过无 `next`；模板 `workflow.js:62,77` 角色缺失即放行 | RP-P1-5 类 | 已确认 |
| P-3 | 权限卡只写“职责分离”，没写所有两两互斥角色对；脱敏只写“按角色”，没写显示值和全入口一致性 | P1 | RC-3 | 规范 | `design-writing.md:211`、`:266`；报告 C3 共 6 条 | PF-D16、PF-D17、RR-D05、RR-D13、RP-P1-12、RP-P2-4 | 已确认 |
| P-4 | 字段卡没写多个候选来源的取值优先级，也没写明细行粒度和多行汇总 | P1 | RC-4 | 规范 | `design-writing.md:182-205`、`:201`；`design-methodology.md:55`；报告 C4 共 4 条 | PF-D08、PF-D14、RP-P1-7、N-05 | 已确认 |
| P-5 | `2.3.0` 候选仍是 AntD 13 类页面库迁移，与已切换的原生轻原型不一致 | P2 | RC-5 | 文档/版本治理 | `version-history.md:26` 与 `:11` | 无 | 已确认，待 D-1 |

## 3. 根因证据

### RC-1｜状态机结构只解析不校验

- **根因描述**：`_extract_state_machines` 已把 8+7 流转表解析成 `object`、`from_states`、`to_states`、`operator`、`failure_states`（`design-index.py:1039-1065`），但后续只检查终态出边、非终态无出边、非初始态无入边、单向无终态和失败引用非法（`:1086-1144`）。没有“执行角色为空”“同路径角色交集重复”“回退目标可达性”三类检查。
- **复现步骤**：
  1. 用 8+7 夹具构造两条 `待收货→待验收`、执行角色都为 `仓管员` 的迁移；再造一条执行角色为空的迁移；再造一条失败目标为非终态、只能走到终态而回不到前置状态的迁移。
  2. 执行 `python scripts/python/design-index.py compile --project-root <夹具根>`。
  3. 当前代码路径不会产生对应错误码，退出码仍由 `errors` 决定。
- **复现结果**：`design-index.py:1039-1065` 只赋值，不校验；`:1086-1144` 无相关分支；`:1691-1746` 的 `diagnostics` 只处理空实体、旧六列和旧契约表；`:1771` 的 `ok` 只看 `errors`。
- **为什么不是表象级补丁**：任何项目只要出现同路径重复迁移、空执行角色或回退死锁都会复现，不是某一条设计写错。
- **现有机制为什么没解决**：`references/design-state-format.md:79-80` 已定义 S-2、S-3，`contracts/design-review-checklist.md:23-24` 也要求人工核对；但没有脚本判据，Review 漏看就会进入 PRD/Prototype。
- **证据边界**：
  - **已证明**：源码中不存在这三类检查分支，现有测试也没有对应错误码。
  - **仅推断**：真实项目存在这类写法；报告已给出设备租赁实例，但本轮不遍历真实项目。
  - **待验证**：用仓储入库、请假审批两个夹具证明正反例，并证明旧六列不新增错误。

### RC-2｜workflow.js 动作只对账名称，不校验结构

- **根因描述**：`_parse_workflows` 只负责把 `workflows` 对象解析成 Python 字典（`prototype-consistency-check.py:638-653`）；动作循环 `:1038-1069` 只检查 `operation/label/key` 是否在 Design 操作集合、`from` 是否引用已定义状态键。没有检查同一流程内 `label`/`key` 重复，也没有检查带 `next` 的动作 `roles` 是否为空。
- **复现步骤**：
  1. 在 `output/prototype/src/workflow.js` 写两个 `label` 都是“提交”的动作，或两个 `key` 都是 `submit` 的动作；再写一个带 `next` 但无 `roles` 或 `roles: []` 的动作。
  2. 执行 `python scripts/python/prototype-consistency-check.py --project-root <夹具根>`。
  3. 当前只有未知操作/未定义前置状态会报；重名和空角色不进入 `deterministic_conflicts`。
- **复现结果**：`:1038-1069` 无重名/角色分支；`:849-877` 的 `_verbatim_action_label_conflicts` 在 `:853` 直接跳过无 `next` 动作，且只比较标签；`:1074-1075` 只在已有冲突时退出 1。
- **为什么不是表象级补丁**：所有使用 `workflow.js` 的原生原型共用这个数据形状，换一个模块仍会出现。
- **现有机制为什么没解决**：`templates/prototype/src/workflow.js:62,77` 用 `action.roles && ...` 做守卫；`roles` 缺失时等价于所有角色都可执行，但脚本没有把“状态机动作必须有角色”变成结构门禁。
- **证据边界**：
  - **已证明**：现有解析器和动作循环没有这两类检查，模板在角色缺失时放行。
  - **仅推断**：真实项目是否已有空角色动作；报告 RP-P1-5 给出过实例。
  - **待验证**：用仓储入库、请假审批两个 `workflow.js` 夹具证明正反例。

### RC-3｜权限卡缺两个可核对判据

- **根因描述**：`design-card-permissions`（`design-writing.md:206-258`）只写“先写默认权限，再写角色例外、数据范围、字段权限例外和敏感操作限制”（`:211`），并指向权限三项必答；常驻的 `design-writing-permissions-rules:266` 只泛写“职责分离”，没有要求列出所有两两互斥角色对，也没有写脱敏后的显示值和全入口一致性。
- **复现步骤**：
  1. 打开 `references/design-writing.md` 的 `design-card-permissions` marker。
  2. 对照报告 C3 的 6 条缺陷：三权分离只写一对、价格脱敏漏服务费比例和优惠折扣、列表/详情/导出/排序/筛选口径不一致。
  3. 卡内没有对应判据，Review 只能凭经验追问。
- **复现结果**：`:211` 只写写作顺序；`:266` 只有“职责分离”四个字和人员变动兜底，没有“所有两两互斥角色对”；全文没有“脱敏后的显示值”和“列表、详情、排序、筛选、导出、汇总同一口径”的组合判据。
- **为什么不是表象级补丁**：缺的是两个跨项目通用的权限判据，不是设备租赁项目的角色名或价格字段。
- **现有机制为什么没解决**：`contracts/design-review-checklist.md:25` 只要求“权限和数据范围可执行”，没有把两两互斥和脱敏一致性列为可核对项。
- **证据边界**：
  - **已证明**：`design-writing.md` 卡内没有这两句判据；报告 C3 逐条给出缺陷。
  - **仅推断**：补句后 Review 能稳定发现同类问题；需真实 Design 验证。
  - **待验证**：用 `context-pack.py --dry-run` 证明只进入 `permissions` 卡，不进入常驻 pack。

### RC-4｜字段卡缺来源优先级和行粒度

- **根因描述**：`design-card-fields-placement`（`design-writing.md:182-205`）列了列表、筛选、排序、导入导出、批量、跨系统字段等页面规则，并在 `:201` 要求“字段和操作事实在对应位置完整定义”，但没有写多个候选来源的取值优先级；`design-card-fields`（`design-methodology.md:38-59`）只写字段全集和布局，`:55` 要求不同来源不得合并，但没有写“两个来源都有值或都为空时取哪个”，也没有写“明细行是一条业务对象一行还是一条计费段一行、多行如何汇总”。
- **复现步骤**：
  1. 打开两张字段卡 marker。
  2. 对照报告 C4 的 4 条缺陷：合同与订单两个来源都有值时取哪个、设备行是一条设备一行还是价格段一行、多服务费单如何汇总。
  3. 卡内没有对应判据。
- **复现结果**：`design-writing.md:187-192` 只有页面规则清单；`:201` 只要求完整定义；`design-methodology.md:55` 只禁止合并来源，没有优先级和行粒度。
- **为什么不是表象级补丁**：缺的是字段建模的两个通用判断点，换成仓储入库或请假审批同样需要。
- **现有机制为什么没解决**：`contracts/design-review-checklist.md:28` 只要求字段事实完整，没有把来源优先级和明细行粒度列为可核对项。
- **证据边界**：
  - **已证明**：两张字段卡没有这两句判据；报告 C4 逐条给出缺陷。
  - **仅推断**：补句后设计者会写出唯一取值；需真实 Design 验证。
  - **待验证**：用 `context-pack.py --dry-run` 证明只进入 `fields` 卡。

### RC-5｜版本候选未跟随原生轻原型切换

- **根因描述**：`docs/iterations/version-history.md:26` 仍把 `2.3.0` 候选写成“原型 AntD 13 类页面库迁移”，但 2.2.0 已完成三场景原生轻原型重构（`:11`），V2 当前模板是零构建原生轻原型（`references/prototype-writing.md:29`）。候选未随架构切换更新，继续保留会误导下一轮排期。
- **复现步骤**：
  1. 读 `version-history.md` 主表和候选表。
  2. 对照 2.2.0 备注与仓库当前 `templates/prototype` 结构。
  3. 候选内容与实际架构不一致。
- **复现结果**：`:26` 仍写 AntD 13 类页面库迁移；`:11` 已写原生轻原型重构。
- **为什么不是表象级补丁**：这是版本治理的候选基线问题；不处理会让 2.3.0 的版本含义分叉。
- **现有机制为什么没解决**：`version-history.md` 没有“架构切换后自动失效候选”的机制，只能人工在版本收口时核对。
- **证据边界**：
  - **已证明**：候选行与 2.2.0 备注冲突。
  - **仅推断**：主人可能仍想保留 AntD 作为未来素材；所以列入 D-1，不自行删除。
  - **待验证**：D-1 结论写入 T-6 的版本历史改动。

## 4. 三层归属

| 根因/改动 ID | 根因或改动 | 修复层 | 规范层依赖 | 实现层依赖 | 产物层证据 | 不替代的验收 |
|---|---|---|---|---|---|---|
| RC-1 / F-1 | 状态机空角色、重复迁移、回退可达性检查 | 实现 | `references/design-state-format.md:79-80`（S-2、S-3，已存在，不改） | `scripts/python/design-index.py` | 两个业务模块夹具的 CLI JSON 与退出码 | 不能替代真实 Design 的业务语义审查 |
| RC-2 / F-2 | `workflow.js` 动作重名、空角色检查 | 实现 | `references/prototype-writing.md:130-132`；`templates/prototype/src/workflow.js:62,77`（已存在，不改） | `scripts/python/prototype-consistency-check.py` | 两个业务模块 `workflow.js` 夹具的冲突清单 | 不能替代浏览器点击和角色切换验证 |
| RC-3 / F-4 | 权限两两互斥、脱敏显示值与全入口一致性 | 规范 | `references/design-writing.md:206-258` | `contracts/context-loading.manifest.json:85-88`（不改） | `context-pack.py --dry-run` 的 `permissions` 卡字符数 | 不能替代 Design Review 的权限判断 |
| RC-4 / F-5 | 字段来源优先级、明细行粒度 | 规范 | `references/design-writing.md:182-205` | `contracts/context-loading.manifest.json:81-84`（不改） | `context-pack.py --dry-run` 的 `fields` 卡字符数 | 不能替代 Design Review 的字段判断 |
| RC-1/RC-2 / F-3 | 正反例、跨模块和角色门禁回归 | 实现（测试） | 无 | 四个现有测试文件 | 目标测试与 15 项全量测试输出 | 不能替代真实项目全量实测 |
| RC-5 / F-6 | 版本候选处置 | 文档/版本治理 | `AGENTS.md` 第 2 节；`version-history.md` | 无 | 版本历史链接、状态和候选行 | 不能证明 AntD 迁移已实现或已评估 |

### 4.1 规范层

- **权威文件**：`references/design-writing.md` 的 `design-card-permissions`（`:206-258`）和 `design-card-fields-placement`（`:182-205`）。两段都被 `contracts/context-loading.manifest.json:81-88` 的按需卡引用。
- **本轮修复的规则**：
  - `permissions` 卡补 2 句：所有两两互斥角色对逐个写清；字段脱敏写清脱敏后的显示值，并逐项说明列表、详情、排序、筛选、导出、汇总是否适用同一口径，不能只写“按角色脱敏”。同时改写该卡 `:213` 的定位句，避免“本节只说明写作顺序”与新增判据自相矛盾。
  - `fields` 卡补 2 句：同一字段有多个候选来源时写清取值优先级和同有值/同为空时的取值；明细行写清行粒度（一条业务对象一行还是一条计费段一行）和多行汇总方式，不能只写“按明细展示”。
- **规则不负责的内容**：具体角色名、具体字段值、具体业务公式；这些仍由项目和 Design 事实决定。
- **规范层完成条件**：
  - 4 句都在上述两个 marker 内，逐字可定位，无重复表述；`permissions` 卡 `:213` 定位句已同步改写。
  - 不修改 `design-writing-permissions-rules`（`:259-267`）和 `design-methodology.md`，保证 `design-writing` 常驻 pack 零增长（`analysis` 9551、`writing` 30101 均不变），并保持 `design-review-checklist.md:28` 对 `design-writing.md` 的既有引用有效。
  - `contracts/design-review-checklist.md:25,28` 不复制规则，仅复核现有引用已覆盖。

### 4.2 实现层

- **权威实现或真实消费者**：`scripts/python/design-index.py`、`scripts/python/prototype-consistency-check.py`；真实消费者是 Design 编译/检查命令和 Prototype 一致性检查命令。
- **本轮修复的机制**：
  - `design-index.py` 在现有 `errors` 与 `diagnostics` 上扩展；新增非阻断条目带 `severity: warning|info`（沿用 `prd-style-lint.py:40` 的既有词表），不新增 `warnings` 顶层字段；`compile` 的 `ok` 仍由 `errors` 决定，`check` 的 `valid` 语义不变，退出码判定方式不变（新错误按既有规则参与）。
  - `prototype-consistency-check.py` 在现有 `deterministic_conflicts` 上扩展；任一 `flow_action_invalid` 进入冲突清单并退出 1。
- **实现层不承担的判断**：重复迁移是否真的业务重复、角色是否符合业务职责、字段来源优先级在业务上是否正确；这些仍由人工 Review。
- **实现层完成条件**：
  - 三类 Design 结构检查与一类 Prototype 动作检查的确定性行为都已验证。
  - 旧六列状态表、无状态机页面、无 `next` 的通用界面动作不被误伤。
  - `design-index.py compile` 仍只写既有派生索引路径（`:27`、`:1579`），不新增中间产物；两个脚本都没有 `--fix`。

### 4.3 产物层

- **目标产物**：仓储入库、请假审批两个不相关业务模块的静态 Design/Prototype 夹具，以及 `context-pack.py --dry-run` 的装载结果。
- **本轮要证明的结果**：同一套检查能在一个模块命中、在另一个模块不误报；空角色、重复迁移、回退死锁、动作 `key` 重名和同前置状态的按钮重名都能稳定报出；4 句规则只进入对应按需卡。
- **产物层不接受的替代证据**：仅 15 项测试全绿、仅脚本退出 0、仅 `ok: true` 都不算产物层完成；必须看到具体错误码、严重度、退出码和字符数。
- **产物层完成条件**：
  - 两个模块的正反例均有原始 JSON 证据。
  - 常驻 `analysis` pass 保持 9551、`writing` pass（无 `--card`）保持 30101；两个按需卡增量各不超过 120 字符（`permissions` ≤31777、`fields` ≤31197）。
  - 4 句新规则不出现在无 `--card` 的 `writing` pass 输出中。
  - 未跑真实项目时明确写“真实项目未验证”，不把静态夹具写成真实产物通过。

## 5. 用户必须决策的事项

| ID | 决策问题 | 为什么阻塞 | 选项及取舍 | 影响层 | 影响范围 | 当前状态 |
|---|---|---|---|---|---|---|
| D-1 | `version-history.md:26` 的原 `2.3.0` 候选“原型 AntD 13 类页面库迁移”如何处理 | T-6 必须知道删除还是移动候选行，否则版本含义分叉 | A（推荐）：永久取消，2.2.0 已切零构建原生轻原型，AntD 页面库不再适用，在 2.3.0 迭代说明记录取消原因；B：顺延到 `2.4.0`，改候选行版本号和触发条件 | 规范/版本治理 | `version-history.md`、`iteration-note-2.3.0.md` | 已决策：A（主人 2026-12-08 确认） |
| D-2 | `REVERSE-EDGE-NO-FORWARD-PATH` 遇到失败目标是合法终态（已作废、已取消）时怎么处理 | 决定检查是否跳过或报 INFO，直接影响误报和测试预期 | A（推荐）：跳过不报，终态表示流程结束，S-2 只约束可继续推进的非终态回退，零误报；B：报 INFO，保留可见性但合法取消会进入诊断，需要人工过滤 | 实现 | `design-index.py`、`test-modeling-defects.py` | 已决策：A（主人 2026-12-08 确认） |

## 6. 执行顺序

| 步骤 | 前置条件 | 层级 | 动作 | 修改范围 | 交付物 | 完成判据 | 失败后的动作 |
|---|---|---|---|---|---|---|---|
| T-0 | 计划已确认 | 证据 | 冻结基线：分支、HEAD、标签、15 项测试、4 个 dry-run 字符数、工作区状态 | 无（只读） | 基线记录 | 分支 `prototype-shadcn`、HEAD `77f875d`、标签 `v2.2.1`；15/15 绿；字符数 9551/30101/31657/31077；工作区只有 3 个既存未跟踪 `HANDOFF-*.md` 与本轮计划目录 `docs/iterations/2.3.0/` | 停止，不修无关问题 |
| T-1 | T-0 完成 | 规范 | 在 `design-card-permissions` 和 `design-card-fields-placement` 内补 4 句，并改写 `:213` 定位句 | `references/design-writing.md` 两个 marker | 规范差异 | 4 句逐字落位；`:213` 定位句已改写；常驻 `design-writing-permissions-rules` 未改；Review 引用未改 | 停止；不复制到常驻或第三个文件 |
| T-2 | T-0 完成；D-2 已决策 | 实现 | 扩 `design-index.py`：补空角色错误、重复迁移诊断、回退可达性诊断 | `scripts/python/design-index.py` | 代码差异 | `missing_transition_role` 进 `errors`，`compile` 退出 1；另两项进 `diagnostics`、带 `severity`、退出 0；`check` 维持索引一致性语义；旧六列不新增错误 | 停止；不放宽判据 |
| T-3 | T-2 完成 | 实现 | 扩 `prototype-consistency-check.py`：补 `flow_action_invalid` | `scripts/python/prototype-consistency-check.py` | 代码差异 | 同流程 `key` 重名、`from` 有交集或缺失的 `label` 重名、带非空 `next` 动作的 `roles` 非法进 `deterministic_conflicts` 并退出 1；`from` 不相交的同名 `label` 不报；无 `next` 动作不要求角色 | 停止；只修夹具中确实不合法的旧写法 |
| T-4 | T-1、T-2、T-3 完成 | 实现（测试） | 补正反例、跨仓储入库/请假审批夹具、旧格式兼容、卡装载与双常驻零增长断言 | 四个测试文件 | 测试差异 | 每个新码至少有 1 个正例和 1 个反例；两个模块各至少覆盖 1 个正例（合法通过）与 1 个反例（命中新码）；旧六列不新增错误；卡规则只在对应 marker，4 句不出现在无 `--card` 的 `writing` pass 输出 | 停止；不扩大到新工具 |
| T-5 | T-1～T-4 完成 | 产物/验证 | 跑目标测试、15 项全量、4 个 dry-run、`--fix` 扫描、`git status` | 无（只读） | 验收输出 | 目标测试全绿；15/15 全绿；常驻 `analysis` 9551 与 `writing` 30101 均不变；`permissions` ≤31777；`fields` ≤31197；无 `--fix`；无意外文件 | 停止，按 §8 处理 |
| T-6 | T-5 完成；D-1 已决策 | 文档/版本治理 | 写迭代说明与执行报告，按 D-1 处置候选行，更新版本历史 | `docs/iterations/2.3.0/iteration-note-2.3.0.md`、`execution-report.md`、`docs/iterations/version-history.md` | 三件套与版本行 | 三件套齐全；版本号/状态/相对链接一致；候选行按 D-1 删除或移到 `2.4.0`；不夹带代码或规范改动 | 停止；只修文档一致性 |

## 7. 每步完成判据

### 7.1 步骤判据

#### T-0｜基线冻结

- **输入**：`D:/work/ShitPM` 当前工作区、15 个 `scripts/python/test-*.py`、`contracts/context-loading.manifest.json`、`docs/iterations/version-history.md`。
- **动作**：记录 `git branch --show-current`、`git rev-parse HEAD`、`git describe --tags --exact-match`、`git status --short`；复跑 15 项测试；复跑 4 个 dry-run。
- **必须留下的证据**：分支/HEAD/标签原始输出；15 项测试汇总；4 个 `characters` 数值；工作区未跟踪文件清单（3 个既存 HANDOFF 与本轮计划目录）。
- **完成判据**：
  - 分支、HEAD、标签与 `prototype-shadcn` / `77f875d` / `v2.2.1` 一致。
  - 15 项测试全绿；若不全绿，先记录基线失败，不在本轮修复。
  - 字符数为 9551 / 30101 / 31657 / 31077；工作区只有 3 个既存未跟踪 `HANDOFF-*.md` 与本轮计划目录 `docs/iterations/2.3.0/`。
- **不能据此宣布的结论**：不能据此宣布新检查有效或真实项目可用。

#### T-1｜按需卡短规则

- **输入**：`design-writing.md:182-205`、`:206-258` 两个 marker；`context-loading.manifest.json:81-88`。
- **动作**：只在两个 marker 内插入 4 句，并按 F-4 改写 `design-card-permissions` 内 `:213` 定位句；不改 `design-writing-permissions-rules`、`design-methodology.md`、Review 清单。
- **必须留下的证据**：4 句与 `:213` 改写后的逐字文本；marker 起止行；`git diff --word-diff -- references/design-writing.md` 只出现 `design-writing.md` 两个区段。
- **完成判据**：
  - 4 句逐字落在正确 marker 内，语句通顺，无重复；`:213` 改为「权限三项必答的完整判据见本文『权限三项必答（唯一定义处）』；本节说明写作顺序，并补充职责分离与字段脱敏的细化展开要求。」
  - 常驻 `design-writing` pack 不含新增句子；`design-card-permissions`、`design-card-fields-placement` 各自只被对应卡引用。
  - `contracts/design-review-checklist.md:25,28` 既有引用仍指向 `design-writing.md`，不需要改正文。
- **不能据此宣布的结论**：不能宣布所有项目都会写全权限或字段事实；规则只是判据。

#### T-2｜状态机结构检查

- **输入**：`design-index.py:1039-1065` 的 `transition` 结构、`:1086-1144` 的现有检查、`:1691-1746` 的 diagnostics、`:1771-1800` 的退出码。
- **动作**：在 8+7 流转表解析后补 `missing_transition_role`；新增状态机诊断函数，补 `state_dup_transition` 和 `reverse_edge_no_forward_path`。四条实现约定：① 遍历 `data["state_machines"]` 时按单台非 legacy `machine` 独立执行，天然隔离多模块同名对象；② `state_dup_transition` 跳过 `not from_states or not to_states`，`reverse_edge_no_forward_path` 跳过 `not from_states`；③ 正向图只取该 machine 全部流转行的 `from_states -> to_states` 边（不含 `failure_states`），`failure_states` 只解析「失败与逆向」列；④ 角色切分使用 `re.split(r"[、,，/／]+", ...)`，诊断按 `(source_file_id, object, line, code)` 排序。旧六列路径不进入新检查。
- **必须留下的证据**：`compile`/`check` 的原始 JSON，包含 `errors`、`diagnostics`、`severity`、退出码；旧六列夹具的 `diagnostics` 无新码；多模块同名对象的隔离证据。
- **完成判据**：
  - 空执行角色（含缺失列、空白、`—`、`-`、`无`）进 `errors`；`compile` 退出 1，`check` 维持既有索引一致性语义（索引一致时退出 0 且在 JSON 输出 `errors`/`diagnostics`）；`系统` 视为有效角色。
  - 同对象同前置/目标集合、人类角色有交集进 `diagnostics` 且 `severity=warning`；两边全为“系统”或交集仅含“系统”进 `diagnostics` 且 `severity=info`；无角色交集不报；均按单台 machine 独立判断，多模块同名对象不互相比较；`state_dup_transition` 跳过 `not from_states or not to_states`。
  - 失败目标 F 未在状态清单定义时交给现有 `invalid_failure_reference`，新检查跳过；F 已定义且非终态、不属于前置状态、不能沿正向图到达任一前置状态时进 `diagnostics` 且 `severity=warning`；F 是终态时按 D-2 执行；`reverse_edge_no_forward_path` 跳过 `not from_states`；正向图只取该 machine 全部流转行的 `from_states -> to_states` 边（不含 `failure_states`），`failure_states` 只解析「失败与逆向」列。
  - 角色切分正则同时匹配全角/半角 `re.split(r"[、,，/／]+", ...)`；诊断按 `(source_file_id, object, line, code)` 确定性排序；同一输入重复编译结果一致。
- **不能据此宣布的结论**：不能宣布重复迁移在业务上一定错误；脚本只报结构交集。

#### T-3｜workflow 动作检查

- **输入**：`prototype-consistency-check.py:638-653` 的解析结果、`:1038-1069` 的动作循环、`:1074-1075` 的退出码。
- **动作**：在同一流程内建 `key` 全表与 `label` 按前置状态集合的表；`key` 重复直接非法；`label` 仅在与已有动作的 `from` 集合有交集（或任一方缺少/为空 `from`）时判非法；`next` 按非空字符串或含至少一个非空字符串的列表识别；`roles` 必须是非空字面量 `list` 且每个元素为非空 `str`；每个非法动作只产生一条 `flow_action_invalid`，把多个原因放进 `reasons`。
- **必须留下的证据**：重复 `key`、`from` 相交或缺失的重复 `label`、`from` 不相交的同名 `label`、缺 `roles`、`roles: []`、`roles: ['']`、`roles: ['admin', '']`、`roles` 非数组或未求值标识符、`next` 为字符串与列表的原始 JSON；无 `next` 动作的通过 JSON。
- **完成判据**：
  - 同流程 `key` 重复进 `deterministic_conflicts` 并退出 1；`label` 相同且 `from` 状态集合有交集（或任一方缺少/为空 `from`）同样非法；`from` 互不相交的多级审批复用同一按钮文案“审批通过”不报。
  - 带非空 `next` 的动作才检查 `roles`：`next` 同时识别非空字符串与含至少一个非空字符串的列表；`roles` 必须是非空字面量 `list` 且每个元素均为非空 `str`，缺失、非数组、空数组、含空字符串与未求值标识符均非法；每个非法动作只产生一条 `flow_action_invalid`，`reasons` 记录多个原因。
  - 不同流程之间重名不报；无 `next` 的动作不检查 `roles`，但仍参与 `key` 重名与 `label` 交集检查。
  - 不新增解析器、不改变现有未知操作/未定义前置状态错误码。
- **不能据此宣布的结论**：不能宣布按钮在浏览器里的角色显隐一定正确；还需真实原型巡检。

#### T-4｜测试夹具

- **输入**：`test-modeling-defects.py`、`test-design-index.py`、`test-prototype-consistency-check.py`、`test-context-loading.py` 现有夹具和辅助函数。
- **动作**：补仓储入库与请假审批两个模块的状态机/动作正反例（含多级审批 `from` 不相交的同名按钮）；补旧六列兼容；补卡规则只进对应 marker 的断言和双常驻零增长断言；更新现有 `WORKFLOW_OK`、`CURRENT_WORKFLOW` 和旧六列 workflow 夹具的角色。
- **必须留下的证据**：每个新码的命中用例和未命中用例；两个模块名称出现在测试输出；旧六列无新错误码；无 `--card` 的 `writing` pass 不含 4 句新规则。
- **完成判据**：
  - 每个新码至少 1 个正例和 1 个反例。
  - 仓储入库、请假审批两个模块各至少覆盖 1 个正例（合法通过）与 1 个反例（命中新码）。
  - 现有 15 项测试仍全绿。
  - `test-context-loading.py` 断言 4 句新规则不出现在无 `--card` 的 `writing` pass 输出中，并断言 `analysis` 9551、`writing` 30101 两个基线不变。
- **不能据此宣布的结论**：不能宣布真实项目全量通过；测试只覆盖静态夹具。

#### T-5｜确定性验收

- **输入**：T-1～T-4 的全部改动。
- **动作**：跑目标测试和 15 项全量；跑 4 个 dry-run；扫描 `--fix`；检查 `git status`。
- **必须留下的证据**：目标测试输出；15 项测试汇总；4 个 `characters`；`--fix` 无匹配；`git status --short`。
- **完成判据**：
  - 目标测试全绿，15/15 全绿。
  - `analysis` 常驻 9551 不变；`writing`（无 `--card`）30101 不变；`permissions` ≤31777；`fields` ≤31197；4 句新规则不出现在 `writing` 常驻 pass 输出中。
  - 两个脚本无 `--fix`；工作区只有本轮预期文件和 3 个既存 HANDOFF。
- **不能据此宣布的结论**：不能据此宣布真实业务项目有效；未跑 LLM 实测。

#### T-6｜版本收口

- **输入**：T-5 验收结果、D-1 结论、`templates/iteration-note.md` 的双读者结构。
- **动作**：写 `iteration-note-2.3.0.md` 和 `execution-report.md`；在 `version-history.md` 新增 2.3.0 行；按 D-1 删除或移动 AntD 候选行。
- **必须留下的证据**：三件套文件；版本历史 diff；相对链接检查；状态词一致性检查。
- **完成判据**：
  - 迭代说明包含“面向使用者”和“面向研发团队”两部分，根因写稳定机制和证据位置。
  - 执行报告按规范层、实现层、产物层分别给结论；不得用测试通过替代产物层。
  - 版本历史行、计划、迭代说明、执行报告的版本号和状态词一致；D-1 处置有明确去向。
- **不能据此宣布的结论**：不能宣布未验证的真实项目有效。

### 7.2 每项改动卡

#### F-1｜design-index 三类状态机检查

- **表象**：P-1。
- **根因**：RC-1。
- **根因证据**：`design-index.py:1039-1065`、`:1086-1144`、`:1509-1513`、`:1691-1746`、`:1771-1800`。
- **修复层**：实现层。
- **修改内容**：新增 `missing_transition_role`（`errors`，`compile` 退出 1、`check` 索引一致时退出 0）；新增 `state_dup_transition`（`diagnostics`，warning/info，退出 0）；新增 `reverse_edge_no_forward_path`（`diagnostics`，warning，退出 0）。四条实现约定：① 遍历 `data["state_machines"]` 时按单台非 `legacy_state_table` 的 machine 独立执行，多模块同名对象不互相比较；② `state_dup_transition` 跳过 `not from_states or not to_states`，`reverse_edge_no_forward_path` 跳过 `not from_states`；③ 正向图只取该 machine 全部流转行的 `from_states -> to_states` 边（不含 `failure_states`），`failure_states` 只解析「失败与逆向」列；④ 角色用 `re.split(r"[、,，/／]+", ...)` 拆分并去空白，诊断按 `(source_file_id, object, line, code)` 确定性排序。`系统` 不计入人类角色；人类角色有交集报 warning，交集仅含“系统”报 info。失败目标未定义时由现有 `invalid_failure_reference` 处理、新检查跳过；F 为终态时按 D-2 执行。
- **不修改哪一层**：不改 `references/design-state-format.md` 的 S-2/S-3 定义，不改旧六列解析器，不改 `compile` 的 `ok=not errors`、`check` 的 `valid` 语义与退出码判定方式，不改索引 schema。
- **最终产物证据**：两个业务模块的 `compile`/`check` JSON，含错误码、严重度、行号和退出码。
- **仅有哪种证据时仍不能宣布完成**：只有 15 项测试全绿、没有两个模块的正反例时不能宣布完成。

#### F-2｜workflow 动作非法检查

- **表象**：P-2。
- **根因**：RC-2。
- **根因证据**：`prototype-consistency-check.py:638-653`、`:1038-1069`、`:1074-1075`；`templates/prototype/src/workflow.js:20,58-63,74`。
- **修复层**：实现层。
- **修改内容**：新增 `flow_action_invalid`：同流程 `key` 重复直接非法；`label` 重复仅在与已有动作的 `from` 状态集合有交集（或任一方缺少/为空 `from`）时非法，`from` 互不相交的多级审批复用同一按钮文案不报；`next` 同时识别非空字符串（`isinstance(v, str) and v.strip()`）与含至少一个非空字符串的列表（`isinstance(v, list) and any(isinstance(x, str) and x.strip() for x in v)`）；带非空 `next` 的动作，`roles` 必须是非空字面量 `list` 且每个元素均为非空 `str`（拦截缺失、非数组、空数组、`['']`、`['admin', '']` 与未求值标识符）；每个非法动作只产生一条，`reasons` 记录多个原因；进 `deterministic_conflicts`，退出 1。
- **不修改哪一层**：不改 `workflow.js` 模板本身，不改 `runAction` 行为，不改现有未知操作/未定义前置状态错误码，不新增行号解析器。
- **最终产物证据**：两个业务模块 `workflow.js` 的冲突清单和退出码；多级审批 `from` 不相交同名按钮的通过证据；无 `next` 动作通过证据。
- **仅有哪种证据时仍不能宣布完成**：只有重复 `label` 一个反例、没有空角色和 `key` 重复时不能宣布完成。

#### F-3｜测试与跨模块夹具

- **表象**：P-1、P-2。
- **根因**：RC-1、RC-2。
- **根因证据**：现有 15 项测试没有新错误码；三个现有 `next` 夹具位置共 5 个动作无角色（`test-modeling-defects.py:314-315`、`:618`；`test-prototype-consistency-check.py:411-412`）。
- **修复层**：实现层（测试）。
- **修改内容**：在四个现有测试文件补正反例、旧格式兼容、两个模块夹具（含多级审批 `from` 不相交同名按钮）、卡装载与双常驻零增长断言；给三个现有 `next` 夹具补 `roles`。
- **不修改哪一层**：不新建测试框架，不改生产脚本来迁就夹具，不扩大测试范围到真实项目。
- **最终产物证据**：目标测试输出、15 项全量输出、跨模块用例名称。
- **仅有哪种证据时仍不能宣布完成**：只有一个模块的用例时不能宣布跨模块成立。

#### F-4｜permissions 卡 2 句与定位句

- **表象**：P-3。
- **根因**：RC-3。
- **根因证据**：`design-writing.md:206-258`、`:211`、`:213`、`:266`；报告 C3。
- **修复层**：规范层。
- **修改内容**：在 `design-card-permissions` 内补：①「职责分离必须逐个写清所有两两互斥的角色对，不只写一对。」②「字段脱敏必须写清脱敏后的显示值，并逐项说明列表、详情、排序、筛选、导出、汇总是否适用同一脱敏口径，不能只写“按角色脱敏”。」同步微调该卡 `:213` 为「权限三项必答的完整判据见本文『权限三项必答（唯一定义处）』；本节说明写作顺序，并补充职责分离与字段脱敏的细化展开要求。」；按两个列表符计算增量 113 字符，纳入 `permissions ≤120` 字符预算内。
- **不修改哪一层**：不改 `design-writing-permissions-rules`（常驻）、不改 Review 清单正文、不改 `SKILL.md`。
- **最终产物证据**：`context-pack.py --dry-run --card permissions` 的章节清单和字符数（≤31777）。
- **仅有哪种证据时仍不能宣布完成**：只有文字写入、没有常驻零增长证据时不能宣布完成。

#### F-5｜fields 卡 2 句

- **表象**：P-4。
- **根因**：RC-4。
- **根因证据**：`design-writing.md:182-205`、`:201`；`design-methodology.md:55`；报告 C4。
- **修复层**：规范层。
- **修改内容**：在 `design-card-fields-placement` 内补：①「同一字段有多个候选来源时，必须写清取值优先级，以及各来源同时有值或同时为空时分别取哪个。」②「明细行写清行粒度（按业务对象成行还是按计费段成行）及多行汇总展示方式，不能只写“按明细展示”。」；按两个列表符计算增量 97 字符，控制在 120 字符内。
- **不修改哪一层**：不改 `design-methodology.md` 的 `design-card-fields`，不改 Review 清单正文，不改模板字段表头。
- **最终产物证据**：`context-pack.py --dry-run --card fields` 的章节清单和字符数（≤31197）。
- **仅有哪种证据时仍不能宣布完成**：只有文字写入、没有 `fields` 卡字符数证据时不能宣布完成。

#### F-6｜版本历史处置

- **表象**：P-5。
- **根因**：RC-5。
- **根因证据**：`version-history.md:11`、`:26`。
- **修复层**：文档/版本治理。
- **修改内容**：新增 2.3.0 版本行；D-1 选 A 时删除 AntD 候选行，并在 `iteration-note-2.3.0.md` 记录取消原因；D-1 选 B 时把候选行版本号改为 `2.4.0` 并更新触发条件。
- **不修改哪一层**：不修改 2.2.0/2.2.1 历史行；不修改计划正文的产品范围。
- **最终产物证据**：版本历史 diff、三件套链接、状态词一致性检查。
- **仅有哪种证据时仍不能宣布完成**：只有版本行新增、没有候选行去向记录时不能宣布完成。

## 8. 失败/停止条件

| 触发条件 | 说明 | 处理动作 | 是否允许继续 |
|---|---|---|---|
| D-1 或 D-2 未决策 | T-2/T-6 无法确定终态处理和候选行去向 | 停止，等待主人决策 | 否 |
| 基线 15 项测试不全绿 | 无法区分基线失败与本轮失败 | 停止，记录基线失败；本轮不修无关问题 | 否 |
| 新检查命中合法旧六列或简单模式 | 说明判据过宽或范围放错 | 停止，收窄到非 legacy 的 8+7；不得删除检查 | 否 |
| `diagnostics` 的 warning/info 改变退出码 | 违反“非阻断”要求 | 停止，修回 `ok=not errors` 的既有语义 | 否 |
| 常驻 pass 字符数增长（`analysis` ≠9551 或 `writing` ≠30101） | 违反零增长边界 | 停止，把文字移回对应按需 marker | 否 |
| 单卡增量超过 120 字符（`permissions` >31777 或 `fields` >31197） | 违反小增量边界 | 停止，压缩规则措辞 | 否 |
| 必须修改第三张规范文件或 Review 清单正文 | 超出“仅改 2 张按需卡”的范围 | 停止，向主人申请扩围 | 否 |
| 15 项测试全绿但两个业务模块正反例缺失 | 证据不足以证明跨模块 | 标记部分完成，不得宣布完成 | 否 |

## 9. 最终验收

### 9.1 规范是否正确

- **权威文件**：`references/design-writing.md:182-205`、`:206-258`。
- **规则一致性证据**：4 句逐字落在两个 marker；`permissions` 卡 `:213` 已按 F-4 改写；`design-writing-permissions-rules:259-267` 未改；`design-methodology.md` 未改；Review 清单 `:25,28` 仍引用同一文件。
- **冲突表述检查**：`design-writing.md:213` 已随新增判据同步改写为“说明写作顺序并补充细化展开要求”，不再声称“本节只说明写作顺序”；`design-writing-permissions-rules:266` 的“职责分离”是泛写，新增句是 card-only 的具体化，不构成相反表述；`design-card-fields-placement:201` 的“事实完整”与新增句是补充关系。
- **高影响未决事项**：D-1、D-2 已记录；未记录则不能进入 T-2/T-6。
- **结论**：通过。4 句逐字位于 `references/design-writing.md:203-204` 与 `:218-219`；定位句 `:216` 已改写；常驻 `design-writing-permissions-rules:259-267` 与 `design-methodology.md` 未改；`test-context-loading.py` 证明 4 句只出现在对应按需卡，常驻 `analysis` 9551、`writing` 30101 不变，`permissions` 31771、`fields` 31175 均低于上限。

### 9.2 实现是否正确

- **修改文件**：`scripts/python/design-index.py`、`scripts/python/prototype-consistency-check.py`、四个测试文件。
- **确定性行为证据**：`missing_transition_role` 在 `compile` 退出 1、在 `check` 索引一致时退出 0；`state_dup_transition`、`reverse_edge_no_forward_path` 只在 `diagnostics` 且退出 0；`flow_action_invalid` 退出 1；旧六列无新码；同一输入诊断顺序稳定。
- **消费者/回归证据**：15 项 `test-*.py` 全绿；`test-context-loading.py` 证明卡规则只在对应 card，且 `analysis` 9551、`writing` 30101 两个常驻基线不变；`test-resource-integrity.py` 通过；`prd-consistency-check.py` 仍可读取 Design 索引。
- **基线失败与本轮失败**：2026-12-08 基线 15/15 绿；执行后若出现失败，默认记为本轮失败，除非 T-0 已记录同项基线失败。
- **结论**：通过。`missing_transition_role` 在 `compile` 退出 1，在索引一致的 `check` 中退出 0；`state_dup_transition`、`reverse_edge_no_forward_path` 只进 `diagnostics` 且退出 0；`flow_action_invalid` 退出 1；旧六列无新码；连续两次编译输出一致；15/15 测试全绿，`test-design-index.py` 35 项、`test-modeling-defects.py` 35 项、`test-prototype-consistency-check.py` 15 项通过，两个脚本 `py_compile` 通过、`--fix` 扫描 0 命中。

### 9.3 产物是否有效

- **目标产物**：仓储入库、请假审批静态夹具；`context-pack.py --dry-run` 输出。
- **事实对照证据**：两个模块的 Design 状态表与 `workflow.js` 夹具；报告 C3/C4 的缺陷编号；`design-state-format.md:79-80` 的 S-2/S-3。
- **真实场景/浏览器/研发试读证据**：本轮不做真实项目、不做浏览器巡检、不做 LLM 实测；只做静态夹具。
- **用户可见或可操作结果**：命令输出能看到具体错误码、严重度、行号和退出码；卡内容只在对应 `--card` 出现。
- **仍未验证的内容**：真实业务项目的 Design/PRD/Prototype；角色名是否合理；重复迁移是否业务重复；脱敏规则是否符合真实权限模型。
- **结论**：部分通过（限静态夹具）。仓储入库与请假审批两个模块的 Design/Prototype 正反例原始 JSON 已保存，覆盖 `missing_transition_role`、`state_dup_transition`、`reverse_edge_no_forward_path`、`flow_action_invalid` 与对应退出码；多级审批同名按钮、同名对象隔离、终态失败目标跳过均通过。未跑真实项目、未做浏览器巡检，不得写成真实产物通过。

### 9.4 总结结论

- **规范层**：通过。
- **实现层**：通过。
- **产物层**：部分通过（限静态夹具）。
- **本轮总状态**：已完成（产物层结论限静态夹具）。
- **不得省略的负面结论**：未跑真实项目全量 LLM 实测；未做浏览器点击与角色切换巡检；脚本只查结构，不判断业务语义；WARN/INFO 不阻断，不等于问题已修；D-1 = A 是永久取消 AntD 迁移候选，不是完成迁移。

## 10. 不在本计划中的问题

| ID | 问题 | 发现证据 | 为什么不纳入本轮 | 后续建议 | 是否需要用户决策 |
|---|---|---|---|---|---|
| O-1 | 74 条中 60 条已由现有规则/Review 覆盖的缺陷 | `REPORT.md` 第 2 节 | 本轮只补 10 条按需规则覆盖项和 3 个独立结构空白；4 条单项目事实不纳入 | 由真实项目 Design/Review 逐条验证 | 否 |
| O-2 | V3 React/AntD 视觉规则：7 列上限、160 操作列、手写 z-index、blueprint 列数 | `REPORT.md` 第 2.2、2.5、3.3 节 | V2 已切零构建原生轻原型，没有对应产物 | 留在 V3 或项目层 | 否 |
| O-3 | 4 条 V3 单项目事实 | `REPORT.md` 第 2.2、2.5 节 | 属设备租赁项目事实，不是 V2 通用规则 | 在对应项目 Design 中处理 | 否 |
| O-4 | 真实项目全量 LLM 实测 | `AGENTS.md` 1.2 验证红线 | 未经主人明确授权不得跑 | 需要时单独申请 | 是 |
| O-5 | 重复迁移的业务语义是否真的重复 | `REPORT.md` 第 3.1 节 | 脚本只能判同对象、同前置/目标集合、角色交集 | 由 Review 判断业务含义 | 否 |
