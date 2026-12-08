<!-- context:prototype-guidelines-entry:start -->
# 原型视觉指南

> 本目录按 Figma Make kit 的渐进披露结构组织：入口只做路由和裁决，具体判据在短卡里。不要整目录通读。

## 阅读顺序

1. 先读 `output/design/体验指南/DESIGN.md`（风格）与 `页面布局方案.md`（每页版面）。
2. 按本页任务从下表选 2–4 张短卡装载，不一次读完。
3. 最后写页面；结构服务本页任务，不套固定模板。

## 路由表

| 当前任务 | 装载短卡 |
|---|---|
| 写任何页面前 | `layout` + `hierarchy` |
| 页面要分区块、加容器、加分隔线 | `surfaces` |
| 要改导航壳层、页签 | `navigation` |
| 要排按钮、筛选、表单、弹窗 | `actions-and-forms` |
| 要放表格、指标卡、BI 图、驾驶舱图 | `data-and-charts` |
| 交付前自检或做 Review | `polish-and-review` |
| 不确定选哪套风格 | 三张 `preset-*` 中选一张 |

## 冲突裁决铁律

1. 产品事实与平台契约最高：Design 业务事实、DOM 锚点、权限、状态机、无障碍、零外部 CDN 不可被风格覆盖。
2. 项目 `DESIGN.md` 第二：与通用工艺冲突时，项目 `DESIGN.md` 胜出。
3. 通用 `composition/` 与 `components/` 只在 `DESIGN.md` 未覆盖处生效，不反压外部现成 `DESIGN.md`。
<!-- context:prototype-guidelines-entry:end -->

<!-- context:prototype-core-rules:start -->
## 原型阶段常驻硬边界

- 零构建、零外部 CDN：基础工程只依赖本地文件；图表只能按需使用本地离线 ECharts。
- `output/prototype/tokens.css` 是原型唯一视觉变量源；页面不写死 `#hex`、`rgb()`、`rgba()`，不另起第二套主题。
- `data-page` 与 `data-mode` 由 `src/app.js` 路由容器唯一输出；业务页面只写 `data-field`、`data-operation`、`data-state`、`data-mark-scope`。
- 同一 `[data-mark-scope]` 内同类交互锚点及 `<th>`/`<dt>` 表头锚点不重复；跨区块允许同名，由 Mark 消歧。
- 原生 `alert`/`confirm` 禁用；确认用 `<dialog>`，轻提示用 `notify(message, tone)`。
<!-- context:prototype-core-rules:end -->

<!-- context:prototype-writing-routing:start -->
## 写页面顺序

1. 定结构：先按 `页面布局方案.md` 写出分区和唯一焦点，不先挑组件。
2. 定行为：补角色差异、状态差异、空态、错误态、加载态和离页守卫。
3. 定内容：最后填真实业务字段、操作和文案，删掉研发解释性文字。

每页只装载与本页相关的短卡；页面之间只换内容不换节奏时，回 `layout` 重做配比。
<!-- context:prototype-writing-routing:end -->

<!-- context:prototype-review-routing:start -->
## Review 顺序

1. 先查断任务、丢数据、误导状态、不可达路径。
2. 再查加载、空、错、成功、禁用、权限状态。
3. 再查流程、层级、响应式与 `DESIGN.md` 漂移。
4. 最后查视觉、动效与代码清理；结论必须带位置和证据。
<!-- context:prototype-review-routing:end -->
