---
name: spm-prototype-review
description: "Prototype Review：独立审查零构建 Prototype 的文件结构、浏览器预览、DOM 锚点、Design 一致性、状态权限表达与 shadcn/Radix 规范执行。触发于用户要求审查 Prototype；只输出独立第二意见，不修改、修复或推进。"
---

## 目的与边界

Review 是独立第二意见，事实基线是被审 Prototype 模块登记的 Design 依据。读取当前项目的 `output/design/`、`output/prototype/`、`.workflow/`，以及 `$BUNDLE/contracts/`、`$BUNDLE/scripts/python/` 和契约指向的 references。

- 内容只读：不手工编辑 `src/`、`index.html`、`vendor/` 或其他原型文件；仅可启停本地只读静态 HTTP 服务用于浏览器检查。
- 不自动修复、确认、推进或调用 `spm-fix`。
- PRD 只作冲突参考；不要求 metadata、`pages.json` 或其他 Review 产物。
- 每条问题按 `$BUNDLE/contracts/review-checklist.md` 的 `red`、`risk` 或 `decision` 标注；无法判断的项显式标记为 `risk` 未评估。

## 审查流程

1. 读取 `.workflow/provenance/prototype.json` 中该 target 的 `design_inputs` 对应正式 Design 文件、Design 修改状态，并核对 `output/prototype/` 工程入口（`index.html`、`vendor/runtime.js`、`vendor/babel.min.js`、`src/project.config.js`、`src/routes.jsx`、`src/workflow.js`、`src/modules/`、`原型工具.bat`）及锁定壳层基建文件是否被业务代码篡改；PRD 如存在，仅作为冲突线索。**完成条件**：Design 依据与原型源文件均可读；只有旧 `dist/` 而缺少 `index.html` 或 `src/` 时记为 structure P1 并停止继续业务判断。
2. 零构建静态预览与控制台自检：先运行 `node $BUNDLE/scripts/prototype-inspect.mjs --project-root .`（需查多状态详情记录时加 `--extra-routes /path?id=...`），自动启停本地只读静态服务并完成默认首跳、全部注册路由、全角色切换、安全弹窗探测、`console` error、`devcheck.js` 告警与布局几何探针采样；对涉及数据变更的表单校验、行操作、流转动作与未保存守卫补充定点交互验证；**看图策略（方案 Y）**：不默认全量看图，只取本次改动页与新增弹层——`issues` 非空时只看 `issues` 各条目的 `screenshot` 路径（文件名形如 `issue-*.png` / `page-*.png` / `modal-*.png`，以字段值为准），`issues` 为空时按页型最多抽看 3 张（首页/看板 1 张、列表 1 张、详情或弹层 1 张，同页型只取代表页；默认 `--screenshots key` 已为每页存下主图，若传过 `issues` 或 `none` 则无图可看，须先补跑），全新生成场景（改动页等于全部页面）同样按页型抽样最多 3 张，不退化为全量看图。**完成条件**：全部注册路由与关键弹层白屏检查、`console` error 及 `devcheck.js` 警告（`[规则 ...]` / `[锚点]`）记录完整；页面加载失败或路由白屏按 structure P1 处理，跳过后续业务语义审查但仍输出结论。
3. 运行确定性一致性检查：

```text
python $BUNDLE/scripts/python/prototype-consistency-check.py --project-root .
```

该脚本对 `routes.jsx` 页面名、`workflow.js` 状态/动作对 `设计集清单.json` 授权集合，以及 `src/modules/` 手写 DOM 锚点做确定性检查；`deterministic_conflicts` 必须标为 `red`。字段、操作与状态的页面落位覆盖必须结合真实浏览器渲染的 DOM 锚点（`[data-page]`、`[data-field]`、`[data-operation]`、`[data-state]`）与 `src/modules/` 源码人工复核，不得把脚本退出 0 当作语义或覆盖通过。无视觉模型时，只记录 DOM、计算样式、浏览器交互和截图等可观察证据；信息层级、密度、品牌感觉和审美标记为人工/视觉模型验收或 `risk` 未评估。

**完成条件**：一致性结果已作为审查证据记录；脚本结果不是 Review 启动门禁。
4. 读取 `$BUNDLE/contracts/review-checklist.md`、`$BUNDLE/contracts/prototype-review-checklist.md`、`$BUNDLE/references/prototype-writing.md`、`references/prototype-page-types.md`、`references/prototype-visual-spec.md` 与 `references/prototype-visual-craft.md`。**完成条件**：专项契约的每个适用结构、内容和一致性检查项均有证据和结论。
5. 从 Design 页面清单提取全部页面，与 `src/routes.jsx` 逐项对照 `存在 / 缺失 / 幻觉`；结合 DOM 锚点与页面代码核对字段、状态、主路径、权限、操作限制、异常反馈和 Design 未授权高影响行为。**完成条件**：每个页面和关键对象都有明确结论或待决策标记。
6. 执行六条专项检查：**① 角色差异与状态机表达**——核对顶栏角色切换器（切换后无权限页签清理、受限路由 403 拦截）、`workflow.js` 与 `FlowActions`/`DetailList`/`DataTable` 的四级权限表达（无权限不渲染、状态不满足不渲染（`FlowActions` 默认隐藏；需要置灰时显式传 `showWhenDisallowed`）、自定义意见弹窗设 `confirm: false`、不用 `?mode=` 替代状态机、只读不用禁用输入框、数据范围按角色切换实测数据差异）；**② 视觉 token 与布局合规**——无硬编码色值、未定义 `var(--xxx)` 或旧主题残留，字号落在 `12/13/14/16/18/20/24`（`18` 仅官方弹窗与空态标题），侧栏 `256` / 顶栏 `56` / 页签栏 `40` 与样张一致，页面 token 与 `.interface-design/system.md` 一致，一屏只有一主按钮，边框只做分隔不叠加阴影，间距为 4 的倍数，一级页不渲染 `PageHeader`，区块间距、页脚与 `ActionBar` 吸底、单行 `Toolbar`（无死表单）、Modal/Drawer 内 `DetailList`/`FormSection` 设 `card={false}`、百分比用 `valueType: 'percent'` 与默认 `scroll={{ x: 'max-content' }}` 合规；**③ 图标、图表与四类 DOM 锚点**——业务页面从 `lucide-react` 导入真实存在的官方图标名，不引入其他图标库，不臆造图标名；图表走 `Chart`（ECharts）；业务页面 JSX 不手写 `data-page`/`data-field`/`data-operation`/`data-state`，由共享组件自动输出；**④ 项目名与页脚口径**——`src/project.config.js` 的 `name`（以及渲染后的 `document.title`/Brand）已设为真实项目名称，非占位符；**⑤ 界面文案业务化**——无面向研发的规则说明、计算公式、触发机制、解释性横幅或解释性括号；**⑥ 页面设计判断证据**——关键页有「场景/骨架/区块分配/动作」四项判断且与页面一致，页面体现主次（非等宽卡片机械堆叠）、区块分配与判断卡一致（「本阶段不出现」的区块确实未渲染，Design 标注「始终」的区块确实已渲染）、未整页照搬示例结构；判断卡与页面不一致或整页复刻示例按 `content` P2 记录。**完成条件**：每个适用项均有证据和结论；不存在的场景标记不适用；表现问题与语义问题分开标注且不修改源码。
7. 按公共契约写入 `.workflow/reviews/prototype-review-N.md`。**完成条件**：结论符合三档门槛，每个 P0/P1 可追溯到位置、影响和建议，逐页面结果、三类问题分布及上游同步信息完整；输出后停止。

## 判定与失败

- 结论门槛、问题分级和专项严重度以公共契约与 Prototype 专项契约为准。
- Design 待确认事实不能在 Prototype 中被当成确定行为；只报告问题并设置 `needs_upstream_sync`。
- 失败处理按公共契约执行；脚本、预览加载或共享依据失败时保留原始错误，不把退出码包装成质量证明。

- 不能据此宣布的结论：一致性检查 0 冲突、巡检脚本退出 `0` 或静态服务可访问均不能宣布视觉审美或真实业务逻辑通过，仍需结合 Design 语义、关键交互与截图人工核对。
