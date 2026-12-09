# Fix 核心规则

> 默认只读本文件；完整传播细则仅在使用 `--card propagation` 时读取 [fix-propagation-rules.md](../contracts/fix-propagation-rules.md)。

<!-- context:fix-core-signals:start -->
## 一、六项模型信号与回建模

先逐项判断六个模型信号：

1. 记录归属（谁在哪个动作产生哪条记录）；
2. 唯一键（一条记录凭什么唯一）；
3. 对象划分（一个对象还是多个）；
4. 实体与视图（是否只是已有记录的聚合）；
5. 列表一行含义（一行代表什么）；
6. 角色可见范围（谁能看到哪些行和字段）。

六项模型信号中任一项变化或无法判断时，禁止局部补丁，必须回到 `spm-design` 重建受影响对象与流程。只重写受影响闭环，不受“不整篇重写”限制；六项均不变时才做局部修复。用户明确给出的清单、数值和实际数据例子是权威来源，修改后逐项对照，不按推断补回。
<!-- context:fix-core-signals:end -->

<!-- context:fix-core-scope:start -->
## 二、三类同步范围

每次 Fix 按以下三类范围判断，不把下游副本当事实源：

1. **事实源**：只修改 Design 集合中承载该事实的唯一位置；Align 仅作输入参考。
2. **实际下游**：同步实际存在且受影响的 PRD、Prototype 模块；不存在的不创建，不受影响的不改动。
3. **验证与依据**：规则语义变化时同步受影响验证包；更新下游依据状态。纯文件移动、拆分、排版或措辞变化只更新路径和指纹，不制造语义变更。
<!-- context:fix-core-scope:end -->

<!-- context:fix-core-checks:start -->
## 三、针对性检查映射

- 只改 PRD 文字 → `prd-style-lint.py`
- 改 PRD 表格或枚举 → `prd-consistency-check.py`
- 改 Design 结构 → `design-set.py check`
- 改跨模块契约 → `design-index.py compile`
- 改 Prototype 源码或交互 → `prototype-consistency-check.py` + 浏览器巡检
- 改 Mark → `prototype-mark-check.py`

检查失败时保留失败状态并修到通过；不能用“已手工核对”代替可执行检查。
<!-- context:fix-core-checks:end -->

<!-- context:fix-core-ledger:start -->
## 四、逐号核销与停止条件

每个缺陷必须逐号核销，不得用“已修改”概括：

| 缺陷号 | 级别 | 处置方式 | 修改位置 | 闭合说明 |
|---|---|---|---|---|
| D-1 | P0/P1/P2 | 事实源修改、下游同步或判定不成立 | 文件与对象或页面 | 正文证据与检查结果 |

停止条件：

- 同一问题修复 3 次仍失败，停止并写明存疑假设；
- 无法判断事实归属、模型信号或影响范围时，按高影响处理并回到 Design；
- 输入不可读、唯一事实源缺失或必要检查不可运行时，保留现状并说明具体阻断。
<!-- context:fix-core-ledger:end -->
