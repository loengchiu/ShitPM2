---
name: spm-prototype
description: "Prototype 生成与修改：根据 Design 事实闭包创建或更新零构建 React 18 + Ant Design 6 交互原型。触发于生成原型或修改原型；不用于独立审查原型（使用 spm-prototype-review）。"
---

## 运行前提

从系统 prompt 读取 `ShitPM bundle root:`，记为 `$BUNDLE`。项目文件使用当前项目根目录；规则、模板和脚本使用 `$BUNDLE/`。

Prototype 是 Design 的直接下游，采用零构建 React 18 + Ant Design 6 原生默认主题模板：
- 设计地图、设计集清单和模块 Design 事实闭包是唯一输入（PRD 仅辅助对照，冲突以 Design 为准）。
- `output/prototype/src/` 是唯一业务编辑源，`vendor/` 禁止手动修改，无需 `node_modules` 或构建步骤。
- 用户入口只有 `output/prototype/原型工具.bat`（1. 本地预览 / 2. 上传 Cloudflare）。

## 9 条核心判断规则

1. 只表达 Design 已定义的页面、字段、状态、角色、动作；不新增未定义事实。
2. 数据范围、审批链、谁能删谁、跨组织可见、金额口径属于高影响，必须问用户，不得静默拍板。
3. `src/workflow.js` 的状态、动作、角色逐条来自 Design 状态机；写完先对照 Design 再写页面。
4. 先判页型，复制对应样板页再改；判别表与样板路径见 `$BUNDLE/references/prototype-page-types.md`。
5. 页面文案是业务用户在生产系统里看到的话（禁止公式、触发时机、后台说明或解释性括号）；不可见规则交给 `spm-prototype-mark`。
6. 每个可见按钮都要有可观察结果（弹层、校验、状态变化、列表变化、跳转、提示）；做不出就删。
7. 详情页只读（用 `DetailList`，不用禁用输入框），编辑走弹窗或抽屉；看板不下钻、图表不超过 4 个。
8. 低影响推断（菜单归组、按钮位置、字段可见性）在交付说明里列一张表，每行写 Design 依据。
9. 交付前用浏览器打开全部路由，切每个角色；页面使用共享 `DataTable` / `Chart` / `SectionCard(stateful)` 等状态组件时逐页切换顶栏「数据状态」（正常/空/加载/失败），未使用状态组件时写明不适用及组件依据；console 零 error、本地预览无 `devcheck.js` 告警。

## 执行流程

1. 运行 `python $BUNDLE/scripts/python/stage-context.py --project-root .`，确认 `design_change.active` 不为 `true`；读取设计地图、设计集清单与目标模块 Design 事实闭包（修改原型时同时读取现有 `output/prototype/` 与 `prototype-feedback.md`，按 `$BUNDLE/templates/prototype-feedback-classification.md` 分类）。
2. 读取 `$BUNDLE/references/prototype-page-types.md` 与 `$BUNDLE/references/prototype-writing.md`；仅在调整主题 token、图表样式或固定表头时按需读取 `$BUNDLE/references/prototype-visual-spec.md`；仅在需要控件细节时按 `$BUNDLE/references/design-sources/ant-design-official/ADAPTATION.md` 查阅对应章节。
3. **首次生成**：复制 `$BUNDLE/templates/prototype/` 到 `output/prototype/`（非空且缺 `index.html` 与 `src/` 时停止确认）。清理 `src/modules/demo/` 及其样板路由；写入真实项目名到 `src/project.config.js`；配置 `src/shared/role.jsx`、`src/workflow.js`、`src/routes.jsx`（菜单自动从 `routes` 派生）；按页型复制样板页创建 `src/modules/<模块>/*.jsx`。需上传 Cloudflare 时在用户确认项目名后生成 `wrangler.toml`（`name = "<slug>"`）。
4. **修改已有原型**：确认 `index.html`、`vendor/runtime.js`、`src/` 存在，定位 `src/routes.jsx` 与受影响模块只改源码；表现问题只改原型，语义问题转 Design/Fix。
5. **一致性与浏览器验收**：
   - 运行 `python $BUNDLE/scripts/python/prototype-consistency-check.py --project-root .`（返回 `1` 存在 `deterministic_conflicts` 直接修复，返回 `2` 致命输入错误停止）。
   - 启动本地 HTTP 预览遍历全部路由、角色、关键弹窗/表单交互；对使用共享 `DataTable` / `Chart` / `SectionCard(stateful)` 等状态组件的页面切换 4 种数据状态（正常/空/加载/失败），不使用状态组件的页面写明不适用及组件依据；确认 console 零 error、本地预览无 `devcheck.js` 告警。
   - 更新 `.workflow/status.json` 的 `current_stage=prototype`，并运行 `design-set.py record-inputs` 记录读取的 Design 文件依据。未实测 Cloudflare 上传时在交付说明显式注明。

## 边界与下游

- 发现活动 Design 事务、清单不可读、运行包缺失或无法消除的运行时错误时立即停止报告；不把静态检查返回 `0` 写成视觉或交互通过。
- 独立审查使用 `spm-prototype-review`；不可见规则标注按需使用 `spm-prototype-mark`（旁挂生成 `output/prototype/mark/notes.md`，不改动原型源码）。
