# 2.3.0 执行报告：状态机结构脚本补齐与权限字段按需短规则

> 版本号：2.3.0
> 日期：2026-12-08
> 状态：已完成
> 分支：`prototype-shadcn`（基线 HEAD `77f875d`，标签 `v2.2.1`；未提交、未推送）
> 计划：[plan-2.3.0.md](./plan-2.3.0.md)
> 迭代说明：[iteration-note-2.3.0.md](./iteration-note-2.3.0.md)
> 版本历史：[version-history.md](../version-history.md)

## 1. 总状态

| 层 | 结论 | 说明 |
|---|---|---|
| 规范层 | 通过 | 4 句新规则只在两张按需卡内；常驻 `analysis` 9551、`writing` 30101 零增长；`permissions` 31771、`fields` 31175 均低于上限 |
| 实现层 | 通过 | 15 个 `test-*.py` 全部退出 0；四个目标测试扩展通过；两个脚本 `py_compile` 通过，`--fix` 扫描 0 命中 |
| 产物层 | 部分通过（限静态夹具） | 仓储入库与请假审批两个模块的 Design/Prototype 正反例原始 JSON 覆盖 4 个新码；未跑真实项目、未做浏览器巡检 |
| 总状态 | 已完成（产物层结论限静态夹具） | D-1、D-2 均按主人决策 A 执行；无基线失败；无意外工作区文件 |

## 2. 执行基线

- 分支：`prototype-shadcn`
- HEAD：`77f875deded4a0c450ed9a7ec4af41d8a5f95bb2`（short `77f875d`）
- 标签：`v2.2.1`
- 基线工作区：3 个既存未跟踪 `HANDOFF-*.md` 与本轮 `docs/iterations/2.3.0/`
- 基线 15 项测试：15/15 退出 0
- 基线字符数：`analysis` 9551、`writing` 30101、`permissions` 31657、`fields` 31077

原始记录：`D:/work/tmp/shitpm-v2-2.3.0-exec/baseline.txt`、`baseline-tests.txt`。

## 3. 规范层验收

| 判据 | 结论 | 证据 |
|---|---|---|
| 权限卡补“所有两两互斥角色对”和“脱敏后显示值 + 全入口一致性”两句 | 通过 | `references/design-writing.md:218-219`；逐字可定位，无重复表述 |
| 字段卡补“多来源取值优先级”和“明细行粒度 + 多行汇总”两句 | 通过 | `references/design-writing.md:203-204`；逐字可定位，无重复表述 |
| `permissions` 卡定位句同步改写 | 通过 | `references/design-writing.md:216`；已改为“说明写作顺序，并补充职责分离与字段脱敏的细化展开要求” |
| 常驻 `design-writing-permissions-rules` 未改 | 通过 | `references/design-writing.md:259-267` 原文保留；常驻 `writing` 字符数 30101 不变 |
| `design-methodology.md` 与 Review 清单正文未改 | 通过 | `git diff --stat` 只列 7 个文件；Review 清单不在改动列表 |
| 4 句只出现在对应按需卡 | 通过 | `test-context-loading.py` 的 `check_design_card_rules` 逐句扫描 Design 阶段全部章节，4 句各自只出现在 `design-card-permissions` 或 `design-card-fields-placement` |
| 无 `--card` 的 `writing` 与常驻 `analysis` 不含 4 句 | 通过 | 同一测试断言；`writing` 30101、`analysis` 9551 |

最终字符数：

| 装载 | 基线 | 本轮 | 门槛 | 结论 |
|---|---:|---:|---:|---|
| `analysis` | 9551 | 9551 | 不变 | 通过 |
| `writing`（无 `--card`） | 30101 | 30101 | 不变 | 通过 |
| `--card permissions` | 31657 | 31771 | ≤31777 | 通过 |
| `--card fields` | 31077 | 31175 | ≤31197 | 通过 |

原始记录：`D:/work/tmp/shitpm-v2-2.3.0-exec/characters-final.txt`。

## 4. 实现层验收

### 4.1 状态机检查

| 判据 | 结论 | 证据 |
|---|---|---|
| 空执行角色进 `errors`，`compile` 退出 1 | 通过 | `scripts/python/design-index.py:1067-1078`；`test-modeling-defects.py` 的空值、空白、`—`、`-`、`无`、缺列用例均命中 `missing_transition_role` |
| `check` 在索引一致时保持既有语义 | 通过 | `test-design-index.py::test_missing_transition_role_blocks_compile_but_check_keeps_consistency`：compile 退出 1，check 退出 0 且 `ok: true`，JSON 仍输出 errors |
| `state_dup_transition` 同前置/同目标且角色有交集 | 通过 | warning 用例命中；两边全为“系统”时 severity 为 `info`；无角色交集不报；空前置/空目标跳过 |
| `reverse_edge_no_forward_path` 回退可达性 | 通过 | 非终态失败目标无法回前提前置状态时 warning；失败目标在提前置状态、沿正向可达、未定义、终态时均跳过 |
| D-2 = A：终态失败目标跳过不报 | 通过 | `test-design-index.py::test_terminal_failure_target_is_skipped`；`test-modeling-defects.py` 的终态变体无该码 |
| 按单台非 legacy machine 独立遍历 | 通过 | 仓储入库与请假审批同名“单据”对象夹具在索引中保留 2 台 machine，`MOD-001`/`MOD-002` 来源独立，无跨模块 `state_dup_transition` |
| 角色切分支持全角/半角分隔符 | 通过 | `_ROLE_SPLIT_RE = re.compile(r"[、,，/／]+")`；重复迁移夹具覆盖中文顿号角色列表 |
| 诊断按 `(source_file_id, object, line, code)` 排序 | 通过 | `_state_machine_diagnostics` 末尾统一排序；`test-design-index.py` 连续两次 compile 输出完全相等 |
| 旧六列不新增新码 | 通过 | `test-modeling-defects.py::test_legacy_state_table_still_compatible` 将 3 个新码加入 blocked 集合，errors 与 diagnostics 均未命中 |
| `summary` 键集合不变 | 通过 | `test-design-index.py` 断言仍为 `files/pages/blocks/fields/operations/errors` |

### 4.2 原型动作检查

| 判据 | 结论 | 证据 |
|---|---|---|
| 同流程 `key` 重复进 `deterministic_conflicts` 并退出 1 | 通过 | `scripts/python/prototype-consistency-check.py:879-960`；重复 key 用例命中 `flow_action_invalid` |
| `label` 重复且 `from` 有交集或缺失时非法 | 通过 | 重叠 `from` 与缺失 `from` 的两个动作各命中一条；`reasons` 记录 label 原因 |
| `from` 互不相交的多级审批复用“审批通过”合法 | 通过 | 请假审批待初审、待复审两个动作同文案不同前置状态；跨模块用例退出 0 |
| 带非空 `next` 的动作才检查 `roles` | 通过 | `next` 为字符串、非空列表、含非空字符串列表时均检查；无 `next` 或 `next: ['']` 时不要求 roles |
| `roles` 必须是字面量非空数组且每项非空字符串 | 通过 | 缺失、`[]`、`['']`、`['admin', '']`、字符串、未求值标识符、对象字面量均命中 |
| 每个非法动作只产生一条 `flow_action_invalid` | 通过 | 重复 key 与重复 label 同时命中时，每动作仍只输出一条，`reasons` 合并多个原因 |
| 不同流程之间重名不报 | 通过 | `_flow_action_invalid_conflicts` 按 flow 单独调用，`seen_keys`/`seen_labels` 不跨流程 |
| 不新增解析器、不改变既有错误码 | 通过 | 复用 `_parse_workflows` 结果与既有动作循环；`unknown_workflow_operation`/`unknown_workflow_transition_state` 逻辑未改 |

### 4.3 确定性测试

原始汇总：`D:/work/tmp/shitpm-v2-2.3.0-exec/all-15-tests.txt`。

| 测试 | 退出码 | 结果 |
|---|---:|---|
| `test-anti-hallucination.py` | 0 | 4 类预期幻觉均检出 |
| `test-context-loading.py` | 0 | manifest、章节、来源、按需卡规则与双常驻零增长通过 |
| `test-context-runtime.py` | 0 | 项目材料资产测试通过 |
| `test-design-index.py` | 0 | 35 项通过 |
| `test-design-set.py` | 0 | 29 项通过 |
| `test-modeling-defects.py` | 0 | 35 个用例通过 |
| `test-native-prototype.py` | 0 | 8 组通过 |
| `test-phase7-scenarios.py` | 0 | 通过 |
| `test-prd-consistency-semantics.py` | 0 | 通过 |
| `test-prd-simplification.py` | 0 | 通过 |
| `test-prd-style-lint.py` | 0 | 通过 |
| `test-prototype-consistency-check.py` | 0 | 15 个用例通过 |
| `test-prototype-mark-notes.py` | 0 | 通过 |
| `test-resource-integrity.py` | 0 | 资源完整性通过 |
| `test-shitpm-regression.py` | 0 | 4 个回归层用例、直接测试脚本 5 个 |

汇总：15/15 退出码 0，无 skip、无降级断言。

### 4.4 新增测试覆盖

- `test-modeling-defects.py`：空执行角色 7 类形态、重复迁移 warning/info/no-overlap、回退可达/终态/未定义、仓储入库与请假审批双模块正反例、同名对象隔离、旧六列兼容。
- `test-design-index.py`：`missing_transition_role` 的 compile/check 语义、两个诊断的非阻断与确定性、终态失败目标跳过。
- `test-prototype-consistency-check.py`：`roles` 7 类非法形态与 5 类合法形态、重复 key、重叠/缺失 `from` 的同名 label、两个模块双流程正反例、多级审批同名按钮。
- `test-context-loading.py`：4 句只进对应按需卡、`analysis` 9551、`writing` 30101、`permissions` ≤31777、`fields` ≤31197。

## 5. 产物层验收

### 5.1 跨模块静态夹具

原始 JSON：`D:/work/tmp/shitpm-v2-2.3.0-exec/`。

| 证据文件 | 场景 | 退出码 | 命中 |
|---|---|---:|---|
| `design-warehouse-positive-leave-negative.json` | 仓储入库合法；请假审批回退无正向出路 | 0 | `reverse_edge_no_forward_path`，severity `warning` |
| `design-warehouse-negative-leave-positive.json` | 仓储入库重复迁移；请假审批合法 | 0 | `state_dup_transition`，severity `warning` |
| `design-warehouse-missing-role.json` | 仓储入库缺执行角色；请假审批合法 | 1 | `missing_transition_role` |
| `prototype-warehouse-positive-leave-negative.json` | 仓储入库动作合法；请假审批带 `next` 缺 `roles` | 1 | `flow_action_invalid`（仅 leave） |
| `prototype-warehouse-negative-leave-positive.json` | 仓储入库重复 key；请假审批多级审批同名按钮合法 | 1 | `flow_action_invalid`（仅 warehouse） |
| `prototype-warehouse-positive-leave-positive.json` | 两个模块动作均合法 | 0 | 无 |

补充：同名对象隔离夹具在 `test-modeling-defects.py::test_state_machine_isolation_across_modules_with_same_object_name` 中验证，两个模块各有 1 台“单据”状态机，T-5 全量测试退出 0。

### 5.2 用户可见结果

- 状态机 `compile` JSON 能看到 `errors`、`diagnostics`、`severity`、`line`、`object`、`action` 与退出码。
- 原型检查 JSON 能看到 `flow_action_invalid` 的 `flow`、`action_key`、`label`、`action_index` 与 `reasons`。
- 按需卡内容只在 `--card permissions` 或 `--card fields` 出现；无卡写作不增加长度。

### 5.3 未验证内容

- 真实业务项目的 Design、PRD、Prototype 未验证。
- 浏览器点击、角色切换、按钮显隐未验证。
- 角色名称、职责分离是否符合真实业务，脱敏口径是否覆盖真实入口，未验证。
- 重复迁移是否在业务语义上真的重复，未验证。

结论：产物层只记“部分通过（限静态夹具）”，不写成真实产物通过。

## 6. 版本与文档收口

- `docs/iterations/2.3.0/plan-2.3.0.md` 状态改为“已完成”，§9.1～§9.4 已回填实证与负面边界。
- `docs/iterations/2.3.0/iteration-note-2.3.0.md` 已按双读者结构撰写；第一部分不含代码文件名。
- `docs/iterations/version-history.md` 新增 `2.3.0` 已完成行；按 D-1 = A 永久删除 AntD 13 类页面库迁移候选；下一修复候选更新为 `2.3.1`。
- 计划、迭代说明、执行报告、版本历史的版本号均为 `2.3.0`，状态均为“已完成”；相对链接指向同一组文件。

## 7. 负面边界声明

1. **未跑真实业务项目全量 LLM 实测**。本轮结论只证明规范、确定性脚本、缺陷注入与本地静态夹具按预期工作，不能证明真实业务项目的业务事实、权限、状态机与跨模块口径没有错误。
2. **未做浏览器巡检**。按钮是否真的按角色显隐、弹窗内是否出现重复按钮，仍需真实原型验证。
3. **诊断不等于业务结论**。`state_dup_transition` 只报同对象、同前置/目标集合、角色交集；不判断业务上是否真的重复。`reverse_edge_no_forward_path` 只报正向图不可达；不判断业务是否允许人工兜底。
4. **WARN/INFO 不阻断**。`state_dup_transition` 与 `reverse_edge_no_forward_path` 只给提示，不代表问题已修。
5. **AntD 候选已永久取消**。这不是“完成迁移”，而是确认当前架构不再适用；未来如需旧组件库产物，应重新提出并单独评估。
6. **检查脚本只读**。两个改动脚本都没有 `--fix`、没有自动写产品文件入口。

## 8. 证据索引

目录：`D:/work/tmp/shitpm-v2-2.3.0-exec/`

| 文件 | 用途 |
|---|---|
| `baseline.txt` | T-0 分支、HEAD、标签、工作区与 4 个字符数基线 |
| `baseline-tests.txt` | T-0 15 项测试原始输出 |
| `all-15-tests.txt` | T-5 15 项测试原始输出与汇总 |
| `characters-final.txt` | T-5 最终 4 个字符数 |
| `no-fix-scan.txt` | 两个脚本 `--fix` 扫描，`rg exit=1`，0 命中 |
| `py-compile.txt` | 两个脚本 `py_compile` 通过 |
| `design-*.json` | 仓储入库/请假审批状态机正反例原始 JSON |
| `prototype-*.json` | 仓储入库/请假审批动作正反例原始 JSON |
| `gen_cross_module_evidence.py` | 跨模块证据生成脚本 |
| `exec-summary.md` | 本轮执行结论汇总 |

## 9. 边界核对

- 未执行 `git add`、`git commit`、`git push`。
- 未修改 `D:/work/ShitPM-v3`。
- 未修改 `docs/archive/`。
- 未修改常驻 `design-writing-permissions-rules`（`references/design-writing.md:259-267`）。
- 未启动嵌套 worker 或子代理。
- 仓库内未新增执行临时文件；所有日志与夹具证据均在 `D:/work/tmp/shitpm-v2-2.3.0-exec/`。
