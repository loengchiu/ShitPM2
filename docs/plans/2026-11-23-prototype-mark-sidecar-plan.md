# Prototype Mark 旁挂式重构 迭代计划

> 日期：2026-11-23
> 状态：待执行
> 决策人：用户
> 执行人：AI
> 依据：`D:/work/ShitPM/docs/plans/2026-11-23-prototype-default-antd-theme-iteration-plan.md`（原型去构建计划）、`D:/work/ShitPM/skills/spm-prototype-mark/SKILL.md`、`D:/work/ShitPM/references/prototype-mark-injection.md`、`D:/work/ShitPM/scripts/python/prototype-mark-notes.py`、用户 2026-11-22 至 2026-11-23 的多次确认
> 关联执行报告：执行后写入 `D:/work/ShitPM/docs/reports/`，与本计划分开保存

<!--
本文件是执行基线，不是执行报告。
先填写事实和根因，再填写修复方案。不得把未确认的推断写成产品事实。
每项改动必须说明修复所在层，并说明哪一层没有被修改。
“规范正确”“实现正确”“产物有效”必须分别验收，任一项不能替代其他项。
-->

## 1. 当前状态与执行边界

### 1.1 当前状态

- **当前已确认事实**：
  - Mark 现在的形态是「复制原型副本再注入」：`skills/spm-prototype-mark/SKILL.md:27` 要求把 `output/prototype/` 复制成 `output/prototypemark/`，在副本里 `npm ci`、`npm run build`，然后 `:40` 在副本源码上逐控件写 `data-pm-mark="N"`，`:44` 注入 `notes.js`（用 Vite `?raw` 读 `notes.md`）、`MarkLayer.jsx`、`pm.css` 并在 `App.jsx` 挂载。（来源：`D:/work/ShitPM/skills/spm-prototype-mark/SKILL.md`）
  - 该形态已在真实项目跑通两轮：租金清分 58 条、垃圾费管理 96 条备注全部落位，浏览器实测角标、浮窗、索引面板、页面级内联展开均正常。（来源：2026-11-22 会话实测记录；副本 `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prototypemark/`）
  - 用户已否决复制形态的成本：「我觉得花这么长时间（40+分钟）和token来标注 真的不能接受。」（来源：用户 2026-11-22 原话，m01385）
  - 备注文字的来源问题已单独解决：`scripts/python/prototype-mark-notes.py`（907 行）从 Design 的字段表、操作表、规则正文、`- 页面展示行为：` 行、`### 导出模板` 节机械抽取 `notes.md`，并报出「设计有、源码没挂」「源码标了、设计没写」「抽取后无内容」三类缺口；回归测试 `scripts/python/test-prototype-mark-notes.py` 9 用例全 PASS。（来源：`D:/work/ShitPM/scripts/python/prototype-mark-notes.py`、`D:/work/ShitPM/scripts/python/test-prototype-mark-notes.py`）
  - 原型即将去构建：`2026-11-23-prototype-default-antd-theme-iteration-plan.md` 已锁定 D-1（预打包 `vendor/runtime.js` + `vendor/babel.min.js` + `index.html` 内置 fetch+Babel 多文件 `.jsx` 加载器）、D-3（删 `prototype-source-check.py`、`prototype-shared-guard.py`，瘦身 `prototype-consistency-check.py`）、D-4（本地静态 HTTP 预览 + `npx wrangler pages deploy "."`）、D-5（直建 `templates/prototype/`，T-5 后删 `templates/prototype-vite/`）；该计划 L32/L41/L55/L239 四处写明 `spm-prototype-mark` 由用户单独重构、本轮不处理兼容。（来源：该计划文件）
  - 零构建后 `import './styles/pm.css'` 与 `import raw from 'notes.md?raw'` 均无定义：虚拟模块表只映射 JS 包，自研 loader 不处理 CSS 与 `?raw`。（来源：该计划 §4.2「预打包运行时与多文件 JSX 加载」的模块表设计）
  - 旁挂方案硬前提「四类 DOM 锚点由共享组件统一输出」已写进去构建计划 §4.2：新增「锚点组件接口契约」表（`data-page` 由壳层取 `route.title`；`data-field` 由 `DataTable`/`DetailList`/`FormSection` 取 `column.field → column.dataIndex → column.title` / `item.field → item.label` / `Form.Item` 的 `label`；`data-operation` 由 `FlowActions`/`BatchBar`/`RowActions`/`ActionBar`/`PageHeader` 取 `action.operation`；`data-state` 由 `StatusTag` 取 `state`），并写进其 T-1（定形状、冻结签名）、T-2（落地）、F-3（改动卡）、§9.2（验收）；`devcheck.js` 相应从 10 项扩到 11 项，第 11 项专检锚点缺失与同页同名重复。（来源：该计划 §4.2、§6 T-1/T-2、§7.1、§7.2 F-3）
  - 因此本计划**不再修改 `shared/ui`**：四类锚点由去构建计划负责，本计划只在 T-3 核验锚点是否覆盖 `notes.md` 需要的控件，缺口交回该计划。（来源：本次一致性核对）
  - 交付节奏由用户定为两次，同一个 Cloudflare 地址：「第一次是评审时会打开CF讲解，这个时候可以没有mark，因为评审后还会有修改。直到修改完成才会正式提供研发，也是CF地址。」（来源：用户原话，m02788）
  - 上传隔离已放弃：「防止上传时暴露工具脚本 这个无所谓，没有人会下载的。一个URL」（来源：用户原话，m02851）。已核实 `wrangler pages deploy` 的忽略清单硬编码在 wrangler 源码 `IGNORE_LIST`（9 条，不含 `.cfignore`），`deploy.ts` 无 cfignore 读取逻辑；Cloudflare 维护者在 issue #14500 回复「there is no plan to change it」。该计划中 9 处 `.cfignore` 措辞已于本次一并删除。
  - 现有 Mark 的数据格式已稳定且被脚本产出：`notes.md` 用 `# 页面` / `## 编号 控件名 锚点` / `### 类别` / `- 一行一条` 四级；类别只能是 `口径`、`权限`、`流转`、`校验`、`结果`；锚点只能是 `field`、`input`、`action`、`page`。（来源：`D:/work/ShitPM/references/prototype-mark-injection.md:58-93`）
  - 垃圾费管理实测：96 条备注、66 个不同控件名、6 个页面；同页同控件名但锚点不同的 4 处（季度账单｜季度 input:3/field:9、季度账单｜状态 input:6/field:14、季度账单｜清运商户名称 input:7/field:10、退场对账｜服务区或停车区 field:137/input:140）；同页同控件名且同锚点的重复 0 处。源码侧 `data-pm-mark` 共 134 处、分布在 8 个 `.jsx` 文件。（来源：对 `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prototypemark/notes.md` 与 `src/` 的脚本统计）
  - 现有组件实现可复用：`MarkLayer.jsx` 219 行（角标、浮窗、索引面板、`.ant-table-measure-row` 去重、`inViewport` 视口裁剪均已修好），`pm.css` 含 `z-index` 9994/9995/9996/9999 四层。（来源：`D:/work/ShitPM/references/prototype-mark-injection.md:143-646`）
- **当前已观察到的表象**：
  - 每做一次标注要复制一份完整原型、装依赖、构建；零构建后复制虽变便宜，但仍会出现「原型改一次、副本漂移一次」的两份维护。
  - 标注编号写死在页面源码里，原型页面一旦重写（用户已说明原型框架要重做），编号全丢、需人工重挂。
  - 零构建模板下 CSS 与 `?raw` 两种导入都没有承接机制，现有注入写法直接失效。
  - 页面根节点被壳层自动接管 `data-page` 后，`data-pm-mark-page` 没有源码承接位。
  - 备注文字虽已由脚本生成，但脚本产物仍要落进副本、随副本构建，无法只在交付前生成一次。
- **当前尚未确认的事项**：
  - `templates/prototype/shared/ui/` 里 `DataTable`、`DetailList`、`FormSection`、`QueryCard` 实际输出哪些 `data-*` 属性——契约已在去构建计划 §4.2 定稿，但模板尚未创建，契约是否真被实现要等该计划 T-1（测试页验证）与 T-2（样板页零手写）的验收证据。
  - 零构建 loader 的异步就绪时机（首屏 `data-page` 何时出现）尚无实测。
  - Cloudflare Pages 上 `fetch('mark/notes.md')` 的缓存头行为未实测（本地 `http.server` 与 Pages 的 404 表现需各验一次）。
- **本轮目标**：
  - 规范层：把 Mark 从「复制原型 + 改源码」改成「旁挂三文件 + 运行时按名匹配」，`SKILL.md` 与 `references/prototype-mark-injection.md` 只保留这一条路径。
  - 实现层：产出 `templates/prototype/mark/mark.js` 与 `mark.css`，让编号不再进入任何页面 `.jsx`；四类 DOM 锚点由去构建计划 §4.2 的组件契约提供，本计划只核验覆盖度。
  - 产物层：在零构建模板上做出一个可评审的带标注原型——评审版无 `mark/notes.md`（静默无角标），交付版放回 `mark/notes.md` 即出现角标，两者同一个 URL。

### 1.2 执行边界

- **本轮范围**：
  - `D:/work/ShitPM/skills/spm-prototype-mark/SKILL.md`
  - `D:/work/ShitPM/references/prototype-mark-injection.md`
  - `D:/work/ShitPM/templates/prototype/mark/mark.js`（新建）
  - `D:/work/ShitPM/templates/prototype/mark/mark.css`（新建）
  - `D:/work/ShitPM/templates/prototype/index.html`（加两行引用）
  - `D:/work/ShitPM/USAGE.md` §6.3
  - `D:/work/ShitPM/scripts/python/prototype-mark-notes.py`（页面级编号不再依赖源码扫描）
- **本轮不修改**：
  - `D:/work/ShitPM/templates/prototype/` 的其他部分（壳层、`workflow.js`、`project.config.js`、`devcheck.js`、样板页）——由去构建计划负责。
  - `D:/work/ShitPM/templates/prototype/shared/ui/`——四类 DOM 锚点（`data-page`/`data-field`/`data-operation`/`data-state`）已写进去构建计划 §4.2 的锚点组件接口契约，由该计划 T-1 定形状、T-2 落地；本计划只在 T-3 核验锚点是否够用，缺口记录后交回，不在这里改组件（两个计划改同一文件会互相覆盖）。
  - `D:/work/ShitPM/templates/prototype-vite/` 与现有 `output/prototypemark/` 副本——等去构建计划 T-5 后再决定删除。
  - 任何真实项目的 `output/prototype/`、Design、PRD。
  - `scripts/python/prototype-mark-notes.py` 的 Design 解析、类别映射、噪音过滤逻辑（已定稿，只改编号来源）。
- **允许修改的层**：规范层、实现层、产物层（仅限 `.tmp/` 隔离验收工程）。
- **执行前置条件**：
  - 去构建计划 T-1 已按 §4.2 契约冻结 `shared/ui` 签名（四类锚点的取值来源与落地位置不再变）。
  - 去构建计划 T-2 产出 `templates/prototype/` 骨架（至少 `index.html`、`shared/ui/`、一条路由能渲染，且样板页 JSX 里零手写锚点）。
  - 用户已确认方案 A（旁挂）。
  - 在 `.tmp/` 下建隔离验收工程，不动真实项目。
- **不可逆动作**：无。删除 `templates/prototype-vite/` 与旧副本不在本轮。

## 2. 表象 → 根因映射

<!--
每条表象必须映射到根因。只能修单个实例、换一种输入仍会复现的改动，不得直接进入执行清单。
一个根因应尽量解释多个表象；无法解释时，标记为“待验证”，不要强行归并。
-->

| ID | 表象 | 级别 | 根因 ID | 根因所在层 | 复现证据 | 同根因的其他表象 | 当前判断 |
|---|---|---|---|---|---|---|---|
| P-1 | 每轮标注要复制整份原型、装依赖、构建 | P1 | RC-1 | 规范 | `skills/spm-prototype-mark/SKILL.md:27` | P-2、P-5 | 已确认 |
| P-2 | 原型一改，副本就漂移，需要重建副本并人工重挂编号 | P1 | RC-1 | 规范 | 同文件 `:59`（「先从最新 output/prototype/ 重建副本，再按稳定编号重新挂载」） | P-1 | 已确认 |
| P-3 | 页面源码里散落 `data-pm-mark="N"`，页面重写即全丢 | P1 | RC-1 | 规范 | 垃圾费管理 134 处编号属性（8 个 `.jsx` 文件），见 `notes.md` 与源码对照 | P-2 | 已确认 |
| P-4 | 零构建模板下 `import './styles/pm.css'`、`import raw from 'notes.md?raw'` 无法解析 | P0 | RC-2 | 实现 | 去构建计划 §4.2「预打包运行时与多文件 JSX 加载」的虚拟模块表只列 JS 包 | P-1 | 已确认 |
| P-5 | 页面根节点被壳层接管后 `data-pm-mark-page` 无承接位 | P1 | RC-3 | 实现 | 去构建计划 §4.2 锚点契约（`data-page` 由壳层按 `route.title` 输出、页面不手写锚点） | P-3 | 已确认（契约已定稿，实现待该计划 T-2） |
| P-6 | 备注文字必须随副本构建才能生效，无法只在交付前生成一次 | P2 | RC-4 | 规范 | `SKILL.md:44`（`notes.js` 用 `?raw` 静态导入） | P-1 | 已确认 |
| P-7 | 交付两版（评审无 mark / 交付有 mark）需要两套产物 | P1 | RC-4 | 规范 | 用户 m02788 原话 | P-6 | 已确认 |

## 3. 根因证据

### RC-1｜编号与备注都写进原型源码，标注因此必须依附一份副本

- **根因描述**：现有设计把「哪一条备注」和「哪一个控件」的对应关系编码为源码属性 `data-pm-mark="N"`，于是标注无法独立于原型源码存在：要标注就必须有一份可改源码的副本，副本一过期就必须重建，页面重写编号即全丢。
- **复现步骤**：
  1. 打开 `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prototypemark/src/modules/waste-fee/pages/BillListPage.jsx`。
  2. 搜索 `data-pm-mark`。
  3. 观察结果：编号硬编码在列头 `title:` 属性、`Form.Item`、`Button` 上，与备注内容无任何结构关系。
- **复现结果**：同一份 `notes.md` 的 96 条备注，对应源码里 134 处编号属性（8 个 `.jsx` 文件）；编号 42/43 还需经 `const infoMarks = { 状态: '42', 清运商户名称: '43' }` 动态映射才能挂上（`BillDetailPage.jsx:377/399`），编号 145 只能经 `okButtonProps` 透传（`ReconciliationPage.jsx:204`）——这些都是「编号必须存在于源码」带来的绕行。
- **为什么不是表象级补丁**：只要编号仍在源码里，原型每次重写都要重新分配、重新挂载、重新核对；把复制步骤省掉并不能消除这个耦合。零构建后复制变便宜，但「两份漂移」和「重写即重挂」都还在。
- **现有机制为什么没解决**：`SKILL.md:41` 只规定「id 只作内部对应，界面上不显示」，从未把编号从源码中移出；`references/prototype-mark-injection.md` 整篇都建立在「源码属性 + 组件读 `notes.js`」之上。
- **证据边界**：
  - **已证明**：编号全部在源码；`notes.md` 与源码编号需靠脚本交叉核对（`notesOnly`/`srcOnly`）才能发现缺口。
  - **仅推断**：把编号移出源码后，运行时按名匹配的命中率能覆盖现有 96 条的绝大多数——依据是 96 条里同页同控件名同锚点的重复为 0，锚点+控件名已是事实上的唯一键。
  - **已用 T-0 实测收窄**：在 58 条样本上，名字取自 `data-field` / `data-operation` 时命中 24/26 = 92.3%；只靠 DOM 文本猜名字只有 18/26 = 69.2%。所以「按名匹配」成立的前提是组件必须输出 `data-field`，不能靠读表头文本。剩下 8.7% 是样本自身的挂载遗漏（12 号缺 `data-operation`）与备注命名问题（1 号用汇总名），不是匹配机制的问题。
  - **待验证**：模板壳层与 `shared/ui` 是否真的对每个控件都输出 `data-field` / `data-operation` / `data-page` / `data-state`。契约已写进去构建计划 §4.2（含取值优先级、落地位置、四条约束），但仍需该计划 T-1 的测试页证据与 T-2 的样板页零手写证据；本计划 T-3 会在真实 Design 上做一次覆盖核验。

### RC-2｜零构建 loader 不处理 CSS 与非 JS 资源

- **根因描述**：`index.html` 内置的 loader 只做「虚拟包名映射 + Babel 转译 `.jsx`」，没有 Vite 的 CSS 注入与 `?raw` 导入。现有注入方案的两条导入（`import './styles/pm.css'`、`import raw from '../../../notes.md?raw'`）在该 loader 下都不成立。
- **复现步骤**：
  1. 按去构建计划 §4.2「预打包运行时与多文件 JSX 加载」的虚拟模块表实现 loader。
  2. 在页面里 `import './styles/pm.css'`。
  3. 观察结果：loader 把 `.css` 当未知模块，`fetch` 回 CSS 文本后交给 Babel 解析，报语法错误。
- **复现结果**：去构建计划已把这条列为「虚拟模块表只列 JS 包」的直接后果；本轮不改 loader。
- **为什么不是表象级补丁**：在 loader 里加 CSS 支持等于重造 Vite，与「去构建」目标冲突。正解是让 Mark 自带 `<link>` 与 `<script>`，完全不经过模块系统。
- **现有机制为什么没解决**：`SKILL.md:44` 与 `references/prototype-mark-injection.md:143` 都假定 Vite 存在。
- **证据边界**：
  - **已证明**：现有两条导入在零构建 loader 下无定义。
  - **仅推断**：`<link>` + `defer <script>` 足以在首屏后挂载，无需模块系统。
  - **待验证**：零构建下首屏渲染完成的时刻（loader 是异步 fetch+Babel），需实测 `data-page` 出现时机。

### RC-3｜页面级编号没有源码承接位

- **根因描述**：页面级备注（`page` 锚点）原来挂在页面根容器的 `data-pm-mark-page="N"` 上；新模板由壳层自动包裹 `<div data-page={route.title}>`，页面自己不再写根容器，编号无处可写。去构建计划 §4.2 已把「`data-page` 由壳层按 `route.title` 输出、页面 JSX 一律不手写锚点」写成契约，所以页面级备注的承接位只能是「按页面名匹配 DOM」，不能再往源码里塞属性。
- **复现步骤**：
  1. 读去构建计划 §4.2 的锚点组件接口契约表（`data-page` 行）与 §7.1 T-2 的「升级壳层（`App.jsx` 自动包裹 `data-page`…）」。
  2. 对比 `skills/spm-prototype-mark/SKILL.md:40` 的「页面级规则用 `data-pm-mark-page="N"`」。
  3. 观察结果：壳层产出的容器不在页面文件里，页面无法给它加属性。
- **复现结果**：垃圾费管理 6 个页面各有 1 条页面级备注（编号 1/19/41/91/103/131），全部依赖 `data-pm-mark-page`。
- **为什么不是表象级补丁**：把编号写进 `routes.jsx` 只是换了个存放位置，仍然要求「原型源码里存编号」，RC-1 未解；且 `routes.jsx` 属于原型文件，标注仍会污染原型。
- **现有机制为什么没解决**：现有规范从未设想壳层接管页面根节点。
- **证据边界**：
  - **已证明**：壳层将自动产 `data-page`；页面级编号原承接位消失。
  - **仅推断**：页面级备注可以完全不依赖任何源码属性，只按「页面名」匹配 `[data-page]` 容器。
  - **待验证**：同名页面（列表与详情若标题相同）是否会在同一时刻共存于 DOM。

### RC-4｜备注内容必须随源码构建，交付两版无法共用一套产物

- **根因描述**：`notes.md` 经 `?raw` 静态导入进 bundle，意味着「有没有备注」在构建时就被决定；交付两版（评审版无 mark、交付版有 mark）只能各构建一次、各存一份。
- **复现步骤**：
  1. 读 `SKILL.md:44` 与样本 `output/prototypemark/src/shared/pm/notes.js` 首行 `import raw from '../../../notes.md?raw'`。
  2. 设想删掉 `notes.md` 后重新构建。
  3. 观察结果：构建失败（模块找不到），而非「静默无角标」。
- **复现结果**：现有实现下「无 mark 版」必须另存一份代码或另一套构建参数。
- **为什么不是表象级补丁**：把 `notes.md` 改成可选构建参数，仍要求两套构建与两份产物；而用户要的是同一个 URL、同一份产物、只换一个文件。
- **现有机制为什么没解决**：现有规范只有「副本」这一种产物形态，没有「同一份原型、两种加载状态」的概念。
- **证据边界**：
  - **已证明**：静态导入使 notes 的存在性变成构建期常量。
  - **仅推断**：运行时 `fetch` 一个可能 404 的 `mark/notes.md`，即可把「有没有备注」变成部署期开关。
  - **待验证**：Cloudflare Pages 对不存在的 `mark/notes.md` 返回 404 还是 SPA 回退到 `index.html`（若回退，需按内容特征判定）。

## 4. 三层归属

<!--
三层可以形成传播链，但不得把一层的完成写成另外两层完成。
规范层回答“应该是什么”；实现层回答“系统如何稳定执行”；产物层回答“最终生成了什么、用户看到什么”。
-->

| 根因/改动 ID | 根因或改动 | 修复层 | 规范层依赖 | 实现层依赖 | 产物层证据 | 不替代的验收 |
|---|---|---|---|---|---|---|
| RC-1 / F-1 | 编号移出源码，改为 notes.md 单一来源 + 运行时按名匹配 | 规范 + 实现 | `SKILL.md` 第 5 步改为不写源码属性；`references` 重写锚点节 | `mark/mark.js` 匹配器；四类锚点由去构建计划 §4.2 契约提供 | 隔离工程里页面 `.jsx` 零 `data-pm-mark` 且角标正常 | 不能替代「角标准确贴在对应控件上」的目视验收 |
| RC-2 / F-2 | CSS 与脚本改为 `index.html` 两行引用 | 实现 | `references` 删除 Vite 注入写法 | `templates/prototype/index.html` | 零构建下角标样式正确、无 FOUC | 不能替代浮窗交互验收 |
| RC-3 / F-3 | 页面级备注只按 `[data-page]` 匹配 | 规范 + 实现 | `SKILL.md:40` 改口径 | `mark.js` 页面级分支 | 6 个页面各有页面级条目且只在面板展开 | 不能替代「页面级内容确实只属该页」的事实核对 |
| RC-4 / F-4 | `mark/notes.md` 是否存在即开关 | 规范 + 实现 | `SKILL.md` 增交付两版流程 | `mark.js` 的 fetch 容错 | 删掉 `mark/notes.md` 后刷新：零角标、零报错、控制台无红字 | 不能替代「交付版角标齐全」的验收 |
| RC-1 / F-5 | 抽取脚本不再扫源码编号 | 实现 | 无 | `prototype-mark-notes.py` | 脚本在无任何源码属性的工程上仍能产出 notes.md | 不能替代「脚本报出的缺口被人工补过」 |

### 4.1 规范层

- **权威文件**：
  - `D:/work/ShitPM/skills/spm-prototype-mark/SKILL.md`
  - `D:/work/ShitPM/references/prototype-mark-injection.md`
  - `D:/work/ShitPM/USAGE.md` §6.3
- **本轮修复的规则**：
  - 标注产物只有三件：`mark/notes.md`（数据）、`mark/mark.js`（运行时）、`mark/mark.css`（样式）；原型页面 `.jsx` 一字不动。
  - 编号只活在 `notes.md` 里，`N` 是给人读的序号（研发说「第 12 条」），不再对应任何源码属性。
  - 匹配键是「页面名 + 控件名 + 锚点」；同页同控件名同锚点必须唯一，重复时在 `notes.md` 的 `##` 行尾追加第 4 段区块名。
  - 页面级备注不写任何源码属性，只按页面名匹配。
  - 交付两版共用一份原型与一个 URL：评审版不放 `mark/notes.md`，交付版放回。
- **规则不负责的内容**：控件名如何从 Design 抽出来（由脚本负责）、某个控件该写哪几类内容（由五类追问与脚本缺口清单负责）。
- **规范层完成条件**：
  - `SKILL.md` 里不再出现 `output/prototypemark/`、`npm ci`、`npm run build`、`?raw`、`data-pm-mark` 作为必需步骤。
  - `references/prototype-mark-injection.md` 的「MarkLayer 组件」一节改为旁挂版，旧 Vite 写法整节删除而不是并列保留。
  - `USAGE.md` §6.3 与两处规范表述一致，无相反说法。

### 4.2 实现层

- **权威实现或真实消费者**：
  - `D:/work/ShitPM/templates/prototype/mark/mark.js`（新建，从现有 219 行 `MarkLayer.jsx` 移植逻辑，去掉 React 依赖，改原生 DOM）
  - `D:/work/ShitPM/templates/prototype/mark/mark.css`（新建，从现有 `pm.css` 移植）
  - `D:/work/ShitPM/templates/prototype/index.html`（加 `<link rel="stylesheet" href="mark/mark.css">` 与 `<script src="mark/mark.js" defer></script>`）
  - `D:/work/ShitPM/scripts/python/prototype-mark-notes.py`
- **本计划不修改 `shared/ui`**：四类 DOM 锚点由去构建计划 §4.2「锚点组件接口契约」负责（该计划 T-1 定形状并冻结签名、T-2 落地、`devcheck.js` 第 11 项检测缺失与重复）。本计划 T-3 只做「锚点覆盖核验」：拿 `notes.md` 的每个「页面 + 控件名 + 锚点」去 DOM 里找，找不到就记缺口，交回该计划处理，不在本计划里改组件。
- **`mark.js` 依赖的锚点契约（权威定义在去构建计划 §4.2，此处只摘与匹配相关的部分）**：

  | 匹配键 | 取哪个属性 | 由谁输出 | 缺失时本计划的行为 |
  |---|---|---|---|
  | 页面 | `[data-page]`，值 = `route.title` | 壳层 `App.jsx` | 整页不挂角标，`console.warn` 报页面名 |
  | 字段 | `[data-field]`，值 = 列名 / 项名 / 表单标签原值 | `DataTable`、`DetailList`、`FormSection` | 该条进缺口清单，不画角标 |
  | 操作 | `[data-operation]`，值 = 动作名原值 | `FlowActions`、`BatchBar`、`RowActions`、`ActionBar`、`PageHeader` | 该条进缺口清单，不画角标 |
  | 状态 | `[data-state]`，值 = 状态名原值 | `StatusTag` | 该条进缺口清单，不画角标 |

- **本轮修复的机制**：
  - 运行时匹配：先按 `[data-page="页面名"]` 收窄 scope，再按锚点找元素——`field` 取 `th [data-field]` 优先、其次 `[data-field]`；`input` 取非 `th` 的 `[data-field]`；`action` 取 `[data-operation]`；`page` 不找元素，只进面板。
  - 同名多命中：同页同锚点同名时取文档序第一个可见元素（与现有 `MarkLayer` 的 `seen` 去重一致）；若该页确有两个同名同锚点控件，说明 `notes.md` 需要第 4 段区块名（D-4 的备选 B），由 T-3 实测决定是否启用。
  - 匹配不到的元素进 `console.warn` 缺口清单（仅 localhost 或 `?mark=1` 时打印），不画角标、不报错。
  - 加载时序：`defer` 脚本 → `DOMContentLoaded` 后轮询 `[data-page]`（间隔 100ms，上限 5s）→ 首帧到位后 `collect()`，并用 `MutationObserver`（节流 200ms）跟随路由切换重扫。
  - 容错：`fetch('mark/notes.md')` 失败（404 或 `file://` reject）时静默 `return`，不创建任何 DOM。
- **实现层不承担的判断**：某个控件该不该有标注、标注内容对不对、页面级条目归属哪一页——这些是 Design 事实与人工判断。
- **实现层完成条件**：
  - 在无任何 `data-pm-mark` 属性的隔离工程上，96 条口径的样本能挂出角标，且与手工挂载版的角标位置一一对应。
  - `notes.md` 每条都能在 DOM 里找到锚点或落进缺口清单，缺口清单条数为 0（或有明确归因并已交回去构建计划）。
  - 删除 `mark/notes.md` 后刷新，`document.querySelectorAll('.pm-badge').length === 0` 且控制台零 error。
  - 现有组件缺陷修复全部保留：`.ant-table-measure-row` 去重、`inViewport` 视口裁剪、同编号只保留文档序第一个可见元素。
  - 回归测试 `python D:/work/ShitPM/scripts/python/test-prototype-mark-notes.py` 与 `test-shitpm-regression.py` 仍通过。

### 4.3 产物层

- **目标产物**：
  - `D:/work/ShitPM/.tmp/mark-sidecar-acceptance/`（隔离验收工程，用完评估清理）
  - 同一工程连续两次部署到同一个 Cloudflare Pages 项目：第一次不放 `mark/notes.md`（评审版），第二次放回（交付版）
- **本轮要证明的结果**：
  - 评审版：打开 URL，页面与普通原型完全一致，无角标、无面板、无控制台报错。
  - 交付版：同一个 URL，角标出现、浮窗内容正确、右下角「本页 N 条备注」可展开。
  - 页面 `.jsx` 在整个过程中未被修改（用 git diff 或文件哈希证明）。
- **产物层不接受的替代证据**：仅脚本 exit 0、仅 `python -m http.server` 下能看、仅 `mark.js` 单测通过。
- **产物层完成条件**：
  - 两版在同一 URL 上的浏览器截图与 `pageerror` 记录。
  - `notes.md` 手改一行文字 → 刷新即见，不需要任何构建。
  - 6 个页面 × 3 个角色的角标数与 `notes.md` 条目数对得上（页面级只进面板）。

## 5. 用户必须决策的事项

<!--
涉及产品事实、核心流程、角色权限、状态、数据范围、系统边界或不可逆范围时必须停下来询问。
没有用户决策时，不得用“看起来合理”的默认值代替。
-->

| ID | 决策问题 | 为什么阻塞 | 选项及取舍 | 影响层 | 影响范围 | 当前状态 |
|---|---|---|---|---|---|---|
| D-1 | Mark 的形态：复制副本 vs 旁挂三文件 | 决定本轮全部改动方向 | A：旁挂（不复制、不改源码）；B：继续复制（零构建后复制便宜，但编号仍在源码、两份漂移） | 规范 + 实现 | 全部 | 已决策：A（用户 m02782/m02787 后确认） |
| D-2 | 交付两版如何区分 | 决定是否需要两套产物 | A：同一 URL，`mark/notes.md` 存在与否作开关；B：两套产物各部署一次 | 规范 | 部署流程 | 已决策：A（用户 m02788） |
| D-3 | 是否继续为「上传时不暴露工具脚本」做隔离 | 决定要不要临时目录部署或 `.assetsignore` | A：不做，一个 URL；B：改部署目录只放网页文件 | 实现 | 部署脚本 | 已决策：A（用户 m02851「这个无所谓，没有人会下载的。一个URL」） |
| D-4 | 同页同控件名不同锚点（垃圾费管理 4 处）如何区分 | 决定 `notes.md` 是否需要第 4 段 | A：锚点本身就是区分键，无需第 4 段；B：所有条目统一加第 4 段区块名 | 规范 | `notes.md` 格式 | 已决策：A（实测同页同控件名同锚点重复 0 处） |
| D-5 | 控件类型×五类矩阵（`docs/plans/2026-11-22-prototype-mark-control-matrix.md`）是否并入 references | 决定规范体量 | A：并入，防漏；B：不并入，只留五类追问 | 规范 | `references` | 移出本轮：见 §10 O-1（矩阵属内容质量标准，与形态重构正交；本轮若并入会同时改规范内容与规范形态，出问题无法归因） |

## 6. 执行顺序

<!--
先执行证据和决策，再执行规范层，随后执行实现层，最后验证产物层。
如果某一步的前置条件不成立，停止并报告，不跳过或自行降级。
-->

| 步骤 | 前置条件 | 层级 | 动作 | 修改范围 | 交付物 | 完成判据 | 失败后的动作 |
|---|---|---|---|---|---|---|---|
| T-0 | 无 | 证据 | 在 `templates/prototype/` 尚未就绪时，先用现有 Vite 样本（`D:/work/ShitPM/.tmp/prd-narrative-sequence-20261026/租金清分/output/prototypemark/`）做「按名匹配」可行性探针：用 Playwright 注入一段只按 `data-page`/`data-field`/`data-operation` 匹配的脚本，统计 58 条样本的命中率 | `.tmp/` | 命中率与未命中清单 | 命中率 ≥ 90%，未命中项能逐条说出原因（动态挂载、重名、无锚点） | 命中率不足时停止，重新评估 D-1，不改规范 |
| T-1 | T-0 完成 | 规范 | 重写 `references/prototype-mark-injection.md`：锚点节改为「按名匹配」、注入节改为「index.html 两行」、删除 Vite 的 `?raw` 与 CSS 导入写法、新增「交付两版」与「同页重名」两小节 | `references/prototype-mark-injection.md` | 新规范文本 | 全文搜索 `?raw`、`npm ci`、`output/prototypemark` 零命中 | 停止，回到 T-0 补证据 |
| T-2 | T-1 完成 | 规范 | 改写 `skills/spm-prototype-mark/SKILL.md`：删掉复制与构建两步，第 5 步从「加源码属性」改为「核对控件名与锚点」，新增交付两版步骤 | `skills/spm-prototype-mark/SKILL.md` | 新 SKILL | 初始化流程 ≤ 5 步，且没有一步要求改原型源码 | 停止 |
| T-3 | T-2 完成 且 去构建计划 T-2 已产出四类锚点 | 实现 | 在 `templates/prototype/mark/` 写 `mark.js` 与 `mark.css`（移植现有 `MarkLayer.jsx` 与 `pm.css`，去 React 依赖）；在 `index.html` 加两行；用真实 `notes.md` 核验四类锚点覆盖度（缺口记录交回去构建计划，不改 `shared/ui`） | 模板文件 | 可用的旁挂运行时 | 隔离工程里角标、浮窗、面板、高亮全部可用 | 定位到具体缺陷修；若根因在壳层契约则停止上报 |
| T-4 | T-3 完成 | 实现 | 改 `prototype-mark-notes.py`：页面级编号改为输出页面名（不再需要源码 `data-pm-mark-page`）；补「notes 里有、DOM 里找不到」的运行时缺口提示 | 脚本 | 新版脚本 | 在零属性工程上仍产出完整 notes.md，且 9 用例通过 | 停止，保留旧脚本 |
| T-5 | T-4 完成 | 产物 | 在 `.tmp/mark-sidecar-acceptance/` 用一份真实 Design 跑端到端：脚本产出 notes.md → 浏览器验角标 → 删 notes.md 验静默 → 放回验恢复 | `.tmp/` | 验收记录与截图 | 两版在同一份原型上行为正确，页面 `.jsx` 哈希未变 | 记录具体缺口并按根因回 T-1 或 T-3 |
| T-6 | T-5 完成 | 产物 | 用 `python -m http.server` 与 `npx wrangler pages deploy "."` 各部署一次，验同一个 URL 的评审版与交付版 | 外部 CF 项目 | 两个 URL 的访问记录 | 评审版零角标、交付版角标齐全，且是同一个 URL | 若 Pages 对缺失 `mark/notes.md` 回退 `index.html`，改为按内容特征判定并回 T-3 |

## 7. 每步完成判据

### 7.1 步骤判据

#### T-0｜按名匹配可行性探针（已执行，实测结果见本节末）

- **输入**：现有 Vite 样本 `D:/work/ShitPM/.tmp/prd-narrative-sequence-20261026/租金清分/output/prototypemark/`（含 `notes.md` 16408 字节、58 条备注、7 个页面）、Playwright。
- **动作**：写一段独立注入脚本，只用 `[data-page]` / `[data-field]` / `[data-operation]` 三个选择器，遍历 `notes.md` 的每条「页面 + 控件名 + 锚点」，记录命中元素与未命中项。脚本分四轮迭代（`D:/work/ShitPM/.tmp/t0-*.mjs`）：第一轮只按 `th` / `.ant-form-item-label` / `button` 取名字，第二轮扩到 placeholder / aria / tab / summary，第三轮改用「从元素自身位置推导名字」并对 `data-field` 优先，第四轮把「元素是否已渲染」从「匹配质量」里剥离。
- **必须留下的证据**：命中率数字、未命中条目清单及逐条原因、脚本原文路径。
- **完成判据**：
  - 命中率 ≥ 90%。
  - 未命中项每条都有可归因的原因（动态挂载、同页重名、DOM 里确无该元素）。
  - 结论能回答「编号移出源码后，现有 96 条还挂不挂得上」。
- **实测结果（2026-11-23 00:33，已执行）**：
  - **名字取自 `data-field` / `data-operation` 时：24/26 命中 = 92.3%**（`self:data-field` 15/15、`self:data-operation` 9/10）。→ 达到 ≥90% 判据。
  - **只靠 DOM 文本猜名字时：18/26 = 69.2%**（`formLabel` 3/3、`button` 10/11、`sibling` 3/9、`th` 1/1、`placeholder` 0/1）。→ 不到 90%，说明「猜文本」这条路不成立，必须由组件输出 `data-field`。
  - 两个未命中都有明确原因：12 号「导出合同附件」的 `<Button>` 只有 `data-pm-mark`、没有 `data-operation`（`RentCalculator.jsx:181`），属样本自身的挂载遗漏；1 号「批量操作按钮（提交/通过/驳回/确认应收等）」是编辑性汇总名，DOM 里只有「批量提交」，属 `notes.md` 的命名问题而非匹配问题。
  - **覆盖率另算**：58 条备注在默认态只有 26 条元素渲染（28 条可见 + 2 条在 DOM 不可见 + 28 条当前状态不渲染），但这是「页面状态」问题不是「匹配」问题——勾选行、切页签、开抽屉后新出现的元素仍 100% 命中（4 组交互：3/3、3/3、5/5、4/6）。4/6 的两个失败与上条同因。
- **不能据此宣布的结论**：不能据此宣布零构建模板下也能命中——样本仍是 Vite 工程，`data-field` 由人工写在源码里。本轮只证明「有 `data-field` 就能按名匹配」，不证明「新模板会自动输出 `data-field`」，后者是 T-3 的验收项。

#### T-1｜重写 references

- **输入**：T-0 结论、`references/prototype-mark-injection.md`（670 行）。
- **动作**：改四节——「锚点与编号」改按名匹配、「标注数据」保留 md 格式并补第 4 段说明、「用脚本生成 notes.md」去掉源码扫描依赖、「MarkLayer 组件」整节换成旁挂版 `mark.js` 与 `mark.css` 代码围栏。
- **必须留下的证据**：改后行数、`?raw`/`npm ci`/`output/prototypemark` 的 grep 结果、代码围栏成对检查。
- **完成判据**：
  - 三个关键词零命中。
  - 围栏数为偶数且每段语言标记正确。
  - 「交付两版」「同页重名」「运行时缺口提示」三个小节各自有可执行步骤，不是描述性文字。
- **不能据此宣布的结论**：不能据此宣布实现可用。

#### T-2｜改写 SKILL

- **输入**：T-1 后的 references。
- **动作**：初始化流程从 7 步压到 ≤5 步（检查工程 → 跑脚本 → 补缺口 → 核对控件名 → 验交互），删掉复制、构建两步；第 5 步改为「对照源码确认 notes.md 里的控件名与该页实际控件一致」；新增「交付两版」小节。
- **必须留下的证据**：新旧步骤对照、全文关键词检查。
- **完成判据**：
  - 没有任何一步要求修改原型 `.jsx`。
  - `npm`、`build`、`?raw`、`prototypemark` 零命中。
  - 「交付两版」写明「评审版不放 `mark/notes.md`，交付版放回，同一个 URL」。
- **不能据此宣布的结论**：不能据此宣布 SKILL 已被正确触发，触发行为需另测。

#### T-3｜旁挂运行时

- **输入**：`templates/prototype/`（去构建计划 T-2 产物，含四类锚点）、现有 `MarkLayer.jsx` 219 行、`pm.css`、一份真实 `notes.md`（建议垃圾费管理 96 条）。
- **动作**：把 React 组件改写成原生 DOM 脚本；保留全部已修缺陷（measure-row 去重、视口裁剪、同编号只留首个可见元素）；`index.html` 加两行；逐个页面核验 `notes.md` 的「页面 + 控件名 + 锚点」能否在 DOM 里找到对应 `[data-page]`/`[data-field]`/`[data-operation]`，找不到的记成缺口清单并归因（锚点未输出 / 控件名与设计不一致 / 该控件当前状态不渲染）。
- **必须留下的证据**：`mark.js` 与 `mark.css` 行数、`index.html` diff、浏览器截图与 `pageerror` 记录。
- **完成判据**：
  - 隔离工程 6 页角标全出，位置与手工挂载版一致。
  - 缺口清单条数为 0，或每条都有归因且已写成回交去构建计划的具体条目。
  - 删 `mark/notes.md` 后 `.pm-badge` 数量为 0、控制台零 error。
  - 路由切换后角标跟随刷新（`MutationObserver` 生效）。
- **不能据此宣布的结论**：不能据此宣布线上 Cloudflare 表现一致。

#### T-4｜脚本去源码依赖

- **输入**：`scripts/python/prototype-mark-notes.py`（907 行）、`test-prototype-mark-notes.py`（342 行）。
- **动作**：页面级编号不再依赖 `data-pm-mark-page` 扫描，改输出页面名；`scan_source_marks` 保留但降级为「可选：若源码仍有属性则核对」；新增运行时缺口说明。
- **必须留下的证据**：脚本 diff、9 用例输出、回归套件输出。
- **完成判据**：
  - 在零属性工程上脚本仍产出完整 `notes.md`。
  - `ALL 9 prototype-mark-notes TESTS PASSED!`
  - `ShitPM 回归测试通过：4 个回归层用例；直接测试脚本 5 个`
- **不能据此宣布的结论**：不能据此宣布 notes 内容质量合格。

#### T-5｜端到端产物

- **输入**：一份真实 Design（建议垃圾费管理，已有 96 条对照基线）、新模板。
- **动作**：在 `.tmp/mark-sidecar-acceptance/` 生成原型 → 跑脚本 → 浏览器验两版 → 记录页面 `.jsx` 哈希。
- **必须留下的证据**：两版截图、`pageerror` 记录、`.jsx` 哈希前后对比、手改 `notes.md` 一行后的热更新记录。
- **完成判据**：
  - 评审版零角标零报错；交付版角标数与条目数对得上。
  - 手改一行 → 刷新即见，无构建。
  - 页面 `.jsx` 哈希未变。
- **不能据此宣布的结论**：不能据此宣布研发/测试能独立完成实现判断（需另做试读）。

#### T-6｜真实部署

- **输入**：T-5 验收工程、`wrangler.toml`、Cloudflare 账号。
- **动作**：先部署评审版，再放回 `mark/notes.md` 部署交付版，两次同一个项目。
- **必须留下的证据**：两次部署命令输出、同一个 URL、两版页面表现记录。
- **完成判据**：
  - 两次部署 URL 相同。
  - 评审版无角标；交付版角标齐全。
  - 若 Pages 对缺失文件回退 `index.html`，已改为按内容特征判定且仍然正确。
- **不能据此宣布的结论**：不能据此宣布 Mark 内容已被研发认可。

### 7.2 每项改动卡

#### F-1｜编号移出源码

- **表象**：页面源码散落 `data-pm-mark`，页面重写即全丢，副本过期要重挂。
- **根因**：RC-1，标注与源码强耦合。
- **根因证据**：垃圾费管理 96 条备注对应 134 处源码属性（8 个文件）；42/43/145 需动态映射与 `okButtonProps` 绕行。
- **修复层**：规范层 + 实现层。
- **修改内容**：`notes.md` 成为编号唯一来源；`mark.js` 按「页面 + 控件名 + 锚点」匹配 DOM。
- **不修改哪一层**：产物层的业务事实不改——备注内容仍来自 Design。
- **最终产物证据**：页面 `.jsx` 零 `data-pm-mark` 且角标正常。
- **仅有哪种证据时仍不能宣布完成**：仅「角标数对得上」不能宣布完成，必须目视确认每个角标贴在该控件边界内。

#### F-2｜CSS 与脚本改外部引用

- **表象**：零构建下 `import './styles/pm.css'` 与 `?raw` 无法解析。
- **根因**：RC-2，loader 不管 CSS 与非 JS 资源。
- **根因证据**：去构建计划 §4.2「预打包运行时与多文件 JSX 加载」的虚拟模块表只列 JS 包。
- **修复层**：实现层。
- **修改内容**：`index.html` 加 `<link>` 与 `defer <script>`；不再经过模块系统。
- **不修改哪一层**：不改 loader 本身。
- **最终产物证据**：零构建下样式正确、无 FOUC。
- **仅有哪种证据时仍不能宣布完成**：仅样式出现不能宣布完成，浮窗层级（z-index 9994–9999）与遮罩下隐藏需实测。

#### F-3｜页面级按名匹配

- **表象**：壳层接管页面根节点后 `data-pm-mark-page` 无承接位。
- **根因**：RC-3。
- **根因证据**：去构建计划 §4.2 锚点契约表「壳层 `App.jsx`｜`data-page`｜`route.title`｜页面内容区根 `<div>`，每页唯一」与 §7.1 T-2「升级壳层（`App.jsx` 自动包裹 `data-page`）」。
- **修复层**：规范层 + 实现层。
- **修改内容**：页面级备注只按页面名匹配 `[data-page]`，不写任何源码属性。
- **不修改哪一层**：不改壳层。
- **最终产物证据**：6 个页面各有页面级条目，且只在右下角面板展开。
- **仅有哪种证据时仍不能宣布完成**：仅面板能展开不能宣布完成，需确认同名页面不会串条目。

#### F-4｜notes.md 作开关

- **表象**：交付两版需两套产物。
- **根因**：RC-4。
- **根因证据**：`notes.js` 首行 `import raw from '../../../notes.md?raw'`，删文件即构建失败。
- **修复层**：规范层 + 实现层。
- **修改内容**：运行时 `fetch`，404 或 reject 时静默 return。
- **不修改哪一层**：不改部署方式（仍一个 URL）。
- **最终产物证据**：删文件后零角标零报错，放回后角标齐全。
- **仅有哪种证据时仍不能宣布完成**：本地删文件通过不能宣布完成，Cloudflare Pages 的 404 行为需实测。

#### F-5｜脚本去源码依赖

- **表象**：脚本需要扫源码编号才能对上锚点。
- **根因**：RC-1。
- **根因证据**：`scan_source_marks()` 返回值被 `build()` 用作 `label_to_id`。
- **修复层**：实现层。
- **修改内容**：页面级改输出页面名；源码扫描降级为可选核对。
- **不修改哪一层**：不改 Design 解析、类别映射、噪音过滤。
- **最终产物证据**：零属性工程上脚本仍产出完整 `notes.md`。
- **仅有哪种证据时仍不能宣布完成**：脚本跑通不能宣布完成，notes 内容仍需人工补三类缺口。

## 8. 失败/停止条件

<!--
停止条件必须对应可观察的失败信号，并说明停止、回滚还是请求用户决策。
-->

| 触发条件 | 说明 | 处理动作 | 是否允许继续 |
|---|---|---|---|
| T-0 命中率 < 90% | 「按名匹配」前提不成立 | 停止，重新评估 D-1（旁挂 vs 复制） | 否 |
| 模板 `shared/ui` 未按契约输出 `data-field`（T-3 核验时发现缺项） | 匹配器没有锚点来源 | 记录缺项清单（哪个组件、哪个字段、期望值），停止，交回去构建计划修组件；本计划不改 `shared/ui` | 否（等对方修完再续） |
| 壳层 `data-page` 与页面名不一致（如路由 title 与 Design 页面名不同） | 匹配整体错位 | 停止，先定「页面名以哪一处为准」 | 否 |
| Cloudflare Pages 对缺失 `mark/notes.md` 回退 `index.html` | 开关判定失效 | 改为按内容特征判定（首行非 `<!--` 或含 `## ` 才解析），记录证据 | 是（限本项） |
| 去构建计划改了 `shared/ui` 锚点契约（如把 `data-field` 改名或改取值来源） | 本计划的匹配器与文档会立刻失效 | 停止，按新契约重算匹配规则，同步改 `mark.js` 与本计划 §4.2 摘录 | 否（改完再续） |
| 仅本地 `http.server` 通过但 CF 未验 | 证据不足 | 标记部分完成，不得宣布完成 | 否 |

## 9. 最终验收

<!--
最终验收必须分层记录。规范、实现和产物三类结果分别填写；任何一类未完成，都只能报告“部分完成”。
-->

### 9.1 规范是否正确

- **权威文件**：`skills/spm-prototype-mark/SKILL.md`、`references/prototype-mark-injection.md`、`USAGE.md` §6.3。
- **规则一致性证据**：三处都写「旁挂三文件 + 按名匹配 + notes.md 作开关」，无 Vite 残留。
- **冲突表述检查**：全文 grep `?raw`、`npm ci`、`npm run build`、`output/prototypemark`、`data-pm-mark` 应为零命中（或仅在「已废弃」说明中出现）。
- **高影响未决事项**：无。D-1～D-4 已决；D-5（矩阵是否并入）已移出本轮，见 §5 与 §10 O-1。
- **结论**：待执行后填写。

### 9.2 实现是否正确

- **修改文件**：`templates/prototype/mark/mark.js`、`mark.css`、`index.html`、`scripts/python/prototype-mark-notes.py`。（`shared/ui` 不在本计划修改范围，四类锚点由去构建计划 §4.2 与 T-1/T-2 负责）
- **确定性行为证据**：`test-prototype-mark-notes.py` 9 用例、`test-shitpm-regression.py` 全套、`mark.js` 匹配器的未命中清单。
- **消费者/回归证据**：`templates/prototype/` 5 张样板页在带 `mark/notes.md` 与不带两种状态下均零 error。
- **基线失败与本轮失败**：需区分「模板本身未建好」与「mark 运行时缺陷」。
- **结论**：待执行后填写。

### 9.3 产物是否有效

- **目标产物**：`.tmp/mark-sidecar-acceptance/` + 同一个 Cloudflare URL 的两版。
- **事实对照证据**：96 条基线（垃圾费管理）与脚本产出逐条对照。
- **真实场景/浏览器/研发试读证据**：两版截图、`pageerror`、手改热更新记录、页面 `.jsx` 哈希。
- **用户可见或可操作结果**：评审版像普通原型；交付版角标可点、面板可展开。
- **仍未验证的内容**：研发/测试不看 PRD 能否完成判断（需真实试读）。
- **结论**：待执行后填写。

### 9.4 总结结论

- **规范层**：待执行后填写。
- **实现层**：待执行后填写。
- **产物层**：待执行后填写。
- **本轮总状态**：待执行。
- **不得省略的负面结论**：本计划未执行前，不得认为旁挂形态已可替代现有复制形态。

## 10. 不在本计划中的问题

<!--
只记录发现但明确不纳入本轮的问题，不要在执行中顺手扩大范围。
-->

| ID | 问题 | 发现证据 | 为什么不纳入本轮 | 后续建议 | 是否需要用户决策 |
|---|---|---|---|---|---|
| O-1 | 控件类型×五类矩阵（58 行 8 组）是否并入 references | `D:/work/ShitPM/docs/plans/2026-11-22-prototype-mark-control-matrix.md` | 属内容质量标准，与形态重构正交；并入会扩大规范体量，且与规范形态改动混在一起后出问题无法归因 | 本轮结束后单独决策（D-5 已移出本轮，见 §5） | 是 |
| O-2 | 旧副本 `output/prototypemark/` 与 `templates/prototype-vite/` 的删除时机 | 去构建计划 D-5 | 须等新模板 T-5 验收通过，否则回退无路 | 去构建计划 T-5 后一并清理 | 否 |
| O-3 | `notes.hand.md`（手写版 128 条）与 `notes.md.bak` 等过程文件 | 垃圾费管理副本根目录 | 属历史对照材料，不影响新流程 | 需要时归档到 `.tmp/` | 否 |
| O-4 | 研发/测试「不打开 PRD 能否完成判断」的真实试读 | 本轮只有浏览器证据 | 需要真实研发参与，非 AI 可代 | 交付版上线后组织试读 | 是 |
| O-5 | 去构建计划里 `devcheck.js` 与 mark 缺口检测是否合并 | 去构建计划 §4.2（11 项 devcheck，第 11 项已专检锚点缺失与同页同名重复） | 两者都在 localhost 打警告，合并与否不影响本轮正确性 | 若重复度高再合并 | 否 |
