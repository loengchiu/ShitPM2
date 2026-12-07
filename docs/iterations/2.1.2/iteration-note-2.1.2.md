# 2.1.2 迭代说明：修复三项既有基线测试失败

> 版本号：2.1.2
> 类型：修复
> 日期：2026-12-07
> 迭代计划：无（修复不写计划）
> 执行报告：无（修复可省）
> 版本历史：`docs/iterations/version-history.md`

本文件分两部分。第一部分面向使用 ShitPM 的产品与业务同事，只讲能感知到的变化；第二部分面向研发与仓库维护者，讲发现的问题、根因和具体改动。两部分各自独立可读，不要求先读另一部分。

---

## 第一部分：面向使用者

### 这次改了什么

上一版交付时留下了三项自动检查失败。这一版把它们全部修好，现在仓库自带的 14 项自动检查全部通过。

### 1. 原型标注的说明文档链接能点开了

- 标注说明里有一处指向「页面元素定位规则」的链接，点过去会落到空处，因为那节标题早前改过名，链接没跟着改。
- 现在链接指向真实存在的章节，读者点一下就能看到完整规则。

### 2. 业务规则不再被整条丢掉

- 以前在业务设计里写「账单生成」「批量通过」这类规则，如果标题里没带上页面名，程序会把整条规则当作「不知道放哪一页」直接丢弃，页面上看不到这些说明。
- 现在按文档写的判定顺序处理：标题含页面名优先，其次是这一页独有的按钮名，最后看规则里提到的字段名。只有标题同时点名两个不同页面时才提示人工确认。

### 3. 导出说明不再只认一句话

- 以前导出类的通用说明只保留「文件格式为 Excel 工作簿」这一种写法，换成「一项导出一个表格」这类同义表述就会被丢掉。
- 现在按意思判断，只要讲的是导出文件形态或一次导出几份，都能保留。

### 4. 说明模板的版本号示例已换成新写法

- 迭代说明模板里原来的版本号示例还是旧的四段写法，新写说明的人容易照抄。现在示例改成三段式的 `2.2.0`。

### 本次仍未完成的部分

- 这次只修检查失败，不改任何业务规则内容，也不改产品交付物的写法。
- 没有跑真实业务项目的全量实测；按仓库红线，只做确定性脚本和本地样例验收。

---

## 第二部分：面向研发团队

### 问题

`0.2.1.1` 执行报告第 6 节记录了三项既有基线失败，实际是两处独立缺陷，第三项是连带：

1. `test-resource-integrity.py` 报 `Markdown 链接锚点不存在: references/prototype-mark-injection.md:prototype-writing.md#四类-dom-锚点契约唯一权威定义`。
2. `test-prototype-mark-notes.py::test_rule_distribution` 第 260 行断言 `A_s = T - A_m` 失败，实际抽取结果只剩「服务区公共部分金额」。
3. `test-shitpm-regression.py` 报 `test_direct_regression_scripts` 失败，原因是它直接调用 `test-prototype-mark-notes.py`，被第 2 项连带。

### 根因

| 根因 | 所在层 | 证据 |
|---|---|---|
| `references/prototype-writing.md` 的章节标题在 `f8fa5bb` 从「四类 DOM 锚点契约（唯一权威定义）」改为「DOM 锚点契约（唯一权威定义）」，`prototype-mark-injection.md` 的跨文件链接仍指向旧锚点，`test-resource-integrity.py` 按标题生成锚点后判定不存在 | 规范层 | `git show f8fa5bb:references/prototype-writing.md` 第 48 行标题；`references/prototype-mark-injection.md` 第 51 行旧链接；`test-resource-integrity.py` 第 67 行锚点比对 |
| `5c6e2e8` 在规则分发前插入「标题必须恰好命中一个页面名，否则整条丢弃」的门槛，并把「规则名匹配独占操作名」限定为标题含页面名时才执行；这与同文件文档写明的「标题含页面名 → 独占操作名 → 字段名命中数」三级判定顺序相反，导致标题不带页面名的规则正文全部被丢弃 | 实现层 | `git show 5c6e2e8 -- scripts/python/prototype-mark-notes.py` 新增 `page_hits`、`title_points_to_page`；`references/prototype-mark-injection.md` 第 150 行的判定顺序；复跑抽取结果中规则 1/2/3 均报「页面归属不确定，规则正文未写入」 |
| `5c6e2e8` 把通用导出规则的保留条件从「整条写入」改为白名单正则 `^文件格式为 Excel 工作簿`，只有逐字匹配这一句才保留，其他等价表述被静默丢弃 | 实现层 | `git show 5c6e2e8:scripts/python/prototype-mark-notes.py` 第 151 行 `EXPORT_COMMON_ALLOW_RE`；同提交新增的 `EXPORT_COMMON_SKIP_RE` 分割逻辑 |

### 改动

1. `references/prototype-mark-injection.md` 第 51 行：链接文字与锚点同步改为 `[DOM 锚点契约](prototype-writing.md#dom-锚点契约唯一权威定义)`，指向真实存在的章节；`test-resource-integrity.py` 检查强度不变。
2. `scripts/python/prototype-mark-notes.py` 规则分发：去掉「标题必须恰好含一个页面名」的提前退出，恢复为标题含页面名 → 独占操作名 → 字段名命中数的原判定顺序；页面名命中改为去重后的列表，仅当标题同时点名两个互不包含的页面时才告警「页面归属不确定」。
3. `scripts/python/prototype-mark-notes.py` 通用导出规则：`EXPORT_COMMON_ALLOW_RE` 从单句白名单改为语义匹配 `文件格式|工作簿|工作表|导出文件|(?:一项|每项|每次|一份)导出`，`EXPORT_COMMON_SKIP_RE` 的噪音过滤保持不变。
4. `templates/iteration-note.md` 第 3 行：版本号示例由 `0.2.1.1` 改为 `2.2.0；V2 用三段式 2.x.y`，与 `docs/iteration-plan-template.md` 一致。
5. 新建本文件，并在 `docs/iterations/version-history.md` 登记 `2.1.2` 修复行，候选下一修复更新为 `2.1.3`。

### 行为变化

- 标题不含页面名的规则条目不再被整条丢弃，按独占操作名与字段名正常落到按钮、字段或页面级条目。
- 标题同时点名两个互不包含页面时仍保留人工确认告警，避免误挂。
- 通用导出规则接受同义表述，不再依赖某一固定句式；明确属于「筛选范围、分页、导出失败」等噪音的表述仍被过滤。
- 跨文件链接检查恢复通过，检查脚本本身未放宽。

### 验证结果

| 层 | 结论 | 关键证据 |
|---|---|---|
| 规范层 | 通过 | `references/prototype-mark-injection.md` 锚点与 `prototype-writing.md` 第 51 行标题一致；规则判定顺序与文档第 150 行描述一致；`templates/iteration-note.md` 示例版本号与计划模板一致 |
| 实现层 | 通过 | 逐项运行 `scripts/python/test-*.py`，14/14 exit 0：anti-hallucination、context-loading、context-runtime、design-index、design-set、modeling-defects、phase7-scenarios、prd-consistency-semantics、prd-simplification、prd-style-lint、prototype-consistency-check、prototype-mark-notes（13 个用例全 PASS）、resource-integrity、shitpm-regression（4 个回归层用例） |
| 产物层 | 通过 | `docs/iterations/2.1.2/iteration-note-2.1.2.md` 与版本历史相对链接可达；版本号、类型、状态两处一致；`git diff --check` 无空白告警 |
| 总状态 | 已完成 | 三项基线失败全部消除，无新增失败 |

### 已知未完成项

1. 未跑真实业务项目全量实测；本次为检查失败修复，按仓库红线只做确定性验收。
2. `EXPORT_COMMON_ALLOW_RE` 仍按关键词判断「是否讲导出文件形态」，遇到完全不含这些词的合法表述仍需人工补写，不做语义模型判断。
