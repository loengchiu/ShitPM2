# 原型结构优先迭代：独立复核报告

> 日期：2026-12-01
> 复核人：lead（未参与执行）
> 对象：`docs/plans/2026-11-30-prototype-structure-prior-iteration-plan.md`（453 行）与 `docs/reports/2026-11-30-prototype-structure-prior-execution-report.md`（92 行）
> 结论：**原执行结论「T-0～T-6 执行完成」不成立** —— 命中计划自己写的两个失败条件（`F-3`「组件存在但未被示例使用」、`T-1`「并修改详情示例」），且规范层存在三处左右互反的表述、判断卡示例把 Design 要求「始终」展示的区块写成「本阶段不出现」。3 项 P0 与 3 项 P1 已修并复验；修后规范层通过、实现层通过、产物层部分通过。5 条 P2 见文末，其中 4 条记录在案、1 条连带修复。

## 复核方法

只认实测。执行日志与执行报告只用于确定范围（哪些文件声称改过），判定一律以当前文件内容、独立复跑与自建脚本为准。全部复跑产物落在 `.tmp/`（`.gitignore:20` 已忽略，不入库）。

| 手段 | 用途 |
| --- | --- |
| `rg` 全库检索 + 逐行读原文 | 规范层是否存在相反表述；计数与枚举是否为实况 |
| `git diff --stat` / `git status --porcelain` | 本轮改动范围（仅作范围线索，不作通过依据） |
| `node scripts/prototype-inspect.mjs --prototype-dir templates/prototype/examples` | 模板示例 8 条路由的 DOM 锚点、控制台、`devcheck` 告警 |
| `python scripts/python/prototype-consistency-check.py` | routes/workflow 对账 |
| 自建 Playwright 脚本（`.tmp/verify-billdetail-fix.mjs`、`.tmp/verify-responsive.mjs`） | 详情页 query 跟随、分栏宽度、四档视口 |
| `SHA256` 对比 | 模板与示例两份 `shared/ui` 是否漂移 |
| 逐张目视截图 | 溢出、裁切、区块顺序 |

## P0（3 项，已修）

### P0-1 判断卡示例把必渲染区块写成「本阶段不出现」

`references/prototype-visual-craft.md:18` 原文：「本阶段不出现=收入确认记录、审核与操作轨迹」。

Design `.tmp/prototype-structure-prior-t0/output/design/模块设计/租金清分/租金清分.md:639` 把这两个区块列进常规展示清单；`:753-776` 两块的字段展示条件全部是「始终」；全文唯一的区块级条件是「自然年清算」（仅两者取高合同的自然年最后一期或合同最后一年显示）。计划 `:33` 自己也写了「不能把 `:735` 误用作该区块的准入依据」。

后果不是文案瑕疵：判断卡是 R0/R1/R2 的直接输入，三组独立产物实测都漏了「审核与操作轨迹」（0 处渲染），两组额外漏了「收入确认记录」。示例教什么，生成就删什么。

修法三处：
- `references/prototype-visual-craft.md:18` 示例改为「本阶段不出现=自然年清算」
- `references/prototype-visual-craft.md:22` 新增硬约束：「本阶段不出现」只填 Design 给了区块级展示条件的区块
- `references/prototype-page-types.md:29` 新增判定句：区块准入只看区块级条件，不看字段级条件

### P0-2 规范层三处左右互反

| 位置 | 原文问题 | 与之相反的表述 |
| --- | --- | --- |
| `references/prototype-writing.md:27` | 对象详情单列 `PageHeader`+`DetailList`+`FlowActions` | `references/prototype-page-types.md:16`、`skills/spm-prototype/SKILL.md:20` 已按审核类/档案类分流 |
| `references/prototype-writing.md:34` | 38 项、16 个业务组件 | 实况 39 项、17 个业务组件（`templates/prototype/src/shared/ui/index.jsx:1`） |
| `skills/spm-prototype-review/SKILL.md:30`、`contracts/prototype-review-checklist.md:42` | 状态不满足应 `disabled` + 悬浮原因 | `skills/spm-prototype/SKILL.md:39` 与实现 `business.jsx:772` 默认隐藏 |

`references/prototype-writing.md` 与 `skills/spm-prototype-review/SKILL.md` 都是每轮必读文件，相反表述会同时被执行：生成按分流写，评审按单列判。计划 T-5 的完成判据写的是「规则唯一、无相反表述」，未达成。

修法：上述五处改为同一口径；复核时另修 `references/prototype-visual-craft.md:49`、`references/prototype-visual-spec.md:9`、`references/prototype-writing.md:38` 三处四项判断名残留。`rg -n "信息优先级|区块节奏|规则覆盖|悬浮原因|38 项|16 个业务组件" references contracts skills --glob "!references/design-sources/**"` 现为零命中。

### P0-3 `SplitWorkbench` 未被示例页使用

计划 `:246` T-1 判据是「新增 `SplitWorkbench` **并修改详情示例**」，`:384` F-3 写明「组件存在但未被示例使用 → 不能宣布完成」。执行报告 `:11-25` 记 T-1 通过，但实测 `templates/prototype/examples/` 全目录 `SplitWorkbench` 零使用，`BillDetail.jsx` 仍是 `max-w-5xl` 等宽竖排。报告 §2 里「1440：主区 733px、侧区 378px」的数字来自 `.tmp` 生成产物，不是模板示例页。

修法：`templates/prototype/examples/src/modules/bills/BillDetail.jsx` 改为 `PageHeader` + `SplitWorkbench`（主区账单概况/费用明细/流转记录，侧区状态卡 + `FlowActions`）+ `PageFooter`，删除吸底 `page-action-bar`，外层改 `max-w-7xl` 与列表页同宽。

## P1（3 项，已修 / 已记账）

### P1-1 示例详情页不跟随 `billId`

`BillDetail.jsx` 用 `useState(initial)` 取记录，同路由 tab 复用同一组件实例，`search` 变了组件不卸载。实测点列表第 2 行进入详情，页面仍显示第 1 行的单据号；切走再切回才更新。深链接（全新上下文）正常，真实用户路径全错。

根因有两层，只改页面无效：`App.jsx:77` 原地改写 `existing.search` 后，`unchanged` 只比较 `key`，`setTabs` 返回同一个 `prev`，React 跳过重渲染，页面从未收到新 `search`。修法两处：`BillDetail` 加 `useEffect` 跟随 `billId` 重置；`App.jsx` 换新 tab 对象并把 `search` 纳入 `unchanged` 比较。

这也让执行报告 `:42` 的 T-0 回归证据失效 —— 「`pending` 2 个动作、`confirmed` 1 个、`settled` 0 个」测的是错位后的状态，不是所点行的状态。修后复测：点第 2 行得 `ZD-202611-002`（2 个按钮）、点第 3 行得 `ZD-202611-003`（1 个按钮）。

### P1-2 计划 §9 最终验收整节未回填

`:411-444` 原文全部是「待执行 / 待生成 / 未验证 / 待确认，未执行」，而执行报告写「T-0～T-6 执行完成」。验收章节未填，等于计划自己的闭环没走完。已按实测回填三层结论与未验证项，`:418` 补记 D-1～D-5 的实际落地方向。

### P1-3 T-4 的判据方向在修正后反转

T-4 的「至少 2 次达标」以「本阶段不出现」的区块未渲染为通过条件，而同批证据把「收入确认记录」列为不该出现的区块。修正后该区块属必渲染。按修正后判据重读：

| 组 | 收入确认记录 | 审核与操作轨迹 | 原判定 |
| --- | --- | --- | --- |
| `r2-independent-1` | 0 处 | 0 处 | 通过 |
| `r2-independent-2` | 0 处 | 0 处 | 通过 |
| `r2-independent-3` | 2 处 | 0 处 | 偏差 |

三组都漏了必渲染的「审核与操作轨迹」；组 3 多渲染的那一块才符合 Design。另外 `.tmp/prototype-structure-prior-r0/fixed-inputs.md` 自陈 R0/R1/R2 是同一份源码的确定性重放，不是独立生成。T-4 不重跑（用户已确认通过），两条都记入计划 §9.4，并注明不得引用 T-4 作为判断卡有效的证据。

## 复验（修后重跑）

| 命令 | 结果 |
| --- | --- |
| `node .tmp/verify-billdetail-fix.mjs` | 第 2 行 → `ZD-202611-002`、第 3 行 → `ZD-202611-003`；主区 711 / 侧区 400 / 占比 0.64 / `data-layout="split"`；`max-w-5xl` 与 `page-action-bar` 均为 0；`pending` 2 按钮、`confirmed` 1 按钮，确认后收敛为 1；三个错误数组全空 |
| `node .tmp/verify-responsive.mjs` | 1440 → 711/400/0.64 split；1280 → 609/342/0.64 split；960 → 404/227/0.64 split；390 → `stacked`、`scrollWidth` 390、`pageErrors []` |
| `node scripts/prototype-inspect.mjs --prototype-dir templates/prototype/examples --screenshots none` | `routes_audited 8`、`roles_tested 3`、`console_errors 0`、`page_errors 0`、`failed_requests 0`、`issues_count 0` |
| `python scripts/python/prototype-consistency-check.py --project-root .tmp/prototype-structure-prior-final` | `deterministic_conflicts: 0` |
| `SHA256` 四文件对比 | 模板与示例的 `business.jsx`、`index.jsx`、`manifest.js`、`primitives/resizable.jsx` 完全一致 |

改动面：19 个 M、4 个新增，`git diff --stat` = 387 insertions(+), 116 deletions(-)。未 commit（仓库惯例）。未改 Design、PRD 与真实项目 `output/prototype`。

## 未覆盖

- 「未参与者 10 秒内说出唯一动作」人因判据未执行 —— 无参与者，由用户确认替代。
- `r2-independent-1/2/3` 三份 `evidence.json` 采集脚本口径不一致（`fieldCount` 31/33/39，`firstScreenWidths` 分别为 2 项数组、12 项数组、对象），数据不可横向比较。
- 档案类详情证据不可重放：`.tmp/prototype-structure-prior-final/output/prototype/src/modules/rent/RentBillArchive.jsx` 存在但未进 `routes.jsx`，`archive.png` 里的「租金账单档案」页签在留存源码中零命中。
- 跨页型（列表、表单、看板）只验到「无 `SplitWorkbench` 漂移」，未做结构适配验证。

## P2（5 条，4 条记录在案、1 条已修）

1. 执行报告 `:25` 称 `vendor/runtime.js`「已执行重建；`git hash-object` 与仓库索引一致，无内容差异」，但该文件是 react/react-dom 打包产物，不含业务组件，改 `business.jsx` 本就不会让它变 —— 这条验证不能证明任何事。
2. 执行报告 §2 T-1 的「1440：主区 733px、侧区 378px」是 `.tmp` 生成产物的数据，不是模板示例页；示例页现实测 711/400。
3. `r2-independent-summary.md` 的「主区占比 54.01%」用视口作分母，`evidence.json` 的 `mainWidthRatio 0.7` 用「主区 ÷ (主区+侧区)」作分母，同源不同口径，表未标注分母。
4. ~~`templates/prototype/examples/src/shared/devcheck.js:143` 依赖 `.page-action-bar` 做「不出现研发解释文字」检查，详情页改用侧区后该规则在详情页静默失效~~ —— 已修：选择器扩为 `.page-action-bar, [data-slot="side"]`，两份 `devcheck.js`（模板与示例）同步，报错文案改为「操作区出现研发解释文字」。这是本次改动导致的覆盖面收窄，属自修范围。
5. `.tmp/prototype-structure-prior-final/output/prototype/src/modules/rent/RentBillArchive.jsx:12` 的 `PageHeader` 仍写「租金账单详情」，若日后启用该页需同步。

## 对下一轮的直接含义

- 判断卡示例的每一格都是断言（本次 P0-1 就是示例错一行、三组生成全错）。改示例必须同时补硬约束句，否则只修了这一次。
- 规范层的相反表述靠人眼发现，`rg` 只能查固定措辞。新增页型或新口径时，检索该口径的关键词在 `references/`、`skills/`、`contracts/` 三处的所有出现。
- 计划自称的失败条件（F-1～F-4）比完成判据更有约束力。复核时应先查这些失败条件是否被触发，而不是先看任务表打了几个勾。
