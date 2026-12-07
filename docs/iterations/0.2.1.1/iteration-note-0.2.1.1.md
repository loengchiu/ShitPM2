# 0.2.1.1 迭代说明：建模增强与版本治理落地

> 版本号：0.2.1.1
> 类型：迭代
> 日期：2026-12-07
> 迭代计划：`docs/iterations/0.2.1.1/plan-0.2.1.1.md`
> 执行报告：`docs/iterations/0.2.1.1/execution-report.md`
> 版本历史：`docs/iterations/version-history.md`

本文件分两部分。第一部分面向使用 ShitPM 的产品与业务同事，只讲能感知到的变化；第二部分面向研发与仓库维护者，讲发现的问题、根因和具体改动。两部分各自独立可读，不要求先读另一部分。

---

## 第一部分：面向使用者

### 这次改了什么

这一轮把「状态到底怎么流转」和「同一个词是不是同一个意思」变成了可以自动核对的内容，并给 V2 建立了版本记录。

### 1. 状态机可以写清楚，也能被检查

- 以前一张状态表要把状态和流转混在一起写，同一个模块里两个对象都有「草稿」时，看不出这个「草稿」属于谁。
- 现在状态清单可以分别写清所属对象、生命周期、是否初始、是否终态、能不能编辑；流转表单独写动作、前置状态、目标状态、执行角色、前置条件和失败后的去向。
- 检查会发现这些明显错误：同一个对象写了两种生命周期、单向流程没有终态、终态还能继续流转、非初始状态没有任何入口、失败处理引用了不存在的状态、只是枚举值的对象被拿去做流转。
- 循环型业务（比如停车位「空闲—占用」来回切换）没有终态是允许的，不会被误判。
- 同一对象有两个合法初始入口也允许；只有「非初始、又没有任何入边」的状态才会被报出来。

### 2. 原型和设计不再各写各的

- 原型里的状态键必须和设计里的英文键逐字一致，动作名称必须和设计流转表里的动作名逐字一致。
- 「查询、重置、返回、取消、保存、查看、新建、编辑、导出」这类通用界面动作不参与逐字比对，避免正常页面被误报。
- 原型流程会先按名称找到设计里的对象；找不到或多份同名时，会明确指出是哪一条流程对不上。

### 3. 术语有唯一叫法，跨模块字段要对得上

- 设计和 PRD 可以维护一张术语表：每个规范词后面列出不允许再用的别名。
- PRD 正文里如果用了禁用别名，会直接报错并指出应该改成哪个词；术语表本身、代码块和引用原文不会被误报。
- 同一个别名同时指向两个规范词，或者别名本身又是另一个规范词，会单独报冲突。
- 跨模块约定写了「传递字段清单」后，字段必须在上游和下游模块里都存在；只在一边存在会报出来，模块名写错也会报出来。单模块项目没有跨模块约定时直接跳过。

### 4. 旧项目不会被新规则打断

- 历史上的旧状态表仍然可以解析，只提示建议升级，不会因为新规则直接报错。
- 但旧检查通道遇到新格式时会明确报错，不再出现「读不到状态，却当作没有问题」的假通过。

### 本次仍未完成的部分

- 没有用真实业务项目做全量模型实测，本轮只验证了确定性脚本、单元测试和本地静态样例。
- 三个本来就存在的测试失败没有在本轮修复，详见执行报告。

---

## 第二部分：面向研发团队

### 问题

- 旧六列状态表把状态定义和迁移压在一张表里，无法表达所属对象、生命周期、初始入口、可编辑性和终态；同一模块两个对象都有「草稿」时无法区分归属。
- 循环型业务没有终态时，旧判定容易把「非终态无出边」当成缺陷。
- 旧检查通道遇到新格式状态表时解析不到状态，PRD 状态对比会以空集合通过，形成静默假通过。
- 原型只做集合匹配，状态键改名、动作名近名漂移都不会被逐字发现。
- 术语只有中文词条，没有禁用别名；单模块项目没有术语表落点；跨模块约定没有字段清单，单侧缺失无人发现。

### 根因

| 根因 | 所在层 | 证据 |
|---|---|---|
| 状态表结构只承载「状态 + 迁移」，没有对象、生命周期、初始、终态、可编辑性字段 | 规范层 | `references/design-state-format.md` 旧六列表头；计划 P-1 |
| 旧解析器只认六列表头，缺列直接跳过，无法区分「没有状态机」与「解析不到」 | 实现层 | `scripts/python/stage-prep.py:374-399`（改动前）；计划 P-12 |
| 原型检查只比较状态名和操作名集合，没有英文键和动作名的逐字来源 | 实现层 | `scripts/python/prototype-consistency-check.py`（改动前集合匹配逻辑）；计划 P-3、P-4 |
| 术语表没有禁用别名列，PRD 检查没有读取设计术语表的入口 | 规范层 + 实现层 | `templates/design-system.md`、`templates/design-module.md`（改动前）；计划 P-7 |
| 跨模块契约只有文字输入输出，没有传递字段清单，字段索引没有双侧比对 | 规范层 + 实现层 | `templates/design-contract.md`（改动前）；计划 P-8 |

### 改动

1. `scripts/python/design-index.py`：`_extract_state_machines` 支持 8 列状态清单和 7 列流转表，按对象输出 `key`、`object`、`lifecycle`、`initial`、`terminal`、`editable`；旧六列降级为 `legacy_state_table=True` 并只输出诊断；新增 12 个状态机错误码；`_validate_contract_fields` 校验跨模块传递字段双侧同名，输出 `contract_field_missing`、`contract_module_unknown`；`_extraction_diagnostics` 增加 `legacy_state_table`、`legacy_contract_table`。
2. `scripts/python/stage-prep.py`：`_extract_states_from_tables` 检测到 8+7 表头时抛出 `unsupported_legacy_state_format`，不再静默跳过；旧六列解析和初始态推断保持不变。
3. `scripts/python/prototype-consistency-check.py`：用 `flow.label` 映射 Design 所属对象，可选 `module` 消歧；8+7 模式逐字核对 `states` 键和带 `next` 的 `actions[].label`；通用界面动作白名单跳过；旧六列只保留集合匹配；同一对象的多个状态机按模块合并比较。
4. `scripts/python/shared_md.py`：新增 `is_glossary_table`、`parse_glossary_terms`、`build_alias_map`，不改变 `load_design_manifest` 返回结构。
5. `scripts/python/prd-style-lint.py`：保留位置参数 `prd_file`，新增可选 `--project-root`；读取已登记的系统和模块术语表；排除术语章节、术语表整表、代码块和引用块；命中禁用别名报 `STYLE017`，别名冲突报 `avoid_alias_conflict`，均为 error。

### 行为变化

- `design-index.py compile/check` 遇到 8+7 模型违规时退出 1，错误项带 `file_id`、行号、对象和状态。
- 旧六列项目仍可编译，升级提示只出现在 `diagnostics`，不新增 error。
- `prototype-consistency-check.py` 在状态键或动作名漂移时退出 1；旧六列项目跳过逐字校验。
- `stage-prep.py` 和 `prd-consistency-check.py --legacy` 遇到 8+7 表时非零退出，错误信息包含 `unsupported_legacy_state_format`。
- `prd-style-lint.py` 不传 `--project-root` 时行为不变；传入后新增术语别名检查，`STYLE017` 和 `avoid_alias_conflict` 均退出 1。
- 未新增 `--fix`；`design-index.py` 和 `prototype-consistency-check.py` 未新增 `--legacy`。

### 验证结果

| 层 | 结论 | 关键证据 |
|---|---|---|
| 规范层 | 通过 | T-1 已验收 8+7 表头三处逐字一致、术语表与契约 7 列落位；`test-context-loading.py` exit 0 |
| 实现层 | 通过 | 14 项测试中 11 项 exit 0；新增缺陷注入 29 个用例全部通过；21 个错误码全部命中 |
| 产物层 | 部分通过 | 本地静态夹具可解析、旧夹具 0 新增误报；未跑全量 LLM 业务项目实测 |
| 总状态 | 部分完成 | 3 项既有基线失败仍在：`test-prototype-mark-notes.py`、`test-resource-integrity.py`、`test-shitpm-regression.py` |

### 已知未完成项

1. 未跑全量 LLM 业务项目实测，本轮不能宣布真实业务项目零缺陷。
2. `test-prototype-mark-notes.py` 的 `A_s = T - A_m` 断言失败、`test-resource-integrity.py` 的锚点缺失、`test-shitpm-regression.py` 的连带失败均为本轮改动前既有基线，未在本轮修复。
3. 术语别名只做字面命中，不判断同义词和上下文语义；跨模块字段只做同名比对，不判断类型和口径。
