# 2.2.0 迭代说明：视觉指南分层、生成前风格说明与三场景原生轻原型

> 版本号：2.2.0
> 类型：迭代
> 日期：2026-12-08
> 状态：已完成
> 迭代计划：[plan-2.2.0.md](./plan-2.2.0.md)
> 执行报告：[execution-report.md](./execution-report.md)
> 版本历史：[version-history.md](../version-history.md)

本文件分两部分。第一部分面向产品与业务同事，只讲能感知到的变化和使用方法；第二部分面向研发与仓库维护者，讲发现的问题、根因、具体改动和验证结果。两部分各自独立可读。

---

## 第一部分：面向使用者

### 这次改了什么

这一轮换掉了原来笨重的原型底座，建立了「先定风格，再生成页面」的统一入口，并让操作页、分析报表页和态势驾驶舱可以放在同一个项目里。

### 1. 生成原型前先定一套风格

- 以前每个页面各写各的样式，同一个项目里容易出现这一页偏蓝、那一页偏灰，标题大小和留白也不一致。
- 现在做原型前先写一份风格说明和一份页面布局方案，写清配色、表面层次、字号、间距、图表颜色，以及每页谁是主角、怎么排。
- 生成原型时直接按这份风格说明落地，不再靠每个页面临场发挥。

### 2. 三种页面可以放在同一个项目里

- 操作型中后台：列表、筛选、表单、审核弹窗、状态流转和角色权限，适合日常业务办理。
- 分析型报表：顶部筛选、指标卡、趋势图、对比图和明细表，适合看经营数据。
- 态势型驾驶舱：没有侧栏的全屏深色大屏，突出几个关键指标和图表，适合指挥和值守。
- 三种页面共用一套导航、页签、角色、弹窗和提示能力；驾驶舱需要深色时只影响驾驶舱自己，不会把普通业务页也变黑。

### 3. 图表按需使用，不拖累普通项目

- 普通操作页不需要图表时，项目里不会多出一个一百多万字节的图表文件，页面体积保持轻量。
- 只有分析报表页或驾驶舱页真的要用图表时，才把这一个离线图表文件复制进项目；打开页面不需要联网，也不会去外部网站取数据。
- 图表颜色会跟着项目风格说明走，浅色报表和深色驾驶舱各用各的色板。

### 4. 原型标注不再静默失效

- 换成原生页面后，输入框、下拉框、弹窗里的标注仍然能正常挂上。
- 同一个字段名出现在不同区块时，标注能按区块区分；表格里同一列的多行也不会被误判成重复。
- 没有标注文件时页面保持安静，不会冒出空角标。

### 5. 自动检查不再把正常版式当错误

- 以前合法的 48 像素间距和左右分栏会被误报成「区块间距异常」，现在不会。
- 52 像素这类不在标准档位里的间距只记录为测量数据，不阻断交付；真正过大的 65 像素间距仍然会报出来。
- 页脚压住内容、同一操作栏两个按钮错行、弹窗内容横向溢出、缺少角色切换入口，都会明确报出来。

### 6. 旧模板体积大幅下降

- 旧原型模板约 12.98 兆，主要被预打包运行时、编译器和示例页面占满。
- 新模板约 14.5 万字节，约为旧模板的 1.11%，不再需要安装依赖或构建，页面模块直接写原生脚本。

### 7. 预览反馈补充

- 导航、品牌、角色切换和常见按钮现在使用统一线框图标，不再共用同一个圆点。
- 中文和数字默认优先霞鹜新晰黑屏幕阅读版（LXGW Neo XiHei Screen Full），再回退思源黑体与微软雅黑，数字等宽对齐，不再使用细窄的 DIN Alternate / Bahnschrift。
- 经营分析报表的「经营趋势」与「业务对比」恢复 20 像素间距；窄屏自动改为上下排列。

### 怎么用

1. 在设计阶段写风格说明和页面布局方案。
2. 生成原型时选择操作型、分析型或态势型页面模式。
3. 用本地预览工具打开原型；不要直接双击页面文件，否则浏览器会因为安全限制显示空白。
4. 需要图表时再复制离线图表文件；不需要就不复制。

### 本次仍未完成的部分

- 没有用真实业务项目跑一遍完整的全自动生成；本轮验收以确定性脚本、本地三场景样例和浏览器实测为准。
- 没有验收手机和窄屏布局。
- 没有实际发布到线上，只验证了本地预览和上传入口仍然存在。

---

## 第二部分：面向研发团队

### 问题

1. 旧原型依赖 React、shadcn/Radix、预打包运行时和浏览器内 Babel 编译，改壳层或样式必须重建运行时，普通业务项目无法按选定风格定制。
2. 生成原型前没有统一风格输入，跨页风格漂移；视觉规则只有上限没有下限，AI 为不违规把层级做平。
3. 原生页面替换后，标注脚本依赖的 `#root`、`.jsx`、`.proto-field-control` 等选择器全部失效；一致性检查还会把模板字符串里的锚点抹空。
4. 巡检脚本依赖 `window.Babel`、Tailwind/shadcn 类名和 `#root`，并把合法 48px、左右分栏误判为区块间距异常；视觉测量只有 6 个旧字段。
5. 测试夹具强耦合 `.jsx`，没有一套自含的三场景原生回归测试。

### 根因

| 根因 | 所在层 | 证据 |
|---|---|---|
| 旧模板把运行时、组件库和示例打进 12.98MB 资产，样式权威分散在壳层与组件库 | 模板层 | 批次 2 报告：旧模板 221 个文件、12,980,062 字节；新模板 25 个文件、144,695 字节 |
| 原型生成前没有 `DESIGN.md` 风格输入，视觉规则两份长文按全量加载 | 规范层 | `references/guidelines/**` 建立前的 `prototype-visual-{spec,craft}.md` |
| 一致性检查先抹空字符串再找锚点，页面映射只认 `.jsx` 与 `src/modules/` | 实现层 | `prototype-consistency-check.py` 旧版 `_strip_comments_and_strings`、`_parse_routes` |
| 标注脚本页面映射只看 `routes.js`，未归属条目来源回落到路由文件 | 实现层 | `prototype-mark-notes.py` 旧版 `scan_source_marks` |
| 巡检用 `pageRoot.children` 当流式区块，真实页面内容在 `.proto-page-body` 里，永远测不到区块间距 | 实现层 | `prototype-inspect.mjs` 旧版 `flowBlocks` |
| 巡检视觉测量用 `rgba()` 正则直接算亮度，无法处理 `oklch()`/`color-mix()`；边框面积用简单合并，嵌套边框重复计数 | 实现层 | 本轮 `bordered_area_ratio`、`background_brightness_delta` 改造 |
| 测试夹具直接写 `.jsx`，没有覆盖原生模板字符串、`route.page`、`src/pages/` | 测试层 | `test-native-prototype.py` 新增前无对应回归 |

### 改动

#### 规范层

- 新增 `references/guidelines/` 12 份三层指南（入口、基础、编排、组件），每条规则按「情境 → 做什么 → 避免什么 → 为什么」写，废除「18px 仅弹窗」「字号差 ≤1 档」等僵硬上限。
- 新增 `templates/design-experience-design-md.md` 与 `templates/design-experience-layout.md`；`DESIGN.md` 定位为生成前风格唯一输入，`页面布局方案.md` 固定 `### 页面布局：<页面名>`。
- 新增 `contracts/context-loading.manifest.json` 的 `stages.prototype`、11 张按需短卡与可选 `design-experience` pack；`context-pack.py` 支持 `--stage prototype`。
- 重写 `contracts/prototype-review-checklist.md` 的 19 项；同步 8 个 Skill、5 份契约、Schema 与 3 份对外文档。

#### 实现层

- `prototype-consistency-check.py`：
  - 检测 `src/routes.jsx` + `vendor/runtime.js` 时退出码 2，提示 2.1.x 迁移边界；
  - `_parse_routes` 优先读 `route.page`，扫描 `src/pages/` 与 `pages/demo/`；
  - 只剥 JS 注释，从模板字符串提取五类 `data-*` 锚点，跳过 `${...}` 动态插值；
  - 禁止业务页手写 `data-page`、禁止 `src/ui/` 输出业务锚点；唯一性收敛为同 `[data-mark-scope]` 内同类交互锚点与 `<th>`/`<dt>` 不重复；
  - 新增低误报 `missing_page_anchor`：Design 页面声明字段或操作，但页面模块完全没有对应锚点时阻断。
- `prototype-mark-notes.py`：
  - 扫描后缀扩展为 `.js/.mjs/.html`；
  - 页面映射固定为 `routes.js` 的 `title` → `route.page` → `src/pages/<page>.js`；
  - 未归属条目写入 `notes.todo.md` 时，来源链接指向页面模块而不是 `routes.js`；
  - 保留机械映射、噪音过滤与跨次编号稳定。
- `prototype-inspect.mjs`：
  - 删除 `window.Babel.transform`，改为浏览器内动态 `import('./src/routes.js')` 与 `import('./src/role.js')`；
  - `#root` → `#app`；类名依赖全部换成语义属性；
  - `flowBlocks` 改从 `.proto-page-body` 取顶层流式区块，只判水平重叠且垂直上下相邻，排除 `fixed/sticky/absolute` 与 `[data-overlay]`，48px 与左右分栏不报，65px 进 `issues`，52px 只进 `visual`；
  - 页脚检测同时覆盖页面内页脚与壳层页脚；操作栏错行、弹层横向溢出、缺少角色切换入口分别报 `action_bar_misaligned`、`modal_horizontal_overflow`、`role_switch_missing`；
  - `visual` 分模式输出 `page_mode`、`font_size_ratio`、`font_weight_count`、`block_gap`、`bordered_area_ratio`、`background_brightness_delta`；`block_gap` 用中位数，边框面积用顶层带边框容器的矩形并集，亮度用 1×1 canvas 转 sRGB 后算 HSB `V` 百分比；`visual` 不进入 `issues`、不影响退出码。
- `templates/prototype/src/base.css`：
  - 增加 `.proto-page-body > * + * { margin-top: var(--space-5); }`，给原生页面顶层区块统一垂直节奏；该问题由新的真实流式区块检测发现，属于本轮实现层修正。
- 测试层：
  - `test-native-prototype.py` 重写为 7 组自含用例，全部夹具在临时目录内基于 `templates/prototype/` 与 `templates/prototype-addons/charts/` 动态构建；
  - `test-prototype-mark-notes.py` 补测未归属条目来源链接指向页面模块；
  - `test-modeling-defects.py`、`test-design-index.py` 的 `.jsx` 夹具改为 `pages/order.js` + `routes.js`；
  - `test-shitpm-regression.py` 修正 `prototype-inspect.mjs` 位于 `scripts/` 而非 `scripts/python/` 的路径错误。

#### 模板层

- 旧 `templates/prototype/` 与 `scripts/prototype-runtime-builder/` 归档到 `docs/archive/prototype-react-shadcn/`，保留可回退版本。
- 新 `templates/prototype/` 为 25 个文件、144,695 字节：`index.html`、`tokens.css`、`src/base.css`、`src/app.js`、`src/router.js`、`src/role.js`、`src/shell.js`、`src/workflow.js`、`src/routes.js`、`src/charts.js`、`src/devcheck.js`、`src/ui/` 5 个轻文件、`mark/`、`public/favicon.svg`、`原型工具.bat`、`README.md`。
- 新增 `src/ui/icons.js`：41 个统一线框内联 SVG 图标；壳层导航、品牌、系统切换、返回后台与角色切换接入 `icon()`；`tokens.css` 默认字体改为 LXGW Neo XiHei Screen Full 优先，回退思源黑体与微软雅黑；`src/base.css` 补齐 `.chart-layout`、`.kpi-cell`、`.section-tag`、驾驶舱头部与 `.band + .band` 等共享版面，修复 BI 报表两区块 0px 紧贴。
- 新增 `templates/prototype-addons/charts/`：Apache ECharts 6.1.0 UMD 单文件 1,121,883 字节、`LICENSE`、`NOTICE`、`README.md`；仅 BI 与驾驶舱按需复制。

### 行为变化

- 新项目默认零构建、零依赖、零外部 CDN；直接双击页面会显示中文提示，必须通过本地预览工具打开。
- `routes.js` 的 `page` 字段与 `src/pages/<page>.js` 成为唯一页面映射链；`data-page` 只由壳层输出。
- 页面模块可以写原生模板字符串和动态插值；静态检查只校验字面量锚点，动态部分交给 `workflow.js` 与 `devcheck.js`。
- 巡检对真实页面内容计算间距与视觉指标；`visual` 只报数，不改变退出码。
- 页签最多 8 个，第 9 个淘汰最早的非固定且非当前页签；刷新后从 `sessionStorage` 恢复。

### 验证结果

| 层 | 结论 | 关键证据 |
|---|---|---|
| 规范层 | 通过 | `test-resource-integrity.py`、`test-context-loading.py`、`test-design-set.py` 退出码 0；12 份指南 marker 与 manifest 逐一对应；活动目录旧词 0 命中 |
| 实现层 | 通过 | 15 个 `test-*.py` 全部退出码 0；`test-native-prototype.py` 7 组通过；`python -m py_compile` 通过；`node --check scripts/prototype-inspect.mjs` 通过 |
| 产物层 | 通过 | `fixture-native/` 三脚本退出码 0；连续两次巡检退出码 0、console 零 `SyntaxError`、同一页面 `visual` 数值最大差异 0.00%；浏览器实测 53/53 通过 |
| 总状态 | 已完成 | 无本轮新增失败；未跑全量 LLM 业务项目实测 |

### 与旧版的关系

- 2.1.x 的 React/shadcn 原型属于旧模板项目，本轮不提供双栈兼容；检查与巡检检测到旧特征会退出码 2，并提示人工决定迁移或沿用旧版本分支。
- 2.2.0 只面向新建原生原型项目。

### 已知未完成项

1. 未跑真实业务项目全量 LLM 实测；静态夹具通过不等于真实业务项目已验证。
2. 未验收移动端与窄屏布局。
3. 未实际发布到 Cloudflare Pages；只保留并验证上传入口。
4. `visual` 指标只提供确定性几何与色彩数据，不替代人工主观审美验收。
