---
name: spm-prototype
description: "Prototype 生成与修改：根据 Design 事实闭包创建或更新零构建纯原生交互原型。触发于生成原型或修改原型；不用于独立审查原型（使用 spm-prototype-review）。"
---

## 运行前提

从系统 prompt 读取 `ShitPM bundle root:`，记为 `$BUNDLE`。项目文件使用当前项目根目录；规则、模板和脚本使用 `$BUNDLE/`。

原型采用零构建纯原生 ES 模块模板：零 React、零 Babel、零 Tailwind、零 `vendor/`、零 `.jsx`、零外部 CDN。基础模板不默认携带图表库，只有 BI 或驾驶舱页面需要交互图表时才按需复制离线 ECharts。

## 输入与装载

1. 运行 `python $BUNDLE/scripts/python/stage-context.py --project-root .`，确认没有进行中的 Design 事务。
2. 读取设计地图、设计集清单与目标模块 Design；PRD 只作冲突参考。
3. 必须读取 `output/design/体验指南/DESIGN.md` 与 `页面布局方案.md`。`DESIGN.md` 是生成前唯一风格输入，`tokens.css` 只是它的落地变量，不另造第二套风格源。
4. 用 `python $BUNDLE/scripts/python/context-pack.py --stage prototype --pass writing [--card ...] --dry-run` 检查按需装载；每页只装 2–4 张短卡，不整目录通读。
5. 修改已有原型时同时读取现有 `output/prototype/` 与 `prototype-feedback.md`。

## 工程边界

- 首次生成复制 `$BUNDLE/templates/prototype/` 到 `output/prototype/`。非空且缺 `index.html` 或 `src/` 时停止确认。
- 业务页面写在 `src/pages/<页面名>.js`，在 `src/routes.js` 的 `pages` 映射与路由表登记。
- 页面模块导出 `mount(root, ctx)`；需要随 query 更新时导出 `update(root, ctx)`；需要重新显示后调图表尺寸时导出 `activate(root, ctx)`。
- `src/app.js` 是 `data-page`、`data-primary`、`data-mode` 的唯一输出点。页面模块不得手写 `data-page`。
- 页面手写 `data-field`、`data-operation`、`data-state`、`data-mark-scope`；`src/ui/` 不得输出四类业务锚点。
- 同一 `[data-mark-scope]` 内同类交互锚点及 `<th>`/`<dt>` 表头锚点不重复；跨区块允许同名；表格 `<td>` 与行内操作允许循环重复。
- 业务弹层只用原生 `<dialog role="dialog">`，同时具备 `[data-dialog-title]`、`[data-dialog-close]`、`[data-dialog-footer]`。

## 页面写作

1. 先按 `页面布局方案.md` 写出分区、唯一焦点与动线，再写 HTML；不先挑组件。
2. 四种壳层由路由 `shell` 选择：`sidebar`、`topbar-switch-sidebar`、`topbar`、`cockpit`。
3. 一级页标题按 D-4 = A：`sidebar` 与 `topbar-switch-sidebar` 禁止主标题、副标题与返回按钮；`topbar` 与 `cockpit` 应提供标题头；内页有标题和返回。
4. 三种界面模式由路由 `mode` 选择：`operate`、`bi`、`cockpit`。同一工程可混用浅色操作页与深色驾驶舱页。
5. 页签最多 8 个；刷新用 `sessionStorage` 恢复；第 9 个淘汰最早非固定且非当前页签；非激活页用 `[hidden]` 保留状态。
6. 脏表单用 `ctx.setLeaveChecker(fn)` 注册；切换 Hash、页签、角色前必须弹原生确认 `<dialog>`；保存或放弃后清除 checker。
7. 权限外菜单与按钮直接隐藏，不渲染禁用态；受限路由显示 `[data-result="403"]`，未知路由显示 `[data-result="404"]`。
8. `src/workflow.js` 保持 `{ key: { label, states, actions } }`；流转动作走 `runAction()`。`confirm !== false` 时由系统弹确认；`confirm: false` 由自定义弹窗接管，成功后调用 `notify(successMessage, 'success')`。
9. 可见业务按钮必须有可观察结果（弹层、校验、状态变化、列表变化、跳转或提示）；做不出结果就删掉。
10. 页面文案面向真实业务用户，不写计算公式、触发时机、后台说明、解释性括号或未定义 CSS 变量。

## 三场景与图表

- 操作型：筛选 + 批量动作 + 表格/详情 + 状态动作；首屏保留一个主任务焦点。
- 分析型 BI：顶置多维联动筛选 + KPI 卡矩阵 + 主图辅图非对称 + 联动明细表。
- 态势型驾驶舱：`shell: "cockpit"` + `data-mode="cockpit"` + 大 KPI 焦点 + 非对称多图网格 + 绝对定位浮层 + 返回后台。
- 迷你趋势、进度、徽标用 `src/charts.js` 的零依赖内联 SVG。
- BI/驾驶舱交互图按需复制 `$BUNDLE/templates/prototype-addons/charts/{echarts.min.js,LICENSE,NOTICE}` 到 `output/prototype/assets/`，再由 `src/charts.js` 用 `new URL('../assets/echarts.min.js', import.meta.url)` 注入并读取 `globalThis.echarts`。
- 图表主题自动读 `tokens.css` 的 `--chart-1..8`、`--text-*`、`--surface-*`、`--border-*`；`[data-mode="cockpit"]` 自动读深色覆写值。页面不写死颜色。

## 交付验收

1. 运行一致性检查 `python $BUNDLE/scripts/python/prototype-consistency-check.py --project-root .`；冲突先修，不把脚本退出 0 当作业务语义通过。
2. 运行巡检 `node $BUNDLE/scripts/prototype-inspect.mjs --project-root .`；把 `issues` 与 `visual` 只读测量分开看。
3. 通过 `output/prototype/原型工具.bat` 的 `1. 本地预览` 打开，禁止直接 `file://`；遍历全部路由、角色、关键弹层、空态与状态动作；console 零 error，`devcheck.js` 零告警，1440×900 无横向溢出。
4. 核对 `[data-role-switch]` 可点、`[data-role-option]` 覆盖全部角色、`<dialog>` 三个属性齐全、页签刷新恢复与第 9 个淘汰、离页守卫三入口。
5. 更新 `.workflow/status.json` 的 `current_stage=prototype`；用 `design-set.py record-inputs --artifact prototype` 登记输入，清单中存在 `type == "guide"` 文件时必须包含全部 `GUI-*` ID，漏一个即失败。

## D-5 与停止条件

- `2.2.0` 只面向新建原生原型。遇到旧 `routes.jsx` + `vendor/runtime.js` 时停止，按 2.1.x 旧模板项目提示人工决定迁移或沿用旧版本分支。
- 发现活动 Design 事务、清单不可读、模板缺失、外部 CDN、默认塞入 ECharts、console 报错或无法消除的运行时错误时停止并报告。
- 独立审查使用 `spm-prototype-review`；不可见规则标注按需使用 `spm-prototype-mark`。
