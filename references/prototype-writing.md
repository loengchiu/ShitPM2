# 原型写法参考

> 本文件只说明 Ant Design 组件调用、源码工程边界和页面组织。视觉 Token、页面骨架、状态矩阵与视觉自检的唯一事实源是 `prototype-visual-spec.md`；页面类型与标准结构见 `prototype-page-types.md`；生成或修改页面前按任务需要读取。视觉口径：结构、尺寸、字体、阴影与图标按 antd 官方规范，颜色体系沿用 Tabler 主题；页面不选择主题。
> 流程、停止条件和反馈传播由 `skills/spm-prototype/SKILL.md` 负责；多页面 shell、导航或空白页问题再读取 `prototype-shell.md`。

## 目录

- 一、源码工程边界
- 二、组件与视觉入口
- 三、交互硬规则
- 四、表格、表单与弹层规则
- 五、页面组合
- 六、输入与反馈边界
- 七、交付前检查

## 一、源码工程边界

Prototype 与 PRD 平级，均以 Design 为事实基线；原型只表达 Design，不新增业务规则、字段、状态、权限、流程或跨系统责任。

标准工程使用 Vite + React 18 + Ant Design 6：

```text
output/prototype/
├─ 原型工具.bat       用户唯一操作入口
├─ index.html          应用入口
├─ package.json        依赖与 dev/build/preview scripts
├─ package-lock.json   锁文件，安装使用 npm ci
├─ vite.config.js      Vite 配置
├─ src/                唯一业务编辑源
│  ├─ main.jsx         ConfigProvider 与应用挂载
│  ├─ App.jsx          shell
│  ├─ routes.jsx       唯一路由注册表
│  ├─ modules/<模块>/  Design 模块页面
│  ├─ shared/          共享 UI、图标、图表和异常页
│  └─ styles/          全局样式
├─ public/             静态资源
└─ dist/               只由 npm run build 生成
```

执行边界：

1. 只编辑 `src/`、`index.html`、`package.json`、`vite.config.js`、`public/`、README 等源码文件；dist、node_modules 和带哈希构建资源由工具生成。
2. 依赖统一由 package.json/package-lock.json 定义；不复制旧原型 lib，不使用外部 CDN、浏览器端 Babel、UMD lib 或第二套构建链。
3. 路由使用 Hash 模式；页面由 `src/routes.jsx` 和模块组件表达，默认保留 `path: "*"` 的 NotFound 兜底。
4. 本地即时预览使用 `npm run dev`；交付前必须 `npm run build` 后用 `npm run preview` 检查构建产物；用户操作写入 `原型工具.bat`，不要求用户手输 npm 命令。
5. **项目应用标题**：`index.html` 的 `<title>` 标签与 `src/App.jsx` 壳层的品牌标题必须设为当前项目真实名称（如「智慧停车区」「租金清分」），严禁使用「原型系统」「项目名称」等默认占位。

Hash 地址可能带查询参数（例如 `#/demo-form?case=1`）；路由匹配前只使用 `?` 之前的路径，不能把查询参数拼进路由名导致已注册页面落入 NotFound。模板路由解析结果至少提供 `{ path, query, route }`，query 使用 `URLSearchParams` 保留；同一路径 query 改变时页面必须更新，`navigate()` 接受 `/demo-form?mode=edit&id=1` 或 `#/demo-form?mode=edit&id=1`。

## 二、组件与视觉入口

视觉规则只从 `prototype-visual-spec.md` 读取。运行时主题入口是 `src/theme/tablerTheme.ts`；图表必要颜色由 `tablerTokens.ts` 的 `chart` 段提供；高频结构在 `src/shared/ui/`。页面不复制全局颜色、字号、间距、圆角或阴影。

需要被全局样式或 Portal 内容读取的 CSS 变量挂在 `document.documentElement`；不要只挂在 `#root`。Ant Design 的 Modal、Dropdown 等内容可能渲染到 `document.body`，无法继承 `#root` 上的变量。

### 视觉入口（官方结构 + Tabler 颜色）

模板 `main.jsx` 已固定引入 `tablerTheme`/`tablerCssVars`，并将 CSS 变量注入 `document.documentElement`。普通页面直接使用该默认入口，不新增主题选择、运行时换肤或页面级视觉分支。

颜色由 Tabler 主题承担（`tablerTheme.ts` 只含颜色 token）；结构、尺寸、间距、字体、圆角、阴影、控件规格走 antd 6 官方默认，主题不得覆盖非颜色 token。如视觉事实需要改变，先修改 `prototype-visual-spec.md`，再同步主题（限颜色）与共享组件并复验。

布局、操作栏、列宽、版权和标题等项目组壳层习惯按本项目规范执行；页面不因品牌选择产生视觉分支。

常用基础组件：

| 用途 | 首选写法 |
| --- | --- |
| 按钮 | `<Button type="primary">保存</Button>` |
| 查询 | `<Form layout="inline">` + `Form.Item`，查询/重置属于 Form |
| 表单 | `Form layout="vertical"` + `Form.Item` + `Row/Col` |
| 下拉/日期/数字 | `Select` / `DatePicker` / `InputNumber` |
| 详情 | `Descriptions`，默认两列，长文本独占一行 |
| 结果/异常 | `Result` + 恢复或返回操作 |

### 共享语义组件清单（`src/shared/ui/`）

高频结构统一复用 `src/shared/ui/`（权威导出见 `templates/prototype-vite/src/shared/ui/index.jsx` 或业务原型源码的 `src/shared/ui/`），不复制其 DOM/CSS 或自行重复封装。共享层导出以下 11 个中立语义组件以及 1 个底部版权行组件（底层对接 Tabler 实现，共 12 项）：

| 语义组件名 | 内部实现 | 典型用途与说明 |
| --- | --- | --- |
| `PageHeader` | `TablerPageHeader` | **仅内页使用**（详情 / 结果 / 异常等下钻页面），支持 `prefix`（所属模块）、`title`、`subtitle`、`onBack`、`actions`。一级页面（菜单 / 壳层页签可直达）不渲染页面级主标题、副标题与右上返回——页面名由壳层表达；判定与禁止项见 [prototype-page-types.md](prototype-page-types.md) §一「一级页面与内页的标题口径」 |
| `SectionCard` | `TablerSectionCard` | 模块内容卡片容器，支持 `title`、`extra`、`children` |
| `MetricCard` | `TablerMetricCard` | 看板/概览核心指标卡，支持 `title`、`value`、`suffix`、`trend` ("up"/"down")、`trendLabel`、`icon` |
| `Toolbar` | `TablerToolbar` | 列表/内容区顶部工具栏，左侧 `children` 承载筛选/操作，右侧 `actions` 承载主按钮 |
| `DataTable` | `TablerDataTable` | 统一数据表格，内置空态规范、中文分页总条数、空字段自动回退 `—`（0 与 false 保留） |
| `StatusTag` | `TablerStatusTag` | 状态标签，支持语义 status（`success` / `progress` / `warning` / `error` / `weak`）或直接指定 `color` |
| `IconButton` | `TablerIconButton` | 纯图标按钮，必须传 `ariaLabel` 与 `title` 保证无障碍支持与悬浮提示 |
| `RowActions` | `TablerRowActions` | 表格行操作，≤3 个动作直接展示，>3 个自动将超出项收敛至“更多”下拉菜单 |
| `FormSection` | `TablerFormSection` | 分组/配置表单卡片，支持 `title`、`extra`、`children` |
| `EmptyState` | `TablerEmptyState` | 缺省/空状态展示，支持 `icon`、`title`、`description`、`action` 与 `compact` 紧凑模式 |
| `ActionBar` | `TablerActionBar` | 页面级底部吸底/浮动操作栏容器，承载主操作按钮组 |
| `PageFooter` | `PageFooter` | 页面最底部版权行，位于页面内容末尾、ActionBar 之前 |

图表统一使用 `src/shared/charts/TablerChart.jsx`，色板和坐标轴来自该封装；页面 option 使用 `useMemo` 保持引用稳定：

```jsx
const trendOption = useMemo(() => ({
  color: tablerChartPalette,
  tooltip: { trigger: "axis" },
  xAxis: { type: "category", data: labels, ...tablerChartAxis },
  yAxis: { type: "value", ...tablerChartAxis },
  series: [{ type: "line", data: values }],
}), [labels, values]);
```

图标统一经 `src/shared/icons/` 再导出取用 `@ant-design/icons` 官方图标；不直接 import 任何图标库。找不到语义精确对应时先查官方实际导出清单，使用语义最近的图标并在共享映射中记录，不臆造名称。

## 三、交互硬规则

1. 先查 Ant Design 是否已有组件；弹窗、抽屉、下拉、确认和反馈使用 antd 组件与 React 状态，不使用原生 `alert`、`confirm` 或 `window.confirm`。
2. 配置管理的新增、编辑、启用、停用必须使用真实 `Modal` + `Form`；破坏性操作使用 `Modal.confirm`，不能用“示意”消息代替。
3. 必填、只读、选填使用 antd 语义表达：必填用 `Form.Item required`，只读/系统判定用 `disabled` 或等价属性，选填不加星；页面不写“（只读）”“（必填）”“入口：”“去向：”等解释性标注。
4. **页面文案 100% 面向业务用户，严禁出现面向研发的解释性文字**：
   - 原型界面上的所有标题、表头、按钮、表单 label、Tag、提示和反馈文案必须符合真实业务用户在生产系统中的使用语境；
   - 严禁将面向研发的逻辑规则、计算公式、触发时机、系统机制、接口说明、数据流转逻辑或实现口径直接写在页面上；
   - 严禁在按钮、表头、标签或字段中使用解释性括号，如“登记到账（待财务复核）”“年度清算（并入最后一期营业额租金单）”“开始滞留告警核实（后台自动触发）”“应收金额（公式：A+B-C）”；
   - 严禁在页面顶部、卡片顶部或表格上方放置面向研发/实现的规则说明横幅或提示条（如 `<Alert message="说明：本表格仅展示已确认账单，未提交数据不计入累计..." />`、“角色职责说明：操作员录入，财务复核…”、“整批未写入、原页面保持不变”、“跳过已提交油站”等）；
   - 若研发实现或测试需要了解不可见规则、计算公式或后台机制，统一由 `spm-prototype-mark`（标注浮窗）承载，绝不可直接写在原型可见界面上。
5. 状态机不允许的操作可见且 `disabled`；角色不满足的操作不渲染。不要把两者混成一种表现。
6. 列表、看板和关键详情必须能观察空数据、加载、失败/重试、无权限或其他 Design 要求的异常状态；不只展示满数据 mock。
7. 多角色项目的角色切换统一放 shell Header；页面不放“演示角色切换”。
8. JSX 中使用的组件、图标和工具函数必须逐一确认已 import；构建通过不代表关闭态或条件渲染分支没有运行时 `ReferenceError`，必须在真实浏览器中打开这些分支。
9. 可见按钮必须产生打开/关闭层、校验、状态变化、列表变化、路由变化或反馈之一；无行为的视觉样张按钮删除或改为非交互展示。可编辑字段使用稳定 `name`，必填/格式/范围通过 `rules` 表达；页面外 ActionBar 通过 Form 实例调用 `submit()` / `resetFields()`。
10. route、row、menu、action、field 使用稳定唯一 ID；共享表格与行操作不得以展示文案或数组下标作为身份。Table wrapper 对 `scroll`、`pagination`、`locale` 明确默认、合并或透传规则，不得静默丢失调用方配置。
11. Modal、message、notification 等上下文相关 API 使用 antd `App.useApp()`；Portal 层必须验证主题变量、焦点、Esc、关闭后焦点回归和点击穿透。响应式按 <576、576–991、≥992、≥1200 处理，本轮不执行 390px 专项测试。

## 四、表格、表单与弹层规则

### 表格

- 操作列使用 `whiteSpace: "nowrap"`；表头全局不换行；状态列使用 `TablerStatusTag`。
- 列数较多或总宽超过卡片宽度时，每列给出合理 `width` 并设置 `scroll={{ x: ... }}`；只有确有业务需要固定列时才使用 `fixed: 'end'`（左侧固定统一使用 `fixed: 'start'`；旧的 `left/right` 在 antd 6 仍会被 rc-table 归一化兼容，但项目新代码统一使用 `start/end`），并按组件行为规范复核背景、层级和横向滚动遮挡。
- 查询按钮和重置按钮放查询 Form；工具栏放新增、批量和其他业务操作。
- 数字、金额和时间按视觉规范处理为可读的等宽数字和合适对齐，不在页面临时发明样式。

### 表单与文本域

- 三列表单使用 `Row gutter` 与 `Col span={8}`；多行/长文本使用 `Input.TextArea`，编辑态用 `autoSize`，长文本字段占 `span={24}`。
- 只读长文本用 `disabled` 的 TextArea 承载；多行内容用 TextArea 而非单行 Input 压缩。
- 详情 `Descriptions` 默认 `column={2}`；长文本字段 `span: 2`。
- `DatePicker` / `RangePicker` 的控件值使用 Dayjs 对象；如果业务状态保存字符串，必须同时实现字符串 → `dayjs()` 的回填和控件值 → 字符串的提交转换，不能只做单向转换。

### 弹层与页面操作

- Modal/Drawer 内的垂直表单直接占满可用宽度，不用 `Row/Col` 把字段挤成窄列；复杂弹层按内容需要设置宽度。
- OK/取消按钮使用中文文案；页面级保存、提交、审批、返回和取消等操作统一放 `TablerActionBar`，同一操作不重复出现。列表 toolbar 的新建、行内操作和配置入口可留在对应区域。
- 自定义 Modal 底部操作使用 `footer` 或同一 flex 容器布局，保持取消在前、确定在后，并按视觉规范对齐；按钮统一由 flex 容器横向排布，不靠 `float` 或零散块级拼接。

## 五、页面组合

生成时先按 `prototype-page-types.md` 判定页面类型（7 类 + 公共页 + 快照/只读态横切模式），再按以下顺序落位：统一 shell → 页面类型标准结构 → Design 字段/数据/状态 → 弹窗、抽屉、分页、空态和异常表达。

- 业务页面放 `src/modules/<模块>/`，跨页共享件放 `src/shared/`，路由在 `src/routes.jsx` 登记。
- 高频页头、Card、Toolbar、Table、Status、Empty、ActionBar 和 Chart 优先复用模板共享组件；不要为单个页面复制一套 Tabler CSS。
- 页面结构、颜色 Token、状态矩阵、响应式、焦点和弹层要求以视觉规范对应章节为准；页面类型标准结构以 `prototype-page-types.md` 为准；本文件不再复制那套数值或结构定义。
- 业务规则以 Design 为准；Design 待确认项不能在原型中静默拍板。

## 六、输入与反馈边界

1. 生成和修改前读取设计地图、设计集清单和目标模块 Design 事实闭包；PRD 仅用于辅助发现表达差异，冲突时以 Design 为准。
2. 有 `output/prototype/prototype-feedback.md` 时，先按模板分类，再决定修改范围。
3. 表现问题只改 Prototype；字段、状态、权限、流程、异常、责任边界或模块冲突属于语义问题，停止静默修改并转入 Design/Fix。
4. 反馈无法归类时先澄清，不直接改源码。

### 稳定事实锚点

为便于确定性检查和后续审查，只在能稳定对应 Design 对象时使用显式锚点：页面使用 `data-page` 或路由登记项，区块使用 `data-block`/`data-section`，字段使用 `data-field` 配合稳定 `name`，操作使用 `data-operation` 配合稳定 action key，状态使用 `data-state`。普通文字、注释、变量名、隐藏字符串或任意源码命中不能单独证明业务事实已落地。

显式锚点中的未知对象属于确定性冲突；Design 事实没有可靠锚点时只报告 `possible_omissions`。路由 `title` 改写、缺少 `title` 的 `element` 写法或组件身份未精确对账，不能单独判为幻觉页面；脚本会把这类情况列为 `route_page_identity_unresolved`，由 Review 结合 Design、组件和运行时证据判断。只有显式路由标题与路径均未登记且没有可确认源码组件时才阻断。

同义表达、字段合并/拆分、复杂权限、状态转换和异常后果属于 `needs_semantic_judgment` 的审查责任；脚本不声称能够自动区分这些语义关系，Review 必须结合 Design、源码和运行时证据逐项判断。

## 七、交付前检查

完成前确认：源码工程检查通过；npm ci 和 npm run build 通过；用真实浏览器打开默认页、全部注册路由和带 query 的 Hash 地址，且 console 无错；对实际存在的 Modal、Form、Select、角色切换和响应式状态完成代表性操作。角色切换若只存在 React 内存中，切换后先断言，不要立即 reload；除非 Design/实现明确要求持久化。Select 使用真实 `.click()` 打开并选择可见选项；行内操作按 role、可见文字、`aria-label` 或 `title` 定位，不假设一定是链接元素。关键 Design 事实、状态、权限和异常可观察；视觉规范的共享 UI、图标、图表和状态要求已落实；未编辑 dist；未把未验证内容说成完成。

只在必须挂钩样式时使用稳定的自定义 `className` 或 `data-*`；不要维护 Ant Design 内部 DOM 类名清单作为跨版本契约，组件升级后按锁定版本的真实渲染结果复查。
