# Prototype Mark 旁挂式重构 迭代计划

> 日期：2026-11-23
> 状态：待执行（已于 2026-11-24 按实仓现状与 D-4 决策修订）
> 决策人：用户
> 执行人：AI
> 依据：`D:/work/ShitPM/docs/plans/2026-11-23-prototype-default-antd-theme-iteration-plan.md`（原型去构建计划，已于 commit `359d621` 落地）、`D:/work/ShitPM/templates/prototype/` 实仓代码、`D:/work/ShitPM/skills/spm-prototype-mark/SKILL.md`、`D:/work/ShitPM/references/prototype-mark-injection.md`、`D:/work/ShitPM/scripts/python/prototype-mark-notes.py`、用户 2026-11-22 至 2026-11-24 的多次确认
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
  - 备注文字抽取基线已存在：`scripts/python/prototype-mark-notes.py`（907 行）从 Design 的字段表、操作表、规则正文、`- 页面展示行为：` 行、`### 导出模板` 节机械抽取 `notes.md`，现行回归 `scripts/python/test-prototype-mark-notes.py` 9 用例基于旧 `output/prototypemark/` + `data-pm-mark` 夹具。（来源：`D:/work/ShitPM/scripts/python/prototype-mark-notes.py`、`D:/work/ShitPM/scripts/python/test-prototype-mark-notes.py`）
  - **零构建原型已在 commit `359d621` 落地**：`D:/work/ShitPM/templates/prototype/` 已创建（预打包 `vendor/runtime.js` + `vendor/babel.min.js` + `index.html` 多文件加载器 + `原型工具.bat`），`templates/prototype-vite/`、`prototype-source-check.py` 与 `prototype-shared-guard.py` 已删除。当前 `skills/spm-prototype-mark/SKILL.md:25` 仍引用已删除的 `prototype-source-check.py` 与 `package.json`，现行 Mark 初始化流程已不可运行。（来源：git `359d621` 与实仓文件核验）
  - 零构建 loader（`templates/prototype/index.html:111-115`、`167-170`）已支持 `.css` 导入，但**不支持 `notes.md?raw`**（仅支持 `.json` 与 Babel JS 转译，传入 `?raw` 会交给 Babel 报错）；且旁挂方案禁止修改 `src/main.jsx` 与 `src/App.jsx`，因此 CSS 与脚本均通过 `index.html` 外部引用加载。（来源：`D:/work/ShitPM/templates/prototype/index.html`）
  - 实仓 `shared/ui` 与壳层已实现四类 DOM 锚点基础输出，但存在必须由 `mark.js` 适配的结构特性与已知缺口（来源：2026-11-24 实仓代码逐行核验）：
    - 壳层 `src/App.jsx:253` 输出 `<div className="page-content" data-page={activeRoute.title}>`（位于 `#root` 内）；但 Ant Design 6 的 `<Modal>` / `<Drawer>`（如 `ListQueryDemo.jsx:343`）通过 Portal 挂载到 `document.body` 下，**在 `[data-page]` 外部**。若先按 `[data-page]` 收窄作用域，弹窗/抽屉内控件将 0 命中。
    - `DataTable` 在列头 `<th>`（`shared/ui/index.jsx:547-548`）与每个 `<td>` 单元格（`:606`）都输出 `<span data-field>`；`DetailList` 在标签（`DetailList.jsx:74`）和值（`:75`）都输出 `<span data-field>`；`FormSection`/`QueryCard`/`Toolbar` 的 `injectFormFieldAnchors` 在标签输出 `<span data-field>`（`shared/ui/index.jsx:144`），并在录入控件外包裹 `<div className="proto-field-control" data-field>`（`:116,151`）；`QueryCard`（`:391,411,425`）默认折叠超限筛选项（`display: none`）。若只按「`input` 取非 `th` 的 `[data-field]`」匹配，会把角标贴到小号 label 上，或在筛选项折叠时错落到表格首行 `<td>` 上。
    - 已核实的模板缺口：`MetricCard`（`shared/ui/index.jsx:335`）未输出 `data-field`；原生 `<Modal>` footer 按钮（`ListQueryDemo.jsx:343`）未经过 `injectOperationAnchors`、缺 `data-operation`；`<Tabs>`（`ListToolbarDemo.jsx:142`）无锚点属性。
    - `templates/prototype/src/shared/ui/` 已预打包进 `vendor/runtime.js`（修改 `shared/ui` 需重跑 `scripts/prototype-runtime-builder/` 构建）；因此本计划**不修改 `shared/ui`**，只在 T-3 核验并把上述及新增缺口记入 §10 O-6，交回模板运行时维护流单独修复。
  - 交付节奏由用户定为两次，同一个 Cloudflare 地址：「第一次是评审时会打开CF讲解，这个时候可以没有mark，因为评审后还会有修改。直到修改完成才会正式提供研发，也是CF地址。」（来源：用户原话，m02788）
  - `.cfignore` 已废弃：`templates/prototype/原型工具.bat:84` 已用 `robocopy "." ".pages-upload" /MIR ... /XF "原型工具.bat" "README.md" "wrangler.toml" ".gitignore"` 做上传目录整理并部署 `.pages-upload`；本计划只需把 `"notes.todo.md"` 加入 `/XF` 排除项（避免待处理缺口文件被发布到线上）。（来源：`D:/work/ShitPM/templates/prototype/原型工具.bat:84` 与用户 m02851 原话「一个URL」）
  - `notes.md` 数据格式沿用四级标题并扩展可选第 4 段：`# 页面名` / `## 编号 控件名 锚点 [区块或弹窗名]` / `### 类别` / `- 一行一条`；类别只能是 `口径`、`权限`、`流转`、`校验`、`结果`；锚点只能是 `field`、`input`、`action`、`page`。（来源：`D:/work/ShitPM/references/prototype-mark-injection.md:58-93` 与用户 2026-11-24 对 D-4 的确认）
  - 垃圾费管理实测：96 条备注、66 个不同控件名、6 个页面；同页同控件名但锚点不同的 4 处（季度账单｜季度 input:3/field:9、季度账单｜状态 input:6/field:14、季度账单｜清运商户名称 input:7/field:10、退场对账｜服务区或停车区 field:137/input:140）；同页同控件名且同锚点的重复 0 处。源码侧 `data-pm-mark` 共 134 处、分布在 8 个 `.jsx` 文件。（来源：对 `D:/work/交投软件中心/智慧服务区/垃圾费管理/output/prototypemark/notes.md` 与 `src/` 的脚本统计）
  - 现有组件实现可复用：`MarkLayer.jsx` 219 行（角标、浮窗、索引面板、`.ant-table-measure-row` 去重、`inViewport` 视口裁剪均已修好），`pm.css` 含 `z-index` 9994/9995/9996/9999 四层。（来源：`D:/work/ShitPM/references/prototype-mark-injection.md:143-646`）
- **当前已观察到的表象**：
  - 每做一次标注要复制一份完整原型、装依赖、构建；零构建后复制虽变便宜，但仍会出现「原型改一次、副本漂移一次」的两份维护。
  - 标注编号写死在页面源码里，原型页面一旦重写（用户已说明原型框架要重做），编号全丢、需人工重挂。
  - 零构建模板下 `?raw` 导入没有承接机制，且 `SKILL.md:25` 引用的旧脚本与 `package.json` 已不存在，现有注入流程直接报错。
  - 页面根节点被壳层自动接管 `data-page` 后，`data-pm-mark-page` 没有源码承接位。
  - 备注文字虽已由脚本生成，但脚本产物仍要落进副本、随副本构建，无法只在交付前生成一次。
- **当前尚未确认的事项**：
  - 零构建首屏冷启动时 `vendor/runtime.js`（约 3.8 MB）+ `vendor/babel.min.js`（约 3.2 MB）+ 多文件 Babel 编译总耗时及 `[data-page]` 就绪时机尚无实测（可能超过 5s）。
  - Cloudflare Pages 上 `fetch('./mark/notes.md', { cache: 'no-store' })` 在缺失文件时的实际响应（404 还是 SPA 回退 `index.html`）及同 URL 覆写发布后的缓存刷新表现未实测。
  - 上述已核实的 `shared/ui` 缺口（`MetricCard`、`Modal` footer、`<Tabs>`）在真实业务 Design（如垃圾费管理）中的实际阻塞数量需在 T-3 覆盖核验中确认。
- **本轮目标**：
  - 规范层：把 Mark 从「复制原型 + 改源码」改成「旁挂三文件 + 运行时按名匹配」，`SKILL.md`、`references/prototype-mark-injection.md` 及关联文档只保留这一条路径。
  - 实现层：产出 `templates/prototype/mark/mark.js` 与 `mark.css`，让编号不再进入任何页面 `.jsx`；重做 `prototype-mark-notes.py` 以支持无源码属性工程与可选第 4 段区块/弹窗名。
  - 产物层：在零构建模板上做出一个可评审的带标注原型——评审版无 `mark/notes.md`（静默无角标），交付版放回 `mark/notes.md` 即出现角标，两者同一个 URL。

### 1.2 执行边界

- **本轮范围**：
  - `D:/work/ShitPM/skills/spm-prototype-mark/SKILL.md`
  - `D:/work/ShitPM/references/prototype-mark-injection.md`
  - `D:/work/ShitPM/skills/spm-prototype/SKILL.md`（`:41` 移除 `output/prototypemark/` 副本口径）
  - `D:/work/ShitPM/README.md`（`:113` 更新职责说明）
  - `D:/work/ShitPM/USAGE.md`（`:54`、`:113` 与 `§6.3` 同步为旁挂模式）
  - `D:/work/ShitPM/scripts/python/stage-context.py`（`:358` 动作说明同步为旁挂口径）
  - `D:/work/ShitPM/templates/prototype/README.md`（补充 `mark/` 旁挂说明）
  - `D:/work/ShitPM/templates/prototype/mark/mark.js`（新建）
  - `D:/work/ShitPM/templates/prototype/mark/mark.css`（新建）
  - `D:/work/ShitPM/templates/prototype/index.html`（加两行引用）
  - `D:/work/ShitPM/templates/prototype/原型工具.bat`（`:84` `/XF` 增加 `"notes.todo.md"`；`:51` 补充 `.md` MIME）
  - `D:/work/ShitPM/scripts/python/prototype-mark-notes.py`（输入输出切到 `output/prototype/`，零属性确定性分配与复用编号，重名自动附加第 4 段区块名）
  - `D:/work/ShitPM/scripts/python/test-prototype-mark-notes.py`（夹具切到零属性 `output/prototype/`，覆盖编号稳定与第 4 段消歧）
- **本轮不修改**：
  - `D:/work/ShitPM/templates/prototype/src/` 全部源码（壳层 `App.jsx`、`shared/ui/`、`workflow.js`、`project.config.js`、`devcheck.js`、样板页）及 `vendor/runtime.js`——改动 `shared/ui` 需重打预打包运行时，已核实或新发现的组件锚点缺口统一记录到 §10 O-6，不在本计划顺手改组件。
  - 历史项目下的 `output/prototypemark/` 目录（见 §10 O-2，`templates/prototype-vite/` 已在 commit `359d621` 删除）。
  - 任何真实项目的 `output/prototype/`、Design、PRD。
  - `scripts/python/prototype-mark-notes.py` 的 Design 解析、类别映射与噪音过滤核心规则（本轮仅调整输入输出路径、编号分配/复用及重名第 4 段消歧逻辑）。
- **允许修改的层**：规范层、实现层、产物层（仅限 `.tmp/` 隔离验收工程）。
- **执行前置条件**：
  - commit `359d621` 已落地 `D:/work/ShitPM/templates/prototype/` 零构建模板及四类 DOM 锚点基础输出。
  - 用户已确认 D-1～D-4（包括 2026-11-24 确认支持可选第 4 段区块/弹窗名）。
  - 在 `.tmp/` 下建隔离验收工程，不动真实项目。
- **不可逆动作**：无。删除历史项目 `output/prototypemark/` 旧副本不在本轮。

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
| P-4 | 零构建模板下 `import raw from 'notes.md?raw'` 无法解析，且旁挂方案不可改 `src/main.jsx` | P0 | RC-2 | 实现 | `templates/prototype/index.html:111-132` 只处理 `.css`/`.json`/JS，不处理 `?raw` | P-1 | 已确认 |
| P-5 | 页面根节点被壳层接管后 `data-pm-mark-page` 无承接位 | P1 | RC-3 | 实现 | `templates/prototype/src/App.jsx:253`（`data-page` 由壳层按 `route.title` 输出、页面不手写锚点） | P-3 | 已确认 |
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
  - **已用 T-0 实测收窄**：在 58 条样本上，名字取自 `data-field` / `data-operation` 时命中 24/26 = 92.3%；只靠 DOM 文本猜名字只有 18/26 = 69.2%。所以「按名匹配」成立的前提是组件必须输出 `data-field` / `data-operation`，不能靠读表头文本。剩下 7.7%（2/26）是样本自身的挂载遗漏（12 号缺 `data-operation`）与备注命名问题（1 号用汇总名），不是匹配机制的问题。
  - **待验证**：实仓 `App.jsx:253`、`shared/ui/index.jsx`、`DetailList.jsx` 已输出核心锚点，但存在 Portal 脱离 `[data-page]`、`<td>` 与标签双 `data-field`、`QueryCard` 折叠隐藏及三处缺口（`MetricCard`、原生 `<Modal>` footer、`<Tabs>`）；真实 Design 下结构化匹配器（含可选第 4 段）覆盖率由 T-3 实测确认。

### RC-2｜零构建 loader 不处理 `?raw` 且旁挂不能修改 `src/`

- **根因描述**：`templates/prototype/index.html` 内置 loader 只处理 `.css`、`.json` 与 Babel `.jsx`/`.js`，没有 Vite 的 `?raw` 文本模块导入；且旁挂方案要求不改动 `src/main.jsx` 与 `src/App.jsx`。现有注入方案的 `?raw` 导入及 `main.jsx`/`App.jsx` 挂载在零构建下均不可行。
- **复现步骤**：
  1. 打开 `templates/prototype/index.html:108-156` 查看 `preloadModule`。
  2. 设想在模块里 `import raw from '../../../notes.md?raw'`。
  3. 观察结果：路径不以 `.css`/`.json` 结尾，`fetchCandidate` 请求带 `?raw` 后交给 `window.Babel.transform`，触发语法错误；且把 `MarkLayer` 写进 `src/App.jsx` 会侵入业务源码。
- **复现结果**：`index.html` loader 无法解析 `?raw`；本轮不改 loader 与 `src/`。
- **为什么不是表象级补丁**：在 loader 里再仿造 `?raw` 仍要求修改 `src/App.jsx` 挂载；正解是让 Mark 自带 `<link>` 与 `defer <script>`，完全独立于模块系统与 `src/`。
- **现有机制为什么没解决**：`SKILL.md:44` 与 `references/prototype-mark-injection.md:143` 都假定 Vite 存在且允许修改 `src/`。
- **证据边界**：
  - **已证明**：`?raw` 在零构建 loader 下无定义；`templates/prototype/` 壳层与 `src/` 应保持零侵入。
  - **仅推断**：`<link>` + `defer <script>` 配合常驻 `MutationObserver` 可在任意异步编译耗时后稳定挂载。
  - **待验证**：冷加载 `vendor/runtime.js` + `vendor/babel.min.js` + 多文件编译的实际首屏出现时间。

### RC-3｜页面级编号没有源码承接位

- **根因描述**：页面级备注（`page` 锚点）原来挂在页面根容器的 `data-pm-mark-page="N"` 上；实仓壳层 `templates/prototype/src/App.jsx:253` 已自动包裹 `<div className="page-content" data-page={activeRoute.title}>`，页面自己不再写根容器，编号无处可写。页面级备注的承接位只能是「按页面名匹配 DOM」，不能再往源码里塞属性。
- **复现步骤**：
  1. 打开 `templates/prototype/src/App.jsx:251-257`，确认唯一 `[data-page]` 由壳层按 `activeRoute.title` 输出。
  2. 对比 `skills/spm-prototype-mark/SKILL.md:40` 的「页面级规则用 `data-pm-mark-page="N"`」。
  3. 观察结果：壳层产出的容器不在页面文件里，页面无法给它加属性。
- **复现结果**：垃圾费管理 6 个页面各有 1 条页面级备注（编号 1/19/41/91/103/131），全部依赖 `data-pm-mark-page`。
- **为什么不是表象级补丁**：把编号写进 `routes.jsx` 只是换了个存放位置，仍然要求「原型源码里存编号」，RC-1 未解；且 `routes.jsx` 属于原型文件，标注仍会污染原型。
- **现有机制为什么没解决**：现有规范从未设想壳层接管页面根节点。
- **证据边界**：
  - **已证明**：壳层 `App.jsx:253` 已自动产 `data-page`；页面级编号原承接位消失。
  - **仅推断**：页面级备注可以完全不依赖任何源码属性，只按「页面名」匹配 `[data-page]` 容器。
  - **待验证**：Portal 弹窗/抽屉打开时，页面名仍取 `[data-page]`，但弹窗内控件位于 `document.body` 下的 `.ant-modal-wrap` / `.ant-drawer-content-wrapper`。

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
  - **仅推断**：运行时 `fetch('./mark/notes.md', { cache: 'no-store' })` 即可把「有没有备注」变成部署期开关。
  - **待验证**：Cloudflare Pages 对缺失 `./mark/notes.md` 返回 404 还是 SPA 回退 `index.html`，以及同 URL 覆写部署后的缓存刷新表现。

## 4. 三层归属

<!--
三层可以形成传播链，但不得把一层的完成写成另外两层完成。
规范层回答“应该是什么”；实现层回答“系统如何稳定执行”；产物层回答“最终生成了什么、用户看到什么”。
-->

| 根因/改动 ID | 根因或改动 | 修复层 | 规范层依赖 | 实现层依赖 | 产物层证据 | 不替代的验收 |
|---|---|---|---|---|---|---|
| RC-1 / F-1 | 编号移出源码，改为 notes.md 单一来源 + 运行时按名匹配 | 规范 + 实现 | `SKILL.md` 第 5 步改为不写源码属性；`references` 重写锚点节（含可选第 4 段） | `mark/mark.js` 结构化匹配器（含 Portal 与第 4 段）；复用实仓 `App.jsx`/`shared/ui` 锚点 | 隔离工程里页面 `.jsx` 零 `data-pm-mark` 且角标正常 | 不能替代「角标准确贴在对应控件上」的目视验收 |
| RC-2 / F-2 | CSS 与脚本改为 `index.html` 两行引用 | 实现 | `references` 删除 Vite 注入写法 | `templates/prototype/index.html` | 零构建下角标样式正确、无 FOUC | 不能替代浮窗交互验收 |
| RC-3 / F-3 | 页面级备注只按 `[data-page]` 匹配 | 规范 + 实现 | `SKILL.md:40` 改口径 | `mark.js` 页面级分支 | 6 个页面各有页面级条目且只在面板展开 | 不能替代「页面级内容确实只属该页」的事实核对 |
| RC-4 / F-4 | `mark/notes.md` 是否存在即开关 | 规范 + 实现 | `SKILL.md` 增交付两版流程 | `mark.js` `no-store` 拉取与 HTML 回退判定；`原型工具.bat` 排除 `notes.todo.md` | 删掉 `mark/notes.md` 后刷新：零角标、零报错、控制台无红字 | 不能替代「交付版角标齐全」的验收 |
| RC-1 / F-5 | 抽取脚本去源码依赖并支持可选第 4 段 | 实现 | 无 | `prototype-mark-notes.py` + `test-prototype-mark-notes.py` | 脚本在无任何源码属性的 `output/prototype/` 上仍能稳定分配编号并产出 `mark/notes.md` | 不能替代「脚本报出的缺口被人工补过」 |

### 4.1 规范层

- **权威文件**：
  - `D:/work/ShitPM/skills/spm-prototype-mark/SKILL.md`
  - `D:/work/ShitPM/references/prototype-mark-injection.md`
  - `D:/work/ShitPM/skills/spm-prototype/SKILL.md`（`:41`）
  - `D:/work/ShitPM/README.md`（`:113`）
  - `D:/work/ShitPM/USAGE.md`（`:54`、`:113`、`§6.3`）
  - `D:/work/ShitPM/scripts/python/stage-context.py`（`:358`）
  - `D:/work/ShitPM/templates/prototype/README.md`
- **本轮修复的规则**：
  - 标注产物只有三件：`mark/notes.md`（数据）、`mark/mark.js`（运行时）、`mark/mark.css`（样式）；原型页面 `.jsx` 一字不动。
  - 编号只活在 `notes.md` 里，`N` 是给人读的序号（研发说「第 12 条」），不再对应任何源码属性。
  - 匹配键是「页面名 + 控件名 + 锚点（+ 可选第 4 段区块或弹窗名）」：`## 编号 控件名 锚点` 为默认三段格式；同页同控件名同锚点在多个区块/弹窗/抽屉出现时，在 `##` 行尾追加第 4 段 `区块或弹窗名` 消歧。
  - 页面级备注不写任何源码属性，只按页面名匹配。
  - 交付两版共用一份原型与一个 URL：评审版不放 `mark/notes.md`，交付版放回。
  - 单一源码来源：`references/prototype-mark-injection.md` 只说明旁挂架构、`notes.md` 格式、匹配规则、脚本与两版交付流程，不复制 `mark.js` / `mark.css` 全文代码（唯一代码源为 `templates/prototype/mark/`）。
- **规则不负责的内容**：控件名如何从 Design 抽出来（由脚本负责）、某个控件该写哪几类内容（由五类追问与脚本缺口清单负责）。
- **规范层完成条件**：
  - 上述权威与关联文件里不再出现 `output/prototypemark/`、`prototype-source-check.py`、`npm ci`、`npm run build`、`?raw`、`data-pm-mark` 作为必需步骤或现行机制。
  - `references/prototype-mark-injection.md` 的「MarkLayer 组件」一节改为旁挂运行时契约说明，旧 Vite 写法整节删除而不是并列保留，也不在文档内复制源码全文。
  - `test-resource-integrity.py` 通过（含 `## 目录` 与锚点链接检查）。

### 4.2 实现层

- **权威实现或真实消费者**：
  - `D:/work/ShitPM/templates/prototype/mark/mark.js`（新建，从现有 219 行 `MarkLayer.jsx` 移植逻辑，去掉 React 依赖，改原生 DOM）
  - `D:/work/ShitPM/templates/prototype/mark/mark.css`（新建，从现有 `pm.css` 移植）
  - `D:/work/ShitPM/templates/prototype/index.html`（加 `<link rel="stylesheet" href="./mark/mark.css" />` 与 `<script src="./mark/mark.js" defer></script>`）
  - `D:/work/ShitPM/templates/prototype/原型工具.bat`（`:84` `/XF` 增加 `"notes.todo.md"`；`:51` `mime` 增加 `'.md':'text/markdown; charset=utf-8'`）
  - `D:/work/ShitPM/scripts/python/prototype-mark-notes.py` + `D:/work/ShitPM/scripts/python/test-prototype-mark-notes.py`
- **本计划不修改 `shared/ui`**：实仓 `shared/ui` 已打包进 `vendor/runtime.js`，修改组件需重跑 `scripts/prototype-runtime-builder/`。本计划 T-3 只做「锚点覆盖核验」：拿 `notes.md` 的每个条目去 DOM 里找，把已知缺口（`MetricCard`、原生 `<Modal>` footer 按钮、`<Tabs>`）及新增缺口全部记入 §10 O-6，交回模板维护流处理，不在本计划里改组件。
- **`mark.js` 依赖的四类 DOM 锚点（实仓核验口径；`StatusTag` 的 `[data-state]` 仅供 `devcheck`/Review 使用，不作为 `mark.js` 锚点键）**：

  | 匹配键 | 取哪个属性 | 由谁输出 | 缺失时本计划的行为 |
  |---|---|---|---|
  | 页面（`page`） | `[data-page]`，值 = `route.title` | 壳层 `App.jsx:253` | 整页不挂角标，`console.warn` 报页面名 |
  | 字段（`field`） | `<th>` 内 `[data-field]`、`.ant-descriptions-item-label` / `-content` 内 `[data-field]` 等只读字段节点 | `DataTable`、`DetailList` | 该条进缺口清单（不画角标，仍在面板可读） |
  | 录入（`input`） | `.proto-field-control[data-field]`，回退 `.ant-form-item-label [data-field]` | `FormSection`、`QueryCard`、`Toolbar` | 该条进缺口清单（不画角标，仍在面板可读） |
  | 操作（`action`） | `[data-operation]:not([data-ignore-anchor="true"])` | `FlowActions`、`BatchBar`、`RowActions`、`ActionBar`、`PageHeader`、`SectionCard`、`IconButton` | 该条进缺口清单（不画角标，仍在面板可读） |

- **本轮修复的机制**：
  - **Portal 与页面作用域**：先从 `[data-page]` 读取当前 `pageName`；再检测可见 AntD 弹层 `overlayRoots()`（`.ant-modal-wrap, .ant-drawer-content-wrapper`）。有可见弹层时，控件只在可见弹层根节点内匹配（AntD Modal/Drawer 挂载在 `document.body` 下、`[data-page]` 之外），并隐藏遮罩下页面角标；无弹层时在 `[data-page="页面名"]` 内匹配。
  - **可选第 4 段容器收窄（D-4）**：当条目带第 4 段 `区块或弹窗名` 时，先在当前作用域内匹配标题相符的容器——弹窗/抽屉匹配 `.ant-modal`（`.ant-modal-title`）/ `.ant-drawer`（`.ant-drawer-title`），卡片/描述区块匹配 `.ant-card`（`.ant-card-head-title` 或内部 `.ant-descriptions-title`），筛选区支持 `.proto-query-card`（标题别名 `筛选条件`/`查询条件`）；只在该容器内找控件（容器未展开时不跨区错配到同名控件，内容仍在右下角面板可读）。
  - **结构化选择器（避免 `<td>`/label 误挂）**：
    - `field`：按 `th [data-field="..."]` → `.ant-descriptions-item-label [data-field="..."]` → `.ant-descriptions-item-content [data-field="..."]` → 排除 `.proto-field-control` 与 `td [data-field]` 的 `[data-field="..."]` 顺序取首个可见元素（始终跳过 `.ant-table-measure-row`）。
    - `input`：按 `.proto-field-control[data-field="..."]` → 回退 `.ant-form-item-label [data-field="..."]` 取首个可见元素（绝不落到 `th` 或 `td` 上；折叠隐藏项因 `display: none` 不可见时自动跳过、待展开后重扫再挂）。
    - `action`：匹配 `[data-operation="..."]:not([data-ignore-anchor="true"])` 取首个可见元素（跳过 `.ant-table-measure-row`）。
    - `page`：按 `pageName` 匹配，不画角标，只在右下角面板内联展开。
  - **冷启动与持续观察**：取消 5s 轮询上限，改为首帧立即尝试 + 在 `document.body` 挂载**常驻 `MutationObserver`**（监听 `{ childList: true, subtree: true, attributes: true, attributeFilter: ['style', 'class', 'data-page'] }`，按 rAF / 150ms 节流），同时覆盖大体积 `vendor/` 冷启动延迟、路由切换、`FormDemo.jsx:108` 分步显隐与 `QueryCard` 折叠展开。
  - **拉取与 HTML 回退判定**：`fetch('./mark/notes.md', { cache: 'no-store' })`。当请求抛错（如 `file://`）、`!resp.ok`、`Content-Type` 含 `text/html`，或去空白正文以 `<!doctype` / `<html`（不区分大小写）开头时静默 `return`，不创建任何 DOM。**严禁按「首行是 `<!--`」拒收**（`prototype-mark-notes.py:756` 生成的合法 `notes.md` 首行就是 `<!--` 注释）。
  - **右下角面板完整性与缺口日志**：右下角「本页 N 条备注」面板按 `notes.md` 中当前页全部条目渲染（页面级内联展开 + 全部控件条目列表），当前未渲染的控件（折叠、关闭的弹窗、其他步骤或角色隐藏项）仍可直接在面板展开阅读；匹配不到的控件仅在 `localhost`/`127.0.0.1` 或 `?mark=1` 时打一条汇总 `console.warn`。
  - **抽取脚本 `prototype-mark-notes.py` 重做**：默认读取 `output/prototype/src` 并写入 `output/prototype/mark/notes.md` 与 `output/prototype/notes.todo.md`；取消「无源码属性就进 `missing`」的阻断逻辑，由脚本按稳定键确定性分配递增编号，并在重跑时读取既有 `mark/notes.md` 保留已分配编号；同页同控件名同锚点跨区块重复时自动附加第 4 段 `table.block`；`scan_source_marks` 降级为可选参考。
- **实现层不承担的判断**：某个控件该不该有标注、标注内容对不对、页面级条目归属哪一页——这些是 Design 事实与人工判断。
- **实现层完成条件**：
  - 在无任何 `data-pm-mark` 属性的隔离工程上，96 条口径的样本能挂出角标，且与手工挂载版的角标位置一一对应（除 §10 O-6 记录的模板组件固有缺口外）。
  - `notes.md` 每条都能在 DOM 里找到锚点或有明确状态/缺口归因（未渲染项在面板可读，组件缺口已记入 §10 O-6）。
  - 删除 `mark/notes.md` 后刷新，`document.querySelectorAll('.pm-badge').length === 0` 且控制台零 error。
  - 现有组件缺陷修复全部保留：`.ant-table-measure-row` 去重、`inViewport` 视口裁剪、同编号只保留文档序第一个可见元素。
  - 回归测试 `python D:/work/ShitPM/scripts/python/test-prototype-mark-notes.py`、`test-resource-integrity.py` 与 `test-shitpm-regression.py` 全部通过。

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
  - 6 个页面 × 3 个角色（含展开筛选、打开弹窗、切换标签页）已输出锚点的可见控件都有角标且贴合控件位置（组件固有缺口记入 §10 O-6），当前未渲染项在右下角「本页 N 条备注」面板完整可读（面板总条数 = `notes.md` 当页条数）。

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
| D-4 | 同页重名控件（跨区块/弹窗同名同锚点）如何区分 | 决定 `notes.md` 是否支持第 4 段 | A：仅三段；B：全量强制四段；C：三段默认 + 可选第 4 段 `区块或弹窗名`（仅同页同控件同锚点碰撞时附加） | 规范 + 实现 | `notes.md` 格式、`mark.js`、`prototype-mark-notes.py` | 已决策：C（用户 2026-11-24 确认「支持可选第 4 段区块/弹窗名」） |
| D-5 | 控件类型×五类矩阵（`docs/plans/2026-11-22-prototype-mark-control-matrix.md`）是否并入 references | 决定规范体量 | A：并入，防漏；B：不并入，只留五类追问 | 规范 | `references` | 移出本轮：见 §10 O-1（矩阵属内容质量标准，与形态重构正交；本轮若并入会同时改规范内容与规范形态，出问题无法归因） |

## 6. 执行顺序

<!--
先执行证据和决策，再执行规范层，随后执行实现层，最后验证产物层。
如果某一步的前置条件不成立，停止并报告，不跳过或自行降级。
-->

| 步骤 | 前置条件 | 层级 | 动作 | 修改范围 | 交付物 | 完成判据 | 失败后的动作 |
|---|---|---|---|---|---|---|---|
| T-0 | 无（历史已执行） | 证据 | 已用 Vite 样本（`D:/work/ShitPM/.tmp/prd-narrative-sequence-20261026/租金清分/output/prototypemark/`）完成「按名匹配」探针（24/26 = 92.3%），作为本轮前提基线，无需重跑 | `.tmp/` | 命中率与未命中清单（已留档） | 命中率 ≥ 90%（已通过：92.3%） | — |
| T-1 | T-0 已完成 | 规范 | 重写 `references/prototype-mark-injection.md`：改为旁挂式匹配规范（Portal 作用域、结构选择器、可选第 4 段 `区块或弹窗名`、`index.html` 两行引用、HTML 回退判定、`mark/notes.md` 开关）；删旧 Vite/源码拷贝段落，不复制 `mark.js`/`mark.css` 全文代码 | `references/prototype-mark-injection.md` | 新规范文本 | `?raw`、`npm ci`、`output/prototypemark`、`data-pm-mark` 非历史说明零命中；`test-resource-integrity.py` 通过 | 停止，对照 T-0 与实仓修正 |
| T-2 | T-1 完成 | 规范 | 改写 `skills/spm-prototype-mark/SKILL.md`（删复制/构建/`prototype-source-check.py`），并同步 `skills/spm-prototype/SKILL.md:41`、`README.md:113`、`USAGE.md`（`:54/:113/§6.3`）、`scripts/python/stage-context.py:358`、`templates/prototype/README.md` | SKILL 与仓库文档 | 统一旁挂规范与描述 | 初始化流程 ≤ 5 步且无源码改写；上述 6 处无 `prototypemark` / `prototype-source-check` 残留；`test-resource-integrity.py` 通过 | 停止 |
| T-3 | T-2 完成（实仓模板已就绪） | 实现 | 新建 `templates/prototype/mark/mark.js` 与 `mark.css`（含 Portal、`overlayRoots`、第 4 段容器匹配、结构化选择器、常驻 `MutationObserver`、`no-store` 与 HTML 回退判定、完整面板）；改 `templates/prototype/index.html`（加两行引用）与 `原型工具.bat`（`/XF "notes.todo.md"` 与 `.md` MIME）；核验四类锚点覆盖度并记录缺口 | 模板文件 | 可用的旁挂运行时 | 隔离工程角标、浮窗、面板、高亮、Portal、动态显隐全部可用；删 `mark/notes.md` 静默零报错 | 定位缺陷修；组件锚点缺口记入 §10 O-6 |
| T-4 | T-3 完成 | 实现 | 重做 `prototype-mark-notes.py` 与 `test-prototype-mark-notes.py`：切换至 `output/prototype/src` 与 `output/prototype/mark/notes.md`（`notes.todo.md` 输出到 `output/prototype/`）；零属性下确定性分配并跨次复用稳定编号；重名自动附加第 4 段区块名；补齐回归单测 | 脚本与单测 | 新版脚本与扩展测试 | 零属性工程可产出完整 `mark/notes.md`；新旧单测与 `test-shitpm-regression.py` 全通过 | 停止，定位单测失败项修复 |
| T-5 | T-4 完成 | 产物 | 在 `.tmp/mark-sidecar-acceptance/` 用一份真实 Design 跑端到端：脚本产出 `mark/notes.md` → 浏览器遍历多页/多角色/弹窗/折叠态验角标与面板 → 改一行热更新 → 删 `mark/notes.md` 验静默 → 核对 `.jsx` 哈希 | `.tmp/` | 验收记录、截图、哈希对比 | 评审版/交付版行为均正确，页面 `.jsx` 哈希未变，未渲染控件在面板可读 | 记录具体缺口并按根因回 T-1/T-3/T-4 |
| T-6 | T-5 完成 | 产物 | 通过 `原型工具.bat` 本地预览与 `.pages-upload` 镜像部署两次同一 Cloudflare Pages 项目（先评审版无 `mark/notes.md`，再交付版放回 `mark/notes.md`），验证不上传 `notes.todo.md`、同 URL 切换及 HTML 回退/缓存表现 | 外部 CF 项目 | 两次部署日志与 URL 访问记录 | 同 URL 评审版零角标、交付版角标齐全；线上未泄露 `notes.todo.md` | 若缓存或回退异常，修 `mark.js` 后回 T-3/T-5 重验 |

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
- **不能据此宣布的结论**：不能据此宣布零构建模板下也能命中——样本仍是 Vite 工程，`data-field` 由人工写在源码里。本轮只证明「有 `data-field` 就能按名匹配」，实仓模板在 Portal、多 `data-field` 节点与缺口组件上的覆盖由 T-3 验证。

#### T-1｜重写 references

- **输入**：T-0 结论、`references/prototype-mark-injection.md`（670 行）。
- **动作**：改四节——「锚点与编号」改按名匹配、「标注数据」保留 md 格式并补可选第 4 段 `[区块或弹窗名]` 说明、「用脚本生成 notes.md」切换至 `output/prototype/mark/notes.md` 与确定性编号、「MarkLayer 组件」整节改为旁挂运行时契约与 DOM 匹配规则说明（指向 `$BUNDLE/templates/prototype/mark/mark.js` 与 `mark.css` 单一代码源，不复制全文源码）；补全「交付两版」「同页重名」「HTML 回退判定与缺口日志」小节。
- **必须留下的证据**：改后行数、`?raw`/`npm ci`/`output/prototypemark`/`data-pm-mark` 的 grep 结果、`test-resource-integrity.py` 输出。
- **完成判据**：
  - 旧 Vite/源码注入关键词非历史说明零命中，且文档未内嵌全量 `mark.js`/`mark.css` 源码。
  - `## 目录` 与锚点链接通过 `test-resource-integrity.py` 校验。
  - 「交付两版」「同页重名」「运行时缺口提示」三个小节各自有可执行步骤与结构规则。
- **不能据此宣布的结论**：不能据此宣布实现可用。

#### T-2｜改写 SKILL 与关联文档同步

- **输入**：T-1 后的 references、相关文档（`skills/spm-prototype/SKILL.md:41`、`README.md:113`、`USAGE.md`、`scripts/python/stage-context.py:358`、`templates/prototype/README.md`）。
- **动作**：将 `spm-prototype-mark/SKILL.md` 初始化流程压到 ≤5 步（检查 `output/prototype/index.html` + `src/` 与 Design → 跑脚本生成 `mark/notes.md` → 补缺口与可选第 4 段 → 核对控件名与页面名 → 浏览器验交互），删掉复制、构建及已失效的 `prototype-source-check.py`；新增「交付两版」小节；同步更新 `skills/spm-prototype/SKILL.md:41`、`README.md:113`、`USAGE.md`（`:54`、`:113`、`§6.3`）、`scripts/python/stage-context.py:358`、`templates/prototype/README.md`。
- **必须留下的证据**：新旧步骤对照、上述 6 个文件的全文关键词检查、`test-resource-integrity.py` 输出。
- **完成判据**：
  - 没有任何一步要求修改原型 `.jsx` 或执行 `prototype-source-check.py`。
  - `npm`、`build`、`?raw`、`prototypemark`、`prototype-source-check` 非历史说明零命中。
  - 「交付两版」写明「评审版不放 `mark/notes.md`，交付版放回，同一个 URL」。
- **不能据此宣布的结论**：不能据此宣布 SKILL 已被正确触发，触发行为需另测。

#### T-3｜旁挂运行时与模板接入

- **输入**：`templates/prototype/`（commit `359d621` 实仓模板）、现有 `MarkLayer.jsx` 219 行、`pm.css`、样板页与一份真实 `notes.md`（建议垃圾费管理 96 条）。
- **动作**：把 React 组件改写成原生 DOM 脚本 `templates/prototype/mark/mark.js` 与 `mark.css`，实现 Portal 作用域（`overlayRoots()` 在 `document.body` 匹配）、可选第 4 段容器收窄、结构化 `field`/`input`/`action`/`page` 选择器、常驻 `MutationObserver`（含 `style`/`class`/`data-page` 属性过滤）、`no-store` 拉取与 HTML 回退判定、完整右下角面板；保留全部已修缺陷（measure-row 去重、视口裁剪、同编号只留首个可见元素）；更新 `templates/prototype/index.html` 与 `原型工具.bat`（`/XF "notes.todo.md"` 与 `.md` MIME）；核验四类锚点覆盖度，组件缺口记入 §10 O-6。
- **必须留下的证据**：`mark.js` 与 `mark.css` 行数、`index.html` 与 `原型工具.bat` diff、浏览器截图与 `pageerror` 记录、锚点覆盖与缺口清单。
- **完成判据**：
  - 隔离工程与 5 张样板页（含 `ListQueryDemo` 弹窗、`FormDemo` 切步、`QueryCard` 展开/收起）角标与浮窗位置准确。
  - 缺口清单条数为 0，或每条都有归因并已登记到 §10 O-6。
  - 删 `mark/notes.md` 后 `.pm-badge` 数量为 0、控制台零 error。
  - 路由切换、弹窗开合、分步/筛选折叠切换后角标跟随刷新（常驻 `MutationObserver` 生效）。
- **不能据此宣布的结论**：不能据此宣布线上 Cloudflare 表现一致。

#### T-4｜脚本去源码依赖与第 4 段消歧

- **输入**：`scripts/python/prototype-mark-notes.py`（907 行）、`test-prototype-mark-notes.py`（342 行）。
- **动作**：默认源码与输出切至 `output/prototype/src` 与 `output/prototype/mark/notes.md`（`notes.todo.md` 写入 `output/prototype/notes.todo.md`）；去除 `build()` 对 `label_to_id` / `page_to_id` 的强制依赖，改为无源码属性时确定性分配递增编号并支持重跑保留既有 `mark/notes.md` 编号；当同页 `(label, anchor)` 跨多个 `table.block` 冲突时自动输出第 4 段 `block` 名称；`scan_source_marks` 降级为可选参考；更新 `test-prototype-mark-notes.py` 夹具并新增零属性、编号稳定复用、第 4 段消歧单测。
- **必须留下的证据**：脚本与测试 diff、`test-prototype-mark-notes.py`、`test-resource-integrity.py` 与 `test-shitpm-regression.py` 输出。
- **完成判据**：
  - 在零属性 `output/prototype/` 工程上脚本直接产出完整 `mark/notes.md`，不把正常条目打进 `notes.todo.md`。
  - 重复运行 `--write` 时既有条目的编号保持不变；跨区块同名同锚点条目自动带第 4 段。
  - `test-prototype-mark-notes.py`、`test-resource-integrity.py` 与 `test-shitpm-regression.py` 全通过。
- **不能据此宣布的结论**：不能据此宣布 notes 内容质量合格。

#### T-5｜端到端产物

- **输入**：一份真实 Design（建议垃圾费管理，已有 96 条对照基线）、新模板。
- **动作**：在 `.tmp/mark-sidecar-acceptance/` 生成零构建原型 → 跑脚本产出 `mark/notes.md` → 浏览器遍历页面/角色/弹窗/折叠态验角标与面板 → 改一行 `notes.md` 验刷新即见 → 删 `mark/notes.md` 验静默 → 记录页面 `.jsx` 哈希。
- **必须留下的证据**：两版截图、`pageerror` 记录、`.jsx` 哈希前后对比、手改 `notes.md` 一行后的热更新记录。
- **完成判据**：
  - 评审版零角标零报错；交付版已支持锚点的可见控件都有角标且贴合边界（O-6 固有缺口除外），未渲染项在面板可读。
  - 手改一行 → 刷新即见，无构建。
  - 页面 `.jsx` 哈希未变。
- **不能据此宣布的结论**：不能据此宣布研发/测试能独立完成实现判断（需另做试读）。

#### T-6｜真实部署

- **输入**：T-5 验收工程、`wrangler.toml`、Cloudflare 账号。
- **动作**：通过 `原型工具.bat` 的本地预览与 `.pages-upload` 镜像部署两次同一个 Cloudflare Pages 项目（先部署评审版无 `mark/notes.md`，再放回 `mark/notes.md` 部署交付版）。
- **必须留下的证据**：两次部署命令输出、`.pages-upload` 文件清单（确认不含 `notes.todo.md`）、同一个 URL、两版页面与网络响应记录。
- **完成判据**：
  - 两次部署 URL 相同，且线上未包含 `notes.todo.md` 等工具文件。
  - 评审版无角标；交付版角标齐全。
  - 若 Pages 对缺失 `mark/notes.md` 回退 `index.html`，内容特征判定（`!resp.ok` / `text/html` / `<!doctype` / `<html`）与 `no-store` 缓存行为已实测通过。
- **不能据此宣布的结论**：不能据此宣布 Mark 内容已被研发认可。

### 7.2 每项改动卡

#### F-1｜编号移出源码

- **表象**：页面源码散落 `data-pm-mark`，页面重写即全丢，副本过期要重挂。
- **根因**：RC-1，标注与源码强耦合。
- **根因证据**：垃圾费管理 96 条备注对应 134 处源码属性（8 个文件）；42/43/145 需动态映射与 `okButtonProps` 绕行。
- **修复层**：规范层 + 实现层。
- **修改内容**：`notes.md` 成为编号唯一来源；`mark.js` 按「页面 + 控件名 + 锚点（+ 可选第 4 段区块/弹窗名）」与结构化选择器匹配 DOM（含 Portal）。
- **不修改哪一层**：产物层的业务事实不改——备注内容仍来自 Design。
- **最终产物证据**：页面 `.jsx` 零 `data-pm-mark` 且角标正常。
- **仅有哪种证据时仍不能宣布完成**：仅「角标数对得上」不能宣布完成，必须目视确认每个角标贴在该控件边界内。

#### F-2｜CSS 与脚本改外部引用

- **表象**：零构建下 `notes.md?raw` 无法解析，且旁挂方案不可改 `src/main.jsx`/`src/App.jsx`。
- **根因**：RC-2，loader 不支持 `?raw` 且不应侵入业务源码。
- **根因证据**：`templates/prototype/index.html:108-156` 仅处理 `.css`/`.json`/JS。
- **修复层**：实现层。
- **修改内容**：`index.html` 加 `<link rel="stylesheet" href="./mark/mark.css" />` 与 `<script src="./mark/mark.js" defer></script>`；不再经过模块系统或修改 `src/`。
- **不修改哪一层**：不改 loader 本身。
- **最终产物证据**：零构建下样式正确、无 FOUC。
- **仅有哪种证据时仍不能宣布完成**：仅样式出现不能宣布完成，浮窗层级（z-index 9994–9999）与遮罩下隐藏需实测。

#### F-3｜页面级按名匹配

- **表象**：壳层接管页面根节点后 `data-pm-mark-page` 无承接位。
- **根因**：RC-3。
- **根因证据**：`templates/prototype/src/App.jsx:253` 已由壳层自动输出 `<div className="page-content" data-page={activeRoute.title}>`。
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
- **修改内容**：运行时 `fetch('./mark/notes.md', { cache: 'no-store' })`，非 2xx、`text/html` 或 HTML 正文前缀时静默 return；`原型工具.bat:84` 排除 `notes.todo.md`。
- **不修改哪一层**：不改部署方式（仍一个 URL）。
- **最终产物证据**：删文件后零角标零报错，放回后角标齐全。
- **仅有哪种证据时仍不能宣布完成**：本地删文件通过不能宣布完成，Cloudflare Pages 的 404 行为需实测。

#### F-5｜脚本去源码依赖

- **表象**：脚本需要扫源码编号才能对上锚点。
- **根因**：RC-1。
- **根因证据**：`scan_source_marks()` 返回值被 `build()` 用作 `label_to_id`。
- **修复层**：实现层。
- **修改内容**：输入输出切至 `output/prototype/src` 与 `output/prototype/mark/notes.md`；零属性确定性分配并跨次复用编号，跨区块冲突自动附加第 4 段区块名；源码扫描降级为可选核对。
- **不修改哪一层**：不改 Design 解析、类别映射、噪音过滤。
- **最终产物证据**：零属性工程上脚本仍产出完整 `notes.md`。
- **仅有哪种证据时仍不能宣布完成**：脚本跑通不能宣布完成，notes 内容仍需人工补三类缺口。

## 8. 失败/停止条件

<!--
停止条件必须对应可观察的失败信号，并说明停止、回滚还是请求用户决策。
-->

| 触发条件 | 说明 | 处理动作 | 是否允许继续 |
|---|---|---|---|
| T-0 命中率 < 90% | 「按名匹配」前提不成立（已通过 92.3%） | 历史前提已满足，无需重跑 | 是 |
| 模板 `shared/ui` 缺失锚点（T-3 核验时发现缺项） | 匹配器对特定控件没有 DOM 锚点来源 | 记录缺项清单（组件、字段/按钮、期望值）进 §10 O-6，该条保留在面板阅读，不阻断旁挂其余控件 | 是（O-6 另行修组件与重打 `vendor/runtime.js`） |
| 壳层 `data-page` 与页面名不一致（如路由 title 与 Design 页面名不同） | 匹配整体错位 | 停止，先定「页面名以哪一处为准」 | 否 |
| Cloudflare Pages 对缺失 `mark/notes.md` 回退 `index.html` | 开关判定失效 | 按 HTTP 状态、`Content-Type`（`text/html`）及正文前缀（去空白后以 `<!doctype` / `<html` 开头）拒收，允许以 `<!--` 开头的合法 `notes.md`，记录证据 | 是（限本项） |
| 后续模板迭代改了 `shared/ui` 锚点契约（如把 `data-field` 改名或改取值来源） | 本计划的匹配器与文档会立刻失效 | 停止，按新契约重算匹配规则，同步改 `mark.js` 与本计划 §4.2 摘录 | 否（改完再续） |
| 仅本地 `http.server` 通过但 CF 未验 | 证据不足 | 标记部分完成，不得宣布完成 | 否 |

## 9. 最终验收

<!--
最终验收必须分层记录。规范、实现和产物三类结果分别填写；任何一类未完成，都只能报告“部分完成”。
-->

### 9.1 规范是否正确

- **权威文件**：`skills/spm-prototype-mark/SKILL.md`、`references/prototype-mark-injection.md`、`skills/spm-prototype/SKILL.md:41`、`README.md:113`、`USAGE.md`（`:54/:113/§6.3`）、`scripts/python/stage-context.py:358`、`templates/prototype/README.md`。
- **规则一致性证据**：各处统一写「旁挂三文件 + 按名匹配（含可选第 4 段） + `mark/notes.md` 作开关」，无 Vite 副本或 `prototype-source-check.py` 残留；`references` 不复制 `mark.js`/`mark.css` 全文源码。
- **冲突表述检查**：全文 grep `?raw`、`npm ci`、`npm run build`、`output/prototypemark`、`prototype-source-check`、`data-pm-mark` 应为零命中（或仅在「已废弃」说明中出现）；`test-resource-integrity.py` 通过。
- **高影响未决事项**：无。D-1～D-4 已决（D-4 支持可选第 4 段）；D-5（矩阵是否并入）已移出本轮，见 §5 与 §10 O-1。
- **结论**：待执行后填写。

### 9.2 实现是否正确

- **修改文件**：`templates/prototype/mark/mark.js`、`mark.css`、`index.html`、`原型工具.bat`、`scripts/python/prototype-mark-notes.py`、`scripts/python/test-prototype-mark-notes.py`。（`shared/ui` 不在本计划修改范围，组件缺口记入 §10 O-6）
- **确定性行为证据**：`test-prototype-mark-notes.py`（既有 + 零属性/编号稳定/第 4 段新用例）、`test-resource-integrity.py`、`test-shitpm-regression.py` 全套、`mark.js` 匹配器的未命中/缺口清单。
- **消费者/回归证据**：`templates/prototype/` 5 张样板页（含 `ListQueryDemo` 弹窗、`FormDemo` 分步、`QueryCard` 折叠）在带 `mark/notes.md` 与不带两种状态下均零 error。
- **基线失败与本轮失败**：需区分「`shared/ui` 组件固有缺口（O-6）」与「`mark.js` 运行时缺陷」。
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
| O-2 | 历史项目下旧副本 `output/prototypemark/` 的清理时机 | `templates/prototype-vite/` 已在 commit `359d621` 删除，仅存历史项目旧副本 | 本轮只迁新旁挂模板与脚本，不删真实项目历史目录 | 新流程验收通过后按项目逐步清理或归档 | 否 |
| O-3 | `notes.hand.md`（手写版 128 条）与 `notes.md.bak` 等过程文件 | 垃圾费管理副本根目录 | 属历史对照材料，不影响新流程 | 需要时归档到 `.tmp/` | 否 |
| O-4 | 研发/测试「不打开 PRD 能否完成判断」的真实试读 | 本轮只有浏览器证据 | 需要真实研发参与，非 AI 可代 | 交付版上线后组织试读 | 是 |
| O-5 | 去构建计划里 `devcheck.js` 与 mark 缺口检测是否合并 | 去构建计划 §4.2（11 项 devcheck，第 11 项已专检锚点缺失与同页同名重复） | 两者都在 localhost 打警告，合并与否不影响本轮正确性 | 若重复度高再合并 | 否 |
| O-6 | `shared/ui` 与示范页锚点缺口（`MetricCard`、`Modal` footer、`<Tabs>`） | 2026-11-24 核验 `shared/ui/index.jsx:335`、`ListQueryDemo.jsx:343`、`ListToolbarDemo.jsx:142` | 改动 `shared/ui` 需重打 `vendor/runtime.js`（`scripts/prototype-runtime-builder/`），且应在模板层统一补齐 | 收集 T-3 真实覆盖缺口后，在模板运行时单独补齐并重打包 `vendor/runtime.js` | 否 |
