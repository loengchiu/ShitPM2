---
name: spm-prd-review
description: "PRD Review：独立审查 PRD 的读者任务、单一归属、Design 一致性、数据与验收完整性。触发于用户要求审查 PRD；按模块公共规则与各平权页面节做后端、前端、测试三视角试读，只输出独立第二意见，不修改、修复或推进。"
---

## 路径与资源

从项目根目录读取 `output/` 和 `.workflow/`；从 `$BUNDLE/` 读取 `contracts/`、`references/` 和 `scripts/python/`。

## 职责边界

- Review 是独立第二意见，不是流程门禁，不承担补全 Writing 或 Fix。
- 只审查，不修改 `output/prd/prd.md`、Design 或决策记录，不自动调用 `spm-fix`。
- 审查依赖被审 PRD 模块、模块 Design 依据、Design 修改状态和已有 Review 上下文，不要求额外 Review 资产。
- 输入文件不存在、不可读或完全无法解析时硬阻塞；缺章节、内容不足、冲突和写作质量问题作为审查问题。
- 问题级别按 `contracts/review-checklist.md` 的 `red`、`risk`、`decision` 映射，并按 P0/P1/P2 输出。

## 执行流程

1. 读取 `.workflow/provenance/prd.json` 中目标模块的 Design 输入、`output/prd/prd.md`、Design 修改状态和已有 Review。修改状态只作上下文，不构成门禁。
2. 运行 `python $BUNDLE/scripts/python/prd-style-lint.py output/prd/prd.md`，记录退出码和诊断。脚本失败不等于文字不可审。
3. 运行 `python $BUNDLE/scripts/python/prd-consistency-check.py --project-root . --module <被审模块>`，处理 `deterministic_conflict`、`possible_omission` 和 `needs_semantic_judgment`。无法判断时写“未评估”，不写零冲突。脚本仅校验结构化表格和枚举的确定性一致性；散文中的状态描述、状态机业务闭环以及操作与动作承接完整性，均属本 Review 的读者任务试读与语义审查责任。
4. 运行 `python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage review --pass prd` 生成薄核心包并只读取该包；专项深查才加一张 `--card prd-readers` 或 `--card prd-content`；命中数据结果或用户明确要求完整规则包时改用 `--pass prd-authorities`；字符门禁核对另用 `--dry-run`。需要核对预期时读取 `output/verification/`，但 PRD 验收场景本身必须自包含。
5. 先按 `模块公共规则` 与各平权页面节做读者任务试读。后端从模块公共规则与页面节取 2 至 3 个任务，前端从每个页面节取 2 至 3 个任务，测试从页面节验收场景取 2 至 3 个任务；存在 `跨页异常处理` 时补恢复任务。任务试读只读当前 PRD 模块，不查 Design、原型或旧 PRD。
6. 记录题目的访问标题顺序、标题切换、答错、追问、被迫猜测和答案是否唯一。必须追问或存在两种合理解释时记 P1；只增加重复阅读时记 P2。
7. 每个模块抽取一条状态迁移、一条公式或阈值、一条异常或并发事实，做全文单一归属抽查。其他位置只能出现对象名、状态名、规则名、入口、页面反馈或结果去向。
8. 任务试读完成后读取 Design 依据，检查目标、范围、页面、字段、角色、权限、状态、枚举、流程和未决事项。发现 PRD 新增事实或冲突时标为 P1，并写 `affected_objects`；Design 本身缺失时写 `needs_upstream_sync`。
9. 按公共契约写入 `.workflow/reviews/prd-review-N.md`。输出缺陷表、覆盖摘要和上游同步短引用，字段定义见 `review-protocol` 的 `review-grading`；每条问题包含任务、位置、影响、建议和未评估范围。
10. 输出后停止，不修改 PRD 或 Design，不调用 Fix，不推进阶段。

## 完整规则包说明

完整权威包包含 `contracts/prd-review-checklist.md` 等固定五项核心规则文件，不属于默认步骤。

## 固定判定

- 后端只读模块公共规则与页面节仍不能确定对象起点、状态、写入、失败保留或终态：P1。
- 前端不查原型仍不能确定菜单路径、适用角色、可见数据范围、字段取值口径、校验规则、操作流程、反馈或去向：P1。
- 测试不打开验证包仍不能取得输入、预期和精度：P1。
- 同一事实有两份完整定义或两个口径：P1。
- 无状态汇总页、统计页、图表页缺少独立规则或验收场景：P1。
- 列表、查询、汇总页缺少 `默认排序`、`分页`、`空状态` 或跨页勾选规则：P1。
- Design 已定义的字段在 PRD 中找不到取值口径，只有名称罗列：P1。
- 把字段口径、校验规则或计算方式甩给原型，或用"详见原型"代替：P1。
- 状态只画在 Mermaid 图里、`核心状态流转` 缺状态迁移表，或状态迁移表首列不是 `状态`：P1。
- 导入导出缺 Design 已定义的触发权限、导出范围、关键列或命名模板：P1。
- 同页多人或跨组织隔离未写清，授权撤销或停用后的草稿与历史边界缺失：P1。
- 章节、键名、状态名、环节名或表头出现"X 与 Y""X 及 Y""X 和 Y"拼名：记一条待改。
- 页面或区块标题带"所属对象""只读承接"等内部标注：P2。
- 验收场景带规则 ID、验证包位置或追溯说明：P1。
- 同一组数值在对象规则和验收场景重复：P2。
- 空章节、作者说明或"待补充/待定/按配置/按规则处理/详见原型"掩盖未知：P1。
- 没有可执行验收预期而只有覆盖声明：P1。
- 按顺序通读一遍无法复述业务流转，或抽掉表格后上下文不能自洽读懂：P1。
- 只有脚本通过，没有任务试读和单一归属抽查：不能宣布通过。
