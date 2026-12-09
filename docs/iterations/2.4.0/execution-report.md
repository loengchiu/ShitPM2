# 2.4.0 执行报告：重型 Skill 分段加载瘦身与省时高价值小件

> 版本号：2.4.0
> 日期：2026-12-09
> 状态：已完成
> 分支：`prototype-shadcn`（基线 HEAD `de3d97b`，标签 `v2.3.0`；未提交、未推送）
> 计划：[plan-2.4.0.md](./plan-2.4.0.md)
> 迭代说明：[iteration-note-2.4.0.md](./iteration-note-2.4.0.md)
> 版本历史：[version-history.md](../version-history.md)

## 1. 总状态

| 层 | 结论 | 说明 |
|---|---|---|
| 规范层 | 通过 | Review/Fix 规则唯一权威、三档结论清零、六类白名单、回建模语义和默认读取段均通过静态断言；无冲突表述 |
| 实现层 | 通过 | 17 个 `test-*.py` 全部退出码 0；全部字符门禁达标；三个检查脚本无 `--fix`/`--write`；JSON 输出可解析 |
| 产物层 | 部分通过（限自动化夹具） | 两模块 Design 索引夹具、三模块 PRD 调用夹具、Mark 正反例和安装器临时宿主夹具均通过；真实业务项目全量 LLM 实测与人工浏览器巡检未执行，标为「未验证」 |
| 总状态 | 已完成（产物层结论限自动化夹具） | 无基线失败；工作区只有本轮预期文件和 3 个既存 `HANDOFF-*.md` |

## 2. 执行基线

- 分支：`prototype-shadcn`
- HEAD：`de3d97b`
- 标签：`v2.3.0`
- 基线测试：15/15 退出码 0，总耗时约 176.1 秒
- 基线字符数：简单 `analysis` 9,551；完整 `analysis` 13,259；简单 `writing` 26,393；完整 `writing` 30,101；`permissions` 31,771；`fields` 31,175；PRD `writing` 10,407；PRD `module` 11,077
- 基线工作区：3 个既存未跟踪 `HANDOFF-*.md` 与 `docs/iterations/2.4.0/`

原始记录：`D:/work/tmp/shitpm-v2-2.4.0-exec/batch0-baseline.md`。

## 3. 规范层验收

### 3.1 Review / Fix 唯一权威

| 判据 | 结论 | 证据 |
|---|---|---|
| Review 零通过、零打分、两轮熔断、3+2 盲抽降级、P0/P1/P2 与上游同步字段只在 `review-protocol` 定义一次 | 通过 | `contracts/review-protocol.md:5-49`；四组 marker 各 1 组；`review-grading` 是 `needs_upstream_sync` 与 `affected_objects` 的唯一字段定义处 |
| 三份 Review Skill 只引用协议，不重复字段形状 | 通过 | `skills/spm-design-review/SKILL.md:31,46,51`、`skills/spm-prd-review/SKILL.md:23,28`、`skills/spm-prototype-review/SKILL.md:35` |
| 三档结论与旧门槛清零 | 通过 | `rg` 对 `contracts/ references/ skills/` 的 10 个禁词组合 0 命中；`审查结论门槛` 0 命中；`review-checklist.md` 标题改为「缺陷表与覆盖摘要门槛」 |
| 六项模型信号、三类同步、检查映射、逐号核销表只在 `fix-core` 定义 | 通过 | `references/fix-core.md:5-57`；四组 marker 各 1 组；回建模判断句在 `fix-core` 原样出现，`fix-propagation-rules.md` 只留指针 |
| 六类低影响白名单只在 `data-definition-rules.md` §5.1 定义 | 通过 | `references/data-definition-rules.md:151-168`；`截断提示`、`默认分页` 的命中行 160、162 均在 marker 内；排除三份合法 PRD 文件后 0 命中 |
| 2.6 不再要求临时脚本 | 通过 | `30～50`、`30~50`、`临时脚本` 在 `contracts/ references/ skills/` 0 命中 |
| 默认读取段不再整文件直读旧清单 | 通过 | `test-resource-integrity.py` 的 P0-1 静态断言已收紧为“旧六文件/旧四文件任一命中即失败”；Design 第 3 步与 PRD 第 4 步均只保留 `context-pack.py` 装载命令，完整规则包路径移到默认步骤外的独立说明 |
| 20 分钟红线只用确定性代理指标 | 通过 | Design 主链路新增必经步骤 0、新增硬停顿 0、最大澄清轮次 ≤3；完整 `writing` 30,101→23,347；简单 `writing` 26,393→20,539；`spm-design` 11,273→9,295 |

### 3.2 §9.1 静态断言结果

全部 21 项检查通过，原始记录：`D:/work/tmp/shitpm-v2-2.4.0-exec/batch4-static-checks.json`、`batch4-static-checks.log`。

| 检查 | 结果 | 实测 |
|---|---|---|
| 三档结论、无高风险通过、有问题需修改等禁词 | 通过 | 0 命中 |
| 审查结论门槛 | 通过 | 0 命中 |
| 记录归属判断句 | 通过 | 只在 `references/fix-core.md:10` 命中 |
| 白名单词位于 §5.1 marker 内 | 通过 | marker 155–168，命中行 160、162 |
| 白名单词排除合法 PRD 文件后 | 通过 | 0 命中 |
| 临时脚本、30～50、30~50 | 通过 | 0 命中 |
| `--pass writing-core` | 通过 | `skills/` 内 0 命中 |
| `spm-design` 仍用 `--pass writing` | 通过 | 3 处命中 |
| `data-definition-rules.md` 5.x 标题 | 通过 | 只有 `## 5.` 与 `## 5.1` |
| `review-protocol` 四组 marker | 通过 | core、fusion、blind-check、grading 各 1 组 |
| `fix-core` 四组 marker | 通过 | signals、scope、checks、ledger 各 1 组 |
| 回建模判断句 | 通过 | `fix-core` 与 `spm-fix` 有，传播细则无复制 |
| 上游同步字段定义 | 通过 | `为布尔值`、`为字符串数组` 只在 `review-protocol` |
| `review-checklist.md:21` 反模式措辞 | 通过 | 含「禁止」与「输出后停止，由 PM 手动触发」，无「改为自动推进」 |
| 三份 Review Skill 引用协议 | 通过 | 三份均有 `review-protocol` 引用 |
| Prototype Review 无 3+2 强制盲抽 | 通过 | 无 `3+2`、无 5 条试写；含「核心状态路径」「角色权限显隐」 |
| 三个检查脚本无 `--fix`/`--write` | 通过 | 0 命中 |
| JSON / 文本输出 | 通过 | `design-index.py` 与 `prototype-mark-check.py` 输出可解析；安装器输出 `shitpm-install:ok`、`shitpm-verify:ok` |
| Review / Fix / PRD 装载集合 | 通过 | Design 默认 6 section；PRD 默认 5；Prototype 2；Design 权威包 10 份核心规则；PRD 权威包 5 份；Fix 默认 4 份，加传播 5 份 |
| 全部字符门禁 | 通过 | 见 §4.2 |
| Skill 尺寸 | 通过 | `spm-design` 9,295；Prototype Review Skill 3,397；总计 3,894 |

### 3.3 T-7 发现并修正的字面门禁冲突

首次跑 §9.1 时，`contracts/review-protocol.md:8` 在“禁止三档结论”的说明中复述了禁词“有问题需修改”，触发字面门禁。已改为“通过 / 待修改 / 阻塞”，语义不变；复跑禁词检查 0 命中，`test-resource-integrity.py` 退出码 0。该修正只改这一处措辞，不改 Review 协议的行为约束。

### 3.4 code-review 修复闭合

本轮按两路 `code-review` 报告闭合 5 项 Spec 不一致与 6 项 Standards 硬违规：

| 编号 | 问题 | 闭合证据 |
|---|---|---|
| Spec-1 | Design / PRD Review 默认步骤仍列旧 checklist，P0-1 断言用 `>=3` 且漏 `prd-review-checklist.md` | Design 第 3 步、PRD 第 4 步只保留 `context-pack.py`；完整包路径移到独立说明；`test-resource-integrity.py` 改为旧文件任一命中即失败，并补 `prd-review-checklist.md` |
| Spec-2 | `spm-prd` 阶段 C 未显式写首模块 `--example page` | 阶段 C 增加首模块与后续模块两条对比命令；完成条件改为“首模块装载真实样板，后续模块默认不装载” |
| Spec-3 | `prototype-mark-check.py` 接受 5 段标题，且 `workflow.js` 读取后丢弃 | 标题正则严格只接受 3 段或 4 段；删除无效 `workflow.js` 读取；新增 5 段非法标题反例，Mark 用例 9→10 |
| Spec-4 | `spm-prototype-review` 误删“模板边界”和 `--extra-routes` | 两处已恢复；Skill 字符数 3,397，≤3,400；`--stage review --pass prototype`、核心状态路径、角色权限显隐均保留 |
| Spec-5 | `fix-propagation-rules.md` 删掉旧第 11、17 条且未记账 | 两条恢复在传播细则第 9、10 条，原第 16 条仍以 `fix-core-signals` 指针保留；Fix core + propagation 3,632，≤6,500 |
| Standards-1 | `plan-2.4.0.md` 残留未开工状态表述 | 当前状态、执行前置条件和 §5 决策表统一为 `已完成` / `已确认`；全文未开工表述 0 命中 |
| Standards-2 | `USAGE.md` 对 Review 装载口径描述不准 | 已区分 Design/PRD 薄核心包、Prototype `--pass prototype` 的 core + fusion，以及仍按文件读取的专项视觉与原型规范 |
| Standards-3 | `spm-fix` 第 41 行重复检查映射 | 第 34 行回建模完整判断句保留；第 41 行改为“按 `fix-core-checks` 检查映射执行，不在此复述” |
| Standards-4 | `align-writing.md` 两处重复“每前沿最多 3 个决策单元” | 保留第 51 行定义；第 81 行改为“决策单元按上文定义合并” |
| Standards-5 | `design-analysis-protocol.md` 两个 `4.4` 同号双名称 | 原位保留 `### 4.4 五类流程卡点与三级成本（仅完整模式）`；按需卡改为独立标题 `### 异常防御与三级成本（按需卡正文）`，目录与指针同步 |
| Standards-6 | `iteration-note-2.4.0.md` 使用者部分写 CLI 参数 | 使用者部分改为业务语言；具体命令移到“面向研发团队”的“命令变化”节 |

## 4. 实现层验收

### 4.1 17 项测试实测

命令：逐个执行 `python scripts/python/test-*.py`。原始日志：`D:/work/tmp/shitpm-v2-2.4.0-exec/batch4-test-*.log`；机器结果：`batch4-tests.json`。

| 测试文件 | 退出码 | 耗时（秒） | 结果 |
|---|---:|---:|---|
| `test-anti-hallucination.py` | 0 | 0.27 | 通过 |
| `test-context-loading.py` | 0 | 2.04 | 通过 |
| `test-context-runtime.py` | 0 | 1.42 | 通过 |
| `test-design-index.py` | 0 | 4.93 | 通过（36 项） |
| `test-design-set.py` | 0 | 5.38 | 通过 |
| `test-host-install.py` | 0 | 2.05 | 通过（7 个用例） |
| `test-modeling-defects.py` | 0 | 5.97 | 通过（39 个用例） |
| `test-native-prototype.py` | 0 | 40.88 | 通过（8 组） |
| `test-phase7-scenarios.py` | 0 | 0.81 | 通过（必做场景 A/C/F 全 PASS） |
| `test-prd-consistency-semantics.py` | 0 | 2.67 | 通过 |
| `test-prd-simplification.py` | 0 | 0.28 | 通过 |
| `test-prd-style-lint.py` | 0 | 0.92 | 通过 |
| `test-prototype-consistency-check.py` | 0 | 5.53 | 通过（15 个用例） |
| `test-prototype-mark-check.py` | 0 | 1.22 | 通过（10 个用例） |
| `test-prototype-mark-notes.py` | 0 | 1.38 | 通过（13 个用例） |
| `test-resource-integrity.py` | 0 | 0.18 | 通过 |
| `test-shitpm-regression.py` | 0 | 58.01 | 通过（4 个回归层用例，直接测试脚本 5 个） |

汇总：17/17 退出码 0，无 skip、无降级断言，总耗时 133.94 秒。

### 4.2 字符门禁对比

全部 dry-run 退出码 0，原始 JSON：`batch4-*.json`；汇总：`batch4-dryrun-summary.json`。

| 指标 | 旧基线 | 2.4.0 实测 | 门禁 | 结论 |
|---|---:|---:|---:|---|
| Design 简单 `analysis` | 9,551 | 9,546 | ≤9,551 | 通过 |
| Design 完整 `analysis` | 13,259 | 12,354 | ≤12,450 | 通过 |
| Design 简单 `writing` | 26,393 | 20,539 | ≤20,800 | 通过 |
| Design 完整 `writing` | 30,101 | 23,347 | ≤23,600 | 通过 |
| Design 完整 `writing + permissions` | 31,771 | 25,017 | ≤25,300 | 通过 |
| Design 完整 `writing + fields` | 31,175 | 24,421 | ≤24,700 | 通过 |
| `spm-design/SKILL.md` | 11,273 | 9,295 | ≤9,300 | 通过 |
| PRD `--pass writing` | 10,407 | 10,407 | 不增长 | 通过 |
| PRD `--pass module` | 11,077 | 5,477 | ≤5,600 | 通过 |
| PRD `--pass module --example page` | 11,077 | 11,077 | ≤11,200 | 通过 |
| PRD `--pass module --card scenes` | 12,036 | 6,436 | ≤6,600 | 通过 |
| Design Review 默认 | 23,776（不同输入集） | 2,436 | ≤7,500 | 通过 |
| Design Review 权威包 | 64,895 | 67,386 | ≤70,500 | 通过 |
| PRD Review 默认 | 14,740（不同输入集） | 1,387 | ≤5,500 | 通过 |
| PRD Review 权威包 | 21,519 | 23,297 | ≤27,200 | 通过 |
| Prototype Review 协议包 | 3,293（不同输入集） | 497 | ≤1,900 | 通过 |
| Prototype Review 总计（Skill + 协议包） | 3,293（不同输入集） | 3,894 | ≤5,300 | 通过 |
| Fix 默认 core | 5,992（旧全文路径） | 1,082 | ≤3,000 | 通过 |
| Fix core + propagation | 5,992（旧全文路径） | 3,632 | ≤6,500 | 通过 |

### 4.3 装载集合

- Review Design 默认：`review-protocol-core`、`review-protocol-fusion`、`review-protocol-blind-check`、`review-grading`、`design-review-core`、`design-review-output`。
- Review PRD 默认：前四个协议 section + `prd-review-core`。
- Review Prototype：恰好 `review-protocol-core`、`review-protocol-fusion`。
- Design 权威包：4 个协议 section + 10 个 `design-review-authorities-*` 核心规则 section。
- PRD 权威包：4 个协议 section + 5 个 `prd-review-authorities-*` 核心规则 section。
- Fix 默认：4 个 `fix-core-*` section；加 `--card propagation` 后追加 `fix-propagation-detail`。
- PRD 默认模块：`prd-writing-spec`，不含 `prd-writing-sample`；`--example page` 才追加样板；`--card scenes` 追加场景 section。

### 4.4 脚本只读与输出

| 检查 | 结论 | 证据 |
|---|---|---|
| 三个脚本无 `--fix` / `--write` | 通过 | `rg` 0 命中；`design-index.py`、`prototype-mark-check.py`、`shitpm-host.py` 均只读或只改临时宿主 |
| `design-index.py` JSON 输出可解析 | 通过 | `check --project-root .` 输出 JSON（仓库根无索引时 `ok=false`、退出 2，属预期）；成功路径由 `test-design-index.py` 36 项覆盖 |
| `prototype-mark-check.py` JSON 输出可解析 | 通过 | `--project-root .` 输出 `ok=true`、`skipped=true`；10 组正反例覆盖合法与非法夹具 |
| `shitpm-host.py` 输出 | 通过 | 临时宿主 `install` 输出 `shitpm-install:ok`，`verify` 输出 `shitpm-verify:ok`；该脚本的公开输出是文本状态，不是 JSON |

### 4.5 测试覆盖重点

- `test-design-index.py`：36 项，含仓储入库与请假审批两模块夹具；紧凑字段被解析为独立字段集合；真实漏字段仍报错；`compile` 与 `check` 行为符合契约。
- `test-modeling-defects.py`：39 个用例，覆盖结构化漏字段、紧凑可解析存在、紧凑可解析但下游漏字段、空表/只有表头、紧凑不可解析 warning、单模块跳过。
- `test-host-install.py`：7 个用例，覆盖 V2 Skill 刷新、同名真实目录保留、外部 V3 链接保留、V3 路径字符串不误判、断链保留、权限不足保留、`--host-dir` 与默认 `USER_HOME` 推导。
- `test-prototype-mark-check.py`：10 个用例，覆盖合法三段、3/4 段格式约束、5 段非法标题、编号/类别/页面/锚点错误、`field`/`input`/`action` 不串类、动态锚点局部判定、无 notes 跳过。
- `test-context-loading.py`：覆盖 Design/PRD 默认与完整包、Review 默认与权威包、Fix 薄包、三模块 PRD 调用夹具。

## 5. 产物层验收

### 5.1 两模块 Design 索引夹具

夹具在 `test-design-index.py` 的临时目录内创建仓储入库（字段表）与请假审批（可解析紧凑字段）两个模块，消费方是 `design-index.py compile` 与 `check`。结果：两模块均被索引；紧凑字段被解析；跨模块契约漏字段仍退出 1；36 项测试全部通过。该夹具只证明索引和字段解析，不证明真实写作质量。

### 5.2 三模块 PRD 调用夹具

夹具在 `test-context-loading.py` 的临时项目根内依次调用 `context-pack.py` 三次：首模块 `--example page` 为 11,077（含 `prd-writing-sample`），后两个模块默认 `--pass module` 均为 5,477（不含样板）。默认 module 不含 `prd-verification-scenes`。该夹具只证明装载选择，不证明真实 PRD 写作质量。

### 5.3 Mark 与安装器夹具

- Mark：10 组正反例通过；合法三段夹具 `ok=true`；5 段非法标题命中 `notes_entry_format` 且退出 1；非法夹具命中对应错误码；无 notes 时 `skipped=true`；动态锚点在同一 scope 记 skipped，无法归属到具体 notes 条目时记 warning，同页静态缺失仍报 error。
- 安装器：7 组通过；只删除精确指向 V2 的 junction；真实目录、外部临时链接、断链 V3 junction 均保留并 warning；`ShitPM-v3` 路径字符串不被识别为 V2；`--host-dir` 显式传入时只改动临时宿主，默认 `None` 时按 `USER_HOME` 推导。临时宿主 `install`/`verify` 实际输出 `shitpm-install:ok`、`shitpm-verify:ok`。

### 5.4 用户可见结果

- 产品经理拿到更短的默认上下文，Design 和 PRD 主体仍完整。
- Review 只给待修缺陷表和覆盖摘要，不再给“通过/待修改/阻塞”三档结论。
- Fix 有逐号核销表，能看清每个缺陷改在哪、是否闭合。
- 安装器不会按路径里的一段文字误删自己的 Skill；需要试验时可用临时宿主。

### 5.5 未验证内容

- **真实业务项目全量 LLM 实测：未验证。** 按仓库治理红线，本轮未跑烧 token 的全量对照实验。
- **人工浏览器巡检：未验证。** 页面视觉、按钮显隐、角色切换和运行时交互未做真实浏览器检查。
- **Mark 校验的运行时动态分支：未验证。** 只覆盖静态 DOM 字面量和可识别的动态锚点。
- **真实用户 Skill 目录的安装/移除：未验证。** 安装器只在临时宿主目录执行。
- **20 分钟业务目标：未验证。** 只用确定性代理指标衡量。

结论：产物层只记「部分通过（限自动化夹具）」，不写成真实产物通过。

## 6. 根因闭合对照

| 编号 | 根因 | 闭合改动 | 实测证据 | 状态 |
|---|---|---|---|---|
| F-1 | RC-1、RC-2 | 新增 `design-writing-core`；common-errors 移入 writing-errors 卡；§4.4 移入 exception-cost 卡；新增 writing-economy；`spm-design` 瘦身 | 完整 `writing` 23,347；简单 `writing` 20,539；`spm-design` 9,295；`test-design-index.py` 36 项含两模块夹具 | 已闭合 |
| F-2 | RC-5 | `prd-writing-examples` 改 `example_sections`；首模块 `--example page`，后续不加 | 三模块调用 11,077 / 5,477 / 5,477；后两模块不含样板；默认 module 5,477 | 已闭合 |
| F-3 | RC-3、RC-8 | 新建 `review-protocol`；三份 checklist 拆 core/items/readers/content；rubric 清三档；三份 Review Skill 引用协议 | 默认 2,436 / 1,387 / 3,894；权威包 67,386 / 23,297；四组 marker 唯一 | 已闭合 |
| F-4 | RC-4 | 新建 `fix-core`；回建模判断句原样写入；`fix-propagation-rules` 第 16 条改为 `fix-core-signals` 指针，旧第 11、17 条恢复为传播细则第 9、10 条；`spm-fix` 第 1 步直指 signals；补核销表和检查映射 | Fix 默认 1,082；core+propagation 3,632；四组 marker 唯一；`test-resource-integrity.py` 回建模断言通过 | 已闭合 |
| F-5 | RC-6 | `data-definition-rules.md` §5.1 建 6 类白名单；align 补依赖前沿和来源等级；2.6 删除临时脚本 | 5 个规则断言通过；2.6 无临时脚本；简单 `analysis` 9,546 不增长；5.x 只有 5. 与 5.1 | 已闭合 |
| F-6 | RC-7 | `design-index.py` 四态字段证据解析与阻断诊断 | `test-modeling-defects.py` 39 个用例；真实漏字段仍退出 1；两模块夹具通过 | 已闭合 |
| F-7 | RC-7 | 新建 `prototype-mark-check.py`；动态锚点局部判定；标题严格 3/4 段；删除无效 `workflow.js` 读取；补运行时写入说明 | 10 组正反例；5 段非法标题退出 1；合法三段通过；无 notes 跳过；`--fix`/`--write` 0 命中 | 已闭合 |
| F-8 | RC-7 | `shitpm-host.py` 精确 ownership、安全 unlink、`--host-dir`；不引入退役名单 | 7 组临时宿主用例；真实目录/外部链接/断链保留；路径字符串不误判；临时宿主 install/verify 返回 ok | 已闭合 |
| F-9 | 全部 | 更新 7 个既有测试、新增 2 个测试；静态断言和自动化夹具 | 17/17 退出码 0；每个新码有正反例；§9.1 21 项通过 | 已闭合 |
| F-10 | 文档滞后 | 更新 `USAGE.md` 的 Design/PRD/Review/Fix 命令、安装说明和门禁说明；新增版本行 | `USAGE.md` 已更新；版本历史已新增 2.4.0 行；四处版本号与状态一致 | 已闭合 |

## 7. 文件清单

### 7.1 新增文件

- `contracts/review-protocol.md`
- `references/fix-core.md`
- `references/design-writing-economy.md`
- `scripts/python/prototype-mark-check.py`
- `scripts/python/test-prototype-mark-check.py`
- `scripts/python/test-host-install.py`
- `docs/iterations/2.4.0/iteration-note-2.4.0.md`
- `docs/iterations/2.4.0/execution-report.md`

### 7.2 更新文件

- `contracts/context-loading.manifest.json`
- `contracts/review-checklist.md`
- `contracts/design-review-checklist.md`
- `contracts/prd-review-checklist.md`
- `contracts/fix-propagation-rules.md`
- `references/align-writing.md`
- `references/data-definition-rules.md`
- `references/design-analysis-protocol.md`
- `references/design-quality-rubric.md`
- `references/design-writing.md`
- `references/prototype-mark-injection.md`
- `scripts/python/context-pack.py`
- `scripts/python/design-index.py`
- `scripts/python/shitpm-host.py`
- `scripts/python/stage-context.py`
- `scripts/python/test-context-loading.py`
- `scripts/python/test-design-index.py`
- `scripts/python/test-modeling-defects.py`
- `scripts/python/test-phase7-scenarios.py`
- `scripts/python/test-prd-simplification.py`
- `scripts/python/test-resource-integrity.py`
- `scripts/python/test-shitpm-regression.py`
- `skills/spm-design/SKILL.md`
- `skills/spm-design-review/SKILL.md`
- `skills/spm-prd/SKILL.md`
- `skills/spm-prd-review/SKILL.md`
- `skills/spm-prototype-review/SKILL.md`
- `skills/spm-fix/SKILL.md`
- `USAGE.md`
- `docs/iterations/2.4.0/plan-2.4.0.md`
- `docs/iterations/version-history.md`

### 7.3 未触碰

`templates/`、`schemas/`、`scripts/python/design-set.py`、原型运行时、任何业务项目产物、`D:/work/ShitPM-v3`、3 个既存 `HANDOFF-*.md` 均未修改。未执行 `git add`、`git commit`、`git push`。

## 8. 证据索引

目录：`D:/work/tmp/shitpm-v2-2.4.0-exec/`

| 文件 | 用途 |
|---|---|
| `batch0-baseline.md`、`batch1-summary.md`、`batch2-summary.md`、`batch3-summary.md` | 批次 0～3 原始执行记录 |
| `batch4-tests.json`、`batch4-test-*.log` | 17 项测试的机器结果与逐项原始日志 |
| `batch4-dryrun-summary.json`、`batch4-*.json` | 全部 dry-run 的字符数、section 和原始 JSON |
| `batch4-skill-sizes.json` | `spm-design`、Prototype Review Skill 与总计字符数 |
| `batch4-static-checks.json`、`batch4-static-checks.log` | §9.1 静态断言 21 项逐项结果 |
| `batch4-static-rg.log` | 早期 rg 检查原始输出（修正后复跑，当前无禁词命中） |
| `hostcheck/` | 安装器临时宿主验证目录 |
| `code-review-fix-summary.md` | 本轮两路 code-review 的 11 项修复闭合、17 项测试和字符门禁汇总 |

## 9. 负面边界声明

1. **未跑真实业务项目全量 LLM 实测**。本轮结论只证明规范、确定性脚本、缺陷注入和本地静态夹具按预期工作，不能证明真实业务项目的业务事实、权限、状态机和跨模块口径没有错误。
2. **未做浏览器巡检**。页面是否真的按角色显隐、弹窗和交互是否正常，仍需真实原型验证。
3. **自动化夹具不等于真实产物**。两模块 Design 索引夹具和三模块 PRD 调用夹具只证明索引、字段解析和装载选择，不证明真实 Design/PRD 的写作质量。
4. **Mark 校验只覆盖可识别的静态与动态锚点**。复杂的运行时拼接、跨组件动态值和后端返回数据未验证。
5. **安装器只在临时宿主验证**。真实用户目录的同名目录、权限和链接状态可能更复杂。
6. **20 分钟目标只用代理指标**。新增必经步骤 0、硬停顿 0、澄清轮次 ≤3 和字符数下降不等于真实项目一定在 20 分钟内完成。
7. **检查脚本只读**。三个脚本都没有 `--fix`、`--write` 或自动写产品文件入口。

## 10. 边界核对

- 未执行 `git add`、`git commit`、`git push`。
- 未修改 `D:/work/ShitPM-v3`。
- 未修改 `templates/`、`schemas/`、`design-set.py` 和任何业务项目产物。
- 未触碰 3 个既存 `HANDOFF-*.md`。
- 未启动嵌套 worker 或子代理。
- 仓库内未新增执行临时文件；全部日志、dry-run JSON 和临时宿主均在 `D:/work/tmp/shitpm-v2-2.4.0-exec/`。
