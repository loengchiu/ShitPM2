---
name: spm-fix
description: "同步修复：将变更影响沿事实链传播至唯一事实源并同步受影响下游。触发于用户要求同步修复、fix、回写上游或一致性修复；按传播契约局部修改，不整篇重写、不创建不存在的下游、无确认停顿。"
---

## 路径与资源

从系统 prompt 读取 $BUNDLE。bundle 资源位于 $BUNDLE/references/、templates/、contracts/、schemas/、scripts/python/；项目产物位于当前项目根目录的 .workflow/ 和 output/。

## 职责边界

- Design 是高影响产品事实体系（多文件集合）；目标、范围、建设方式、模块、页面、字段、规则、流程、状态、权限、异常和跨系统责任的语义变化必须回写对应 Design 文件。
- PRD 和 Prototype 是 Design 的两个并列下游，各自独立存在与生成，不存在默认的 Design → PRD → Prototype 链路；只同步实际存在的下游。
- `output/verification/` 是 Design 的第三个下游。规则变化必须同步验证包，未更新不算 Fix 完成；受影响条目标记 `stale` 并说明是规则变了还是预期来源变了，`stale` 条目重新验证前不得作为有效证据。纯组织变化不产生 `stale`。规则类型与 `stale` 判据见 `$BUNDLE/references/verification-and-oracle.md`。
- Align 仅作 Design 输入参考，不是事实源；目标、范围和建设方式以 Design 为准，不经 Align 反向定源。
- 纯格式、措辞、排版或视觉表现修改可以只改对应下游，不触发 Design 同步。
- 体验蓝图（`output/design/体验指南/DESIGN.md` 与 `页面布局方案.md`，`guide` / `GUI-*`）只服务原型：变化时用 `--semantic experience` 提交，只同步 Prototype 的 `tokens.css` 与受影响页面，PRD 保持 current。
- 纯格式/措辞/排版修改直接改 PRD 时，页面节、子节与终端名称遵循 $BUNDLE/templates/prd.md 与 $BUNDLE/references/prd-writing-rules.md 的当前格式：页面用 #### x.x.x 页面名称，子节按需用 ##### 业务流转、页面操作、字段口径、导入导出、验收场景，不拆区块标题、不套动作固定键名清单；PC 页面不加（管理端）（PC端）后缀，特殊终端（移动端/小程序/自助终端）保留终端标识；格式只应用到被触达的页面或操作，不整篇迁移存量 PRD 格式。
- 无法判断影响范围时按高影响变化处理。
- 用户指令明确时一次 fix 连续完成：修改 Design → 同步所有实际存在且受影响的 PRD / Prototype 模块 → 针对性检查 → 更新下游依据；不停止等待重新确认。

## 输入事实源

1. 用户原始修改指令（必须明确改什么和改成什么）。
2. .workflow/status.json（如存在）。
3. 当前阶段人读产物。
4. `$BUNDLE/references/fix-core.md`（默认薄常驻；完整传播细则仅在 `--card propagation` 时读取 `$BUNDLE/contracts/fix-propagation-rules.md`）。
5. 设计地图与设计集清单：定位唯一事实归属和受影响下游。
6. 实际受影响分支所需的上游/下游 references、templates、contracts 和确定性检查脚本；不读取无关阶段资源。
7. 当前任务的 `output/align/align.md` 和 `.workflow/runtime/align/align-notes.json`：命中模型纠正回写时必读；Align 不存在时先按 `spm-align` 建立最小产物。

## 执行流程

1. 读取并解析用户修改指令；必须明确改什么和改成什么，缺一项就停止追问。用户给出业务原则或例子（如“审核到账就是确认收入”）时，按原则推导改成什么，不因没有逐句指令而停止。修改涉及业务模型、同一主题再次被纠正，或用户指出幻觉、过度设计、理解错误时，先按 `fix-core-signals` 做六项分诊；六项模型信号中任一项变化或无法判断时，禁止局部补丁，必须回到 `spm-design` 重建受影响对象与流程；回建模前读取现有 `output/align/align.md` 与 `.workflow/runtime/align/align-notes.json`（不存在时按 `spm-align` 建立最小产物），按 `$BUNDLE/skills/spm-align/SKILL.md` 第 5 步写回纠正记录。六项均不变才做局部修复。用户给出的清单、具体数值和明确说明代表实际数据的例子是权威来源，修改后逐项对照；仅用于解释模型的示例按“示例与模型说明”保留，不据示例补正式数据。
2. 判断修改对象属于目标/范围/建设方式、模块/页面/字段/规则/流程/状态/权限、跨系统/异常，还是表现层/措辞/格式。
3. 读取设计地图与设计集清单，从问题位置定位唯一事实归属文件（系统级基线/跨模块契约/模块设计）。
4. 默认运行 `python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage fix --pass core` 只读取生成的 `fix-core` 包，按 `fix-core-scope` 判定三类同步范围和受影响的最深阶段；仅当 Design 语义变化或无法判断归属/模型信号时才加 `--card propagation`，不默认整读传播细则；字符门禁核对另用 `--dry-run`。
5. 仅当已加 `--card propagation` 时，按 `$BUNDLE/contracts/fix-propagation-rules.md` 第四节步骤 0 做**影响面枚举**：把每个问题改写为业务约束；先做约束类别差集（确认是否有整类约束从未进入核对面）；再建立"业务约束 × 承载面 × 对象（含细分类型）"三维影响表；检查整页、整列属性或整组字段是否缺失；搜索字面变体、统称下的细分类型、同类型对象和兄弟页面，但只修改确认受影响的位置。定义以 `$BUNDLE/references/design-business-closure.md` 为唯一权威来源；默认分支不展开该表。
6. 修改 Design 时按事务写入：单文件用 design-set.py stage-single/commit-single，多文件用 begin/commit；检查失败或中断用 recover。纯组织变化只更新 ID/路径/指纹和依据，下游保持 current。**修改后逐位置回读，并检查新句与既有规则的冲突。**
7. 计算受影响下游：用 design-set.py check-inputs --artifact prd|prototype 检查当前依据；返回 incomplete（provenance_missing）时说明下游产物存在但无依据记录，先补 record-inputs 再继续；用户明确修改事实时连续同步所有实际存在且受影响的 PRD / Prototype 模块，无确认停顿。规则语义变化时同步 `output/verification/` 中受影响的验证包：更新或标记 `stale` 对应条目，并同步受影响模块公共规则与页面节验收场景。
8. 按 `fix-core-checks` 检查映射执行，不在此复述；对实际存在且受影响的分支运行针对性检查。Prototype 的模块级判断由语义审查结合全量结果和对应 Design 模块完成。体验指南变化时同步 `output/prototype/tokens.css` 与受影响页面，不改 PRD。PRD 不存在时不伪造 PRD 检查，Prototype-only 项目仍需走合法原型检查路径。
9. 针对性检查通过后更新下游依据：record-inputs 更新 design_inputs 指纹，status 置 current、check_status 置 passed、清空 affected_by；检查失败时保留 affected 或 incomplete，不得伪装通过。

完成判据：修改对象与影响范围已判定；唯一事实归属已定位；Design 修改已按事务提交；所有实际存在且受影响的下游已同步；规则语义变化时验证包已更新或已标记 `stale`；针对性检查已运行；下游依据与结果一致。

## Design 变化处理

- 用户明确说明改什么、改成什么：修改唯一事实归属并连续同步所有实际存在且受影响的下游，无确认停顿。
- Design 没变、下游不一致：只修错误下游，不修改 Design 和另一份下游。
- 外部未知修改（非当前任务造成）：当前任务触达时用 check-inputs 标记相关下游 affected，不自动传播、不自动改写下游。
- 纯组织变化（文件移动、拆分、排版、措辞）：更新指纹和依据，下游保持 current，不重新生成。
- 体验蓝图变化（`DESIGN.md` / `页面布局方案.md`）：按 `--semantic experience` 提交，只更新 Prototype 的 `tokens.css` 与受影响页面；PRD 保持 current。
- 无法形成唯一产品事实（新产品选择、事实冲突或指令不完整）：停在具体业务问题询问，不要求确认 Design 或确认哈希。

## Fix 完成输出

Fix 完成后输出：

- 实际修改的事实归属文件和文件。
- 修改对象及影响范围。
- 实际同步的下游模块（PRD / Prototype / 验证包，如适用）。
- 实际运行的检查及结果。
- 按 `fix-core-ledger` 输出逐号核销表，每个缺陷号写明级别、处置方式、修改位置和闭合说明。
- 建议进入哪个 Review、检查哪些对象；不自动执行 Review。
- **宣称与实际对照**：逐问题列出"宣称修改位置 ↔ 修改后正文实际内容"，供后续 Review 核对；不得用"已修改"概括。

建议格式：

~~~text
建议进入 [阶段] review，检查对象：[对象列表]
已同步下游：[PRD/Prototype 模块列表]（如适用）
~~~

## 失败与停止

- 传播契约缺失：报告具体路径，不凭记忆扩展传播矩阵。
- 指令含义不清或归属层无法判断：停止澄清，不直接改下游。
- 下游不存在：只处理实际存在的分支，不为了完整创建产物。
- 脚本检查失败：报告确定性错误，不伪装为通过。
- 发现 Design 语义需要修改但用户未说明正确结果：停在具体业务问题询问。

## 硬规则

- 不要求用户确认 Design、确认哈希或选择 Design 文件。
- 不自动创建不存在的 PRD 或 Prototype。
- 不把决策记录、metadata 或旧 Review 结果当作产品事实源。
- 不整篇重写与修改无关的产物。
- 不把 `stale` 验证条目当作有效证据，不用 `ai_inference` 冒充独立预期来源。
- 不自动调用 spm-fix 自身形成循环，不自动推进阶段。

- 不能据此宣布的结论：Fix 完成仅代表变更已按传播契约同步，不能宣布整个系统所有模块均已通过 Review。
