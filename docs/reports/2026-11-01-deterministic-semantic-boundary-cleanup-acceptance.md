# ShitPM 确定层与语义层职责边界重构分层验收报告

> 日期：2026-11-01
> 依据：`D:/work/ShitPM/docs/plans/2026-11-01-deterministic-semantic-boundary-cleanup-iteration-plan.md`
> 执行分支与版本：`main`（基础 commit `bcc3cf5`）
> 验收状态：**全部完成**

---

## 1. 规范层验收

### 1.1 权威规范与引用一致性
- **权威文件**：`templates/prd.md`、`references/prd-writing-rules.md`、`contracts/prd-review-checklist.md`。
- **收敛修改**：
  1. `skills/spm-fix/SKILL.md` 第 17 行：修正旧版“页面用 `###### 页面名称`”为权威当前格式（页面用 `##### 页面名称`，区块用 `###### 区块名称`，动作用 `**动作名称**`）。
  2. `skills/spm-fix/SKILL.md` 第 40 行与 `USAGE.md` 第 271 行：统一 `prd-consistency-check.py` 调用参数为 `--project-root . --module <模块名>`。
  3. `skills/spm-prd-review/SKILL.md` 第 22 行与 `contracts/prd-review-checklist.md` 第 154 行：写明脚本仅校验结构化事实（状态迁移表、字段表枚举、页面标题），正文散文中的状态描述、状态机业务闭环以及操作与动作承接完整性，均属 Review 的读者任务试读与语义审查责任。
  4. `USAGE.md` 第 306、310 行：更新三分类输出说明与 `stage-prep.py` 纯薄适配器声明。

### 1.2 规范层核查证据
- **残留冲突扫描**：
  执行 `rg -n "###### 页面名称" skills contracts references`，匹配数为 **0**。
- **资源完整性与上下文装载验证**：
  - `python scripts/python/test-resource-integrity.py`：退出码 0（路径、链接、目录、profile、stage-context、运行时质量边界和消费者引用均正常）。
  - `python scripts/python/test-context-loading.py`：退出码 0（manifest、章节标记、来源、选择去重、--module 分片和产品边界均正常）。

### 1.3 规范层结论
**通过**。规范层口径唯一，彻底消除了模板、Skill 与 Contract 之间的标题层级与参数格式冲突。

---

## 2. 实现层验收

### 2.1 实际修改文件清单
1. `D:/work/ShitPM/skills/spm-fix/SKILL.md`（规范层修正）
2. `D:/work/ShitPM/skills/spm-prd-review/SKILL.md`（规范层修正）
3. `D:/work/ShitPM/contracts/prd-review-checklist.md`（规范层修正）
4. `D:/work/ShitPM/USAGE.md`（文档契约同步）
5. `D:/work/ShitPM/scripts/python/shared_md.py`（补充 `clean_page_title` 前缀清理与公共 Markdown 原语）
6. `D:/work/ShitPM/scripts/python/stage-prep.py`（补充标题推断页面名清理）
7. `D:/work/ShitPM/scripts/python/prd-consistency-check.py`（核心重构：切断旁路、正则分级、D-2 判定、管线拆解）
8. `D:/work/ShitPM/scripts/python/test-prd-consistency-semantics.py`（升级默认夹具为当前格式，新增 5 组回归测试用例）

### 2.2 确定性行为证据
1. **主路径零加载 `stage_prep` 证据**：
   运行验证脚本断言 `sys.modules` 中是否包含 `stage_prep`：
   `HAS_STAGE_PREP_IN_SYS_MODULES: False`（测试通过）。
2. **长入口函数收敛证据**：
   `prd-consistency-check.py` 中的 `main()` 从 **699 行** 缩减至 **16 行**（≤ 120 行指标达成）。
   拆解为 4 个职责清晰的纯净子管线：
   - `_resolve_prd_input`
   - `_resolve_design_input`
   - `_perform_consistency_comparison`
   - `_assemble_and_output_report`
3. **管线重构前后金样 100% 幂等证据**：
   对覆盖主路径基线、散文箭头、带斜杠字段、通用后缀、模块隔离、legacy 兼容、租金清分试点稿、智慧停车区试点稿的 8 组金样进行前后对比：
   `ALL 8 GOLDEN SNAPSHOTS ARE 100% IDEMPOTENT AND EXACT MATCH!`。

### 2.3 测试回归证据
- **基线红灯修复（`test-anti-hallucination.py`）**：
  - 重构前：检出 0/4 项（退出码 1，红灯）。
  - 重构后：检出 **4/4** 类预期注入幻觉（`fields: 幻觉字段_X`, `pages: 幻觉页面Z`, `states: 幻觉状态X`, `permissions: 幻觉权限页Y`），退出码 0，绿灯通过。
- **pytest 全量测试**：
  - 重构前基线：`87 passed, 1 failed in 37.70s`。
  - 重构后全量：`93 passed in 39.46s`（0 failed）。
  - 本轮新增失败数：**0**。

### 2.4 实现层结论
**通过**。接口切清，旁路读取消除，旧版依赖有效隔离，全量单测全绿。

---

## 3. 产物层验收

### 3.1 真实业务试点稿前后回放对比
| 测试对象 | 重构前表象 | 重构后结果 | 判定 |
|---|---|---|---|
| 智慧停车区试点稿 (`parking/pilot.md`) | `上/下行` 字段被切词切碎，产生 `上` 与 `下行` 2 条 `name_variant` 伪变体告警 | `上/下行` 整体精确匹配，伪变体列表为空 (`name_variants: []`)，碎片告警彻底消除 | **通过** |
| 租金清分试点稿 (`rent/pilot.md`) | 15 个状态全部来自结构化表；全文箭头与散文括号存在误判风险 | 15 个状态精确匹配，移除散文正则与全文箭头降级，零误报，退出码 0 (`possible_omission`) | **通过** |
| 故障注入 1：`rent/pilot.md` 注入 `商户复核时间` | 未修复前因共享 2 字 bigram（“复核”“时间”）被降级放行至变体 (exit=0) | 按 D-2=A 剥离通用后缀“时间”后判定词干无匹配，稳定触发 `deterministic_conflict` (exit=1) | **通过** |
| 故障注入 2：`parking/pilot.md` 注入 H4→H6 跳级 | 页面从落点清单消失或被当作无效标题 | 准确捕获 `page_body_omissions: ['车辆数据管理']`，触发页面落点遗漏提示 | **通过** |
| 养护平台 Prototype-only (`--allow-no-prd`) | 无 PRD 时可能阻塞或返回致命错误 | 稳定返回 `skipped`，退出码 0，不阻塞 Fix 流程 | **通过** |

### 3.2 外部业务项目零变化与只读安全证明
在测试前后对外部 5 个业务项目（智慧服务区/智慧停车区、智慧服务区/租金清分、养护平台、设备租赁、审计系统）的 **1766 个关键文档与清单文件** 计算 SHA-256 哈希值并做全量对比：
- **发生变动文件数**：**0**
- **结论**：100% 保持只读未变，零污染、零写入。

### 3.3 产物层结论
**通过**。真实试点稿误报彻底消除，注入幻觉与格式异常稳定检出，外部业务资产严格保持只读。

---

## 4. 总结与遗留事项

### 4.1 各层结论汇总
- **规范层**：通过
- **实现层**：通过
- **产物层**：通过
- **本轮总状态**：**全部完成**

### 4.2 仍未验证的内容与负面声明
1. 本计划重构的是 ShitPM 核心确定性检查器及相关规范契约，保证确定性检查脚本不越界误报、不漏放结构化冲突且规范口径唯一；
2. 本次重构**不能替代**人工或 `spm-prd-review` 对自然语言业务规则与跨对象异常的读者任务试读；
3. 本次重构**不会自动升级**外部业务项目仓库中的旧版存量 PRD 正文（如租金清分与智慧停车区正式 `output/prd/prd.md` 仍需由对应项目迭代计划按对象单元格式执行重写）。
