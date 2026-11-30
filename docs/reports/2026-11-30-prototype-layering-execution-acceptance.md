# 原型模板分层与灵动页面生成：执行验收报告

> 日期：2026-11-30
> 验收人：lead（独立复测，未参与执行）
> 对象：docs/plans/2026-11-30-prototype-template-layering-and-interface-design-plan.md 的执行结果与 `.tmp/prototype-layering-execution-log.md` 的声明
> 结论：**验收通过**。T-0～T-9 全部落地，D-1～D-4 均已决策（A）并有用户签收记录；独立复测全部通过；无 P0/P1/P2 问题，3 条 P3 记录性备注见文末。

## 验收方法

实测优先于自述：逐 T 项以当前文件内容与独立复跑为准，不采信执行日志的声明文字。执行日志本身只在两处用作旁证：D-1～D-4 的用户答复引文、T-9 签收引文（均为用户原话）。

## 逐项判定

| 项 | 判定 | 独立证据 |
| --- | --- | --- |
| T-0 基线 | 通过 | `.tmp/prototype-layering-baseline/` 存在 `git-diff.patch`（6.8MB）、`git-status.txt`、两份 inspect 日志、shots/ |
| T-1 三层规则 | 通过 | references/prototype-visual-spec.md:3-11 规则分层与判断归属；页签高度口径已收敛（:28 页签栏 40、页签项撑满，全仓 grep「页签项高 32」零命中）；contracts/prototype-review-checklist.md:5-13 分层判定口径 |
| T-2 灵动协议 | 通过 | page-types.md:3、:29-30 只给判别与组件组合；spm-prototype/SKILL.md:20 判断卡优先、:60 复制后删除 examples、不复制示例整页；visual-craft.md:5-12 判断卡四项；writing.md:18 同口径；spm-prototype-review/SKILL.md:30 ⑥ 页面设计判断证据专项 |
| T-3 官方侧栏 | 通过 | app-sidebar.jsx:17-21、:124-192 全部使用官方 SidebarMenu/Sub 组件；App.jsx:12、:124、:132 SidebarProvider + SidebarTrigger；`.tmp/prototype-layering-verify/t3-collapsed.png`、`t3-mobile-drawer.png` |
| T-4 页签公司规则 | 通过 | src/shared/tabs.js:2 MAX_TABS=8、:33 capTabs 淘汰最早非固定页签；App.jsx:49 blockedRoute 守卫（受限路由不写入页签）；自写等价单测 8/8 通过（见下） |
| T-5 状态色 token | 通过 | global.css:46-57 明色 + :101-112 暗色共 12 个 --status-* token；business.jsx:648-665、primitives/result.jsx:5-8 全部改用 token；emerald/amber/sky/red 残留仅 toast.jsx:78（官方 sonner 逐字代码，允许）；vendor/runtime.js 15:10 重建晚于全部源码改动 |
| T-6 示例隔离 | 通过 | templates/prototype/examples/ 完整独立工程（112 文件，含 index.html、vendor、mark、src）；模板 routes.jsx:8-10 仅剩 NotFound 空壳；README.md:21 与 routes.jsx:6 声明只读参考、生成后删除 |
| T-7 两页新样例 | 通过 | `.tmp/prototype-layering-sample/`：账单管理 + 账单详情两页，.design/JUDGMENT.md 两张判断卡完整（主任务/信息优先级/区块节奏/规则覆盖四项，明示未复制示例）；追加样例 `.tmp/prototype-rent-sample/` 为真实业务「租金清分」复刻，routes.jsx:8-9 注册租金账单 + 详情 |
| T-8 全量回归 | 通过 | 独立复测见下节，四目标全零问题 |
| T-9 人工签收 | 通过 | 执行日志记录用户原话签收（「可以了 T9先这样吧…」），符合 D-4 选 A 的口径 |

## 独立复测（验收当日重跑，非沿用执行方结果）

| 命令 | 结果 |
| --- | --- |
| `node scripts/prototype-inspect.mjs --prototype-dir templates/prototype` | routes []、issues []、failed_requests 0 |
| 同上 `templates/prototype/examples` | issues []、console_errors 0、failed_requests 0、8 页全部渲染 |
| 同上 `.tmp/prototype-layering-sample/output/prototype` | issues_count 0、console_errors 0 |
| 同上 `.tmp/prototype-rent-sample/output/prototype` | issues_count 0、console_errors 0 |
| `python scripts/python/prototype-consistency-check.py --project .tmp/prototype-rent-sample` | deterministic_conflicts 0 |
| 同上 `.tmp/prototype-layering-sample` | deterministic_conflicts 0 |
| capTabs 单测（自写，验 MAX_TABS/固定页保留/淘汰最早/keepKey/非数组安全） | 8/8 通过 |

另核对：primitives/chart.jsx:26-35 ResizeObserver 容器尺寸监听（页签隐藏后图表自恢复）；skills/spm-fix/SKILL.md 第 8 步补「视觉 token 变化时同步 system.md」；README.md / USAGE.md 已改 React 19 + shadcn/Radix 口径。

## P3 记录性备注

1. 执行日志声明的 T-4 产物（`t4-tabs-unit.mjs` 等三个临时脚本）已被清理、不在 `.tmp/prototype-layering-verify/`；行为已由本验收自写等价单测覆盖，无实质影响。
2. `.tmp/prototype-rent-sample/` 无 `.design/JUDGMENT.md`：该样例是用户中途追加的真实业务复刻（判断责任由真实 Design「模块设计/租金清分」承载），不属计划原定产物；计划 F-5 的判断卡判据由 layering-sample 的 JUDGMENT.md 满足。
3. 执行过程日志位于 `.tmp/prototype-layering-execution-log.md`（临时区）；本报告为其验收结论的长期落盘，`.tmp` 内容不承诺保留。

## 覆盖范围与未覆盖项

- 已覆盖：规范层 5 个文件的口径落地、实现层 4 处源码与 runtime 重建、产物层两个样例的结构与判断卡、确定性脚本全量复跑。
- 未覆盖：T-3/T-7 截图的逐像素观感复核——该项由用户在 T-9 人工签收（D-4 选 A 的设计意图即如此），本验收不重复机器自评。
