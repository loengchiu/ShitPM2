# Prototype 视觉与样式规范（Ant Design 6 原生默认主题）

## 主题 token 与原生默认主题

- 颜色、字体、字阶、圆角、阴影、间距与控件规格全部采用 Ant Design 6 原生默认主题（`src/main.jsx` 直接挂载 `<ConfigProvider locale={zhCN}>`，不加载外部 CSS 主题，不覆盖 `fontFamily`）。
- 顶层画布与容器背景通过 `<Layout>` 与 `theme.useToken()`（如 `colorBgLayout`、`colorBgContainer`、`colorBorderSecondary`、`colorPrimaryBg`）读取；页面与组件**严禁在 JSX `style` 中写死 `#hex`、`rgb()`、`rgba()` 色值**。
- 状态语义通过 `StatusTag`（`success` / `processing` / `warning` / `error` / `default`）表达，不在页面内自造颜色映射或第二套主题变量。

## 图表样式（Chart + ECharts）

- 所有图表统一使用 `src/shared/charts/Chart.jsx` 导出的 `Chart`、`chartPalette`、`chartAxis`，保证色板与 Ant Design 6 默认主题一致并自动响应顶栏四态。
- 折线趋势图展开 `chartAxis` 并传入 `color: chartPalette`；占比饼图/环形图使用清晰图例与 `trigger: 'item'` Tooltip；看板页图表总数不超过 4 个；`option` 建议用 `useMemo` 构建，组件内部亦已做序列化防抖。

## 固定表头与视觉验收边界

- 壳层顶栏固定高度 `56px`、侧栏宽度 `240px`、区块纵向间距 `16px`；`1440px` 视口宽度下页面与容器不得横向溢出。
- 表格列按数据类型声明 `valueType`（`'money'` / `'number'` 右对齐等宽且金额不换行，`'text'` 单行省略加 Tooltip，`'status'` 接 `StatusTag`），表头保持单行不换行；操作列设 `fixed: 'end'` 与 `nowrap`（新代码固定列统一使用 `fixed: 'start' | 'end'`）。
- **固定表头（sticky header）**：数据行超过一屏时为 `DataTable` 传入 `sticky` 或 `scroll={{ x: 'max-content', y: <高度> }}`；一屏可完整展示的短表不固定表头。
- **视觉验收边界**：DOM 锚点、颜色硬编码、一视图单主按钮、表头换行与横向溢出由 `devcheck.js` 与浏览器检查确认；信息层级、内容密度、品牌感觉与审美等主观质量由人工或视觉模型验收，不得把脚本通过写成主观视觉通过。
