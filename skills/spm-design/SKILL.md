---
name: spm-design
description: "产品设计阶段：生成或修改 ShitPM 多文件 Design 唯一事实源。触发于生成或更新 Design、确定业务闭环与事实结构时；先完成或复用 Align，按 simple/full 模式完成产品建模；不用于已有稳定 Design 且仅需生成下游产物的任务。"
---

## 1. 定位与事实源

从系统 prompt 的 ShitPM bundle root 段读取 $BUNDLE。bundle 资源使用 $BUNDLE/，.workflow/ 和 output/ 使用当前项目根目录。

spm-design 同时承担产品定义和唯一 Design 基线。Design 是多文件产品事实体系，目录固定为：

~~~text
output/design/
├── 设计地图.md          低分辨率导航：系统目标与边界、主业务链、模块与职责、跨模块契约入口
├── 设计集清单.json      机器定位：稳定 ID、路径、类型、依赖、指纹、决策状态（不承载第二套产品事实）
├── 系统级基线/          删除某模块后仍成立：系统边界、核心对象、生命周期、角色、权限、数据范围
├── 跨模块契约/          只在模块交接时成立：触发、输入输出、状态衔接、失败和人工处理
├── 模块设计/            只影响一个模块内部：模块流程、页面、字段、操作、局部状态、规则、异常和验收
└── 体验指南/            仅含原型目标时：生成前风格输入 DESIGN.md 与逐页 页面布局方案.md（guide / GUI-*）
~~~

不再生成 design.md、decision-notes.md、确认标记或合并视图。每项正式事实只有一个归属处；判断方法：删除某模块后仍成立放系统级基线，只在交接时成立放跨模块契约，只影响一个模块内部放模块设计。

`体验指南/` 不是产品事实层：它只决定原型怎么呈现风格与版面，不能承载业务规则、字段口径、权限或状态。纯 PRD 项目完全跳过；含 Prototype 目标时，`simple` 模式写 `DESIGN.md` 与 10 行紧凑布局方案，`full` 模式写完整 `DESIGN.md` 与 15 行布局方案及 ASCII 线框。两份文件分别登记为 `GUI-001`（`DESIGN.md`）和 `GUI-002`（`页面布局方案.md`，`depends_on: ["GUI-001"]`），`type` 均为 `guide`。

Design 正文是 PRD 和 Prototype 的唯一产品事实源；设计地图与设计集清单只负责正式文件组织、定位、依赖和指纹，不承载第二套产品事实，也不新增统一事实清单。PRD 和 Prototype 只能承接 Design，不得各自补写会改变产品语义的事实。如果发现下游与 Design 冲突，必须回到 Design 修正。

Design 面向产品经理，描述目标、范围、业务闭环、角色、权限、数据范围、状态、页面、字段、操作、反馈、异常结果、验收和实际适用的产品级非功能要求。不写数据库、接口实现、缓存、队列、Hook 或其他未经产品要求的实现机制。

## 2. 必经 Align 与模式选择

1. 每次首次生成 Design，或用户原话、回答、材料版本发生实质变化时，先在当前 Design 任务内完成或复用 Align：

- 有效 Align 可复用，不重复追问；
- 没有原始材料也必须继续，使用用户描述和回答形成需求事实；
- 有材料时优先读取材料索引和可定位事实；索引不足或存在冲突时定点核对原文，output/align/align.md 只作为对齐索引；
- Align 需要高影响回答时暂停 Design，回答写回当前 Align 后再继续；
- 用户不需要退出后手工再次调用 /spm-align。

Align 不是最终 Design，不新增用户未确认的高影响流程、状态、权限、数据范围、边界或方案；它必须保留材料已有的页面、字段、操作、枚举、规则、状态、异常和验收。

完成条件：Align 可读取且绑定当前输入版本；事实、冲突、推测和未知已分开；需要回答的高影响问题已回答，或用户已明确接受带未决边界继续。

2. 只保留两种用户模式：

- simple：单一主流程、小范围业务闭环；
- full：多个角色、多个阶段、状态流转、权限差异、跨系统或明显分支。

模式依据是业务结构复杂度，不是页面数量、材料数量、关键词或文档长度。
模式必须由用户选择；未明确时只询问一次，AI 可以基于业务结构建议模式，但不得静默代选。

完成条件：当前任务明确记录为 simple 或 full；未获得用户选择前不正式写入 Design。

## 3. 上下文与输入

1. 按 `$BUNDLE/contracts/context-loading.manifest.json` 为分析动作装载最小规则包：

~~~text
python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage design --mode <simple|full> --pass analysis
~~~

完成条件：命令成功返回，规则包模式与用户选择一致，Design 分析核心和当前模式责任已装载；Align 仍按 §2 单独读取，不把规则包装载误认为已读取 Align 产物。

2. Design 至少读取：

- Align 完整对齐稿及 align-notes.json；
- 用户原始需求和已写回的回答；
- 材料索引、分来源事实和合并事实库（有材料时）；
- 当前动作适用的页面、流程、状态、权限、集成和写作规则；涉及状态机时读取 design-state-format.md。

需要读取历史 Design 时按目标事实闭包读取（设计地图 + 设计集清单 → 目标模块及必要基线与契约），不全量读取整套 Design；契约足够时不再读取相邻模块全文，只有目标事实闭包中的契约不足以支撑当前写作时才读取真正需要的相邻模块内部设计，不升级为全系统扫描。规则包装载不等于分析动作完成；Design 正文只保留产品事实与分析结论，编排器回执、metadata、动作 ID 和中间 JSON 写入正文视为违规。

完成条件：每个采用的产品事实都能追溯到 Align 中记录的用户原话、用户回答、材料事实或目标 Design 闭包；未读取无关模块全文；中间运行资产未被当作产品事实。

3. full 模式进入跨层挑战前装载 challenge pass；两种模式进入最终写作前装载 writing pass：

~~~text
python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage design --mode full --pass challenge [--card <flow|state|page-module|fields|permissions|cross-system|data> ...]
python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage design --mode <simple|full> --pass writing [--card <flow|state|page-module|fields|permissions|cross-system|data> ...]
~~~

专项规则较多时，可用 `--applicability-json <path>` 代替重复的 `--card`。只选择当前 Design 实际适用的页面、流程、状态、字段、权限和跨系统规则。
命中复杂规则时追加装载验证包规则（与 `--card` 组合使用，不新增 pass）：

~~~text
python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage design --mode <simple|full> --pass writing --pack design-verification
~~~

项目含 Prototype 目标、需要规划体验指南时，按需追加独立 pack；PRD-only 项目不装载：

~~~text
python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage design --mode <simple|full> --pass writing --pack design-experience
~~~

完成条件：当前动作所需 pass 已成功装载；每个实际适用的专项规则均在规则包中，不适用项未机械展开。

## 4. 执行主图

编排器必须保证 Align 是首个必经责任；材料索引是 Align 的输入，不作为 Align 之后的独立产品阶段。

简单模式：

~~~text
Align → simple-design → 写作自检 → design-set check
~~~

simple-design 先按 `$BUNDLE/references/design-business-closure.md` 2.1 判断对象必要性，再在一次写作动作内完成单一主流程范围内的产品事实承接：目标、范围、用户、场景、最小业务闭环、页面、字段、操作、规则、反馈、异常结果和验收，不展开无关复杂模型（如状态机、权限矩阵、跨系统补偿或完整对象模型），并进行一次内部回读修正。

完成判据：范围内下游产品事实逐项完整；目标-场景-流程-页面-操作-字段-规则-异常-验收链路闭环；适用的页面、字段、操作事实可定位、可回读；不适用的复杂模型未机械填充；多文件 Design 完整可读。

完整模式：

~~~text
Align → A → B → C → design-editor → 写作自检 → design-set check
~~~

完整模式按当前需求适用性承担 A/B/C 三类分析责任，不要求生成独立的 A/B/C 中间资产，不恢复细粒度任务图或固定检查器；不适用的子项简短排除，不生成空章节：

- A：理解问题、目标、角色和边界。
  完成条件：目标、角色、场景、范围内外和系统边界均有来源或未决状态；不适用维度简短排除；冲突和高影响未知已显式记录。
- B：理解业务如何运行。先按 `$BUNDLE/references/design-business-closure.md` 2.1 判断对象必要性，并为每个核心业务结果写一个具体例子核对模型；完整模式命中 §5.2 复杂规则时，在写页面前按 `$BUNDLE/references/design-analysis-protocol.md` §4.2 向用户展示一次模型草图，用户只指出问题，由 AI 改写并复述，理解一致后再展开状态、规则和页面。
  完成条件：每个独立对象、动作和状态都满足独立条件，汇总和报表写为已有记录的聚合；每条适用业务链均能从触发走到结果或恢复；适用的对象、状态、规则、权限和异常互相一致；普通单步流程不被迫展开复杂状态机；不能安全决定的高影响事实未被补写。
- C：确认产品如何承接。
  完成条件：B 中每项需由产品承接的事实都有页面、字段、操作、权限、反馈或验收落点；复杂页面和多角色流程使用详细表达，简单部分不被迫套宽表；C 未创造 A/B 中不存在的高影响规则。
- design-editor：完整整合 Align、详细材料事实和 A/B/C 分析结论，不做摘要替代，并在结束前执行一次内部自检和修正。
  完成条件：A/B/C 的适用结论全部进入拥有该事实的正式 Design 文件或未决事项；同一事实没有重复归属、冲突表达或概括性丢失；不生成独立 A/B/C JSON。

完成判据：A/B/C 分析责任按适用性充分承担，重要结论全部进入正式 Design 正文或未决事项；范围内影响 PRD 和 Prototype 的事实逐项完整；表达格式与业务复杂度适配；高影响未决事项已标明影响范围并局部阻塞。

## 5. 产品事实与下游影响判断

### 5.1 下游影响判断（必须定义的产品事实）
只要会改变以下任一项，就必须在 Design 中完整定义，不能推迟给下游猜测或自行补充：
- 用户看到什么；
- 用户能做什么；
- 数据如何变化；
- 重要数据结果的口径闭包与规则拥有者（四档责任归属于系统级基线、跨模块契约或模块设计）；
- 状态如何变化；
- 谁负责；
- 如何判断成功。

这包括范围内实际适用的页面、区块、字段、操作、状态、权限、规则、反馈、异常结果和验收。

### 5.2 复杂规则触发条件
复杂规则按实际业务影响触发，不由页面数量、步骤数量或材料数量机械触发。以下情况必须详细展开：
- 涉及指标统计、计算派生、周期结算与金额清分（依据 `$BUNDLE/references/data-definition-rules.md` 明确数据口径闭包，禁止只写“系统统计/计算”）；
- 多个业务状态；
- 角色责任变化；
- 审批、驳回、撤回、作废、删除、恢复；
- 权限或数据范围差异；
- 外部系统或人工交接；
- 批量处理、文件处理；
- 失败后存在不同业务结果；
- 涉及数据完整性、责任归属、生命周期或验收口径。

普通单步查询、简单只读展示和不改变业务结果的普通交互，不因页面数量或步骤数量被迫展开复杂异常、补偿、权限矩阵或状态机模型；不适用项简短声明，不填充空章节或大量“无/不适用”。

异常样例和临时脚本按条件引入，触发条件、豁免范围和证据边界见 `$BUNDLE/references/data-definition-rules.md` 2.6；本节只引用，不复述判据。

命中复杂规则时，按 `$BUNDLE/references/verification-and-oracle.md` 判定规则类型（计算、状态、权限、事件、映射、生命周期），并在 Design 写作同一次动作内生成或更新 `output/verification/<业务闭环或模块名>.md`。验证包是 Design 的正式交付物，不新增独立阶段、不新增 Skill、不新增脚本。规则类型划分、`expected_source` 取值和独立性等级以该 reference 为唯一权威，本文件不复制。

完成条件：每条高影响规则有验证条目或显式 `evidence_gap`；只有 `ai_inference` 的条目标记为候选，不计入 Design 完成；验证包与 Design 冲突时先修 Design 再重新验证。

### 5.3 高影响未知与局部阻塞
涉及核心流程或系统边界、角色责任、操作权限或数据范围、审批/驳回/撤销/删除/恢复、对象生命周期、跨系统失败处理，以及任何会改变页面、字段、操作或验收的歧义，严禁静默拍板。

高影响未决事项不阻塞整个项目，只阻塞受影响的页面、字段、操作、流程或验收。
命中计算、批次、金额、人工修正或并发规则时，按 `$BUNDLE/references/design-writing.md`「未决事项与测试级歧义」用同一组输入探测触发时机、舍入与尾差顺序、人工覆盖边界和并发批次可见性。每个适用复杂规则都应能得到唯一预期；不能时进入待确认。
每条未决事项写入拥有该事实的正式 Design 文件未决事项，并在设计集清单登记 decisions（status=pending），至少说明：
1. 问题是什么；
2. 会影响哪些产品事实（对象、页面、字段、操作、流程、金额、报表或验收）；
3. 可选答案及每个答案对上述事实的后果；
4. 当前暂不采用什么假设（保守表达）；
5. 需要谁决定。

PRD 和 Prototype 只能承接 Design 正文中的已确认事实，不得自行猜测或补全未决事项。

### 5.4 横切能力与事实状态识别

在进入页面和模块写作前，按实际适用性对照 `$BUNDLE/references/design-writing.md`「横切能力、自动动作与生命周期」清单（当且仅当未随规则包装载时直接读取该文件），判断相关事实属于已定义、局部定义、未定义或冲突，并把判断结果落实到对应 Design 文件、未决事项或上游冲突说明中。

局部定义必须同时记录已明确部分和缺失部分；未定义或冲突涉及流程、权限、状态、数据边界、生命周期或页面可实现性时，必须进入未决事项并阻断受影响事实的拍板。Design 不得用常见产品经验补齐失败、补偿、历史影响或权限语义。

### 5.5 可推断值与高影响边界

模型可以补充不改变以下内容的低影响表达细节：业务结果、责任、权限、数据范围、状态和验收（如默认值、排序、分页、校验与空态提示文案、标签颜色、低影响交互措辞）。每条推断值写明取值和一句话场景依据。
**页面名、区块名、按钮文案、字段名和状态名不属于推断值**，按 `$BUNDLE/references/design-writing.md` 命名规范确定：材料已有名称逐字沿用，名称中不放判定规则、实现形态、方案代号、适用条件或括号补充，同一对象/动作/状态全库同名。
会改变上述内容的事实，必须来自用户或材料、由已确认事实明确推导，或者进入未决事项。不能仅因为“看起来合理”就写入 Design。

完成条件：每个推断值都有业务场景和依据；每个高影响未知都进入拥有该事实的正式 Design 文件及设计集清单 decisions，未被推断值机制静默拍板。

## 6. 输出与写作要求

1. 首次生成必须建立五项目录结构，并写入：

- output/design/设计地图.md：系统目标与边界、主业务链、模块与职责、跨模块契约、高影响未决入口；
- output/design/设计集清单.json：登记每个正式文件（MAP/SYS/CON/MOD 稳定 ID、路径、类型、模块归属、业务链、依赖、指纹）和决策（DEC 状态）；
- output/design/系统级基线/：系统级事实；
- output/design/跨模块契约/：跨模块交接；
- output/design/模块设计/：每个业务模块一个文件（或模块目录下按子领域拆分）。
- output/design/体验指南/（仅含 Prototype 目标时）：`DESIGN.md`（生成前风格唯一输入，七段必填）与 `页面布局方案.md`（每页固定 `### 页面布局：<页面名>`，`simple` 10 行、`full` 15 行并附 ASCII 线框）。

完成条件：设计地图、设计集清单和所有适用的系统级基线、跨模块契约、模块设计文件均已创建；每项正式事实只有一个归属处。

2. 首次建立清单时运行以下命令补全全部文件指纹（AI 不手工计算 sha256）：

~~~text
python $BUNDLE/scripts/python/design-set.py refresh --project-root .
~~~

完成条件：清单中的全部正式文件均有由工具生成的当前指纹，未手工填写 sha256。

3. 写作完成后运行：

~~~text
python $BUNDLE/scripts/python/design-set.py check --project-root .
~~~

`design-set.py check` 仅用于验证文件集合、路径、ID、依赖关系和文件指纹的一致性，不代表 Design 业务语义或质量完整。产品完成条件由事实完整性、未决暴露和内部回读修正决定。
check 失败时按工具输出的错误项逐条修正（错误类型以工具输出为准，不在本文件另行枚举）；通过后清单和地图即为正式事实体系。局部修改时执行完整事务命令：

~~~text
# 单文件修改：先读取 stage-single 返回的 staged_path，再只写该路径
python $BUNDLE/scripts/python/design-set.py stage-single --project-root . --id <ID>
python $BUNDLE/scripts/python/design-set.py commit-single --project-root . --semantic <fact|organization|experience>

# 多文件修改：只写 begin 创建的 staged 目录中的目标文件
python $BUNDLE/scripts/python/design-set.py begin --project-root . --ids <ID1> <ID2> [...]
python $BUNDLE/scripts/python/design-set.py commit --project-root . --semantic <fact|organization|experience>

# 任一事务中断或检查失败
python $BUNDLE/scripts/python/design-set.py recover --project-root .
~~~

`--semantic experience` 只允许提交全部为 `type: "guide"` 的文件，混入业务文件会被退出码 2 阻断；合法提交只标记 Prototype，不触碰 PRD。体验指南变化不进入 `fact` / `organization` 事务。

完成条件：首次生成通过 `check`；局部修改通过对应事务提交且不存在活动事务；失败时已恢复到旧完整集合或完成可校验的新集合。

4. 按产品经理理解顺序组织最终 Design，不按 A/B/C 或任务目录粘贴；页面、字段、操作和多文件事实归属按 `$BUNDLE/references/design-writing.md`、`design-methodology.md`、`design-fact-format.md` 执行。
产品事实逐项完整，表达格式按复杂度适配：简单页面使用紧凑清单、短表或自然语言；复杂页面和多角色流程使用详细字段表、操作表和状态机表。不得用“基本字段”“相关信息”“支持查询等”代替具体事实。

完成条件：每个独立对象有对象卡；页面清单和区块写所属对象；每个实际页面正式展开；字段和操作等产品事实逐项完整且格式适配复杂度；页面身份、区块、状态和已确认展示行为可定位；详细事实未被概括词替代。

5. 写作时不因篇幅、分段、命令长度或上下文压力删除事实；可分章节写入，但正式结束前重新读取目标模块完整正文。

完成条件：目标模块所有分段已整合，完整正文可读取，后写内容没有导致前文事实密度下降或相互冲突。

上下文不足时：完成当前模块、写入下游依据（provenance），并如实告知用户当前上下文已接近上限，不声称已经清除上下文。只有用户明确要求导出、打印、人工通读或对外发送时，才生成 `.workflow/runtime/完整Design临时视图.md`，并在文件顶部声明它是自动生成的临时阅读视图、不是产品事实源、不得作为 PRD/Prototype/Review/fix 的默认输入。

## 7. 写作动作内自检

simple-design 和 design-editor 各自只执行一次内部自检，不拆成独立任务、不生成检查 JSON、报告或回执。按 `$BUNDLE/references/design-writing.md` 的写作前后检查清单逐项回读，**按 `$BUNDLE/references/design-business-closure.md` 2.1 回读每个对象、动作、状态和页面是否有独立依据，检查对象卡、页面清单和区块的对象归属，并按 3.6 的核心闭环最小回读集逐个核心闭环回读（统称对象先拆细分类型，同类页面对属性集做差集）**；结合 §5.4 横切能力四状态判断与 §5.5 推断值边界；重要数据结果按 `$BUNDLE/references/data-definition-rules.md` 四档责任和加工字段三项必答逐项回读，确认规则拥有者，禁止以“系统统计/计算”替代口径定义；权限按 `$BUNDLE/references/design-writing.md`「权限三项必答」回读行级可见范围、动作执行守卫和变动兜底；完整模式有状态流转对象逐项满足 `$BUNDLE/references/design-state-format.md` 的 8+7 格式与闭环要求，简单模式和仅枚举对象按紧凑表达回读；命中复杂规则时按 `$BUNDLE/references/design-writing.md` 探测测试级歧义。存在验证包时逐条回读其规则 ID、预期来源和独立性等级。发现 `red` 直接修正对应 Design 文件；不能决定的高影响事项写为 `decision`，保留在该文件未决事项并写清可选答案和各自后果。

完成条件：写作清单中的每个适用项都有正文落点或明确未决；每个事实能回指来源，模型推测、无来源或跨来源推导的内容已写明来源类型或列入待确认；修改后的文件已重新回读；命中复杂规则的业务闭环已生成或更新验证包，且不存在仅有 `ai_inference` 预期来源却未被标记为候选的条目；`design-set.py check` 结构检查通过；事实完整且没有未暴露的高影响问题。满足后才能告诉用户 Design 已完成。高影响未决事项保持 pending 状态并说明影响，不要求用户确认 Design 或确认哈希。Review 是按需的第二意见，不是首次生成前置。

## 8. 禁止事项

- 不新增独立完整度检查器、综合报告、验证回执或固定细粒度任务；
- 不把中间资产数量、动作回执、metadata 或规则包哈希当作质量证明；
- 不要求用户确认 Design 或确认哈希；不生成 decision-notes 或合并视图；
- 不自动启动 PRD、Prototype 或 Review；
- 不让完整模式跳过 A/B/C；不让简单模式生成无关的完整 ABC；
- 不把高影响问题推迟给 PRD、Prototype 或 Review。

- 不能据此宣布的结论：不能宣布未经确认的高影响推测已成为正式事实，也不能用 Design 生成替代下游验收。
