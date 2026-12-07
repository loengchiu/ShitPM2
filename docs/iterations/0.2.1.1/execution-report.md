# 0.2.1.1 执行报告：建模增强与版本治理落地

> 版本号：0.2.1.1
> 日期：2026-12-07
> 分支：`prototype-shadcn`（提交 `64ac038`，未提交、未推送）
> 计划：[`plan-0.2.1.1.md`](./plan-0.2.1.1.md)
> 迭代说明：[`iteration-note-0.2.1.1.md`](./iteration-note-0.2.1.1.md)
> 版本历史：[`../version-history.md`](../version-history.md)

## 1. 总状态

| 层 | 结论 | 说明 |
|---|---|---|
| 规范层 | 通过 | T-0/T-1 已验收，T-2 未改动规范文件 |
| 实现层 | 通过 | 5 个脚本扩展完成，21 个错误码全部命中 |
| 产物层 | 部分通过 | 本地静态夹具通过；未跑全量 LLM 业务项目实测 |
| 总状态 | 部分完成 | 3 项既有基线失败仍在，未新增失败 |

## 2. 规范层验收

| 判据 | 结论 | 证据 |
|---|---|---|
| 8 列表头三处逐字一致 | 通过 | `references/design-state-format.md`、`templates/design-module.md`、`references/design-writing.md`；T-1 自检表 |
| 7 列表头三处逐字一致 | 通过 | 同上；T-1 自检表 |
| 8+7 适用范围四处一致 | 通过 | `references/design-state-format.md`、`contracts/design-review-checklist.md`、`skills/spm-design-review/SKILL.md`、`references/design-quality-rubric.md` |
| 系统术语表与模块术语表落位 | 通过 | `templates/design-system.md`、`templates/design-module.md`，列头 `规范词 / 一句话定义 / 禁用别名` |
| 跨模块契约 7 列含传递字段清单 | 通过 | `templates/design-contract.md` |
| 旧六列逐行处置 | 通过 | T-1 的 `t1-legacy-cleanup.md`；`rg` 检索六个旧词 0 命中 |
| manifest 可解析 | 通过 | `python -c "json.load(...)"` 成功，含 `stages`、`sections`、`subagent_roles` |
| `test-context-loading.py` | 通过 | exit 0；`--max-tokens 1 --dry-run` 在测试内部断言 `within_budget: false` |

## 3. 实现层验收

### 3.1 修改文件

| 文件 | 改动 |
|---|---|
| `scripts/python/design-index.py` | 8+7 解析、12 个状态机错误码、跨模块字段校验、legacy 诊断 |
| `scripts/python/prototype-consistency-check.py` | `flow.label` 映射、`module` 消歧、状态键与动作名逐字校验、通用动作白名单 |
| `scripts/python/prd-style-lint.py` | 可选 `--project-root`、`STYLE017`、`avoid_alias_conflict`、术语表与代码块/引用块排除 |
| `scripts/python/shared_md.py` | 术语表识别、行解析、别名映射与冲突检测 |
| `scripts/python/stage-prep.py` | 8+7 表头显式抛 `unsupported_legacy_state_format` |

### 3.2 参数与只读边界

- `prd-style-lint.py --help`：保留位置参数 `prd_file`，新增可选 `--project-root`。
- `design-index.py compile --help`：只有 `--project-root`、`--require-current-format`，无 `--legacy`。
- `prototype-consistency-check.py --help`：只有 `--project-root`、`--prototype-src`、`--design-manifest`，无 `--legacy`。
- 5 个脚本 `rg -- "--fix"` 0 命中；仅 `stage-prep.py` 的错误文案里出现 `--legacy`。
- 未修改 `design-set.py`、`prd-consistency-check.py`、`prototype-mark-notes.py`、`source-index.py`。

### 3.3 21 项错误码覆盖

| 错误码 | 注入用例 | 结果 |
|---|---|---|
| `missing_state_object_column` | 状态清单缺「所属对象」列 | 命中，exit 1 |
| `invalid_lifecycle_type` | 生命周期写「双向」 | 命中，exit 1 |
| `invalid_initial_flag` | 初始状态写「待定」 | 命中，exit 1 |
| `invalid_editable_value` | 可编辑性写「可随便改」 | 命中，exit 1 |
| `invalid_state_key` | 英文键写 `Draft-Key` | 命中，exit 1 |
| `inconsistent_object_lifecycle` | 同对象混写「单向/循环」 | 命中，exit 1 |
| `missing_terminal_for_oneway` | 单向对象无终态 | 命中，exit 1 |
| `non_terminal_without_outgoing` | 非终态无出边 | 命中，exit 1 |
| `terminal_with_outgoing` | 终态仍有出边 | 命中，exit 1 |
| `non_initial_state_unreachable` | 非初始态无入边 | 命中，exit 1 |
| `invalid_failure_reference` | 失败与逆向引用「已作废」 | 命中，exit 1 |
| `enum_object_in_transition` | 仅枚举对象出现在流转表 | 命中，exit 1 |
| `contract_field_missing` | 契约字段「金额」仅上游存在 | 命中，exit 1；`missing_side=下游` |
| `contract_module_unknown` | 下游模块写「不存在模块」 | 命中，exit 1；`side=下游` |
| `unsupported_legacy_state_format` | 8+7 表走 `stage-prep` / `prd-consistency-check --legacy` | 命中，非零退出 |
| `state_key_mismatch` | `draft` 改为 `draft_v2` | 命中，exit 1 |
| `action_label_mismatch` | 「审核通过」改为「审核」 | 命中，exit 1 |
| `workflow_object_unmapped` | `flow.label` 改为不存在对象 | 命中，exit 1 |
| `workflow_object_ambiguous` | 两个模块同名对象且无 `module` 消歧 | 命中，exit 1 |
| `STYLE017` | PRD 正文出现禁用别名「片区」 | 命中，error，exit 1 |
| `avoid_alias_conflict` | 同一别名「片区」指向两个规范词 | 命中，error，exit 1 |

错误码覆盖率：21/21。缺陷注入单测 `test-modeling-defects.py` 共 29 个用例，全部通过。

### 3.4 正向与兼容夹具

| 夹具 | 结论 | 证据 |
|---|---|---|
| 循环型零终态（空闲 ↔ 占用） | 0 error | `test_cycle_without_terminal_is_legal`；`test-design-index.py` 同名用例 |
| 同一对象两个初始入口 | 0 error | `test_multiple_initial_entries_are_legal_and_unreachable_is_reported` |
| 同名状态分属不同对象（含仅枚举对象） | 0 error | `test_same_state_name_in_other_object_is_not_enum_conflict` |
| 旧六列项目带 `flow.label` | 0 error，保留集合匹配 | `test_legacy_only_project_with_label_keeps_set_matching` |
| 通用动作白名单「查询」 | 0 error | `test_generic_action_label_is_whitelisted`；`test-prototype-consistency-check.py` |
| 单模块无契约 | 0 error，跳过 | `test_single_module_without_contract_passes` |
| 旧六列状态表 | 0 新增 error，只出 `legacy_state_table` 诊断 | `test_legacy_state_table_still_compatible` |
| 简单只读项目 | 0 新增 error | `test_old_six_column_and_simple_project_no_new_errors` |
| 术语表整表、术语章节、代码块、引用块 | 0 误报 | `test_style017_alias_hit_and_exclusions`；`test-prd-style-lint.py` |
| 单模块模块术语表 | 生效并命中 `STYLE017` | `test_single_module_glossary_works` |

### 3.5 缺陷注入伴随错误码说明

每个缺陷夹具只注入一处缺陷，12 个缺陷注入用例均只命中目标错误码，无伴随项；循环型零终态为合法夹具，错误码集合为空：

| 用例 | 实际错误码集合 |
|---|---|
| `inconsistent_object_lifecycle` | `inconsistent_object_lifecycle` |
| `invalid_lifecycle_type` | `invalid_lifecycle_type` |
| `invalid_initial_flag` | `invalid_initial_flag` |
| `invalid_editable_value` | `invalid_editable_value` |
| `invalid_state_key` | `invalid_state_key` |
| `missing_state_object_column` | `missing_state_object_column` |
| `enum_object_in_transition` | `enum_object_in_transition` |
| `missing_terminal_for_oneway` | `missing_terminal_for_oneway` |
| `terminal_with_outgoing` | `terminal_with_outgoing` |
| `non_terminal_without_outgoing` | `non_terminal_without_outgoing` |
| `non_initial_state_unreachable` | `non_initial_state_unreachable` |
| `invalid_failure_reference` | `invalid_failure_reference` |
| 循环型零终态 | 空集合 |

## 4. 产物层验收

| 判据 | 结论 | 证据 |
|---|---|---|
| 8+7 静态夹具可解析，状态项含 6 个字段 | 通过 | `test-design-index.py::test_eight_plus_seven_state_tables_compile_with_full_fields` |
| 旧六列夹具可解析且不新增 error | 通过 | `test-modeling-defects.py::test_legacy_state_table_still_compatible` |
| `workflow.js` 状态键漂移可检出 | 通过 | `state_key_mismatch`，exit 1 |
| `workflow.js` 动作近名漂移可检出 | 通过 | `action_label_mismatch`，exit 1 |
| 术语别名与别名冲突可检出 | 通过 | `STYLE017`、`avoid_alias_conflict`，均 exit 1 |
| 跨模块字段单侧缺失可检出 | 通过 | `contract_field_missing`，`missing_side=下游` |
| 旧六列与简单项目 0 新增误报 | 通过 | 上述兼容夹具 |
| 真实业务项目全量实测 | 未执行 | 本轮按主人红线不跑烧 token 的 LLM 实测 |

## 5. 14 项测试结果

| 测试 | 基线 | 本轮 | 结论 |
|---|---|---|---|
| `test-anti-hallucination.py` | 0 | 0 | 一致 |
| `test-context-loading.py` | 0 | 0 | 一致；预算断言仍为 `within_budget: false` |
| `test-context-runtime.py` | 0 | 0 | 一致 |
| `test-design-index.py` | 0 | 0 | 29 项 OK，新增 2 项 8+7 断言 |
| `test-design-set.py` | 0 | 0 | 20 项 OK |
| `test-modeling-defects.py` | 无（新增） | 0 | 29 个用例通过 |
| `test-phase7-scenarios.py` | 0 | 0 | A/C/F 全 PASS，新增 F3 legacy 拒绝断言 |
| `test-prd-consistency-semantics.py` | 0 | 0 | 一致 |
| `test-prd-simplification.py` | 0 | 0 | 一致 |
| `test-prd-style-lint.py` | 0 | 0 | 新增 `STYLE017`、`avoid_alias_conflict`、排除规则断言 |
| `test-prototype-consistency-check.py` | 0 | 0 | 10 个用例，新增漂移与白名单断言 |
| `test-prototype-mark-notes.py` | 1 | 1 | 基线失败，未恶化 |
| `test-resource-integrity.py` | 1 | 1 | 基线失败，未恶化 |
| `test-shitpm-regression.py` | 1 | 1 | 基线失败，未恶化 |

汇总：14 项中 11 项 exit 0；3 项既有基线失败保持原退出码与原文。

## 6. 已知基线失败原文

### 6.1 `test-prototype-mark-notes.py`

```text
test_writes_notes_and_todo: PASS
test_category_mapping: PASS
test_noise_filtered: PASS
Traceback (most recent call last):
  File "D:\work\ShitPM\scripts\python\test-prototype-mark-notes.py", line 487, in <module>
    main()
  File "D:\work\ShitPM\scripts\python\test-prototype-mark-notes.py", line 473, in main
    test_rule_distribution()
  File "D:\work\ShitPM\scripts\python\test-prototype-mark-notes.py", line 260, in test_rule_distribution
    assert "A_s = T - A_m" in amount, amount
AssertionError: ## 3 服务区分摊金额 field

### 口径
- 服务区公共部分金额
```

### 6.2 `test-resource-integrity.py`

```text
资源完整性检查失败：1 项
- Markdown 链接锚点不存在: D:\work\ShitPM\references\prototype-mark-injection.md:prototype-writing.md#四类-dom-锚点契约唯一权威定义
```

### 6.3 `test-shitpm-regression.py`

```text
ShitPM 回归测试失败：1/4
- test_direct_regression_scripts: 直接回归脚本失败:
test-prototype-mark-notes.py (exit 1)
test_writes_notes_and_todo: PASS
test_category_mapping: PASS
test_noise_filtered: PASS
Traceback (most recent call last):
  File "D:\work\ShitPM\scripts\python\test-prototype-mark-notes.py", line 487, in <module>
    main()
  File "D:\work\ShitPM\scripts\python\test-prototype-mark-notes.py", line 473, in main
    test_rule_distribution()
  File "D:\work\ShitPM\scripts\python\test-prototype-mark-notes.py", line 260, in test_rule_distribution
    assert "A_s = T - A_m" in amount, amount
AssertionError: ## 3 服务区分摊金额 field

### 口径
- 服务区公共部分金额
```

## 7. 负面结论与未完成项

1. **本轮未跑全量 LLM 业务项目实测**。以上结论只证明确定性脚本、单元测试和本地静态夹具按预期工作，不能证明真实业务项目的状态机、术语和跨模块字段没有业务错误。
2. 3 项既有基线失败未在本轮修复，也未顺手改计划外文件；它们不计入本轮新增失败。
3. 术语别名只做字面命中，不做同义词和上下文判断；禁用别名出现在引用原文时要求改成引用块，否则仍会报错。
4. 跨模块字段只校验同名存在性，不校验类型、口径、必填和单位。
5. 原型逐字校验只覆盖 `workflow.js`，不覆盖页面组件内部写死的状态文案。

## 8. 边界核对

- 未修改 `D:/work/ShitPM-v3`。
- 未执行 `git commit`、`git push`、切分支或合并。
- 未启动 subagent。
- 证据目录：`D:/work/tmp/shitpm-v2-0.2.1.1-exec/`（仓库外）。
- 仓库内未新增临时验证文件；`scripts/python/test-modeling-defects.py` 是计划内新增测试。
