# Prototype 结构先验修复迭代计划

> 日期：2026-11-30  
> 状态：已执行（2026-11-30）；T-4 经用户确认通过，详见 `docs/reports/2026-11-30-prototype-structure-prior-execution-report.md`  
> 决策人：梁超  
> 执行人：Codex（确认后单独授权执行）  
> 依据：`D:/work/ShitPM/.tmp/B端原型生成-咨询材料-v3.md`、`D:/work/ShitPM/.tmp/B端原型生成-咨询回复.md`、2026-11-30 用户与多方 AI 讨论结论  
> 关联执行报告：`docs/reports/2026-11-30-prototype-structure-prior-execution-report.md`；§9 验收结果于 2026-12-01 独立复核后回填
>
> 修订记录（2026-11-30，独立审计后）：①P0-1 拆分 RC-2a/RC-2b，修正 P-2 归因（区块准入缺出口，非 `DetailList` 空态）；②P0-2 补“先补 `from` 再换组件”前置与反向风险；③P1-3 收窄 T-6 判据；④P1-4 将 D-5 移出 T-4 前置；⑤P2-5 §2 拆“现象状态/根因状态”两列；⑥补充三组固定输入与哈希记录、`BillDetail.jsx:81` 回归对照、三条新增停止条件。
> 复核修正（2026-11-30，Codex）：⑦`:735` 是「审核与到账」区块中的字段条件，不是「收入确认记录」区块条件；P-2/F-2b 改为以「自然年清算」「多缴处理」为可取证对象；⑧T-6 的列表与表单没有既有基线，改为先补建基线再做对照。

<!--
本文件是执行基线，不是执行报告。
未执行前不得把“计划已确认”“已验收”“已生效”写成事实。
所有根因分为“已确认”“仅推断”“待验证”，不得混写。
-->

## 1. 当前状态与执行边界

### 1.1 当前状态

- **当前已确认事实**：
  - 详情页型只提供一种组合：`PageHeader + 返回 + DetailList + FlowActions`（来源：`D:/work/ShitPM/references/prototype-page-types.md:16`）。
  - Skill 写死“详情页用 `DetailList` 只读”（来源：`D:/work/ShitPM/skills/spm-prototype/SKILL.md:20`）。
  - `FlowActions` 默认保留不可用动作并置灰，仅配置 `hideWhenDisallowed` 才隐藏（来源：`D:/work/ShitPM/templates/prototype/src/shared/ui/business.jsx:711`、`:743`）。
  - 模板 `workflow.js` 的动作示例带 `disabledReason`（用于不可执行时的 tooltip 文案），未使用 `hideWhenDisallowed`（来源：`D:/work/ShitPM/templates/prototype/src/workflow.js:13`）。
  - `DetailList` 空数据渲染“暂无详情数据”空卡（来源：`D:/work/ShitPM/templates/prototype/src/shared/ui/business.jsx:973`）。
  - 租金样例未使用 `FlowActions`，手写 6 个动作交给 `ActionBar`（来源：`D:/work/ShitPM/.tmp/prototype-rent-sample/output/prototype/src/modules/rent/RentBillDetail.jsx:34`）。
  - 租金样例手写的 6 个动作只有 `disabledReason`、没有 `from`；`FlowActions` 的 `allowed` 判定为 `!action.from || action.from.includes(current)`，无 `from` 即视为永远允许（来源：`business.jsx:720`）。因此把该数组直接交给 `FlowActions` 会让原来置灰的 5 个动作变为可点击。
  - 模板 `workflow.js` 的动作同时带 `from` 与 `roles`，属合规写法，不是本轮的缺陷来源（来源：`templates/prototype/src/workflow.js:13-16`）。
  - 租金详情缺失「自然年清算」和「多缴处理」区块；Design 对前者有区块级展示条件（两者取高合同的自然年最后一期或合同最后一期），对后者存在字段级“有多缴时”条件（来源：`RentBillDetail.jsx`、`租金清分.md:639`、`:800-809`）。
  - 「收入确认记录」区块的字段展示条件为“始终”，不能把 `租金清分.md:735`（审核与到账区块中的收入确认状态字段）误用作该区块的准入依据（来源：`租金清分.md:746-763`）。
  - 模板全目录仅 1 处 `FlowActions` 调用（来源：`templates/prototype/examples/src/modules/bills/BillDetail.jsx:81`）。
  - Skill 要求流转动作走 `FlowActions`（来源：`D:/work/ShitPM/skills/spm-prototype/SKILL.md:19`）。
- **当前已观察到的表象**：
  - 详情页 6 个区块等宽竖排。
  - 当前状态只允许一个审核动作，页面却显示 6 个动作，其中 5 个置灰。
  - 自然年清算与多缴处理区块缺失，条件区块没有稳定准入处理。
  - 列表、详情、表单三类页面去掉标题后骨架难以区分。
- **当前尚未确认的事项**：
  - 示例页对生成结构的约束力是否高于页型表和规则文本。
  - 只改判断卡输入是否足以改变页面骨架。
  - `SplitWorkbench` 是否能稳定承载审核类详情页。
- **本轮目标**：
  - 消除模板中已确认的反向结构先验。
  - 新增一个最小页面级骨架，使详情页具备非等宽结构的实现能力。
  - 用 R0/R1/R2 三组对照验证“输入修改”和“区块分配”各自的效果。
  - 仅当 R2 有效时，再改详情页型规则。

### 1.2 执行边界

- **本轮范围**：
  - 修复 `FlowActions` 默认行为。
  - 为 `DetailList` 增加空态显示控制。
  - 补齐示例页手写动作的 `from` 数组，并改为 `FlowActions` 渲染。
  - 为示例页中带时序条件的区块加显式准入（RC-2b，仅产物层）。
  - 新增 `SplitWorkbench` 页面级骨架。
  - 修改示例页调用方式与结构示范。
  - 在临时目录生成 R0/R1/R2 对照产物。
  - 依 R2 结果决定是否改页型表与判断卡规则。
- **本轮不修改**：
  - 任何真实项目 `output/prototype/`。
  - Design、PRD、业务字段、状态机语义、角色权限。
  - 状态聚类与多状态视图。
  - 完整 blueprint 流程。
  - 零构建交付方式和构建链。
- **允许修改的层**：
  - 实现层：`D:/work/ShitPM/templates/prototype/src/shared/ui/`、`D:/work/ShitPM/templates/prototype/src/workflow.js`、示例页、`vendor/runtime.js`。
  - 规范层：仅当 R2 通过后修改 `D:/work/ShitPM/skills/spm-prototype/SKILL.md`、`D:/work/ShitPM/references/prototype-page-types.md`、`D:/work/ShitPM/references/prototype-visual-craft.md`。
  - 产物层：仅新增 `.tmp/prototype-structure-prior-*` 临时产物。
- **执行前置条件**：
  - 用户确认 D-1、D-2、D-4；D-3 于 T-1 开始前确认；D-5 于 T-5 开始前确认（D-5 的结果由 T-4 决定，不得提前拍板）。
  - 第 0/1 步先在临时副本完成并验收，再进入正式模板修改。
  - `vendor/runtime.js` 可重建。
- **不可逆动作**：
  - 无。不执行 `git commit`、`git push`、`git reset`、`git checkout`。

## 2. 表象 → 根因映射

> 「现象」指产物可直接观察到的结果；「根因」指机制层面的解释。两者分开判定，不得混写。

| ID | 表象 | 级别 | 根因 ID | 根因所在层 | 复现证据 | 同根因的其他表象 | 现象状态 | 根因状态 |
|---|---|---|---|---|---|---|---|---|
| P-1 | 当前状态只允许一个审核动作，页面显示 6 个动作，5 个置灰 | P1 | RC-1 | 实现层 + 产物层 | `RentBillDetail.jsx:34-49`、`SKILL.md:19` | 流程未到动作占用操作区 | 已确认 | 已确认 |
| P-2 | 展示条件不成立的区块缺少可靠准入处理 | P1 | RC-2b | 实现层 + 产物层 | `租金清分.md:639`、`:800-809`、`RentBillDetail.jsx` 缺失对应区块 | 条件区块被漏画或无条件渲染 | 已确认 | 已确认 |
| P-3 | 详情页 6 个区块等宽竖排 | P1 | RC-3 | 规范层 + 实现层 | `prototype-page-types.md:16`、`SKILL.md:20` | 三类页面骨架难区分 | 已确认 | 仅推断 |
| P-4 | 判断卡写了主次，页面仍等宽堆叠 | P1 | RC-4 | 规范层 | `prototype-visual-craft.md:9-14`、`:39` | 生成器认为合规但产物未变 | 已确认 | 待验证 |
| P-5 | 规则要求用 `FlowActions`，样例手写动作 | P1 | RC-1 | 规范层 + 产物层 | `SKILL.md:19`、`RentBillDetail.jsx:34` | 示例优先于规则 | 已确认 | 仅推断 |
| P-6 | 空数据区块渲染「暂无详情数据」占位卡 | P2 | RC-2a | 实现层 | `business.jsx:973` | 空态卡片让页面显得更长 | 本样例未触发，待复现 | 已确认 |

## 3. 根因证据

### RC-1｜动作展示默认值与示例调用方式冲突

- **根因描述**：`FlowActions` 默认保留不可用动作并置灰（`:713` 需显式配置 `hideWhenDisallowed` 才隐藏）；样例页绕开该组件手写动作数组，且手写动作只有 `disabledReason`、缺 `from`，于是全部渲染成置灰按钮。
- **复现步骤**：
  1. 读取 `D:/work/ShitPM/templates/prototype/src/workflow.js`。
  2. 读取 `D:/work/ShitPM/.tmp/prototype-rent-sample/output/prototype/src/modules/rent/RentBillDetail.jsx`。
  3. 对比 `SKILL.md` 第 19 条规则。
  4. 读取 `business.jsx:711-720` 的过滤与 `allowed` 判定。
- **复现结果**：`workflow.js` 的动作同时带 `from` 与 `roles`（合规）；样例页手写 6 个动作，仅第 4 个有 `onClick`，其余 5 个只有 `disabledReason`、无 `from`，交给 `ActionBar` 渲染。
- **反向风险（修复时必须一并处理）**：把该数组原样交给 `FlowActions`，`allowed` 因缺 `from` 恒为 `true`，5 个原本置灰的按钮会变为可点击，比修复前更差。必须先补齐 `from` 数组再替换组件。
- **为什么不是表象级补丁**：修改单个页面只能修一页；示例页会继续引导后续项目手写动作。
- **现有机制为什么没解决**：`FlowActions` 未提供“隐藏不可用动作”的默认机制；示例页未示范正确调用方式，且违反 `SKILL.md:19`。
- **证据边界**：
  - **已证明**：组件默认置灰；样例页手写动作且缺 `from`；`workflow.js` 写法合规。
  - **仅推断**：模型主要模仿示例页调用方式（P-5 的“示例优先于规则”仍未实验验证）。
  - **待验证**：第 0 步修复后生成页是否稳定使用 `FlowActions`。

### RC-2a｜空数据默认渲染占位卡

- **根因描述**：`DetailList` 无可见字段时默认渲染空态卡，导致“条件不成立且无数据”的区块仍占页面空间。
- **复现步骤**：
  1. 传入 `items=[]`。
  2. 渲染 `DetailList`。
  3. 观察页面出现“暂无详情数据”。
- **复现结果**：`business.jsx:973-976` 渲染空态。
- **证据边界**：
  - **已证明**：空数据渲染空卡。
  - **待验证**：默认不渲染后是否影响需要空态提示的场景。
  - **本样例覆盖情况**：租金详情页的 6 个区块无一经过该分支，本缺陷未被租金样例触发，需另建最小复现。

### RC-2b｜条件区块缺少准入出口

- **根因描述**：页面生成缺少统一的条件区块处理方式。条件成立时可能漏画区块，条件不成立时可能无条件渲染；字段级条件可能被误读成区块级条件。
- **复现步骤**：
  1. 读取 `租金清分.md:639`，确认「自然年清算」的区块级展示条件。
  2. 读取 `租金清分.md:800-809`，确认「多缴处理」的字段级“有多缴时”条件。
  3. 读取 `RentBillDetail.jsx`，确认这两个区块均未实现。
  4. 对照 `租金清分.md:746-763`，确认「收入确认记录」区块字段为“始终”，不能用 `:735` 的字段条件推导区块准入。
- **复现结果**：条件区块没有稳定出口：本样例表现为漏画；同类页面存在把字段条件误当区块条件的风险。
- **为什么不是表象级补丁**：换组件、改空态都不改变“无条件渲染 + 有数据”这一组合；必须让区块准入有显式出口。
- **现有机制为什么没解决**：`SectionCard` 只负责版式，不承担准入判断；规范只写了展示条件，未规定它在 JSX 里由谁消费。
- **证据边界**：
  - **已证明**：自然年清算和多缴处理未实现；收入确认记录字段为“始终”。
  - **仅推断**：同类页面普遍存在条件区块漏画或误读条件层级。
  - **待验证**：准入由页面显式条件控制、还是由 mock 数据按阶段裁剪，哪种更稳定（后者属产物层做法，不进规范）。

### RC-3｜详情页只有一种结构词汇

- **根因描述**：页型表和 Skill 把详情页绑定到 `DetailList` 组合，模板缺少页面级语义骨架。
- **复现步骤**：
  1. 读取 `prototype-page-types.md:16`。
  2. 读取 `SKILL.md:20`。
  3. 检查 `business.jsx` 导出组件。
- **复现结果**：详情页只有一种组合；业务组件均为区块级，无页面级主从骨架。
- **为什么不是表象级补丁**：替换组件表现不改变页面词汇，仍只能堆叠区块。
- **现有机制为什么没解决**：规则描述了“不要等宽堆叠”，但没有提供可执行的非等宽结构组件。
- **证据边界**：
  - **已证明**：详情页型组合单一；无语义化页面骨架。
  - **仅推断**：这是等宽堆叠的主要根因。
  - **待验证**：R2 中 `SplitWorkbench` 是否显著改变结构。

### RC-4｜判断卡产出无法落到代码结构

- **根因描述**：判断卡四项是自然语言描述，不能映射到具体布局槽位或区块准入。
- **复现步骤**：
  1. 读取 `prototype-visual-craft.md:9-14`。
  2. 对照租金样例 6 个等宽卡片。
  3. 检查判断卡产物是否可由代码直接执行。
- **复现结果**：规则要求主次和节奏，但没有输出可核对的结构分配。
- **为什么不是表象级补丁**：仅改输入不改变产出形态，仍无法约束 JSX。
- **现有机制为什么没解决**：判断卡缺少“主区/侧区/收起/不出现”等可执行槽位。
- **证据边界**：
  - **已证明**：判断卡是描述式，不直接生成结构字段。
  - **待验证**：R2 填空式判断卡是否能稳定执行。

## 4. 三层归属

| 根因/改动 ID | 根因或改动 | 修复层 | 规范层依赖 | 实现层依赖 | 产物层证据 | 不替代的验收 |
|---|---|---|---|---|---|---|
| RC-1 / F-1 | 动作置灰 | 实现层 + 产物层 | `SKILL.md:19` | `business.jsx`、示例页（`workflow.js` 无需修改） | 待生成截图 | 规则通过不能替代浏览器动作可见性 |
| RC-2a / F-2a | 空卡占位 | 实现层 | 无 | `business.jsx` | 最小复现截图 | 代码编译不能替代空态表现 |
| RC-2b / F-2b | 区块无准入出口 | 规范层 + 产物层 | 待定（本轮不改） | 示例页 | `RentBillDetail.jsx:153`、`mock.js:49` | 组件存在不能替代区块按状态取舍 |
| RC-3 / F-3 | 单一详情骨架 | 实现层 + 规范层 | `prototype-page-types.md` | `SplitWorkbench` | 待生成 R2 产物 | 组件存在不能替代页面主次可见 |
| RC-4 / F-4 | 判断卡无结构载体 | 规范层 | `prototype-visual-craft.md` | `SplitWorkbench` | 待生成 R2 产物 | 自检文字不能替代代码结构 |

### 4.1 规范层

- **权威文件**：
  - `D:/work/ShitPM/skills/spm-prototype/SKILL.md`
  - `D:/work/ShitPM/references/prototype-page-types.md`
  - `D:/work/ShitPM/references/prototype-visual-craft.md`
- **本轮修复的规则**：
  - 仅当 R2 通过后：详情页按任务形态拆分；判断卡改为填空式；只读字段使用 `DetailList`，不再限制整页。
- **规则不负责的内容**：
  - 不定义业务字段、状态语义、角色权限。
  - 不承载页面实现细节。
- **规范层完成条件**：
  - 规则之间无相反表述。
  - 高影响未决事项进入决策表。

### 4.2 实现层

- **权威实现或真实消费者**：
  - `D:/work/ShitPM/templates/prototype/src/shared/ui/business.jsx`
  - `D:/work/ShitPM/templates/prototype/src/workflow.js`
  - `D:/work/ShitPM/templates/prototype/examples/`
  - `D:/work/ShitPM/templates/prototype/vendor/runtime.js`
- **本轮修复的机制**：
  - `FlowActions` 默认隐藏不可用动作。
  - `DetailList` 支持空态显示控制。
  - 新增 `SplitWorkbench`。
- **本轮明确不改的实现**：
  - `workflow.js` 的动作定义（已带 `from` 与 `roles`，合规，本轮不动）。
- **实现层完成条件**：
  - 修改同步到模板。
  - `vendor/runtime.js` 重建。
  - 现有消费者无新增失败：`templates/prototype` 全目录仅 `examples/src/modules/bills/BillDetail.jsx:81` 一处 `FlowActions` 调用，记录该页改动前后可见动作数与可见文案。
- **实现层不承担的判断**：
  - 不判断业务状态是否合法。
  - 不补全 Design 未定义字段。

### 4.3 产物层

- **目标产物**：`.tmp/prototype-structure-prior-*` 临时原型。
- **本轮要证明的结果**：
  - 不可用动作不再默认占位。
  - 条件不成立区块不再默认占位。
  - 审核类详情页首屏具备主次结构。
- **产物层不接受的替代证据**：
  - 仅代码存在。
  - 仅检查脚本通过。
  - 无浏览器截图或人工观察记录。
- **产物层完成条件**：
  - R0/R1/R2 每组 3 次结果留存。
  - 至少 2 次稳定达到结构信号。
  - 无新增业务字段。

## 5. 用户必须决策的事项

| ID | 决策问题 | 为什么阻塞 | 选项及取舍 | 影响层 | 影响范围 | 当前状态 |
|---|---|---|---|---|---|---|
| D-1 | `FlowActions` 是否默认隐藏不可用动作 | 改变后续所有原型的动作展示默认行为 | A：默认隐藏，需置灰时显式配置；B：维持默认置灰，逐页隐藏 | 实现层 | 模板与后续项目 | 待决策 |
| D-2 | `DetailList` 空态是否默认不渲染 | 影响空数据区块是否占位 | A：默认不渲染，需要空态时显式配置；B：默认渲染空卡 | 实现层 | 模板与后续项目 | 待决策 |
| D-3 | 是否新增 `SplitWorkbench` | 提供页面级结构词汇 | A：新增；B：继续使用通用布局类 | 实现层 | 模板组件 | 待决策 |
| D-4 | 是否先在临时副本验证 | 降低正式模板风险 | A：先临时验证；B：直接改正式模板 | 实现层、产物层 | `.tmp/` 与 `templates/prototype/` | 待决策 |
| D-5 | 是否执行第 3 步规范修改 | R2 结果决定是否值得改规范 | A：R2 通过后执行；B：无论结果都先不改 | 规范层 | Skill 与 references | 待决策 |

## 6. 执行顺序

| 步骤 | 前置条件 | 层级 | 动作 | 修改范围 | 交付物 | 完成判据 | 失败后的动作 |
|---|---|---|---|---|---|---|---|
| T-0 | D-1、D-2、D-4 | 实现层 | 修复 `FlowActions` 默认行为、`DetailList` 空态、补齐示例页动作的 `from`、示例页改用 `FlowActions` | 临时副本优先 | 截图与代码差异 | 可见动作数 = 当前状态允许的动作数；不可用动作不渲染也不可点；空区块不占位 | 停止并请求用户决策 |
| T-1 | T-0 通过、D-3 | 实现层 | 新增 `SplitWorkbench` 并修改详情示例 | 临时副本优先 | 组件代码与示例截图 | 首屏出现至少两种宽度区块 | 停止并保留证据 |
| T-2 | T-1 通过、D-4 | 产物层 | R0 生成 3 次 | `.tmp/prototype-structure-prior-r0-*` | 3 次截图与结构记录 | 建立修复后基线方差 | 停止并检查前置修复 |
| T-3 | T-2 完成 | 产物层 | R1：判断卡输入改为当前状态行，生成 3 次 | `.tmp/prototype-structure-prior-r1-*` | 3 次截图与结构记录 | 与 R0 对比输入变化效果 | 停止并记录失败 |
| T-4 | T-3 完成 | 产物层 | R2：判断卡改为区块分配，生成 3 次 | `.tmp/prototype-structure-prior-r2-*` | 3 次截图与结构记录 | 至少 2 次达到结构信号 | 不进入规范修改 |
| T-5 | T-4 通过、D-5 | 规范层 | 修改详情页型、Skill 详情页规则、判断卡规则 | `SKILL.md`、两个 references | 规范差异 | 规则无冲突 | 停止并请求决策 |
| T-6 | T-5 完成 | 产物层 | 详情页两类任务对照；补建列表与表单基线 | `.tmp/prototype-structure-prior-final-*` | 截图与验收记录 | 详情页审核类与档案类骨架不同；列表与表单各有 1 个基线，未新增事实 | 标记部分完成 |

## 7. 每步完成判据

### 7.1 步骤判据

#### T-0｜确定性默认值修复

- **输入**：`business.jsx`、示例页 `RentBillDetail.jsx`；`workflow.js` 只读不改。
- **动作**：
  1. 先给示例页手写的 6 个动作补 `from` 数组（依据 Design 状态机，逐条写允许状态），再整体替换为 `FlowActions`。
  2. 修改 `FlowActions` 默认为隐藏不可用动作。
  3. 修改 `DetailList` 空态默认不渲染。
  4. 在临时副本重渲染。
- **必须留下的证据**：修复前后截图、代码 diff、浏览器 console 输出、`BillDetail.jsx:81` 前后可见动作数。
- **完成判据**：
  - 可见动作数 = 当前状态允许的动作数（“待服务中心审核”下应为 1 个主按钮 + 必要时 1 个驳回）。
  - 不可用动作既不渲染、也不可点击（不是置灰）。
  - `items=[]` 时 `DetailList` 默认不渲染空卡。
  - 示例页流转动作通过 `FlowActions` 渲染，且每个动作都带 `from`。
  - `BillDetail.jsx` 可见动作数变化一致、无 console error。
- **不能据此宣布的结论**：不能据此宣布页面结构问题已解决；不能据此宣布“改 `DetailList` 修好了 P-2”，P-2 由 RC-2b 造成。

#### T-1｜最小页面骨架

- **输入**：`ResizablePanelGroup`、现有详情示例。
- **动作**：封装 `SplitWorkbench`，详情示例改为左证据右操作台。
- **必须留下的证据**：组件源码、示例页截图。
- **完成判据**：
  - 首屏至少两种宽度区块。
  - 组件内无业务字段和业务文案。
  - 1280 与 1440 宽度可用。
- **不能据此宣布的结论**：不能据此宣布生成器会稳定选择该骨架。

#### T-2｜R0 基线

- **输入**：修复后的规范（固定输入路径见下）、同一份 Design 详情页事实、同一角色与状态。
- **固定输入（三组共用，不得中途变更）**：
  - Design 文档路径与行区间
  - 生成的页面路由与文件名
  - 角色、状态各一个具体值
  - 所用规范文件的哈希清单（`SKILL.md`、`prototype-page-types.md`、`prototype-visual-craft.md`、`business.jsx`）
- **动作**：不修改判断卡，连续生成 3 次；每次记录输入哈希与产出哈希。
- **必须留下的证据**：3 次代码与截图、动作集合记录、区块分配记录、输入与产出哈希。
- **完成判据**：3 次结果可比较，形成基线方差；3 次的输入哈希完全一致。
- **不能据此宣布的结论**：不能据此宣布规则有效。

#### T-3｜R1 输入实验

- **输入**：R0 环境 + 当前状态行输入（只换判断卡第 1 项的取值来源，其余与 R0 完全一致）；固定输入清单沿用 T-2。
- **动作**：连续生成 3 次；记录输入哈希与产出哈希。
- **必须留下的证据**：3 次代码与截图、与 R0 对照记录、输入与产出哈希。
- **完成判据**：可判断 R1 相对 R0 是否改善；R1 三次输入哈希一致，且与 R0 只差判断卡第 1 项。
- **不能据此宣布的结论**：不能据此宣布 R2 也有效。

#### T-4｜R2 结构分配实验

- **输入**：R1 环境 + 填空式页面结构决定；固定输入清单沿用 T-2。
- **动作**：连续生成 3 次；记录输入哈希与产出哈希。
- **必须留下的证据**：3 次代码与截图、结构决定记录。
- **完成判据**：
  - 至少 2 次首屏存在明确主次（判定口径与 T-1 一致：首屏至少两种宽度区块，且主区宽度占比 > 50%）。
  - 至少 2 次“本阶段不出现”的区块确实未渲染。
  - 新增字段数为 0。
  - 去掉标题后未参与者 10 秒内能说出唯一动作。
  - 动作集合三次一致（该项由 T-0 已固定，若不一致说明 R1/R2 引入了回归，判失败）。
- **不能据此宣布的结论**：不能据此宣布三类页面全部适配。

#### T-5｜规范修改

- **输入**：R2 通过证据。
- **动作**：拆详情页型、修 Skill 详情页规则、改判断卡格式。
- **必须留下的证据**：规范 diff、引用关系检查。
- **完成判据**：规则唯一、无相反表述。
- **不能据此宣布的结论**：不能替代浏览器产物验收。

#### T-6｜跨页型验收

- **输入**：T-5 后规范。
- **动作**：
  1. 用同一份 Design 生成两个详情页：审核类（有推进动作）与档案类（无推进动作）。
  2. 使用同一份 Design 生成一个列表页与一个表单页；若 T-2 未包含对应页面，先补建 1 次基线，再按 T-5 后规范各生成 1 次对照。
- **必须留下的证据**：四页截图、结构记录、列表与表单的字段数与动作数对照表、用户任务判断记录。
- **完成判据**：
  - 详情页：审核类与档案类骨架不同（首屏宽度种类或主区占比不同）。
  - 列表页与表单页：对照前后字段数一致、动作集合一致、无 Design 未定义事实；骨架变化仅限本轮明确修改的详情页规则，不应把列表/表单的差异解释为回归或成功。
  - 四页均无新增事实。
- **不能据此宣布的结论**：不能宣布“不同任务骨架都不同”——本轮只新增一个骨架，列表与表单未改，不得据此宣称全面达标；也不能宣布旧项目已迁移。

### 7.2 每项改动卡

#### F-1｜`FlowActions` 默认隐藏

- **表象**：6 个动作中 5 个置灰。
- **根因**：默认保留不可用动作并置灰；示例页绕开组件手写动作，且缺 `from`。
- **根因证据**：`business.jsx:711-715`、`:720`、`RentBillDetail.jsx:34-49`。
- **修复层**：实现层 + 产物层。
- **修改内容**：默认隐藏；显式配置才置灰。示例页替换组件前必须先补 `from`，否则原置灰动作会变为可点击。
- **不修改哪一层**：不修改业务状态机和权限事实；`workflow.js` 不动。
- **最终产物证据**：修复后截图，可见动作数与当前状态允许数一致。
- **仅有哪种证据时仍不能宣布完成**：仅代码存在而无浏览器验证；或仅替换组件而动作仍全部可点。

#### F-2a｜`DetailList` 空态控制

- **表象**：空数据区块渲染「暂无详情数据」占位卡。
- **根因**：空数据默认渲染空卡。
- **根因证据**：`business.jsx:973`。
- **修复层**：实现层。
- **修改内容**：新增 `emptyDisplay`，默认不渲染。
- **不修改哪一层**：不判断区块业务展示条件。
- **最终产物证据**：空数据不占位截图；显式空态仍可用截图。
- **仅有哪种证据时仍不能宣布完成**：仅单测或 lint 通过；或本样例未触发该分支却声称 P-2 已修。

#### F-2b｜条件区块准入出口

- **表象**：自然年清算和多缴处理区块缺失；条件层级存在被误读风险。
- **根因**：条件区块没有统一出口；字段级条件不能直接推导区块级准入。
- **根因证据**：`租金清分.md:639`、`:746-763`、`:800-809`、`RentBillDetail.jsx`。
- **修复层**：产物层（本轮）+ 规范层（待 R2 后评估）。
- **修改内容**：本轮先在示例页实现「自然年清算」和「多缴处理」的条件处理；「自然年清算」按区块条件控制，「多缴处理」先按字段级条件控制字段集合，不把它升格为区块级判定。规范层是否定义统一准入格式留待 T-5 决策。
- **不修改哪一层**：不新增业务判定，不替 Design 补展示条件。
- **最终产物证据**：非清算账单不显示「自然年清算」；无多缴时不显示“有多缴时”字段；「收入确认记录」不被误删。
- **仅有哪种证据时仍不能宣布完成**：仅删掉某页某个区块而无准入机制说明。

#### F-3｜`SplitWorkbench`

- **表象**：详情页等宽竖排。
- **根因**：缺少页面级语义骨架。
- **根因证据**：页型表与组件清单。
- **修复层**：实现层。
- **修改内容**：基于 `ResizablePanelGroup` 封装主区/侧区/动作区。
- **不修改哪一层**：不写业务字段、不写业务文案。
- **最终产物证据**：示例页两种宽度区块截图。
- **仅有哪种证据时仍不能宣布完成**：组件存在但未被示例使用。

#### F-4｜判断卡结构化

- **表象**：主次描述未落到布局。
- **根因**：自然语言判断不可执行。
- **根因证据**：`prototype-visual-craft.md:9-14`。
- **修复层**：规范层。
- **修改内容**：改为场景、骨架、区块分配、动作四类填空。
- **不修改哪一层**：不新增 Design 字段和业务判定。
- **最终产物证据**：R2 至少 2 次稳定达标。
- **仅有哪种证据时仍不能宣布完成**：仅判断卡文本完整。

## 8. 失败/停止条件

| 触发条件 | 说明 | 处理动作 | 是否允许继续 |
|---|---|---|---|
| 现有样例无法复现 | 不能确认问题来源 | 停止并请求用户决策 | 否 |
| `FlowActions` 行为修改破坏既有消费者 | 说明默认值影响面超出预期 | 停止并保留证据 | 否 |
| `DetailList` 空态导致必要信息缺失 | 需要产品口径 | 停止并请求用户决策 | 否 |
| R2 未达到至少 2 次稳定达标 | 不能证明结构化判断有效 | 不进入第 3 步规范修改 | 否 |
| 生成结果出现 Design 未定义字段 | 违反事实边界 | 停止并回滚本轮生成产物 | 否 |
| 仅巡检通过但浏览器未验证 | 证据不足 | 标记部分完成 | 否 |
| 示例页动作替换后出现可点击但无结果的动作 | 违反 `SKILL.md:7`，且比修复前更差 | 停止并回滚，检查 `from` 是否补齐 | 否 |
| R2 三组动作集合不一致 | R1/R2 引入了动作回归，变量不纯 | 停止并回到 T-0 复核 | 否 |
| 三组输入哈希不一致 | 实验不可比 | 停止并重跑对应组 | 否 |

## 9. 最终验收

### 9.1 规范是否正确

- **权威文件**：`skills/spm-prototype/SKILL.md`、`skills/spm-prototype-review/SKILL.md`、`references/prototype-page-types.md`、`references/prototype-visual-craft.md`、`references/prototype-writing.md`、`references/prototype-visual-spec.md`、`contracts/prototype-review-checklist.md`。
- **规则一致性证据**：详情页按审核类（`PageHeader` + `SplitWorkbench` + `FlowActions`）与档案类（`PageHeader` + `DetailList`）分流，三处表述一致（`references/prototype-writing.md:27`、`references/prototype-page-types.md:16`、`skills/spm-prototype/SKILL.md:20`）；判断卡四项统一为场景、骨架、区块分配、动作（`references/prototype-visual-craft.md:10`、`references/prototype-visual-spec.md:9`、`contracts/prototype-review-checklist.md:11`、`skills/spm-prototype-review/SKILL.md:30`）；业务组件计数统一为 39 项 / 17 个业务组件（`references/prototype-writing.md:34`、`references/prototype-writing.md:40`、`templates/prototype/src/shared/ui/index.jsx:1`）。
- **冲突表述检查**：`rg -n "信息优先级|区块节奏|规则覆盖|悬浮原因|38 项|16 个业务组件" references contracts skills --glob "!references/design-sources/**"` 零命中；`FlowActions` 默认隐藏口径在 `skills/spm-prototype/SKILL.md:39`、`skills/spm-prototype-review/SKILL.md:30`、`contracts/prototype-review-checklist.md:42` 三处一致，无 `disabled` + 悬浮原因的相反要求。
- **高影响未决事项**：D-1～D-5 全部按 A 选项落地 —— D-1 `FlowActions` 默认隐藏（`showWhenDisallowed` 显式保留置灰）；D-2 `DetailList` 空态默认不渲染（`emptyDisplay = false`）；D-3 新增 `SplitWorkbench`；D-4 先在 `.tmp/prototype-structure-prior-t0` 副本验证后再动模板；D-5 执行了第 3 步规范修改。
- **结论**：通过。`references/prototype-writing.md:36`「65 个 shadcn 组件 + `result` / `upload` + `toaster`」与 `templates/prototype/src/shared/ui/primitives/` 实有 68 个 `.jsx` 自洽（65 + 3 = 68），无口径差。

### 9.2 实现是否正确

- **修改文件**：`templates/prototype/src/shared/ui/business.jsx`（`FlowActions` 默认隐藏与 `showWhenDisallowed`、`primary` 主按钮、`DetailList` 的 `emptyDisplay`/`emptyText`、新增 `SplitWorkbench`）、`templates/prototype/src/shared/ui/index.jsx`（业务层具名导出 38→39）、`templates/prototype/src/shared/ui/manifest.js`（`SplitWorkbench` 索引 + 三个新属性）、`templates/prototype/src/shared/ui/primitives/resizable.jsx`（`PanelGroup`/`PanelResizeHandle` 兼容）、`templates/prototype/examples/src/shared/ui/`（同步 4 个文件）、`templates/prototype/examples/src/modules/bills/BillDetail.jsx`（改用 `SplitWorkbench` + 跟随 `billId` 重置记录）、`templates/prototype/examples/src/App.jsx`（同路由换 query 时替换 tab 对象并把 `search` 纳入 `unchanged` 比较）。
- **确定性行为证据**：`.tmp/prototype-structure-prior-t0/shots-t0-before/report.json` 与 `shots-t0-after/report.json` 对比，`/rent-bills/detail` 的 `anchors.operations` 由 7 降为 2（该状态允许的动作数），`fields` 49→52，`console_errors` 0、`page_errors` 0。
- **消费者/回归证据**：全库 `<FlowActions` 使用点仅 `templates/prototype/examples/src/modules/bills/BillDetail.jsx:97` 一处，`showWhenDisallowed` 无既有消费者传参，默认口径改动无破坏面；模板示例全路由巡检 `routes_registered 7`、`routes_audited 8`、`roles_tested 3`、`console_errors 0`、`page_errors 0`、`failed_requests 0`、`issues_count 0`；`business.jsx` 两份（模板与示例）SHA256 一致。
- **基线失败与本轮失败**：模板示例详情页在 `billId` 变化后仍显示上一条记录，是**本轮之前既存**缺陷（`useState(initial)` 只在挂载时取值 + 同路由 tab 复用实例），本轮已修；`templates/prototype/examples/mark/` 缺 `notes.md` 导致 `/mark/notes.md` 404，属模板既有缺件，非本轮引入。
- **结论**：通过。

### 9.3 产物是否有效

- **目标产物**：`.tmp/prototype-structure-prior-r0`、`-r1`、`-r2`、`-r2-independent-1/2/3`、`-t0`、`-final`。
- **事实对照证据**：模板示例详情页在 1440 视口实测主区 711px / 侧区 400px（主区占比 0.64）、`data-layout="split"`、`page-action-bar` 计数 0、`max-w-5xl` 计数 0；1280 与 960 视口主区占比同为 0.64；390 视口 `data-layout="stacked"`、`document.documentElement.scrollWidth` = 390（无横向溢出）。
- **真实场景/浏览器/研发试读证据**：列表点第 2 行进入详情得到 `ZD-202611-002`、返回后点第 3 行得到 `ZD-202611-003`（`hash` 同步为 `billId=b-002` / `b-003`）；`pending` 状态 2 个按钮（确认账单、驳回）、`confirmed` 状态 1 个（登记核销）、`settled` 状态 0 个；点「确认账单」后状态变「已确认」且按钮收敛为 1 个。
- **用户可见或可操作结果**：审核类详情页首屏出现两种宽度区块，主区承载证据性区块群，侧区承载状态与动作，无需滚到底部找按钮。
- **仍未验证的内容**：`r2-independent-1/2/3` 三份 `evidence.json` 采集脚本不一致（`fieldCount` 31/33/39，`firstScreenWidths` 分别为数组 2 项、12 项、对象），数据不可横向比较；「未参与者 10 秒内说出唯一动作」人因判据未执行；跨页型（列表、表单、看板）适配只验证到「无 `SplitWorkbench` 漂移」。`.tmp/prototype-structure-prior-final/output/prototype/src/modules/rent/RentBillArchive.jsx` 未被 `routes.jsx` 注册，`archive.png` 的「租金账单档案」页签在留存源码中不可复现，档案类证据不可重放。
- **结论**：部分通过。审核类详情页结构达标；档案类与表单类的对照证据不可重放。

### 9.4 总结结论

- **规范层**：通过。
- **实现层**：通过。
- **产物层**：部分通过（审核类达标，档案类证据不可重放）。
- **本轮总状态**：已执行并完成独立复核；规范层与实现层的 P0/P1 已修复并复验。
- **不得省略的负面结论**：尚未证明示例页、页型表、判断卡三者的影响力排序；尚未证明 `SplitWorkbench` 能稳定改善生成结果 —— R0/R1/R2 三组证据来自同一份源码的确定性重放（见 `.tmp/prototype-structure-prior-r0/fixed-inputs.md` 自陈），只能证明运行时稳定，不能证明生成器方差；尚未确定区块准入应由页面显式条件承担还是由 mock 数据按阶段裁剪承担（RC-2b 只修了示例页，机制层面未定论）。
- **T-4 结论的判据方向已变（2026-12-01 复核发现）**：T-4 的「至少 2 次达标」以「本阶段不出现」的区块未渲染为通过条件，而同批证据同时把「收入确认记录」列为不该出现的区块。修正后的规范认定「收入确认记录」「审核与操作轨迹」字段展示条件全为「始终」，属必须渲染的区块。按修正后判据重读三组独立产物：`r2-independent-1`、`r2-independent-2` 两个区块均为 0 处渲染，`r2-independent-3` 渲染了「收入确认记录」（2 处）但「审核与操作轨迹」仍为 0 处 —— 三组都漏了必渲染的「审核与操作轨迹」，其中两组额外漏了「收入确认记录」。即 T-4 当时的「通过」与「偏差」在该区块上方向相反：组 3 多渲染的那一块才是符合 Design 的。T-4 不重跑，结论保留为「用户确认通过（2026-11-30）」，但在修正后的判据下**没有一组达成区块分配一致性**，不得引用 T-4 作为判断卡有效的证据。

## 10. 不在本计划中的问题

| ID | 问题 | 发现证据 | 为什么不纳入本轮 | 后续建议 | 是否需要用户决策 |
|---|---|---|---|---|---|
| O-1 | 状态聚类与多状态视图 | 多方咨询讨论 | 需先验证单状态结构生成 | R2 通过后再设计 | 是 |
| O-2 | 完整 blueprint 流程 | 多方咨询讨论 | 当前证据不足以证明需要新流程 | 若 R2 失败再评估 | 是 |
| O-3 | 旧项目迁移 | 现有真实项目未修改 | 本轮仅验证模板与生成规则 | 单独立项 | 是 |
| O-4 | 通用检查脚本扩展 | 咨询建议 | 尚无重复缺陷与稳定判据证据 | 依执行结果评估 | 否 |
