# 2.2.0 执行报告：Figma 三层视觉指南 + 生成前 DESIGN.md 驱动 + 三场景原生轻原型重构

> 版本号：2.2.0
> 日期：2026-12-08
> 状态：已完成
> 分支：`prototype-shadcn`（基线 HEAD `f33e6e7`；未提交、未推送）
> 计划：[plan-2.2.0.md](./plan-2.2.0.md)
> 迭代说明：[iteration-note-2.2.0.md](./iteration-note-2.2.0.md)
> 版本历史：[version-history.md](../version-history.md)

## 1. 总状态

| 层 | 结论 | 说明 |
|---|---|---|
| 规范层 | 通过 | 12 份三层指南、2 份体验模板、5 份契约、Schema 与 8 个 Skill 口径一致；资源完整性与上下文装载测试通过 |
| 实现层 | 通过 | 15 个 `test-*.py` 全部退出码 0；新增 `test-native-prototype.py` 7 组自含用例通过；`py_compile` 与 `node --check` 通过 |
| 产物层 | 通过 | 三场景夹具三脚本退出码 0；连续两次巡检退出码 0、console 零 `SyntaxError`、`visual` 最大差异 0.00%；浏览器实测 53/53 通过 |
| 总状态 | 已完成 | 无本轮新增失败；未跑全量 LLM 业务项目实测 |

## 2. 规范层验收

| 判据 | 结论 | 证据 |
|---|---|---|
| 12 份 `references/guidelines/**` 指南存在，每条规则按「情境 → 做什么 → 避免什么 → 为什么」写 | 通过 | `D:/work/tmp/shitpm-v2-2.2.0-exec/guidelines-markers.txt`；`Guidelines.md` 只做路由与裁决，具体判据在唯一短卡 |
| 两份体验模板固定 `DESIGN.md` 生成前风格输入与 `### 页面布局：<页面名>` | 通过 | `templates/design-experience-design-md.md`、`templates/design-experience-layout.md` |
| `context-loading.manifest.json` 的 `prototype` writing/review、11 张短卡与 `design-experience` pack 可装载 | 通过 | `test-context-loading.py` 退出 0；`context-pack-*.log` |
| `design-set.py` 的 `guide`/`GUI`/`experience` 强类型隔离 | 通过 | `test-design-set.py` 29 项通过；混改 `--semantic experience` 退出码 2、PRD 拒 `GUI`、Prototype 漏登 guide 失败 |
| `design-index.py` 非阻断 `experience` 汇总且不破坏既有 `summary` | 通过 | `test-design-index.py` 32 项通过 |
| 活动规范、契约与 Skill 旧词 0 命中 | 通过 | `old-word-scan.txt`；`docs/archive/` 与历史目录排除 |
| D-1～D-5 高影响决策全部拍板并落盘 | 通过 | `plan-2.2.0.md` 第 5 节全部标为「已决策：A（主人 2026-12-08 确认）」 |
| 检查脚本只读、无 `--fix` 或自动写产品文件入口 | 通过 | `test-shitpm-regression.py` 保留工具清单；三个检查脚本无写产品文件分支 |

## 3. 实现层验收

### 3.1 T-4 修改文件

| 文件 | 改动 |
|---|---|
| `scripts/python/prototype-consistency-check.py` | 原生 `route.page`/`src/pages/` 映射；模板字符串五类锚点提取与 `${...}` 跳过；同 `[data-mark-scope]` 唯一性；`data-page` 与 `src/ui/` 禁锚点；旧 2.1.x 项目退出码 2；新增低误报 `missing_page_anchor` |
| `scripts/python/prototype-mark-notes.py` | `.js/.mjs/.html` 扫描；`title → route.page → src/pages/<page>.js` 映射；未归属条目来源链接指向页面模块 |
| `scripts/prototype-inspect.mjs` | 删除 Babel；`#app`；语义属性；真实流式区块间距；页脚/操作栏/弹层/角色切换检测；5 项分模式 `visual`（中位间距、顶层面框并集、canvas 亮度百分比）；`page.evaluate()` 无 `:visible` |
| `templates/prototype/src/base.css` | 增加 `.proto-page-body > * + *` 垂直节奏，修复真实流式区块检测发现的 0px 间距 |
| `templates/prototype/src/base.css` | 补充 `.chart-layout` 非对称双栏与 1120px 单栏、`.band + .band` 20px 间距、`.kpi-cell`/`.section-tag`/驾驶舱头部等共享版面类 |
| `templates/prototype/src/ui/icons.js` | 新增 41 个统一线框内联 SVG 图标，导出 `icon(name, { size, className })` 与 `ICON_NAMES`；零 CDN、无业务锚点 |
| `templates/prototype/src/shell.js` | 导航、品牌、系统切换、返回后台与角色切换接入 `icon()`；保留全部既有契约属性 |
| `templates/prototype/tokens.css` | 默认字体改为 LXGW Neo XiHei Screen Full 优先，回退思源黑体与微软雅黑，数字同族并保留 `tabular-nums`；移除 DIN Alternate / Bahnschrift |
| `scripts/python/test-native-prototype.py` | 重写为 7 组自含测试，全部夹具在临时目录内动态构建 |
| `scripts/python/test-prototype-mark-notes.py` | 13 个用例（含未归属条目来源链接指向页面模块） |
| `scripts/python/test-modeling-defects.py` | `.jsx` 夹具改为 `routes.js` |
| `scripts/python/test-design-index.py` | 夹具改为 `pages/order.js` + `routes.js`；补 guide 重编译用例 |
| `scripts/python/test-shitpm-regression.py` | `RETIRED_DOCS` 增补归档文件；`DIRECT_REGRESSION_SCRIPTS` 增 `test-native-prototype.py`；修正 `prototype-inspect.mjs` 路径 |

### 3.2 确定性测试

原始汇总：`D:/work/tmp/shitpm-v2-2.2.0-exec/batch3-all-15-tests.txt`。

| 测试 | 退出码 | 结果 |
|---|---:|---|
| `test-anti-hallucination.py` | 0 | 通过 |
| `test-context-loading.py` | 0 | 通过 |
| `test-context-runtime.py` | 0 | 通过 |
| `test-design-index.py` | 0 | 32 项通过 |
| `test-design-set.py` | 0 | 29 项通过 |
| `test-modeling-defects.py` | 0 | 29 项通过 |
| `test-native-prototype.py` | 0 | 7 组通过 |
| `test-phase7-scenarios.py` | 0 | 通过 |
| `test-prd-consistency-semantics.py` | 0 | 通过 |
| `test-prd-simplification.py` | 0 | 通过 |
| `test-prd-style-lint.py` | 0 | 通过 |
| `test-prototype-consistency-check.py` | 0 | 12 个用例通过 |
| `test-prototype-mark-notes.py` | 0 | 13 个用例通过 |
| `test-resource-integrity.py` | 0 | 通过 |
| `test-shitpm-regression.py` | 0 | 4 个回归层用例通过，直接测试脚本 5 个 |

汇总：15/15 退出码 0，无 skip、无降级断言。

### 3.3 缺陷注入

`test-native-prototype.py` 的 7 组用例覆盖：

| 类别 | 注入项 | 结果 |
|---|---|---|
| 静态一致性 | 同 `[data-mark-scope]` 重复锚点、业务页手写 `data-page`、`src/ui/` 输出业务锚点、Design 页面声明字段/操作但页面模块零锚点 | 分别命中 `duplicate_anchor_in_scope`、`manual_data_page`、`ui_dom_anchor`、`missing_page_anchor` |
| 路由与流程 | 未登记页面、未知状态、未知操作、未知前置状态键、旧 `routes.jsx` + `vendor/runtime.js` | 分别命中 `unregistered_route`、`unknown_workflow_state`、`unknown_workflow_operation`、`unknown_workflow_transition_state`；旧项目退出码 2 且含 `2.1.x` |
| 合法边界 | 跨 `[data-mark-scope]` 同名字段、48px 间距、非对称左右分栏、绝对定位浮层 | 退出码 0，不报 `abnormal_block_gap` |
| 间距阈值 | 65px、52px | 65px 进 `issues`；52px 只进 `visual.block_gap`，退出码 0 |
| 页面缺陷 | 横向溢出、删除 `data-role-switch`、页脚压住内容、同一 `[data-action-bar]` 两个按钮错行、弹层内容横向溢出 | 分别命中 `devcheck` 横向溢出、`role_switch_missing`、`footer_overlap`、`action_bar_misaligned`、`modal_horizontal_overflow` |
| `devcheck.js` 正向注入 | 2 个主按钮、1 个空字段、1 个空值、1 段研发解释文字 | 各报 1 条：`有 2 个主按钮`、`1 个表单控件缺少 data-field`、`1 个字段为空字符串`、`1 个操作区出现研发解释文字` |
| 页签 | 刷新后 `sessionStorage` 恢复、第 9 个淘汰最早非固定且非当前页签 | 恢复 8 个页签；`/tab-1` 被淘汰，`/home` 与 `/tab-8` 保留 |
| 图表体积 | 无图表副本 | `assets/echarts.min.js` 不存在 |

### 3.4 静态夹具三脚本

在 `D:/work/tmp/shitpm-v2-2.2.0-exec/fixture-native/` 上：

| 命令 | 退出码 | 结果 |
|---|---:|---|
| `python scripts/python/prototype-consistency-check.py --project-root ...` | 0 | `deterministic_conflicts = 0` |
| `python scripts/python/prototype-mark-notes.py ... --write` | 0 | 生成 `mark/notes.md`；未归属条目为 0，`notes.todo.md` 已清理 |
| `node scripts/prototype-inspect.mjs --project-root ... --screenshots none`（第 1 次） | 0 | `issues_count = 0`，`console_errors = 0` |
| 同一命令（第 2 次） | 0 | `issues_count = 0`，`console_errors = 0` |

两次 JSON：`inspect-run1.json`、`inspect-run2.json`。同一页面的 `visual` 数值最大差异为 **0.00%**，低于 5% 上限；两份输出均无 `SyntaxError`。

### 3.5 基线失败与本轮失败

- T-0 基线 `baseline-tests.txt`：14 个既有测试退出码全部为 0。
- 本轮最终 15 个测试全部退出码 0；没有把基线失败写成新增失败，也没有用 skip 换绿。
- `test-shitpm-regression.py` 的 `prototype-inspect.mjs` 路径错误属于 T-4 发现并修复的真实缺陷，不是放宽断言。

### 3.6 2026-12-08 预览反馈补充

| 项 | 结果 |
|---|---|
| 模板规模 | `templates/prototype/` 25 个文件、144,695 字节（原记录 24 个文件、133,060 字节） |
| 图标库 | `src/ui/icons.js` 41 个图标；夹具 5 个菜单渲染 5 个不同导航图标，品牌、系统切换、返回后台与角色切换图标均存在 |
| 字体栈 | 浏览器计算值为 `"LXGW Neo XiHei Screen Full", "LXGW Neo XiHei Screen", "LXGW Neo XiHei", "Source Han Sans SC", ...`；数字字体同族并保留 `font-variant-numeric: tabular-nums` |
| BI 间距 | `.chart-layout` 在 1440×900 下为双栏 `833.953px / 538.047px`、间距 20px；相邻 `.band + .band` 实测 20px；1100px 宽切为单栏且保持 20px |
| 回归 | `test-resource-integrity.py`、`test-context-loading.py`、`test-native-prototype.py`、`test-shitpm-regression.py` 全部退出 0；夹具一致性检查 `deterministic_conflicts = 0`；巡检 11 条路由、`issues_count = 0`、`console_errors = 0` |

## 4. 产物层验收

### 4.1 三场景夹具

- 路径：`D:/work/tmp/shitpm-v2-2.2.0-exec/fixture-native/`
- 场景：
  - 操作型中后台：订单审核工作台，含筛选、列表、审核弹窗、状态流转、角色权限与脏表单离页守卫。
  - 分析型报表：经营分析报表，含顶部多维筛选、指标卡、离线折线/柱状图与联动明细。
  - 态势型驾驶舱：运营指挥驾驶舱，无侧栏全屏、`data-mode="cockpit"` 深色覆写、大指标、非对称图表网格与绝对定位浮层。
- `DESIGN.md`、`页面布局方案.md` 与三页的配色、表面阶梯、字号、图表色板、非对称配比逐项对照通过。
- T-4 补记：驾驶舱头部与态势指标补齐 6 个 `data-field` 锚点，并用 `missing_page_anchor` 复查；`base.css` 增加顶层区块垂直节奏后，巡检不再出现 0px 间距误报。

### 4.2 浏览器实测

来源：批次 2 报告、`browser-result.json`、`screens/`。

- 1440×900，逐路由、逐角色、逐 `<dialog>` 弹层共 53 项检查，53 通过、0 失败。
- console error：0；console warning：8 条，均为 Mark 对隐藏页签或已关闭弹层内条目的「当前未命中可见 DOM」提示，属预期提示。
- `devcheck.js` 零告警：订单页、弹窗、BI、驾驶舱、无图表夹具均通过。
- 离线 ECharts 请求命中 `http://127.0.0.1:4173/assets/echarts.min.js`（200 OK）；Network 共 159 个请求，全部落在本地，零外部 CDN。
- 浅色 BI 图表色板与 `tokens.css` 的 `--chart-1..8` 完全一致；深色驾驶舱读取 `[data-mode="cockpit"]` 覆写变量。
- 页签：`data-tab-path` 保留 query；最多 8 个；第 9 个淘汰最早非固定且非当前页签；刷新后 `sessionStorage` 恢复 8 个。
- Mark：有/无 `notes.md` 双态、`<input>` 锚点、`<dialog>` 遮罩、跨区块第 4 段消歧、隐藏/展示标签均正常。
- `file://` 直接打开显示中文指引「这个原型不能直接双击打开」，指向本地预览工具。
- 无图表副本不含 `assets/echarts.min.js`，页面与 devcheck 正常。

### 4.3 截图

目录：`D:/work/tmp/shitpm-v2-2.2.0-exec/screens/`，全部 1440×900。

| 文件 | 内容 |
|---|---|
| `01-orders-main.png` | 订单审核工作台主屏 |
| `02-bi-main.png` | 经营分析报表主屏 |
| `03-cockpit-main.png` | 运营指挥驾驶舱主屏 |
| `04-orders-dialog.png` | 审核订单弹窗与弹窗内 Mark 角标 |
| `05-mark-visible.png` | Mark 有标注 |
| `06-mark-panel.png` | Mark 备注面板展开 |
| `07-mark-hidden.png` | Mark 隐藏标签 |
| `08-mark-no-notes.png` | 无 `notes.md` |
| `09-tabs.png` | 8 页签上限状态 |
| `10-role-403.png` | 普通操作员直达驾驶舱 403 |
| `11-file-warning.png` | `file://` 直接打开中文提示 |

## 5. 负面边界声明

1. **未跑真实业务项目全量 LLM 实测**。本轮结论只证明规范、确定性脚本、缺陷注入、本地三场景夹具与浏览器巡检按预期工作，不能证明真实业务项目的业务事实、权限、状态机与跨模块口径没有错误。
2. **未验收移动端与窄屏**。本轮分辨率锁定桌面 1440×900 与驾驶舱 16:9 宽屏。
3. **未实际发布到 Cloudflare Pages**。只保留并验证本地上传入口，不执行外部发布。
4. **`visual` 不是审美合格证**。它只提供确定性几何、间距与色彩测量数据，不替代人工主观视觉验收。
5. **三场景夹具是静态样例**。通过静态夹具不等于真实业务项目已验证；真实项目仍需按 Design 事实闭包与 PRD 验收。

## 6. 证据索引

目录：`D:/work/tmp/shitpm-v2-2.2.0-exec/`

| 文件 | 用途 |
|---|---|
| `batch1-report.md` / `batch2-report.md` | T-0/T-1/T-2 与 T-3 执行记录 |
| `batch3-all-15-tests.txt` | 15 个 `test-*.py` 原始输出与退出码 |
| `inspect-run1.json` / `inspect-run2.json` | 连续两次巡检完整 JSON |
| `inspect-preview-feedback.json` | 2026-12-08 预览反馈补充巡检 JSON（11 条路由，issues 0，console 0） |
| `feedback-home.png` / `feedback-reports.png` / `feedback-orders.png` / `feedback-cockpit.png` | 图标、字体与 BI 间距修复后的 1440×900 预览截图 |
| `browser-result.json` | 53 项浏览器检查、console、Network、MIME、无图表结果 |
| `screens/` | 11 张正式截图 |
| `guidelines-markers.txt` | 12 份指南 marker 与 manifest 对照 |
| `old-word-scan.txt` | 活动目录旧词扫描 |
| `baseline-tests.txt` / `baseline-git-status.txt` | T-0 基线与工作区快照 |
| `context-pack-*.log` | 三个原型 pack 的 dry-run 输出 |
| `mime-headers.txt` / `echarts-headers.txt` | `.js`/`.mjs` 与离线 ECharts 响应头 |

## 7. 边界核对

- 未执行 `git add`、`git commit`、`git push`。
- 未修改 `D:/work/ShitPM-v3`。
- 未启动嵌套 worker 或子代理。
- 三个检查脚本无 `--fix`、无自动写产品文件入口。
- 仓库内未新增本次执行临时文件；所有日志、截图与夹具均在 `D:/work/tmp/shitpm-v2-2.2.0-exec/`。
