# 2.4.0 迭代说明：重型 Skill 分段加载瘦身与省时高价值小件

> 版本号：2.4.0
> 类型：迭代
> 日期：2026-12-09
> 状态：已完成
> 迭代计划：[plan-2.4.0.md](./plan-2.4.0.md)
> 执行报告：[execution-report.md](./execution-report.md)
> 版本历史：[version-history.md](../version-history.md)

本文件分两部分。第一部分面向使用 ShitPM 的产品与业务同事，只讲能感知到的变化；第二部分面向研发与仓库维护者，讲发现的问题、根因和具体改动。两部分各自独立可读，不要求先读另一部分。

---

## 第一部分：面向使用者

### 这次改了什么

每天重复装载的内容变短了，评审不再先读整本规则，修复不再默认读完整传播细则，PRD 也不再每个模块重复同一份写作样板。模型要读的字少了，响应通常更快，token 花费更低，重复解释和来回追问也会减少。

### 1. 日常写作和评审的装载量明显下降

| 使用场景 | 改造前 | 2.4.0 | 变化 |
|---|---:|---:|---|
| Design 完整写作 | 30,101 | 23,347 | 约少 22% |
| Design 简单写作 | 26,393 | 20,539 | 约少 22% |
| Design 完整分析 | 13,259 | 12,354 | 约少 7% |
| PRD 每个模块 | 11,077 | 5,477 | 约少 51% |
| Design Review 默认 | 23,776 | 2,436 | 大幅变短 |
| PRD Review 默认 | 14,740 | 1,387 | 大幅变短 |
| Fix 默认 | 5,992 | 1,082 | 大幅变短 |

这些数字是上下文装载的字符数，不代表业务结论变少。Design 的主链路步骤没有增加，也没有新增必须停下来等回答的环节。

### 2. Review 只给能直接修的问题

- 正式 Review 不再输出“通过 / 待修改 / 阻塞”这类结论等级，也不输出质量评分。
- 每次只给两份结果：缺陷表和覆盖摘要。缺陷表逐条写问题、位置和影响；覆盖摘要写清查了什么、没查什么、P0/P1/P2 各多少。
- 完整 Review 最多两轮。第二轮只复审第一轮的问题和未覆盖项，不重新扩大范围，避免无限返工。
- 需要回 Design 改事实源时，固定输出上游同步标记和受影响对象，不再用“整体可接受”代替具体缺陷。

### 3. Fix 先分诊再补

- 修改前先看六项模型信号：记录归属、唯一键、对象划分、实体与视图、列表一行含义、角色可见范围。
- 六项里任何一项变化或判断不了，就停止局部打补丁，回到 Design 重建受影响的对象和流程。
- 默认只读薄核心规则；只有确实涉及 Design 语义变化或归属判断不了时，才追加完整传播细则。
- 每个缺陷要有逐号核销表，写清级别、处置方式、修改位置和闭合说明。

### 4. PRD 样板只在首模块出现

- 第一个模块可以装载一份真实页面样板，帮助保持写法一致。
- 后续模块默认不装载同一份样板，避免每个模块都重复一遍。
- 需要场景自检或数据规则时，按需追加对应的检查内容。

### 5. 三个检查脚本更能兜底

- Design 索引能区分四种字段证据状态：结构化字段表、可解析的紧凑字段、存在内容但无法解析、完全没有字段证据。紧凑写法不再被轻易判成漏字段，真空表仍会报错。
- 原型 Mark 有了独立校验器：检查标题、编号、分类顺序、页面名、静态锚点和可识别的动态锚点；没有 Mark 文件时明确跳过，不制造假失败。
- 安装器只删除精确指向当前 ShitPM 的链接。同名真实目录、外部链接、断链和不明确目标都会保留并提示，不再按路径里的一段文字误判。需要演练时，可只在临时宿主目录里安装、验证和移除。

### 6. 使用入口变化

- 原有 Design、PRD、Review、Fix 入口保持不变，日常仍走默认入口。
- 只有需要完整规则包或完整传播细则时，才追加更多规则；默认不会整本读取。

### 本次仍未完成的部分

- 没有跑真实业务项目的全量 LLM 实测；本轮只用确定性脚本、缺陷注入和本地静态夹具验收。
- 没有做真实原型的浏览器点击、角色切换和视觉巡检；页面是否真的按预期显示仍需真实浏览器验证。
- Mark 校验只覆盖静态 DOM 字面量和可识别的动态写法，不能证明所有运行时状态都正确。
- 安装器测试只覆盖临时宿主目录，没有改动真实用户 Skill 目录。
- 20 分钟业务目标只用确定性代理指标衡量，没有用真实项目计时验证。

---

## 第二部分：面向研发团队

### 问题

2.3.0 的 Design 完整写作常驻约 30,101 字符，其中包含写作阶段不需要的分析核心；三份 Review 默认整文件直读，Design 约 23,776、PRD 约 14,740；Fix 每次读完整传播规则约 5,992 字符；PRD 每个模块固定重复约 5,600 字符的写作样板。规范层还残留三档结论、重复字段定义和临时脚本强制项，三个确定性脚本分别存在紧凑字段误报、Mark 无独立校验、安装器按路径子串误判的问题。

### 根因

| 根因 | 所在层 | 证据 |
|---|---|---|
| RC-1：`writing` pass 把分析核心和材料格式一起常驻 | 装载层 | 改造前 manifest 的 `design-writing` 固定 sections；完整 `writing` 30,101 字符 |
| RC-2：`spm-design` 路由与 references 大量重复 | Skill 路由 | 改造前 `spm-design/SKILL.md` 11,273 字符 |
| RC-3：Review 没有按阶段装载，结论仍是三档等级 | 规范层 + 装载层 | 改造前三份 Review Skill 的直读清单；`review-checklist.md`、`design-quality-rubric.md` 的三档表述 |
| RC-4：Fix 没有薄常驻 | 规范层 + 装载层 | 改造前 `spm-fix/SKILL.md` 把完整传播规则列为默认输入 |
| RC-5：PRD 样板用固定 sections | 装载层 | 改造前 manifest 的 `prd-writing-examples` 每个模块固定装载样板 |
| RC-6：澄清规则与临时脚本要求不完整 | 规范层 | `align-writing.md` 缺依赖前沿和来源等级；`data-definition-rules.md` 2.6 要求临时脚本 |
| RC-7：三个确定性脚本缺口 | 实现层 | `design-index.py` 字段四态缺失；无 `prototype-mark-check.py`；`shitpm-host.py` 用路径子串判断归属 |
| RC-8：Review 提质规则没有编码 | 规范层 | 盲抽降级、两轮熔断、上游同步字段没有唯一权威定义 |

### 改动

1. **规范层**：新建 `contracts/review-protocol.md`，用四组 marker 唯一定义零通过/零打分、两轮熔断、3+2 盲抽降级和 P0/P1/P2 与上游同步字段；改写三份 Review 清单和 `design-quality-rubric.md`，删除三档结论；新建 `references/fix-core.md`，把六项模型信号、三类同步、检查映射和逐号核销表放在薄核心，完整传播规则只留指针；把异常成本移到按需卡，新增 `references/design-writing-economy.md`；在 `data-definition-rules.md` 建立 §5.1 六类低影响白名单唯一权威，删除临时脚本强制项。
2. **装载层**：manifest 新增 `design-writing-core`，`writing` pass 改为“核心 + 卡 + 写作 + 输出”；新增 `review` 和 `fix` 两个按需装载阶段；PRD 样板改为 `example_sections`，只在首模块或显式 `--example page` 时装载；复用 section 补 `shared` 和 `reuse_note`；`context-pack.py` 的 `--stage` 接受 `review`、`fix`，其余参数语义不变。
3. **Skill 路由**：三份 Review Skill 默认改用 `context-pack.py` 薄核心包；Design / PRD 删除旧规则清单直读，Prototype 保留专项视觉与原型规范按文件读取；`spm-fix` 默认读 `fix-core`，执行流程第 1 步直指 `fix-core-signals`；`spm-design` 压到 9,295 字符；`spm-prd` 首模块加样板、后续模块不加；`USAGE.md` 同步命令和语义。
4. **确定性脚本**：`design-index.py` 增加 `structured`、`compact_parsed`、`compact_unparsed`、`missing` 四态；新建 `prototype-mark-check.py`；`shitpm-host.py` 增加 `_is_shitpm_target` 精确归属判断、安全 unlink 和 `--host-dir`，不引入退役名单。
5. **测试**：更新 7 个既有测试文件，新增 `test-prototype-mark-check.py` 与 `test-host-install.py`，合计 17 个测试文件。

### 命令变化

- Design 仍用 `--stage design --mode <simple|full> --pass writing`。新增三张按需卡：`--card exception-cost`、`--card writing-economy`、`--card writing-errors`。
- PRD 用 `--stage prd --pass module [--example page] [--card scenes|data] --module <模块名>`。首模块加样板，后续模块不加。
- Review 新增按需装载入口：`--stage review --pass design|prd|prototype`。只有用户明确要完整规则包时，才用 `--pass design-authorities` 或 `--pass prd-authorities`。
- Fix 新增薄入口：`--stage fix --pass core`；确实需要完整传播细则时再加 `--card propagation`。
- 安装器新增 `--host-dir`：只读写临时宿主目录，可用于安装、验证和移除演练。

### 行为变化

- 完整 `writing` 30,101→23,347，简单 `writing` 26,393→20,539，`spm-design` 11,273→9,295；简单 `analysis` 9,551→9,546，完整 `analysis` 13,259→12,354。
- Review 默认包：Design 2,436、PRD 1,387、Prototype 497；Prototype Review 总计 3,894（Skill 3,397 + 协议包 497）。完整权威包：Design 67,386、PRD 23,297。
- Fix 默认 1,082，加传播细则 3,632。
- PRD 默认模块 5,477，不再含写作样板；首模块加 `--example page` 为 11,077，含样板；`--card scenes` 为 6,436。
- Review 只输出缺陷表和覆盖摘要；Fix 默认先做六项分诊，六项模型信号变化或判断不了时回到 Design。
- 三个检查脚本都没有 `--fix` 或 `--write`，不会自动写产品文件。

### 验证结果

17 个 `test-*.py` 全部退出码 0，总耗时约 133.94 秒：

~~~text
test-anti-hallucination.py
test-context-loading.py
test-context-runtime.py
test-design-index.py
test-design-set.py
test-host-install.py
test-modeling-defects.py
test-native-prototype.py
test-phase7-scenarios.py
test-prd-consistency-semantics.py
test-prd-simplification.py
test-prd-style-lint.py
test-prototype-consistency-check.py
test-prototype-mark-check.py
test-prototype-mark-notes.py
test-resource-integrity.py
test-shitpm-regression.py
~~~

补充证据：两模块 Design 索引夹具通过（`test-design-index.py` 36 项）；三模块 PRD 调用夹具通过（11,077 / 5,477 / 5,477，后两模块不含样板）；Mark 正反例 10 组通过；安装器 7 组通过；`test-modeling-defects.py` 39 个用例通过。全部字符门禁和 §9.1 静态断言见执行报告。

### 已知边界

1. 未跑真实业务项目全量 LLM 实测；本轮结论只证明规范、确定性脚本、缺陷注入和本地静态夹具按预期工作。
2. 未做真实浏览器巡检；页面视觉、按钮显隐和角色切换未验证。
3. Mark 校验只覆盖静态 DOM 字面量和可识别的动态锚点，不覆盖所有运行时分支。
4. 安装器测试只覆盖临时宿主目录，未在真实用户 Skill 目录执行删除或重建。
5. 20 分钟业务目标只用确定性代理指标验收，没有真实项目计时。
