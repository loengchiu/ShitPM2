# 2.3.0 迭代说明：状态机结构检查与权限字段按需短规则

> 版本号：2.3.0
> 类型：迭代
> 日期：2026-12-08
> 状态：已完成
> 迭代计划：[plan-2.3.0.md](./plan-2.3.0.md)
> 执行报告：[execution-report.md](./execution-report.md)
> 版本历史：[version-history.md](../version-history.md)

本文件分两部分。第一部分面向使用 ShitPM 的产品与业务同事，只讲能感知到的变化；第二部分面向研发与仓库维护者，讲发现的问题、根因和具体改动。两部分各自独立可读，不要求先读另一部分。

---

## 第一部分：面向使用者

### 这次改了什么

ShitPM 现在会在设计阶段直接指出三类状态流转问题，在原型检查阶段直接指出三类动作配置问题，并把权限与字段最容易漏写的四个判断点放进了按需提示卡。

### 1. 状态流转的问题能在检查阶段直接看到

- 迁移没有写执行角色时，检查会明确报错并阻止编译通过；系统自动动作写“系统”仍然合法。
- 同一个对象出现相同前置状态、相同目标状态、执行角色又有交集的重复迁移时，检查会给出一条提示，不再完全依赖人工翻表。
- 失败或逆向状态回不到原来的前置状态时，检查会提示“回退后没有正向出路”。
- 如果失败目标本身就是已作废、已取消这类终态，检查直接跳过，不制造无意义的提示。
- 多个模块出现同名对象时，各模块分别判断，不会把一个模块的迁移和另一个模块的迁移混在一起。

### 2. 原型里的重复动作和空角色会被拦住

- 同一个流程里动作标识重复，检查会拦住。
- 同一个流程里按钮文案重复，并且两个动作可能从同一个状态触发，检查会拦住。
- 多级审批中，不同前置状态复用“审批通过”这类同名按钮，仍然合法通过。
- 带下一步流转的动作没有写可用角色、角色为空或角色写法不完整时，检查会拦住，避免本应受角色限制的按钮对所有角色放行。
- 不带下一步流转的查询、重置等通用动作，不强制要求角色。

### 3. 权限与字段的提示卡补了四个判断点

- 权限卡要求把所有两两互斥的角色对逐个写清，不能只写一对。
- 权限卡要求写清脱敏后的显示值，并逐项说明列表、详情、排序、筛选、导出、汇总是否使用同一口径。
- 字段卡要求同一字段有多个来源时写清取值优先级，以及同时有值或同时为空时取哪个。
- 字段卡要求明细行写清是按业务对象成行还是按计费段成行，以及多行如何汇总。

这些提示只在需要权限或字段细化的场景加载，日常通用写作提示不增加长度。

### 4. 原旧界面组件库迁移候选已永久取消

原计划中的“旧界面组件库（AntD）13 类页面迁移”候选已永久取消。2.2.0 已经把 V2 原型切换为零构建原生轻原型，旧组件库页面库不再适用于当前架构，继续保留候选会误导后续排期。该决定按主人的 D-1 选择 A 执行；如果未来确实需要旧组件库产物，应重新提出并单独评估，不再沿用原候选。

### 本次仍未完成的部分

- 没有跑真实业务项目的全量实测；本轮只使用本地静态夹具和确定性脚本验收。
- 没有做真实原型的浏览器点击与角色切换巡检；按钮是否显示正确仍需真实页面验证。
- 脚本只判断结构，不判断重复迁移在业务上是否真的重复，也不判断角色名称和脱敏口径是否符合真实业务。

---

## 第二部分：面向研发团队

### 问题

三个状态机结构问题此前不会被状态机检查脚本报出：同一对象、同一前置状态集合、同一目标状态集合的重复迁移；执行角色为空；失败或逆向目标无法沿正向图回到回退前状态。原型检查同样只核对动作名称与前置状态键，不核对同一流程内的动作 `key` 重名、同前置状态的 `label` 重名，以及带 `next` 动作的 `roles` 缺失或为空。权限卡和字段卡还缺少职责分离、两两互斥、脱敏显示值、来源优先级、明细行粒度这五类可核对判据。版本历史里的 `2.3.0` 候选仍写着已不适用的 AntD 13 类页面库迁移。

### 根因

| 根因 | 所在层 | 证据 |
|---|---|---|
| 8 列状态清单和 7 列流转表只完成解析与既有结构校验，没有把执行角色、同路径重复迁移、失败目标正向可达性纳入检查 | 实现层 | 修复前 `scripts/python/design-index.py:1039-1145` 只收集 `operator`/`from_states`/`to_states`/`failure_states` 并检查终态、入边、单向终态和失败引用；`diagnostics` 只覆盖空实体、旧六列和旧契约表 |
| `workflow.js` 动作循环只核对未知操作和未定义前置状态；`_verbatim_action_label_conflicts` 对无 `next` 动作直接跳过，未检查重名与角色 | 实现层 | 修复前 `scripts/python/prototype-consistency-check.py:1038-1069`、`:849-877`；模板 `templates/prototype/src/workflow.js:62,77` 在 `roles` 缺失时按所有角色可用处理 |
| `design-card-permissions` 只写“职责分离”，没有写所有两两互斥角色对；脱敏只写“按角色”，没有写显示值和全入口一致性 | 规范层 | `references/design-writing.md:211,213,266`；缺陷分类报告 C3 |
| `design-card-fields-placement` 只要求字段事实完整，没有写多来源取值优先级和明细行粒度 | 规范层 | `references/design-writing.md:182-205,201`；`references/design-methodology.md:55`；缺陷分类报告 C4 |
| 版本候选没有跟随 2.2.0 的零构建原生轻原型切换更新 | 文档/版本治理 | `docs/iterations/version-history.md:26` 与 `:11`；`references/prototype-writing.md:29` |

### 改动

1. `scripts/python/design-index.py:1067-1078` 新增 `missing_transition_role`，空执行角色、空白、`—`、`-`、`无` 进 `errors`；`系统` 仍为有效角色。
2. `scripts/python/design-index.py:1699-1806` 新增 `_state_machine_diagnostics`：按单台非 legacy machine 独立遍历，新增 `state_dup_transition`（warning/info）与 `reverse_edge_no_forward_path`（warning），跳过空前置状态、空目标状态、未定义失败目标和终态失败目标，诊断按 `(source_file_id, object, line, code)` 排序。
3. `scripts/python/prototype-consistency-check.py:879-960` 新增 `_flow_action_invalid_conflicts`：同流程 `key` 重名、`from` 相交或缺失的同名 `label`、带非空 `next` 但 `roles` 非非空字面量数组的动作统一生成一条 `flow_action_invalid`，多个原因写入 `reasons`；`next` 同时识别非空字符串和含非空字符串的列表。
4. `references/design-writing.md:203-204,216,218-219` 在两个按需 marker 内补 4 句短规则并改写定位句；`design-writing-permissions-rules`、`design-methodology.md`、Review 清单正文均未改。
5. 四个测试文件补正反例、跨模块夹具、旧六列兼容、诊断确定性和按需卡装载断言；修正 3 处既有带 `next` 缺 `roles` 的旧夹具。
6. `docs/iterations/version-history.md` 新增 `2.3.0` 已完成行；按 D-1 永久删除 AntD 13 类页面库迁移候选，并记录取消原因；下一修复候选更新为 `2.3.1`。

### 行为变化

- `design-index.py compile` 遇到空执行角色时退出 1；`check` 在索引一致时仍退出 0，同时在 JSON 输出 `errors` 与 `diagnostics`。
- `state_dup_transition` 与 `reverse_edge_no_forward_path` 只进 `diagnostics`，带 `severity`，不改变退出码；`summary` 键集合不变。
- `prototype-consistency-check.py` 新增 `flow_action_invalid` 进入 `deterministic_conflicts`，出现即退出 1；不同流程之间重名不报，无 `next` 动作不要求 `roles`。
- 4 句新规则只进入对应 `--card`，无 `--card` 的 `writing` 与常驻 `analysis` 输出不增加长度、不出现新句。

### 验证结果

| 层 | 结论 | 关键证据 |
|---|---|---|
| 规范层 | 通过 | 4 句落在 `references/design-writing.md:203-204` 与 `:218-219`；定位句 `:216` 已改写；常驻 `analysis` 9551、`writing` 30101 不变；`permissions` 31771、`fields` 31175，均低于 31777/31197 上限 |
| 实现层 | 通过 | 15 个 `test-*.py` 全部退出 0；`test-design-index.py` 35 项、`test-modeling-defects.py` 35 项、`test-prototype-consistency-check.py` 15 项、`test-context-loading.py` 通过；两个脚本 `py_compile` 通过，`--fix` 扫描 0 命中 |
| 产物层 | 部分通过（限静态夹具） | 仓储入库与请假审批两个模块的 Design/Prototype 正反例原始 JSON 已保存；`missing_transition_role` 退出 1，`state_dup_transition`/`reverse_edge_no_forward_path` 退出 0 且带 severity，`flow_action_invalid` 退出 1；多级审批同名按钮与同名对象隔离用例通过 |
| 总状态 | 已完成（产物层结论限静态夹具） | 未跑真实项目全量 LLM 实测，未做浏览器点击和角色切换巡检 |

### 已知未完成项

1. 未跑真实业务项目的全量 LLM 实测；按仓库验证红线，本轮只做确定性脚本、缺陷注入和本地静态夹具。
2. 未做真实原型的浏览器点击、角色切换和按钮显隐验证；`flow_action_invalid` 只证明静态结构合法。
3. 脚本不判断重复迁移的业务语义、角色名称是否合理、脱敏口径是否符合真实权限模型。
4. 原 AntD 13 类页面库迁移候选已按 D-1 永久取消；未来如需旧组件库产物，应重新提出并单独评估。
