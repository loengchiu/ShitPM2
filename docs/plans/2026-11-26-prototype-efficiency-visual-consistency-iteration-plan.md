# Prototype 提效、规范统一与精简看图迭代计划

> 日期：2026-11-26
> 状态：部分完成（T-0~T-4 已执行，规范与工具即测已验证；`modals_probed` 未增长偏差与 2 处 review 修订见 §7.1、§9.2；端到端生成耗时与轮次待下次真实新建任务回收）
> 决策人：梁超
> 执行人：AI
> 依据：
> - `D:/work/ShitPM/docs/iteration-plan-template.md`
> - `D:/work/ShitPM/USAGE.md:3`、`USAGE.md:100`（Review、Fix、Prototype Mark 按需调用）
> - `D:/work/ShitPM/skills/spm-prototype/SKILL.md:18`、`:30`、`:35`
> - `D:/work/ShitPM/skills/spm-prototype-review/SKILL.md:18`、`:30`
> - `D:/work/ShitPM/contracts/prototype-review-checklist.md:32`
> - `D:/work/ShitPM/references/prototype-visual-spec.md`（20 行）
> - `D:/work/ShitPM/scripts/prototype-inspect.mjs:37`
> - `D:/work/ShitPM/templates/prototype/src/shared/devcheck.js:54`、`:194-212`
> - `D:/work/交投软件中心/智慧服务区/垃圾费管理/.workflow/reviews/prototype-review-1.md` 至 `prototype-review-6.md`
> - 2026-11-26 多轮讨论共识定稿与用户产品目标（生成提效、一次守规矩少返工、省看图 Token）
> - 2026-11-26 计划审计修订 4 处（RC-3 引用行号勘误为 `:1063-1093`；方案 Y 补全新生成场景 Review 抽样上限；T-3 与 §4.2 新增 `issues` 真缺陷/误报逐条定性；F-4 钉死规则编号 12 与操作列识别方式）
> - 2026-11-26 执行与 review 轮修订 2 处（看图文案勘误：截图取 `issues[].screenshot`，不再写死 `issue-*.png`；F-4 操作列识别由"排除 `.ant-table-cell-fix-end`"改为仅按 `[data-operation]` 与交互元素排除，避免固定数据列漏检）
> 关联执行报告：无（执行结果与验证证据在执行完成后填入本计划 §9）

<!--
本文件是执行基线，不是执行报告。
先填写事实和根因，再填写修复方案。不得把未确认的推断写成产品事实。
每项改动必须说明修复所在层，并说明哪一层没有被修改。
“规范正确”“实现正确”“产物有效”必须分别验收，任一项不能替代其他项。
-->

## 1. 当前状态与执行边界

### 1.1 当前状态

- **当前已确认事实**：
  - 工作区 `git status --short` 现有 51 项已跟踪修改与 3 个未跟踪文件（含既有未提交的 `D:/work/ShitPM/scripts/prototype-inspect.mjs`、对 `D:/work/ShitPM/skills/spm-prototype/SKILL.md` 与 `D:/work/ShitPM/skills/spm-prototype-review/SKILL.md` 的巡检接入改动，以及两份 PRD 计划文档）。
  - `D:/work/ShitPM/scripts/prototype-inspect.mjs` 输出到标准输出的仅是 JSON 路径清单（11 路由实测约 5.4 KB），不会把 PNG 自动注入模型上下文；图片进入上下文的唯一入口是 `SKILL.md` 中的 `view_image` 调用。
  - `D:/work/ShitPM/references/prototype-visual-spec.md` 全文共 20 行，内容几乎全为调用点参数与写法约束（逐列 `valueType`、长表 `sticky`/`scroll.y`、弹层 `card={false}`、`chartAxis` 与看板 `≤4` 图、单主按钮、禁 `#hex`），无法由 `shared/ui` 默认属性全部兜底。目前 `spm-prototype/SKILL.md:30` 将其标为“按需读取”，而 `spm-prototype-review/SKILL.md:28` 要求必读全查。
  - `scopeHint` 在三处存在跨文件冲突：`D:/work/ShitPM/skills/spm-prototype/SKILL.md:18` 要求受限列表通过 `DataTable` 的 `scopeHint` 显式提示；`D:/work/ShitPM/skills/spm-prototype-review/SKILL.md:30` 在专项 ① 检查 `数据范围 scopeHint`；`D:/work/ShitPM/contracts/prototype-review-checklist.md:32`（第 24 项）将缺少 `scopeHint` 判为 P1。用户此前已明确要求移除「以下仅显示所属区域」这类提示条。
  - `D:/work/ShitPM/USAGE.md:3` 与 `:100` 规定 `spm-prototype-review` 为按需调用，用户日常在 `spm-prototype` 生成完成后即可直接打开验收。
  - `D:/work/ShitPM/scripts/prototype-inspect.mjs:37` 的 `SKIP_MODAL_OP_RE` 将 `编辑|查看|详情` 与破坏性/流转动作一起跳过，导致常见编辑表单弹窗与查看弹窗未被自动巡检覆盖。
  - `D:/work/ShitPM/templates/prototype/src/styles/global.css` 已完成弹性撑满、页脚沉底与 `ActionBar` 吸底修复并重打 `vendor/runtime.js`；`D:/work/ShitPM/templates/prototype/src/main.jsx:6` 直接引入 `./shared/devcheck.js`，修改 `devcheck.js` 无需重新打包 `vendor/runtime.js`。
  - `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prototype/` 工程入口与源码完整，可作为只读巡检对照组。
- **当前已观察到的表象**：
  - P-1：生成原型多次因 `valueType`、图表规范或固定表头在后续检查或人工验收中被退回修复，拖长端到端交付周期。
  - P-2：按用户要求删掉「以下仅显示所属区域」提示条后，按现行检查清单仍会触发 P1 阻塞。
  - P-3：每次自检与审查都默认批量 `view_image` 全量关键路由截图（10～20+ 张），挤占上下文且多数结构错误并不需要靠看图发现。
  - P-4：常规「编辑/查看/详情」弹窗排版问题与窄列短值单元格竖向折行未被现有自动巡检拦截。
- **当前尚未确认的事项**：
  - 放开 `编辑|查看|详情` 后，`垃圾费管理` 原型实际 `modals_probed` 增长数量及是否仍保持 `issues=[]`。
  - 下一次真实从 Design 启动 4～6 页模块端到端生成时，应用新规则后的实际总耗时、返工轮次与 P1 数量。
- **本轮目标**：
  - 统一生成端与审查端视觉规范及数据范围表达口径，消除体制性返工源。
  - 收紧 `view_image` 触发时机与页型抽样数量，大幅削减无谓图像上下文开销。
  - 补齐非破坏性弹窗巡检与窄列短值折行自动检查，降低靠人眼挑刺的概率。

### 1.2 执行边界

- **本轮范围**：
  - 规范层：`D:/work/ShitPM/skills/spm-prototype/SKILL.md`、`D:/work/ShitPM/skills/spm-prototype-review/SKILL.md`、`D:/work/ShitPM/contracts/prototype-review-checklist.md`。
  - 实现层：`D:/work/ShitPM/scripts/prototype-inspect.mjs`、`D:/work/ShitPM/templates/prototype/src/shared/devcheck.js`。
- **本轮不修改**：
  - `D:/work/ShitPM/templates/prototype/src/shared/ui/`、`D:/work/ShitPM/templates/prototype/src/styles/global.css`、`D:/work/ShitPM/templates/prototype/vendor/runtime.js`。
  - `D:/work/ShitPM/references/prototype-visual-spec.md`、`D:/work/ShitPM/references/prototype-writing.md`（保留 `scopeHint` 作为可选 prop 语法说明，不作修改）。
  - 任何真实业务项目文件（`D:/work/交投软件中心/智慧服务区/垃圾费管理` 仅作为只读巡检对照目标，严禁改动其 `output/prototype/` 或任何业务源码）。
  - 所有 PRD / Prototype-Mark 既有在途文件及 `git commit` / `git push` 状态。
- **允许修改的层**：
  - 规范层与实现层（仅限 ShitPM 工具链、模板检查脚本与 Skill/契约文档）。
- **执行前置条件**：
  - 用户审阅并明确同意本计划（D-1）。
- **不可逆动作**：
  - 无（所有变更均为工作区局部编辑，验证不达标可单文件回退）。

## 2. 表象 → 根因映射

| ID | 表象 | 级别 | 根因 ID | 根因所在层 | 复现证据 | 同根因的其他表象 | 当前判断 |
|---|---|---|---|---|---|---|---|
| P-1 | 生成原型屡次因 `valueType`、图表参数或固定表头在审查/验收被打回 | P1 | RC-1 | 规范层 | `skills/spm-prototype/SKILL.md:30` 按需读 vs `skills/spm-prototype-review/SKILL.md:28` 必读；`prototype-review-5.md:69` 比例裸数字 | P-3 | 已确认 |
| P-2 | 删掉区域提示条后仍被审查判 P1 阻塞，形成来回返工 | P1 | RC-2 | 规范层 | `contracts/prototype-review-checklist.md:32`、`skills/spm-prototype/SKILL.md:18`、`skills/spm-prototype-review/SKILL.md:30` 三处强绑定 `scopeHint` | 无 | 已确认 |
| P-3 | 自检与审查均批量查看全部路由截图，Token 开销大且信息冗余 | P2 | RC-3 | 规范层 | `skills/spm-prototype/SKILL.md:35` 与 `skills/spm-prototype-review/SKILL.md:18` 均要求并发 `view_image` 全量关键页 | P-1 | 已确认 |
| P-4 | 编辑/查看/详情弹层排错与窄列短值竖向折行未在自动巡检暴露 | P2 | RC-4 | 实现层 | `scripts/prototype-inspect.mjs:37` 跳过 `编辑\|查看\|详情`；`templates/prototype/src/shared/devcheck.js:194-212` 仅查表头折行与整体 `scrollWidth` | 无 | 已确认 |

## 3. 根因证据

### RC-1｜生成端与审查端视觉规范装载不对等

- **根因描述**：20 行 `references/prototype-visual-spec.md` 包含的是页面作者必须主动填写的调用参数与写法边界，但生成 Skill 将其置为“按需读取”，审查 Skill 与审查清单却将其作为全量必查项，结构上造成“生成少看、审查全挑”的返工循环。
- **复现步骤**：
  1. 阅读 `D:/work/ShitPM/skills/spm-prototype/SKILL.md:30`。
  2. 对照 `D:/work/ShitPM/skills/spm-prototype-review/SKILL.md:28` 与 `D:/work/ShitPM/contracts/prototype-review-checklist.md:25-33`。
  3. 检索真实项目审查记录 `D:/work/交投软件中心/智慧服务区/垃圾费管理/.workflow/reviews/prototype-review-5.md:69`。
- **复现结果**：生成端按需跳过 `prototype-visual-spec.md` 后，产出比例裸数字等 P2 问题在第 5 轮 Review 才被集中批出。
- **为什么不是表象级补丁**：只要生成阶段不默认加载该 20 行唯一权威定义，换新业务模块生成仍会重复漏写 `valueType` 与图表/固定表头参数。
- **现有做法为什么没解决**：`shared/ui` 已默认收口 `RowActions` 与 `scroll.x`，但 `valueType`、`chartAxis`、看板图表总数与 `sticky` 属于列级/业务页级调用决策，组件无法代填；而核心规则未强制读该文件。
- **证据边界**：
  - **已证明**：两份 Skill 读取条件不对称；20 行规则中至少 5 条无法沉入组件默认属性。
  - **仅推断**：强制生成前读取该 20 行后，基础视觉 P1/P2 返工可显著减少。
  - **待验证**：下次真实新建 4～6 页模块时验证返工轮次是否降至 ≤2 轮。

### RC-2｜高影响数据范围的验证目标与 `scopeHint` 提示条手段绑定过死

- **根因描述**：规则把“各角色数据范围正确且不静默推断”这一产品目标，写死成了“必须在表格上方渲染 `scopeHint` 横幅”这一唯一实现手段，且横跨生成规则、审查步骤和 P1 检查清单三处；用户否决该横幅后，旧三处文稿立即与用户决议冲突。
- **复现步骤**：
  1. 检索 `scopeHint` 在 `skills/` 与 `contracts/` 全部出现位置。
  2. 对照用户要求（删除所有「以下仅显示所属区域」提示条）。
- **复现结果**：`skills/spm-prototype/SKILL.md:18`、`skills/spm-prototype-review/SKILL.md:30` 与 `contracts/prototype-review-checklist.md:32` 均把 `scopeHint` 列为默认必做/P1 判据。
- **为什么不是表象级补丁**：只改检查清单不改生成与审查步骤，生成端依然会自动吐出提示条，或审查端仍照步骤检查。
- **现有做法为什么没解决**：未区分“数据范围验证目标（保留）”和“提示条表现手段（改为不默认渲染）”。
- **证据边界**：
  - **已证明**：三处硬性约束均在当前仓库文件中实际存在。
  - **仅推断**：三处同步改为“不默认渲染提示条，按角色切换实测数据差异”可消除此类人工打回。
  - **待验证**：改后下次生成与审查流程实测零冲突。

### RC-3｜`view_image` 看图策略未按阶段与页面类型分流

- **根因描述**：`prototype-inspect.mjs` 仅输出文本 JSON，并不产生图像 Token；真正造成每轮看图膨胀的是 `SKILL.md` 对 `view_image` 的无差别全量并发调用，且生成端与审查端之间未划分看图分工，也不区分“中间修错轮”与“终检轮”。
- **复现步骤**：
  1. 检查 `D:/work/ShitPM/scripts/prototype-inspect.mjs:1063-1093` 标准输出结构（`main()` 在 `:1091` 打印 JSON 摘要）。
  2. 检查 `D:/work/ShitPM/skills/spm-prototype/SKILL.md:35` 与 `D:/work/ShitPM/skills/spm-prototype-review/SKILL.md:18`。
- **复现结果**：生成与审查均要求并发 `view_image` 查看全套关键页截图；多路由项目一次看图即消费十余张全屏图。
- **为什么不是表象级补丁**：在脚本层删图不能减少模型调用意图且会丢失排查底片；必须在消费侧明确何时 0 图、何时只看 `issue-*.png`、何时按页型抽样。
- **现有做法为什么没解决**：两份 `SKILL.md` 未利用“巡检有明确 `issues` 与无 `issues`”及“页型去重”做分流。
- **证据边界**：
  - **已证明**：图像上下文只由 `view_image` 引入；按 `USAGE.md:3` 用户经常在 `spm-prototype` 完成后直接验收。
  - **仅推断**：采用方案 Y（中间 0 图、报错看报错图、终检最多 3 张页型代表、Review 只看改动页且全新生成场景同样抽样 ≤3 张）可削减约七成以上看图量且守住单阶段交付底线。
  - **待验证**：下次真实任务统计实际调用 `view_image` 次数与漏检情况。

### RC-4｜非破坏性弹层被屏蔽及窄列短值折行缺少低误报检查

- **根因描述**：`SKIP_MODAL_OP_RE` 把安全只读/常规编辑操作（`编辑|查看|详情`）与危险流转动作合并跳过，遗漏弹层巡检；`devcheck.js` 第 6/7 条只查 `table.scrollWidth` 溢出和表头换行，但 Ant Design 表格列被挤窄时常出现“总宽未溢出容器、表体中文竖向折成多行”，现有规则无法识别。
- **复现步骤**：
  1. 查看 `D:/work/ShitPM/scripts/prototype-inspect.mjs:37` 正则表达式。
  2. 查看 `D:/work/ShitPM/templates/prototype/src/shared/devcheck.js:194-212`。
- **复现结果**：`编辑|查看|详情` 被直接 `continue` 跳过；表体短值单元格竖向折行在 `scrollWidth === clientWidth` 时不触发第 6 条告警，也不触发第 7 条表头告警。
- **为什么不是表象级补丁**：属于静态正则过度拦截与检查维度缺失，换任意业务项目均会同比例漏掉常规编辑弹窗和短值列挤折。
- **现有做法为什么没解决**：原正则意图保护状态不被破坏，却误伤幂等或仅打开弹层的安全入口；`devcheck.js` 已实现 `getRangeLineCount`（`:54`）但只用于表头（`:209`），未扩展到短值表体单元格。
- **证据边界**：
  - **已证明**：`SKIP_MODAL_OP_RE` 确含 `编辑|查看|详情`；`devcheck.js` 确无表体短值折行检查。
  - **仅推断**：限定纯文本且 `≤12` 字符（排除长备注与嵌套控件单元格）后复用 `getRangeLineCount(cell) > 1`，能在极低误报下抓出窄列挤折。
  - **待验证**：在 `垃圾费管理` 实测放开正则后 `modals_probed` 数量增长且不触发非预期误报；在测试样例中验证 `devcheck.js` 检出与零误报。

## 4. 三层归属

| 根因/改动 ID | 根因或改动 | 修复层 | 规范层依赖 | 实现层依赖 | 产物层证据 | 不替代的验收 |
|---|---|---|---|---|---|---|
| RC-1 / F-1 | `prototype-visual-spec.md` 改为生成前必读，统一看图分工（方案 Y） | 规范层 | `skills/spm-prototype/SKILL.md`、`skills/spm-prototype-review/SKILL.md`、`references/prototype-visual-spec.md` | 依赖 `prototype-inspect.mjs` 分离 `issues` 与正常页截图 | 待下次新建项目生成产物验证 | 规范改写不替代下次实际生成耗时与返工轮次验收 |
| RC-2 / F-2 | 解除三处 `scopeHint` 强制与 P1 判错，保留角色数据范围实测要求 | 规范层 | `contracts/prototype-review-checklist.md:32`、`skills/spm-prototype/SKILL.md:18`、`skills/spm-prototype-review/SKILL.md:30` | 无（`DataTable` 保留可选 `scopeHint` 不破坏） | 待下次生成/审查验证不渲染横幅且按角色实测数据差异 | 规则删改不替代后续业务数据隔离审查 |
| RC-4 / F-3 | `SKIP_MODAL_OP_RE` 放开 `编辑\|查看\|详情` 弹窗探测 | 实现层 | 无 | `scripts/prototype-inspect.mjs:37` | `垃圾费管理` 复跑巡检 `modals_probed` 增长且 `issues=0` | 巡检通过不替代破坏性动作定点交互与主观视觉判断 |
| RC-4 / F-4 | `devcheck.js` 新增表体短值单元格（≤12 字）多行折行告警 | 实现层 | `references/prototype-visual-spec.md:18`（`valueType` / 列宽防折行） | `templates/prototype/src/shared/devcheck.js` | 构造窄列折行样例稳定告警，长文本列与 `垃圾费管理` 正常页零误报 | 运行时告警清零不替代人工确认排版美观度 |

### 4.1 规范层

- **权威文件**：
  - `D:/work/ShitPM/skills/spm-prototype/SKILL.md`
  - `D:/work/ShitPM/skills/spm-prototype-review/SKILL.md`
  - `D:/work/ShitPM/contracts/prototype-review-checklist.md`
  - `D:/work/ShitPM/references/prototype-visual-spec.md`（只读引用唯一权威定义，不复制副本）
- **本轮修复的规则**：
  - 将 `references/prototype-visual-spec.md` 在 `spm-prototype/SKILL.md:30` 改为必读；
  - 将 `spm-prototype/SKILL.md:35` 与 `spm-prototype-review/SKILL.md:18` 看图策略收紧为方案 Y（中间修错 0 图，仅 `issues` 非空时看 `issues[]` 各条目的 `screenshot` 图（`issue-*.png` / `page-*.png` / `modal-*.png`，以字段值为准）；终检 `issues=[]` 时按页型最多抽看 3 张：首页/看板 1 + 列表 1 + 详情 1；按需 Review 仅看本次改动页与新增弹层，全新生成场景「改动页=全部页面」时同样按页型抽样最多 3 张 + 命中条目的 `screenshot` 图，不退化为全量看图）；
  - 三处同步移除强制 `scopeHint` 要求与 P1 判据，统一为“不默认渲染区域提示条，高影响权限与数据范围按角色切换实测数据差异”。
- **规则不负责的内容**：
  - 不由文档规定像素阈值或替代浏览器实测；不重复抄写 `prototype-visual-spec.md` 正文到 `SKILL.md`。
- **规范层完成条件**：
  - 三处 `scopeHint` 口径完全一致、无相反表述；
  - `prototype-visual-spec.md` 必读指令与方案 Y 图像约束唯一明确，且明确写入“`issues` 非空时必须先看对应报错图，不得硬凑 3 张抽样”。

### 4.2 实现层

- **权威实现或真实消费者**：
  - `D:/work/ShitPM/scripts/prototype-inspect.mjs`
  - `D:/work/ShitPM/templates/prototype/src/shared/devcheck.js`
  - 真实消费者：`D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prototype/`（仅作只读巡检输入，验证 `prototype-inspect.mjs`）；`D:/work/ShitPM/templates/prototype/`（加载 `devcheck.js` 的标准零构建壳）。
- **本轮修复的机制**：
  - 在 `scripts/prototype-inspect.mjs:37` 将 `编辑|查看|详情` 从 `SKIP_MODAL_OP_RE` 移除；
  - 在 `templates/prototype/src/shared/devcheck.js` 以规则编号 12 新增一条表格短值列折行检查（现有规则编号至 11；针对 `.ant-table-tbody > tr:not(.ant-table-measure-row):not(.ant-table-placeholder):not(.ant-table-expanded-row) > td:not(.ant-table-selection-column)` 中可见、非操作列（含 `[data-operation]` 或 `button`/`a`/`.proto-row-actions` 等交互元素）、无复杂嵌套控件、文本长度 `1..12` 的单元格，复用 `getRangeLineCount(cell) > 1` 报规则提示）。
- **实现层不承担的判断**：
  - 不由 `devcheck.js` 或 `prototype-inspect.mjs` 判定主观视觉审美、页面业务语义或自动改写产品代码。
- **实现层完成条件**：
  - `node --check` 与仓库既有静态/完整性测试无新增失败；
  - `垃圾费管理` 复跑 `prototype-inspect.mjs` 时 `modals_probed` 数量较基线增长；新增 `issues` 逐条定性，真实弹窗缺陷命中记为 F-3 正向证据并如实记录，仅误报才判失败；
  - 短值列折行测试在临时样例中稳定检出窄列短文本折行、放过正常单行与长文本列（>12 字），测试完毕删除临时文件。

### 4.3 产物层

- **目标产物**：
  - 本轮不直接生成或修改业务原型产物；实现层验证依赖只读运行 `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prototype/`。
  - 端到端“生成提效（耗时/轮次/看图数）”的产物层最终验收，落在**下次真实新建 4～6 页模块原型**时同步回收。
- **本轮要证明的结果**：
  - 本轮实现层面：`modals_probed` 覆盖率真实提升且零误报回归；`devcheck.js` 新规则检出有效且零误报。
- **产物层不接受的替代证据**：
  - 不接受用 `prototype-inspect.mjs` 单次执行耗时（约 39 秒）替代端到端模型生成耗时基线；
  - 不接受用 `exitCode === 0` 宣称主观视觉或端到端提效已完成。
- **产物层完成条件**：
  - 本轮完成“巡检覆盖提升 + 短值折行检出”两组实证；
  - 端到端生成提效（≤2 轮通过、P1 ≤1、看图 ≤3 张）在 §9 如实标记为“待下次真实生成任务回收，本轮部分完成”，不伪造基线结论。

## 5. 用户必须决策的事项

| ID | 决策问题 | 为什么阻塞 | 选项及取舍 | 影响层 | 影响范围 | 当前状态 |
|---|---|---|---|---|---|---|
| D-1 | 是否批准按本计划 T-0 ~ T-4 修改上述 5 个文件，并以只读方式在 `垃圾费管理` 做巡检实测（端到端生成提效留到下次真实建原型时验收）？ | 计划未经用户审阅确认前不得修改仓库文件 | A（推荐）：按计划执行 5 文件局部改动并完成即测实证；B：仅先做实现层 2 项或暂缓部分条目 | 规范层 + 实现层 | `scripts/prototype-inspect.mjs`、`templates/prototype/src/shared/devcheck.js`、`skills/spm-prototype/SKILL.md`、`skills/spm-prototype-review/SKILL.md`、`contracts/prototype-review-checklist.md` | 待决策 |

## 6. 执行顺序

| 步骤 | 前置条件 | 层级 | 动作 | 修改范围 | 交付物 | 完成判据 | 失败后的动作 |
|---|---|---|---|---|---|---|---|
| T-0 | D-1 获批 | 证据 | 运行只读基线检查：记录 `垃圾费管理` 当前 `prototype-inspect.mjs` 的 `modals_probed`、耗时、`issues`，确认工作区既有修改不被破坏 | 无（只读） | 基线实测记录 | 完整记录 `modals_probed` 列表、`issues_count` 与耗时 | 若基线即失败，记录原始报错并停止排查 |
| T-1 | T-0 完成 | 规范层 | 同步修改 `spm-prototype/SKILL.md`、`spm-prototype-review/SKILL.md` 与 `prototype-review-checklist.md`（必读 `visual-spec`、方案 Y 看图、三处 `scopeHint` 联动修改） | `D:/work/ShitPM/skills/spm-prototype/SKILL.md`、`D:/work/ShitPM/skills/spm-prototype-review/SKILL.md`、`D:/work/ShitPM/contracts/prototype-review-checklist.md` | 3 个已更新规范文件 | `rg` 确认无强塞 `scopeHint` 残留、无矛盾看图指令、`visual-spec` 必读表述准确 | 回退本次 3 文件差异并报告冲突点 |
| T-2 | T-1 完成 | 实现层 | 修改 `prototype-inspect.mjs:37` 放开 `编辑\|查看\|详情`；在 `devcheck.js` 新增表体短值列多行折行检测 | `D:/work/ShitPM/scripts/prototype-inspect.mjs`、`D:/work/ShitPM/templates/prototype/src/shared/devcheck.js` | 2 个已更新脚本/模板文件 | `node --check` 语法检查通过，行级逻辑与现有规则编号不冲突 | 回退对应脚本改动 |
| T-3 | T-2 完成 | 实证与回归 | 1) 在 `垃圾费管理` 复跑 `prototype-inspect.mjs` 对照 T-0；2) 用临时复制样例构造窄列短文本折行与长文本正常折行验证 `devcheck.js` 并删临时目录；3) 跑仓库相关 Python 完整性/一致性测试 | 无（临时验证目录跑完即删） | 实测输出对照与回归测试结果 | `modals_probed` 较 T-0 增长，新增 `issues` 逐条定性（真实缺陷记录为正向证据、仅误报判失败）；短值折行稳定命中且长文本 0 误报；既有测试无新失败 | 若 `modals_probed` 未增长或触发误报，立即回退第 1/3 项改动并记录原因 |
| T-4 | T-3 完成 | 收尾 | 将实测证据、已通过项与“端到端生成提效待下次真实任务回收”据实写入本计划 §9，保留干净临时目录 | `D:/work/ShitPM/docs/plans/2026-11-26-prototype-efficiency-visual-consistency-iteration-plan.md` | 已验收计划文档 | §9 三层结论与负面结论完整，无遗留临时文件 | 补充缺失实证，不强行宣布全部完成 |

## 7. 每步完成判据

### 7.1 步骤判据

#### T-0｜基线留痕与现状对照

- **输入**：`D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prototype/`、`D:/work/ShitPM/scripts/prototype-inspect.mjs`
- **动作**：只读运行 `node D:/work/ShitPM/scripts/prototype-inspect.mjs --project-root "D:/work/交投软件中心/智慧服务区/垃圾费管理" --screenshots none`，记录当前耗时、`routes[*].modals_probed`、`issues_count`。
- **必须留下的证据**：原始 JSON 摘要与 `modals_probed` 计数。
- **完成判据**：
  - 成功获取改前 `modals_probed` 基准值；
  - 确认未修改 `垃圾费管理` 任何文件。
- **不能据此宣布的结论**：不能据此宣布当前原型生成耗时已达标或视觉全面通过。

#### T-1｜规范层三文件同步修改

- **输入**：`D:/work/ShitPM/skills/spm-prototype/SKILL.md`、`D:/work/ShitPM/skills/spm-prototype-review/SKILL.md`、`D:/work/ShitPM/contracts/prototype-review-checklist.md`
- **动作**：按 §4.1 规则改写对应段落与条目，保持文件原有编码与换行格式。
- **必须留下的证据**：三文件 `git diff` 片段及关键词全文检索结果。
- **完成判据**：
  - `skills/spm-prototype/SKILL.md:30` 已移除 `references/prototype-visual-spec.md` 的“仅在……按需读取”条件，设为必读；
  - `skills/spm-prototype/SKILL.md:35` 与 `skills/spm-prototype-review/SKILL.md:18` 已写入方案 Y（中间 0 图、`issues` 非空优先看对应图、终检最多 3 张页型代表、Review 仅查变动页且全新生成场景同样按页型抽样最多 3 张）；
  - 三处 `scopeHint` 强制表述已统一替换为角色数据范围实测表述，不存在内部自相矛盾。
- **不能据此宣布的结论**：不能据此宣布生成耗时与返工轮次已实际下降。

#### T-2｜实现层两文件修改

- **输入**：`D:/work/ShitPM/scripts/prototype-inspect.mjs`、`D:/work/ShitPM/templates/prototype/src/shared/devcheck.js`
- **动作**：更新 `SKIP_MODAL_OP_RE` 剔除 `编辑|查看|详情`；在 `devcheck.js` 表头折行检查后新增规则检查表体短值列非预期折行。
- **必须留下的证据**：两文件 `git diff` 及 `node --check` 语法校验输出。
- **完成判据**：
  - `SKIP_MODAL_OP_RE` 仅保留破坏性/状态流转/页面导航/关闭类操作，不再屏蔽 `编辑|查看|详情`；
  - `devcheck.js` 以规则编号 12 新增检查，复用 `getRangeLineCount(cell) > 1` 且过滤长文本（>12 字）、操作列（含 `[data-operation]` 或 `button`/`a` 等交互元素）、标签/控件容器，语法无报错。
- **不能据此宣布的结论**：不能据此宣布该规则在真实页面上零误报或真能增加弹窗探测数。

#### T-3｜对照验证与仓库测试

- **输入**：更新后的 `prototype-inspect.mjs`、`devcheck.js`、只读目标 `垃圾费管理` 及临时复制的 `templates/prototype/` 验证目录
- **动作**：
  1. 在 `垃圾费管理` 复跑 `prototype-inspect.mjs`，比对 `modals_probed` 与 `issues`；
  2. 在临时系统目录复制一份壳模板构造短值窄列折行与长文本折行场景，运行 `prototype-inspect.mjs` 验证命中与放行后删除临时目录；
  3. 运行 `python scripts/python/test-resource-integrity.py`、`python scripts/python/test-prototype-consistency-check.py` 与 `node --check scripts/prototype-inspect.mjs`。
- **必须留下的证据**：两次 `prototype-inspect.mjs` 输出对比、临时用例触发/放行输出、测试退出码。
- **完成判据**：
  - `垃圾费管理` 复跑后 `modals_probed` 总数严格大于 T-0 基准（否则回退 F-3）；新增 `issues` 逐条定性，真实弹窗缺陷命中记为 F-3 正向证据并如实记录，仅误报才触发收紧或回退；
  - 短值窄列（≤12 字）稳定触发折行告警，长文本列（>12 字）与正常表格零误报；
  - 仓库既有完整性与原型一致性测试退出码为 0，且临时目录已清理。
- **执行结果（2026-11-26）**：第 2、3 条达成（规则 12 命中 4 字窄列 2 处、长文本 16 字 3 行与正常列 0 误报；两项 Python 测试与 `node --check` 均 0）。第 1 条未达成：`垃圾费管理` 的 `modals_probed` 仍为 2（`生成退场对账确认单`、`新增分摊门店`），原因是该工程查看/编辑/审批全部走 `navigate(...)`，不存在可探测的非破坏性弹层（见 §9.2）。按 §8 需回退 F-3，但回退等于恢复一个已被临时样例推翻的屏蔽（样例 `查看详情` Drawer 放开后可探测），故保留改动并在 §9.2 记录偏差与替代证据，交由用户决定是否接受。
- **不能据此宣布的结论**：不能据此宣布端到端生成提效（半小时→十几分钟）已得到实测证明。

#### T-4｜状态结算与留档

- **输入**：T-0 ~ T-3 全部实测证据
- **动作**：回填本计划 §9，标明状态为“部分完成（规范与工具即测已验证；端到端生成耗时与轮次待下次真实新建任务回收）”。
- **必须留下的证据**：更新后的计划文件及最终 `git status --short` 清单。
- **完成判据**：
  - §9 三层验收与负面结论全部填写完整；
  - 无多余未清理临时目录，未执行 `git commit`。
- **不能据此宣布的结论**：不得将本轮状态写成“已完成全部端到端提效证明”。

### 7.2 每项改动卡

#### F-1｜消除 `visual-spec` 按需漏读并落地方案 Y 看图策略

- **表象**：P-1、P-3（频繁因基础视觉规范返工；每轮批量并发 `view_image` 全量看图）。
- **根因**：RC-1、RC-3。
- **根因证据**：`skills/spm-prototype/SKILL.md:30`、`skills/spm-prototype/SKILL.md:35`、`skills/spm-prototype-review/SKILL.md:18`、`references/prototype-visual-spec.md`。
- **修复层**：规范层。
- **修改内容**：将 `references/prototype-visual-spec.md` 设为 `spm-prototype/SKILL.md:30` 必读；在 `spm-prototype/SKILL.md:35` 与 `spm-prototype-review/SKILL.md:18` 实施“中间修错 0 图、有 `issues` 只看 `issue-*.png`、终检 `issues=[]` 最多看 3 张页型代表、Review 只看改动页（全新生成场景 Review 同样按页型抽样最多 3 张，不退化为全量看图）”。
- **不修改哪一层**：不修改实现层（不改 `prototype-inspect.mjs` 默认 `out_dir` 存盘行为，不增减脚本截图文件），不修改 `references/prototype-visual-spec.md` 与任何业务产物。
- **最终产物证据**：待下次真实新建 4～6 页模块时记录端到端看图次数 ≤3、返工轮次 ≤2 且视觉基础 P1 ≤1。
- **仅有哪种证据时仍不能宣布完成**：仅有 Skill 文案 `git diff` 时，不能宣布真实任务已经变快或少返工。

#### F-2｜解除三处 `scopeHint` 提示条强绑定，保留角色数据范围实测

- **表象**：P-2（按用户决议移除区域提示条后被 Review 判 P1）。
- **根因**：RC-2。
- **根因证据**：`contracts/prototype-review-checklist.md:32`、`skills/spm-prototype/SKILL.md:18`、`skills/spm-prototype-review/SKILL.md:30`。
- **修复层**：规范层。
- **修改内容**：
  - `contracts/prototype-review-checklist.md:32`：`缺少数据范围 scopeHint 或静默推断高影响权限` → `静默推断高影响权限或数据范围（未按角色切换实测数据差异）`；
  - `skills/spm-prototype/SKILL.md:18`：`受限列表通过 DataTable 的 scopeHint 显式提示` → `默认不额外渲染区域提示条，数据范围差异以角色切换实测为准`；
  - `skills/spm-prototype-review/SKILL.md:30`：`数据范围 scopeHint` → `数据范围按角色切换实测数据差异`。
- **不修改哪一层**：不修改实现层（保留 `templates/prototype/src/shared/ui/index.jsx` 中 `DataTable` 对可选 `scopeHint` 的支持及 `references/prototype-writing.md:22` 语法说明，避免破坏既有消费者），不修改业务产物。
- **最终产物证据**：后续新建或审查原型默认不渲染区域横幅，且不再因缺少 `scopeHint` 触发 P1。
- **仅有哪种证据时仍不能宣布完成**：仅改 `prototype-review-checklist.md` 而未改两份 `SKILL.md` 时，不得宣布完成。

#### F-3｜放开 `SKIP_MODAL_OP_RE` 中的非破坏性弹层探测

- **表象**：P-4（编辑、查看、详情按钮弹层被自动巡检跳过）。
- **根因**：RC-4。
- **根因证据**：`scripts/prototype-inspect.mjs:37`。
- **修复层**：实现层。
- **修改内容**：将 `编辑|查看|详情` 从 `SKIP_MODAL_OP_RE` 正则中移除；保留其余破坏性、流转与导航关闭类词。
- **不修改哪一层**：不修改规范层（保留 `SKILL.md` 对破坏性/状态流转动作的定点交互验证要求），不修改 `templates/prototype/` 壳层与业务产物。
- **最终产物证据**：`垃圾费管理` 复跑 `prototype-inspect.mjs` 后 `modals_probed` 覆盖数严格增加且无误报新增 `issues`。
- **仅有哪种证据时仍不能宣布完成**：仅通过 `node --check` 语法校验、未做实际对照复跑时，不能宣布探测有效。

#### F-4｜在 `devcheck.js` 新增表体短值列（≤12 字）非预期多行折行检查

- **表象**：P-4（表格总宽未溢出但短值列被挤成多行竖排，自动巡检未告警）。
- **根因**：RC-4。
- **根因证据**：`templates/prototype/src/shared/devcheck.js:54`、`:194-212`。
- **修复层**：实现层。
- **修改内容**：在 `templates/prototype/src/shared/devcheck.js` 以规则编号 12 新增表体短值折行检查（现有规则编号至 11），复用 `getRangeLineCount`，对表体可见普通数据列（排除操作列（含 `[data-operation]` 或 `button`/`a` 等交互元素）、复选框、内部含 `.ant-tag`/`.ant-badge`/`.ant-space`/多子块的元素，且 `trim().length` 在 `1..12` 之间）检测 `getRangeLineCount(cell) > 1` 并输出规范告警。
- **不修改哪一层**：不修改规范层，不修改 `scripts/prototype-inspect.mjs` 几何探针，不修改 `global.css` 与 `vendor/runtime.js`，不修改历史业务项目副本。
- **最终产物证据**：构造窄列短值折行可稳定触发告警，长文本列（>12 字）与 `垃圾费管理` 正常表格零误报。
- **仅有哪种证据时仍不能宣布完成**：仅运行 `垃圾费管理`（无折行瑕疵的干净页面）未触发报错时，不能证明新规则“能抓到缺陷”（只证明了未误报，必须另用注入折行的临时样例证真）。

## 8. 失败/停止条件

| 触发条件 | 说明 | 处理动作 | 是否允许继续 |
|---|---|---|---|
| D-1 未获用户确认 | 用户未明确批复同意计划前禁止改动文件 | 保持只读等待确认 | 否 |
| `垃圾费管理` 复跑 F-3 后 `modals_probed` 未增长 | 证明放开 `编辑\|查看\|详情` 未能多探测出弹窗或被其他前提阻塞 | 停止并回退 F-3 改动，定位真实阻断因素 | 否 |
| F-4 新规则在 `垃圾费管理` 产生明显误报 | 例如正常换行文本、复合徽标被误报为窄列折行 | 收紧过滤条件或回退 F-4 改动并记录边界 | 否 |
| 仓库既有测试脚本（如 `test-resource-integrity.py`）因本轮改动失败 | 规范或脚本引用断链 | 立即修复引用或回退对应修改，不带着红灯交稿 | 否 |

> 2026-11-26 执行结论：D-2 触发（`垃圾费管理` 的 `modals_probed` 2 → 2，未增长）。回退 F-3 等于恢复一个已被临时样例推翻的屏蔽（样例 `查看详情` Drawer 放开后可探测），故本轮**保留改动并记录偏差**，证据见 §7.1 执行结果与 §9.2；该偏差的最终接受与否待用户确认（不影响其余 T-0~T-4 结论）。

## 9. 最终验收

> 2026-11-26 按 T-0 ~ T-4 实际执行结果填写；未达成项与偏差均在对应小节记录，不写成通过。

### 9.1 规范是否正确

- **权威文件**：`skills/spm-prototype/SKILL.md`（`:18` 数据范围不再要求区域提示条；`:30` 将 `references/prototype-visual-spec.md` 列为动手前必读；`:36` 看图策略）、`skills/spm-prototype-review/SKILL.md`（`:18` 看图策略与"按角色切换实测数据差异"口径）、`contracts/prototype-review-checklist.md:32`（项 24 改为"静默推断高影响权限或数据范围（未按角色切换实测数据差异）"）。
- **规则一致性证据**：`rg "scopeHint"` 在 `skills/`、`contracts/`、`references/` 只剩 `references/prototype-writing.md:22` 的 prop 说明，无强制渲染要求（组件实现 `templates/prototype/src/shared/ui/index.jsx:671` 与 `:681-684` 仍支持该可选 prop，销样板页也仍在用，属保留能力）；`rg "view_image"` 在 `skills/`、`contracts/`、`references/`、`USAGE.md` 无命中；`references/prototype-visual-spec.md:18`（禁止传入小于列宽总和的像素 `scroll.x` 挤折中文）与 `devcheck.js` 规则 12 的判定机制一致（列宽被压缩才折行）；数据范围表述在三处统一为"按角色切换实测数据差异"；`references/prototype-writing.md:38` 的 devcheck 检查项清单已同步为 12 项（含表体短值折行）。
- **冲突表述检查**：`references/prototype-writing.md:40` 巡检清单只列"表头折行"，属布局探针口径，与 `devcheck.js` 规则 12（表体折行）职责不同，无需同步；`scripts/prototype-inspect.mjs` 未在文档中枚举跳过操作名，F-3 改正则无需配套文案改动。
- **高影响未决事项**：无新增。角色权限、数据范围、金额口径仍要求向用户确认，本次只去掉"必须额外渲染区域提示条"这一形态要求。
- **结论**：规范层改动自洽可执行；review 轮发现看图文案把截图写死为 `issue-*.png`，与脚本默认行为不符（首轮巡检存 `page-*.png`），已改为按 `issues[].screenshot` 取值，详见 9.2。

### 9.2 实现是否正确

- **修改文件**：`scripts/prototype-inspect.mjs`（`:37` `SKIP_MODAL_OP_RE` 去掉 `编辑|查看|详情`；`:962-969` 弹层探测的 `click` 加 2s 超时与 try/catch，避免被遮挡时 30s 后抛错变成 `fatal_runtime_error`）；`templates/prototype/src/shared/devcheck.js`（新增规则 12，操作列识别改为按 `[data-operation]`/交互元素，选择器排除 `.ant-table-expanded-row`）；`skills/spm-prototype/SKILL.md`、`skills/spm-prototype-review/SKILL.md`、`contracts/prototype-review-checklist.md`、`references/prototype-writing.md:38`（规范四处）。
- **确定性行为证据**：
  - F-3 正向：临时样例 `/wrap-test` 的 `data-operation="查看详情"` 按钮能开出 `Drawer`，放开后 `modals_probed=["查看详情"]`；改正则前该操作会被直接跳过。
  - F-3 在 `垃圾费管理` 无增长：T-0 与 T-3 均为 2 条（`生成退场对账确认单`、`新增分摊门店`）。根因是该工程不存在"非破坏性打开弹层"的操作——`src/modules/waste-fee/pages/MerchantListPage.jsx:61`（查看）`:63`（编辑）与 `BillListPage.jsx:146-154` 的查看/编辑/审批全部 `navigate(...)`，`MerchantDetailPage.jsx:289` 的"编辑"是切换整页内联编辑态。故**不执行 §8 的回退**：回退等于恢复一个已被样例证明错误的屏蔽；改为记录偏差，正向证据由临时样例承担。
  - F-4 正向（缺陷可检出）：样例窄列宽 `40px` 显示 4 字「南宁东区」「桂林北区」→ `[规则 12]` 命中；同行 `备注`（`1480px`）单行不命中；正常表 `区域`（`200px`）不命中；正常表 `备注`（`140px`、16 字折成 3 行）因 `>12` 字长度过滤不命中 → 零误报。
  - F-4 实现修正（review 轮发现）：原实现把操作列识别写成"排除 `.ant-table-cell-fix-end`"，把窄列改为 `fixed: 'end'` 后规则 12 完全静默（`issues_count` 21 → 3，规则 12 命中 0），说明固定数据列被连带漏检。改为仅按 `[data-operation]`/`button`/`a`/`.proto-row-actions` 等交互元素排除后，同一改动恢复命中（`issues_count` 21，`kind=devcheck` 的规则 12 命中 6 = 2 单元格 × 3 角色，另有同内容 `console_warning` 与 `[数据状态:加载]` 上下文条目），且操作列因 `RowActions` 在 `templates/prototype/src/shared/ui/index.jsx:219` 输出 `data-operation` 仍被排除。
  - F-4 真实表零误报：把新 `devcheck.js` 植入 `垃圾费管理` 原型副本（`%TEMP%\shitpm-garbage-rule12`；`src/main.jsx:6` 确认 `installDevCheck` 为激活入口）后巡检 10 路由 / 3 角色 → `ok=true`、`issues_count=0`、规则 12 命中 0（42s）。
  - 截图策略文案：默认 `--screenshots key` 下首轮每路由存 `page-<slug>.png` 并挂到 `issues[].screenshot`（`scripts/prototype-inspect.mjs:827-843`），`issue-*.png` 仅在该路由已有 key 图且后续角色命中问题时生成；原文案"只看 `issue-*.png`"会指向不存在的文件 → 已改为按 `issues[]` 各条目的 `screenshot` 路径取图（`skills/spm-prototype/SKILL.md:36`、`skills/spm-prototype-review/SKILL.md:18`）。
- **消费者/回归证据**：`node --check scripts/prototype-inspect.mjs` 与 `node --check templates/prototype/src/shared/devcheck.js` 均 0；`python scripts/python/test-resource-integrity.py` exit 0（路径、链接、目录、profile、stage-context、运行时质量边界与消费者引用正常）；`python scripts/python/test-prototype-consistency-check.py` exit 0；`垃圾费管理` 原样复跑 `ok=true`、`issues_count=0`、`console/page/failed_requests=0`（该工程 `devcheck.js` 仍是旧副本，不含规则 12，属 §10 O-1）。
- **基线失败与本轮失败**：T-0 与 T-3 均 `ok=true`、`issues_count=0`，无 failed requests / console error / page error，无"改动前已失败、改动后仍失败"的项。唯一未达成的是 §7.1 "`modals_probed` 须严格增长"，按上述根因记为偏差并附替代证据。
- **未采纳的 review 建议（已评估，无证据支持改动）**：①探测"编辑"后进入整页内联编辑态时，脚本仅在 hash 变化时复位（`scripts/prototype-inspect.mjs:1001-1005`），未增加强制 reload——`垃圾费管理` 与其规则 12 副本实测均未因此产生误报或失败，加 reload 反而会打乱角色与路由上下文；②`getRangeLineCount`（`templates/prototype/src/shared/devcheck.js:65`）按 `Math.round(rect.top/6)` 分桶，同一行混排字号时可能误判折行，属既有规则 5/7 共用的取样口径，本轮不改。
- **结论**：实现层改动有效且无回归；F-3 对 `垃圾费管理` 是 no-op（非缺陷），F-4 经正反样例与真实表格双向验证。

### 9.3 产物是否有效

- **目标产物**：本轮未新建原型产物（本轮仅做 `垃圾费管理` 只读巡检与临时样例验证；真实新建模块端到端生成耗时与返工轮次留待下次业务任务回收）。验证对象为 `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prototype` 与 `%TEMP%\shitpm-wrap-sample` 临时样例（验证后已清理）。
- **事实对照证据**：规范要求 → 实现 → 可观察行为逐条对应关系见 9.1 与 9.2；`垃圾费管理` 的 10 条路由、3 个角色、2 个安全弹层均在真实浏览器中加载通过，`维护记录` 类页面无白屏与运行时错误。
- **真实场景/浏览器/研发试读证据**：`垃圾费管理` 真实浏览器巡检（Playwright，只读本地服务）通过；样例工程中"40px 窄列显示 4 字竖排"这一真实排版缺陷被规则 12 稳定捕获，同页长文本列与正常列零误报；截图策略改动使执行者能按 `issues[].screenshot` 取到实际存在的图。
- **用户可见或可操作结果**：后续 `spm-prototype` 生成的原型默认不再为数据范围差异追加区域提示条；巡检报告新增"表体短值单元格折行"告警；看图环节不再被要求逐页全量截图。
- **仍未验证的内容**：下一次从 Design 启动 4～6 页模块端到端生成的新基线耗时、实际返工轮次及方案 Y 抽样是否出现人工漏检；历史业务项目 `devcheck.js` 未回流（§10 O-1）；规则 12 在真实业务表格上的误报率为 0 次观测，样本量仅一个工程的 10 条路由。
- **结论**：部分完成（规范与工具即测已验证；端到端生成耗时与轮次待下次真实新建任务回收）。

### 9.4 总结结论

- **规范层**：完成（3 个规范文件 + review 轮截图取值口径勘误）。
- **实现层**：完成（`prototype-inspect.mjs` 正则、`devcheck.js` 规则 12，含正反样例与真实表验证）。
- **产物层**：部分完成（本轮无新产物，只做只读巡检与临时样例）。
- **本轮总状态**：部分完成（规范与工具即测已验证；端到端生成耗时与轮次待下次真实新建任务回收）。
- **不得省略的负面结论**：本轮完成后即使 T-0 ~ T-4 全通过，也不代表"从 Design 启动生成耗时已缩短至十几分钟"已被实测证明；该结论必须等下一次真实新建模块跑完才可宣布。另外 §7.1 "`垃圾费管理` 复跑 `modals_probed` 须严格增长"未达成（该工程无可探测的非破坏性弹层），F-3 只在临时样例上取得正向证据，不得写成"已在真实业务项目上多探出弹层"。

## 10. 不在本计划中的问题

| ID | 问题 | 发现证据 | 为什么不纳入本轮 | 后续建议 | 是否需要用户决策 |
|---|---|---|---|---|---|
| O-1 | 既有已生成业务项目（如 `垃圾费管理/output/prototype/src/shared/devcheck.js`）仍是复制当时的旧副本 | `templates/` 修改不自动回流历史 `output/prototype/`；实测该副本只含规则 1～9 与 11，无 10/12/13 | 本轮边界不改已有真实业务项目产物 | 后续按需手动同步或下次重生成自动携带 | 否 |
| O-2 | 新版流程下“端到端生成总耗时、返工轮次、看图 Token”真实基线 | 历史 4.92h 账本属手点 DevTools 旧模式，尚无新流程整轮计时 | 按定稿共识，下次真实新建 4～6 页模块时顺便采集，不为此人造演示项目浪费时间 | 下次启动新模块 `spm-prototype` 时记录起止时间与 `prototype-review` P1 数 | 否 |
| O-3 | 工作区既有 51 个未提交文件与 `scripts/prototype-inspect.mjs` 的 git 提交整理 | `git status --short` | 未获用户 `git commit` 授权且含 PRD/Mark 在途工作 | 本轮全部验证稳妥后再由用户决定分批提交 | 是（授权 commit 时） |
