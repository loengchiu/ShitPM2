---
name: spm-prd
description: "PRD 阶段：根据 Design 事实闭包生成研发可评审的 PRD。触发于用户要求生成 PRD、需求规格或需求文档；按模块公共规则加各平权页面节组织，保持 Design 语义，不依赖 Prototype，不把高影响未决事实静默拍板；成功后记录 PRD 模块依据。"
---

## 事实源与职责

设计集清单登记的正式 Design 文件（系统级基线、跨模块契约、模块设计）是唯一产品事实体系。Prototype、旧 PRD、示例和通用经验只能帮助理解，不能覆盖或补造 Design 事实。`output/prd/prd.md` 是交付物，不是事实源。PRD 与 Prototype 互不作为前置。

`output/design/体验指南/`（`GUI-*`）只服务原型，不是 PRD 事实源；PRD 不读取、不引用，也不得登记为 PRD 输入。

`references/prd-writing-rules.md` 是模块详细需求的唯一写作规范。`templates/prd.md` 提供骨架，`references/prd-writing-examples.md` 提供一个真实样板，`output/verification/<业务闭环或模块名>.md` 供作者核对规则和数值。样板和验证包都不能成为 PRD 的阅读依赖。

PRD 完成后，后端只读模块公共规则与页面节就能确定对象、状态、规则、写入、失败保留和终态；前端只读页面节就能确定菜单路径、适用角色、可见数据范围、字段取值口径与校验规则、操作流程、反馈和结果去向；测试只读页面节验收场景就能取得带输入、预期和精度的用例。

## 承载分工

Design 是唯一产品事实源，原型与 PRD 各自直读 Design，互不做前置、互不替代。

- 原型承载：界面布局、区块与页签划分、控件类型与控件级明细、交互样式。
- PRD 承载：业务主流程与流程图、核心状态流转、角色权限与数据隔离、跨页业务规则、页面操作流程与异常边界、字段取值口径与校验规则、完整验收场景。

PRD 不写"控件为下拉单选""按钮位于列表右上方"这类画面可见信息；字段的取值口径、校验规则、计算方式与对外导出口径必须写进 PRD 正文，不得以"详见原型"代替。分工依据是 Design，与原型是否带标注无关。

## 开始前检查

1. 确认 `output/design/设计地图.md` 和 `output/design/设计集清单.json` 存在、可解析，清单能定位目标模块。
2. 运行 `python $BUNDLE/scripts/python/stage-context.py --project-root .`。`design_change.active` 必须为 `false`；存在活动事务时先执行 `design-set.py recover` 并复查。
3. 按 `$BUNDLE/contracts/context-loading.manifest.json` 装载目标模块事实闭包和写作上下文：

~~~text
python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage prd --pass module [--example page] [--card <scenes|data>] --module <模块名>
~~~

完成条件：命令成功返回，只包含目标模块事实闭包、页面写作规范与适用场景卡；首模块装载真实样板，后续模块默认不装载。模块名与设计集清单登记名称一致。

## 执行模式

写作前明确模式：

- 首次生成：目标 PRD 尚不存在，按模块分片生成。
- 重新生成：用户明确要求重跑、整体重写，或质量问题涉及多个页面时，从模块公共规则到全部页面节整体重写。
- 局部修复：只修改用户指定对象、页面、动作或问题。
- 中断恢复：从最后一个未完成模块继续；运行时规则变化时，受影响模块重新生成。

所有 PRD 统一按模块分片。Subagent 只能并行读取材料或分析模块，没有最终写入权。

## 阶段 A：全局扫描

建立目标范围、系统边界、角色权限与数据范围、核心业务对象、对象关系、共用规则、页面清单、流程图适用性和待确认事项的导航视图。

读取设计地图和设计集清单。需要页面、状态、字段和操作摘要时运行 `python $BUNDLE/scripts/python/design-index.py compile --project-root .`，不把索引全文粘贴进上下文。

模块写作前比较状态表、页面操作和字段校验。同一高影响事实口径不兼容时停止该模块并回到 Design Fix，不自行裁决。
完成条件：导航视图完整；高影响冲突已处理或明确转回 Design。

## 阶段 B：建立最终 PRD 骨架

创建或维护 `output/prd/prd.md`，写入文档信息、总体说明、功能模块标题和模块内实际存在的章节。运行：

~~~text
python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage prd --pass writing
~~~

按 `templates/prd.md` 建立每个模块的 `模块公共规则` 与各平权页面节。`模块公共规则` 必留且含 `角色权限` 表；页面节按 Design 页面逐页建立，页面开头用 `菜单路径`、`适用角色`、`可见数据范围` 三键交代进入条件，`验收场景` 必留，其余子节按需建立，不创建空章节，不按旧固定编号补占位。

未知对象、状态、页面或字段先回 Design 核对。不得用“待补充”“待定”占位。
完成条件：最终骨架无空章节，页面和对象标题与 Design 名称一致，写作上下文成功装载。

## 阶段 C：模块分片写入

每次只处理一个业务模块。运行：

~~~text
python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage prd --pass module --example page [--card <scenes|data>] --module <首模块名>
python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage prd --pass module [--card <scenes|data>] --module <后续模块名>
~~~

首模块加 `--example page` 装载真实样板，后续模块默认不装载样板；有数据计算时追加 `data` 卡，需要语义自检时追加 `scenes` 卡。不得一次读取整套 Design，不把无关模块内容带入上下文。

按 `references/prd-writing-rules.md` 写当前模块：

- `模块公共规则` 只写跨页面共享事实和无页面定时任务，`角色权限` 表首列必须是 `角色`，能力与可见数据范围分列写清，菜单挂载只写页面节 `菜单路径`。
- 页面节按 Design 页面逐页写，页面名称逐字采用 Design 名称，汇总页、统计页和配置页同样平权立节。
- 每个页面节按"业务流转 → 页面操作 → 字段口径、导入导出、验收场景"三层写，并按复杂度加权：重交互页三层都写，简单列表与配置页从简，纯详情页不填占位项。
- 页面节开头用 `菜单路径`、`适用角色`、`可见数据范围` 三键交代进入条件；列表、查询、汇总页补齐 `默认筛选`、`默认排序`、`分页`、`空状态`。
- 常规字段用连贯段落写清名称、业务来源、取值或计算口径、校验规则、展示差异；关键字段另建 3~4 列精简表，推荐列 `字段名 / 口径说明 / 校验规则`，表头必须含"字段"且另有一列命中类型、说明、含义、用途、展示规则、口径、校验之一。不建固定宽表头，不按页签与弹窗分别建表。Design 已定义的字段必须逐个有交代。
- 简单操作一句带过；核心写操作用有序步骤或连贯段落讲清前置条件、可用角色、业务校验、联动、成功结果、失败保留与后续去向，不套固定键名清单。导入导出按 Design 实际定义据实写清，不套固定键位模板。
- 每个页面节至少 1 行验收场景，汇总页、图表页、导出页同样必配。
- 含多角色审批、跨页面推进或状态分支时，在 `业务主流程` 内写 ```mermaid 代码块画主流程，不生成外部图文件、不要 PNG；`核心状态流转` 必须用状态迁移表且首列叫 `状态`，不能只画进流程图。纯查询或单页简单配置模块不强制绘图。

验收场景直接写输入、预期和精度，不写规则 ID、验证包位置或追溯说明。同一组数值只在验收场景出现一次。不写作者说明、过程记录、空章节和重复定义。

本阶段固定自检：

1. 承载范围是否守住：有没有写画面可见的控件形态与布局细节，有没有把字段口径甩给原型。
2. 后端能确定对象起点、状态、规则、写入、失败保留和终态。
3. 前端能确定菜单路径、适用角色、可见数据范围、字段取值口径与校验规则、操作流程、反馈和结果去向。
4. 测试能直接取得带输入、预期和精度的场景。
5. Design 已定义的排序、分页、导出列、计算口径、字段和隔离边界零丢失。
6. 每条事实只有一个完整归属位置；页面、模块和跨页关系不依赖章节编号或外部文件才能理解。
7. 通读是否顺畅：按顺序读一遍能否复述业务流转；把任意表格抽掉后上下文是否仍能自洽读懂。
8. 空章节、规则 ID、对象标注、过程说明、重复数值例子和"与/及/和"拼名均不存在。
9. Design 高影响未决事项是否原样保留为待确认并写清各方案后果，无静默拍板。

发现摘要化、事实断裂、跨章拼接、正文追溯或多种合理解释时，重写对应位置并重新回读。
完成条件：当前模块的公共规则、页面、状态、规则、异常和验收场景均可在正文定位；数据计算已按 `data` 卡核对。

## 阶段 D：有限范围整合

只处理模块编号、标题层级、名词、页面引用、对象名、跨模块状态和实际存在的待确认。页面名保持 Design 原名。PRD 必须自包含：确认规则直接写清，内部引用只指向当前 `prd.md` 的真实标题。

合并后发现重复事实时，保留一处完整定义，其他位置改为对象名、状态名、入口或本页新增反馈。
完成条件：标题、对象名、页面名和内部引用可定位；正文没有新增未授权事实。

## 最终检查与交付

最终顺序固定：最后一次修改正文和适用流程图 → 回读受影响模块 → 运行检查 → 修复真实问题 → 如再次修改则重新回读 → 内容不再变化后更新 `.workflow/status.json` → 交付前再次阅读真实 `prd.md`。

按顺序运行：

~~~text
python $BUNDLE/scripts/python/prd-style-lint.py output/prd/prd.md
python $BUNDLE/scripts/python/prd-consistency-check.py --project-root . --module <模块名>
~~~

- lint 返回 1 时必须修复；warning 和 info 逐项判断；退出码 0 不表示语义通过。
- consistency 的 `deterministic_conflict` 返回 1 时必须修复；`possible_omission` 和 `needs_semantic_judgment` 由 AI 对照 Design 判断；`ok` 仍需阅读。
- 无法提取、无法判断或检查通过时都不得写“零歧义”。

## 记录模块依据

模块成功生成或同步后写入 PRD 模块依据：

~~~text
python $BUNDLE/scripts/python/design-set.py record-inputs --project-root . --artifact prd --target-id prd:<模块名> --target-name <模块名> --output-path output/prd/prd.md --output-locator <PRD 模块标题> --inputs <本次实际读取的 Design 文件 ID，逗号分隔>
~~~

`--inputs` 必须来自本次实际事实闭包。语义变化后的模块同步完成后，provenance 和 status 应反映最新内容。

## 输出与停止边界

只写入 `output/prd/prd.md`、`.workflow/provenance/prd.json`，并更新 `.workflow/status.json`。流程图内嵌在 `prd.md` 的 ```mermaid 代码块里，不生成外部图文件、不建 `output/prd/diagrams/`。

PRD 完成后停在交付点，不自动触发 PRD Review 或 Prototype。不能据此宣布研发无歧义、逻辑零缺陷或所有项目适用；关键模块仍需研发任务式试读。Design 缺失、活动事务未恢复、输入不可解析或高影响事实缺失时停止并报告。
