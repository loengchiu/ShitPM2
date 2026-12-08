<!-- context:data-and-charts:start -->
# 数据与图表

## 情境

放表格、指标卡、BI 图表或驾驶舱图表时。

## 做什么

- 表格：行高 ≥44；数值列右对齐、等宽数字；短值不折行；长文本超过 32 字符截断并给键盘可达的全文入口；表头不折行。
- 可合并列做层级：不可排序列并进相邻列，例如姓名压角色、金额压类型；明细和行内操作允许循环重复。
- 极值：六位数以上用紧凑记法；空值用 `—`；徽标最多 24 字符；卡片描述最多 2 行。
- BI：顶置联动筛选条；指标卡矩阵带比较基线；主图与辅图非对称；明细表在下并与筛选联动。
- 驾驶舱：大 KPI 先回答“现在怎么样”；图表不超过一屏可读数量；绝对定位图例或角标要有 `[data-overlay]`。
- 图表双轨：
  - 迷你趋势、进度、徽标、轻量指示用零依赖内联 SVG。
  - BI 与驾驶舱交互图用本地离线 ECharts UMD 单文件。
- 离线 ECharts 唯一加载方式：把 `templates/prototype-addons/charts/` 里的 `echarts.min.js` 复制到 `output/prototype/assets/echarts.min.js`；`src/charts.js` 用 `new URL('../assets/echarts.min.js', import.meta.url)` 注入 `<script>`，返回同一个幂等 Promise 缓存，`onload` 后读 `globalThis.echarts`。
- 图表主题从 `getComputedStyle(pageRoot || document.documentElement)` 读 `--chart-1..8`、文字、表面和边框变量；`[data-mode="cockpit"]` 下自动读深色覆写值。

## 避免什么

- `import * as echarts from './assets/echarts.min.js'`（UMD 没有命名导出）、重复注入脚本、走外部 CDN。
- 无图表项目也复制 `echarts.min.js`。
- 表格每列都塞一个字段、指标卡一样大、图表色板另起一套。

## 为什么

高密度表格先保证扫得快；内联 SVG 零体积，ECharts 按需加载兼顾交互与离线；主题只读一套变量，浅色和深色才不会漂。
<!-- context:data-and-charts:end -->
