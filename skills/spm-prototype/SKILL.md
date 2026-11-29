---
name: spm-prototype
description: "Prototype 生成与修改：根据 Design 事实闭包创建或更新零构建 React 18 + Ant Design 6 交互原型。触发于生成原型或修改原型；不用于独立审查原型（使用 spm-prototype-review）。"
---

## 运行前提

从系统 prompt 读取 `ShitPM bundle root:`，记为 `$BUNDLE`。项目文件使用当前项目根目录；规则、模板和脚本使用 `$BUNDLE/`。

Prototype 是 Design 的直接下游，采用零构建 React 18 + Ant Design 6 的 Vben 5 视觉壳层模板（视觉数值与规则见 `$BUNDLE/references/prototype-visual-spec.md`）：
- 设计地图、设计集清单和模块 Design 事实闭包是唯一输入（PRD 仅辅助对照，冲突以 Design 为准）。
- `output/prototype/src/` 是唯一业务编辑源，无需 `node_modules` 或构建步骤；业务原型仅允许编辑 `src/project.config.js`、`src/shared/role.jsx`、`src/workflow.js`、`src/routes.jsx` 与 `src/modules/`（及业务自建数据/组件），**严禁修改 `vendor/`、`index.html`、`src/App.jsx`、`src/main.jsx`、`src/styles/global.css`、`src/shared/ui/`、`src/shared/devcheck.js`、`src/shared/useHashRoute.js` 模板壳层基建**。
- 用户入口只有 `output/prototype/原型工具.bat`（1. 本地预览 / 2. 上传 Cloudflare）。

## 9 条核心判断规则

1. 只表达 Design 已定义的页面、字段、状态、角色、动作；不新增未定义事实。
2. 数据范围、审批链、谁能删谁、跨组织可见、金额口径属于高影响，必须问用户，不得静默拍板；数据范围差异默认不额外渲染区域提示条，以角色切换实测数据差异为准。
3. `src/workflow.js` 的状态、动作、角色逐条来自 Design 状态机；流转动作走 `FlowActions`（需先录入意见再执行的危险动作在 `workflow.js` 配 `confirm: false`），禁止用 URL `?mode=` 决定状态机或权限。
4. 先判页型，复制对应样板页再改；详情页用 `DetailList` 只读，Modal/Drawer 内用 `DetailList card={false}` 与 `FormSection card={false}`（不用禁用输入框），看板不下钻、图表不超过 4 个；判别表与样板路径见 `$BUNDLE/references/prototype-page-types.md`。
5. 表格列声明 `valueType`（`money`/`number`/`percent`/`text`/`status`）并保留默认 `scroll={{ x: 'max-content' }}` 防中文折行；空值传 `null`/`undefined`/`''`（不传 `'-'`）；单字段独立卡片用 `Form.Item field="..."` 省略重复 `label`；编辑未保存离页守卫用 `useDirtyGuard()`。
6. 页面文案是业务用户在生产系统里看到的话（禁止公式、触发时机、后台说明、解释性括号或未定义 CSS 变量）；不可见规则交给 `spm-prototype-mark`。
7. 每个可见按钮都要有可观察结果（弹层、校验、状态变化、列表变化、跳转、提示）；做不出就删；`src/modules/` JSX 严禁手写 `data-page`/`data-field`/`data-operation`/`data-state`。
8. 低影响推断（菜单归组、按钮位置、字段可见性）在交付说明里列一张表，每行写 Design 依据。
9. 交付前用浏览器打开全部路由、关键弹窗/抽屉并切换每个角色（含无 `/` 路由时的默认首跳）；空数据与加载态由数据本身与组件 `loading` 表达（已取消顶栏「数据状态」四态演示）；console 零 error、本地预览无 `devcheck.js` 告警。

## 执行流程

1. 运行 `python $BUNDLE/scripts/python/stage-context.py --project-root .`，确认 `design_change.active` 不为 `true`；**并发批量读取**设计地图、设计集清单与目标模块 Design 事实闭包（修改原型时同时读取现有 `output/prototype/` 与 `prototype-feedback.md`，按 `$BUNDLE/templates/prototype-feedback-classification.md` 分类，避免单文件往返重读）。
2. 读取 `$BUNDLE/references/prototype-page-types.md`、`$BUNDLE/references/prototype-writing.md` 与 `$BUNDLE/references/prototype-visual-spec.md`；最后一份必须完整读完再动手写页面，`valueType`、`chartAxis`、看板图表总数、`sticky`、`scroll.x` 与弹层卡片属列级/页面级调用决策，组件默认值无法代填。仅在需要控件细节时按 `$BUNDLE/references/design-sources/ant-design-official/ADAPTATION.md` 查阅对应章节。
   - 生成或重排页面前读 `$BUNDLE/references/prototype-visual-craft.md` 的「层级」「密度」两节。
   - 调整按钮、表格、卡片、空态或加载态前读同一文件的「状态」一节。
   - 视觉数值一律回 `$BUNDLE/references/prototype-visual-spec.md` 与 `src/theme/vben.js`，不在页面里临时造值。
3. **首次生成**：复制 `$BUNDLE/templates/prototype/` 到 `output/prototype/`（非空且缺 `index.html` 与 `src/` 时停止确认）。清理 `src/modules/demo/` 及其样板路由；写入真实项目名到 `src/project.config.js`；配置 `src/shared/role.jsx`、`src/workflow.js`、`src/routes.jsx`（菜单自动从 `routes` 派生；Design 无首页时可移除 `/` 路由，壳层自动跳至首个有权限一级页）；按页型复制样板页创建 `src/modules/<模块>/*.jsx`。需上传 Cloudflare 时在用户确认项目名后生成 `wrangler.toml`（`name = "<slug>"`）。
4. **修改已有原型**：确认 `index.html`、`vendor/runtime.js`、`src/` 存在，定位 `src/routes.jsx` 与受影响模块只改业务源码（不修改模板壳层基建）；表现问题只改原型，语义问题转 Design/Fix。
5. **一致性与浏览器验收**：
   - 运行 `python $BUNDLE/scripts/python/prototype-consistency-check.py --project-root .`（返回 `1` 存在 `deterministic_conflicts` 直接修复，返回 `2` 致命输入错误停止）。
   - 运行一键浏览器巡检 `node $BUNDLE/scripts/prototype-inspect.mjs --project-root .`（对行 1 未覆盖的状态详情页可加 `--extra-routes /path?id=...`）：脚本自动托管只读静态服务，遍历全部路由/角色/安全弹窗并核对 `devcheck.js`、console/网络报错与布局探针（页脚重叠、按钮对齐/折行、块间距、弹层嵌套框/溢出/表头折行），输出报告与关键页截图。
     - **看图策略（方案 Y）**：以脚本 `issues` 分流，不默认全量看图。中间修错轮：`issues` 为空时 0 图；`issues` 非空时只看 `issues` 各条目的 `screenshot` 路径（文件名形如 `issue-*.png` / `page-*.png` / `modal-*.png`，以字段值为准），不得硬凑抽样额度。终检轮：`issues` 为空时按页型最多抽看 3 张（首页/看板 1 张、列表 1 张、详情或弹层 1 张，同页型只取代表页；默认 `--screenshots key` 已为每页存下主图，若传过 `--screenshots issues` 或 `none` 则无图可看，须先补跑）；`issues` 非空则先看报错图，修完复跑后再抽看。
     - 对破坏性/状态流转动作（提交、审批、驳回、删除等）及表单校验、离页守卫做定点交互验证，先修完所有问题再复跑一次验收，不反复逐页截单图。

   - 更新 `.workflow/status.json` 的 `current_stage=prototype`，并运行 `design-set.py record-inputs` 记录读取的 Design 文件依据。未实测 Cloudflare 上传时在交付说明显式注明。

## 边界与下游

- 发现活动 Design 事务、清单不可读、运行包缺失或无法消除的运行时错误时立即停止报告；不把静态检查或巡检脚本返回 `0` 写成业务语义或主观视觉通过。
- 独立审查使用 `spm-prototype-review`；不可见规则标注按需使用 `spm-prototype-mark`（旁挂生成 `output/prototype/mark/notes.md`，不改动原型源码）。
