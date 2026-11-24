# Prototype Review 检查项

> 本文件只保存 Prototype 专项检查项映射。通用审查结论、预检查、输出、独立性和停止规则见 [Review 公共执行契约](review-checklist.md)。Prototype 以 Design 集合为唯一产品事实体系；PRD 只作为冲突线索。

## 检查项映射

| 检查项 | 触发证据 | 权威规则来源 | 默认严重度 | 输出位置 |
| --- | --- | --- | --- | --- |
| 1. 页面覆盖逐项输出 | 没有从 Design 页面清单逐项给出 `存在 / 缺失 / 幻觉` 结果 | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype Review Skill](../skills/spm-prototype-review/SKILL.md) | P1 | `content` / 页面覆盖表 |
| 2. 页面缺失和幻觉分级 | Design 页面缺失率超过 50%，或 Prototype 出现 Design 未定义页面 | [Prototype 写作规则](../references/prototype-writing.md) | P0（超过 50%）/ P1（其他） | `consistency` / affected_objects |
| 3. 页面结构和共享壳层可用 | 多页面任务中导航、共享布局、激活状态、Hash 路由或空白页防护失效 | [Prototype 写作规则](../references/prototype-writing.md) | P1 | `structure` / 页面或路由 |
| 4. 核心状态和主路径可观察 | Design 要求的状态、交互主路径、关键结果或反馈在原型中不可观察 | [Prototype 写作规则](../references/prototype-writing.md) | P1 | `content` / 页面或动作 |
| 5. 角色权限和操作限制可观察 | 角色差异、按钮权限、字段限制或敏感操作限制缺失/冲突 | [Prototype 写作规则](../references/prototype-writing.md) | P1 | `consistency` / 页面或动作 |
| 6. 不引入 Design 未授权高影响行为 | 原型新增页面、状态、权限分支、业务规则、流程、模块边界或跨系统责任 | [Prototype 写作规则](../references/prototype-writing.md)；[同步修复传播规则](fix-propagation-rules.md) | P1 | `consistency` / affected_objects |
| 7. 不静默拍板待确认事实 | Design 的待确认问题在原型中被当成确定行为展示 | [Prototype 写作规则](../references/prototype-writing.md) | P1 | `consistency` / affected_objects |
| 8. Design 优先于 PRD | Prototype 与 PRD/Design 冲突时以 Design 为准，不能使用 PRD 覆盖 Design | [Prototype 写作规则](../references/prototype-writing.md) | P1 | `consistency` / 审查问题 |
| 9. 异常路径和关键反馈可讨论 | 网络、权限、空数据、失败、限制或恢复路径没有可观察表达 | [Prototype 写作规则](../references/prototype-writing.md) | P1 | `content` / 页面或动作 |
| 10. 表现问题与语义问题分离 | 视觉布局问题与产品事实冲突被混在同一修改项，或 Review 自行修复语义 | [Prototype 写作规则](../references/prototype-writing.md)；[同步修复传播规则](fix-propagation-rules.md) | P2 | `content` / 审查问题 |
| 11. 零构建工程完整 | 缺少 `index.html`、`vendor/runtime.js`、`vendor/babel.min.js`、`src/project.config.js`、`src/routes.jsx`、`src/workflow.js` 或 `原型工具.bat`；只有旧 `dist/` 没有 `src/`；手工修改 `vendor/` | [Prototype 写作规则](../references/prototype-writing.md) | P1（不得通过） | `structure` / affected_objects |
| 12. 零构建预览与控制台零告警 | 本地静态预览加载失败、默认页或注册路由白屏、console 存在报错或 `devcheck.js` 告警 | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype Review Skill](../skills/spm-prototype-review/SKILL.md) | P1 | `structure` / 页面或路由 |
| 13. Review 只读边界 | Review 手工修改 `src/`、`index.html`、`vendor/` 或其他原型文件 | [Prototype Review Skill](../skills/spm-prototype-review/SKILL.md) | P1 | `structure` / 审查问题 |
| 14. 一致性脚本与人工复核边界 | 仅凭 `prototype-consistency-check.py` 退出码判通过，未结合浏览器 DOM 锚点与页面源码复核字段、状态、权限覆盖 | [Prototype Review Skill](../skills/spm-prototype-review/SKILL.md)；[Prototype 一致性检查](../scripts/python/prototype-consistency-check.py) | P1 | `consistency` / 审查问题 |
| 15. 四类 DOM 锚点与路由状态机对账 | `routes.jsx` 路由或 `workflow.js` 状态/动作含 Design 未定义项；DOM 缺少 `data-page`/`data-field`/`data-operation`/`data-state` 或业务页面 JSX 手写重复锚点 | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype 一致性检查](../scripts/python/prototype-consistency-check.py) | P1 | `consistency` / affected_objects |
| 16. 非确定性事实不硬判 | 同义表达、字段合并/拆分、复杂权限、状态转换、前置条件或异常后果被字符串匹配直接判定为已实现/冲突 | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype 一致性检查](../scripts/python/prototype-consistency-check.py) | P1 | `consistency` / 审查问题 |
| 17. 视觉验收边界清晰 | 把 DOM/样式/浏览器可观察项与信息层级、密度、品牌感觉、审美等主观项混为脚本通过，或无视觉能力却宣称视觉通过 | [Prototype 视觉规范](../references/prototype-visual-spec.md) | P2 | `content` / 页面或元素 |
| 18. 原生默认主题与色彩合规 | 页面写死 `#hex`、`rgb(`/`rgba(` 颜色，或引入旧主题文件/外部样式覆盖 Ant Design 6 原生默认主题 | [Prototype 视觉规范](../references/prototype-visual-spec.md) | P2 | `content` / 页面或元素 |
| 19. 共享 UI 使用与行为契约 | 高频结构未复用 `src/shared/ui/`，或页面绕过共享组件默认行为；共享组件已承担能力不得误判为手写缺失 | [Prototype 写作规则](../references/prototype-writing.md) | P2 | `content` / 页面或元素 |
| 20. 四种数据状态与控件状态可观察 | 使用共享 `DataTable` / `Chart` / `SectionCard(stateful)` 等状态组件的页面顶栏“数据状态”（正常/空/加载/失败）切换无效；未使用状态组件的页面未写明不适用及组件依据；或仍用“（只读）/（必填）”文字、禁用输入框冒充只读 | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype Review Skill](../skills/spm-prototype-review/SKILL.md) | P2 | `content` / 页面或动作 |
| 21. 图标与图表统一 | `@ant-design/icons` 图标名臆造或引入其他图标库依赖；图表未用 `Chart`（ECharts）或残留旧图表命名 | [Prototype 视觉规范](../references/prototype-visual-spec.md)；[Prototype 写作规则](../references/prototype-writing.md) | P2 | `content` / 页面或图表 |
| 22. 筛选形态与组件边界 | `≤4` 筛选项放进 `QueryCard` 或 `≥5` 筛选项塞入单行 `Toolbar`；`Drawer` 按钮未放 Header 右侧或与 `ActionBar` 重复 | [Prototype 页面类型规范](../references/prototype-page-types.md)；[Prototype 写作规则](../references/prototype-writing.md) | P2 | `content` / 页面或元素 |
| 23. 跨层运行时契约 | 可见操作无结果；Form 缺少稳定 `name`/`rules`；Hash `query` 被丢弃或同路径 `query` 不更新；未使用 `useFeedback()` 而调用原生 `alert`/`confirm`；1440 宽度横向溢出或 Portal 弹层异常 | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype 视觉规范](../references/prototype-visual-spec.md) | P1 | `structure` / `content` / affected_objects |
| 24. 角色权限与状态机表达 | 无权限菜单渲染后置灰；状态机操作未走 `workflow.js` + `FlowActions`（无权限应不渲染、状态不满足应 `disabled` + 悬浮原因）；缺少数据范围 `scopeHint` 或静默推断高影响权限 | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype Review Skill](../skills/spm-prototype-review/SKILL.md) | P1 | `content` / 页面或动作 |
| 25. 页面类型结构与官方布局合规 | 未按 [Prototype 页面类型规范](../references/prototype-page-types.md) 匹配页型与官方结构（分页总条数、空字段 `—`、长文本省略、看板图表 ≤4 等） | [Prototype 页面类型规范](../references/prototype-page-types.md)；[Prototype 视觉规范](../references/prototype-visual-spec.md) | P2 | `content` / 页面或元素 |
| 26. 一级页面不放大标题 | 一级页面（`menu: true`）渲染了页面级主标题、副标题或返回按钮；或内页 `subtitle` 重述页面用途而非承载 Design 口径 | [Prototype 页面类型规范](../references/prototype-page-types.md) | P2 | `content` / 页面或元素 |
| 27. 原型标题为项目名称 | `src/project.config.js` 的 `name`（或 `document.title`/Brand）仍为「原型系统」「项目名称」等默认占位 | [Prototype 写作规则](../references/prototype-writing.md) | P2 | `structure` / 页面或壳层 |
| 28. 原型文案面向业务（无研发解释性文字） | 原型可见界面出现面向研发的规则说明、计算公式、触发机制、实现提示横幅或解释性括号；不可见规格未交给 `spm-prototype-mark` 承载 | [Prototype 写作规则](../references/prototype-writing.md) | P1 / P2 | `content` / 页面或元素 |
