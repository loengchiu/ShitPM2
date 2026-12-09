# Design 写作经济性

<!-- context:design-card-writing-economy:start -->
## 普通字段与留痕字段

普通业务字段按实际适用事实写清含义、来源、取值、校验、展示和交互；原生/留痕字段按 [数据口径闭包规范](data-definition-rules.md) 2.5 的一档免除，一行带过，不展开宽表，也不升级为加工字段。

## 异常防御成本

命中流程卡点或异常防御需求时，按 [Design 分析协议](design-analysis-protocol.md) 4.4 的低成本 → 中成本 → 高成本顺序评估：优先规则拦截或人工兜底，其次复用现有对象，最后才新建独立对象、审批流或页面。未确认的防御场景先列短表交 PM 确认，不擅自建模，也不默认上重型方案。
<!-- context:design-card-writing-economy:end -->
