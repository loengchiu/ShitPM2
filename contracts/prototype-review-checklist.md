# Prototype Review 检查项

> 本文件只保存 Prototype 专项检查项映射。通用审查结论、预检查、输出、独立性和停止规则见 [Review 公共执行契约](review-checklist.md)。Prototype 以 Design 集合为唯一产品事实体系；PRD 只作为冲突线索。

## 规则分层与判定口径

视觉类结论必须先判定所属层，再决定是否阻断：

- **第一层：产品事实与平台契约（不可覆盖）**：Design 业务事实、DOM 锚点、角色权限、状态机、无障碍、零外部 CDN、`tokens.css` 单一变量源。违反即 P1/P2，不因“项目风格”豁免。
- **第二层：项目风格（生成前风格权威）**：`output/design/体验指南/DESIGN.md` 决定色彩表面阶梯、字体字号行高、圆角海拔、组件外观和图表色板。它与通用视觉工艺冲突时，`DESIGN.md` 胜出。
- **第三层：通用视觉与版面工艺**：`references/guidelines/composition/` 与 `references/guidelines/components/` 决定跨风格布局结构、视觉层级、去卡片化和审查纪律；只在 `DESIGN.md` 未覆盖处生效。

审查者不得把项目风格或通用工艺偏好写成第一层底线；也不得因实现了底线就宣称视觉合格。单页设计问题必须指出与 Design 事实、`页面布局方案.md` 或本页内容不符之处，不以主观风格偏好判负。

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
| 11. 零构建原生工程完整 | 缺少 `index.html`、`tokens.css`、`src/base.css`、`src/app.js`、`src/routes.js`、`src/workflow.js`、`src/role.js` 或 `原型工具.bat`；含 BI/驾驶舱图时缺 `assets/echarts.min.js`；只有旧 `dist/` 没有 `src/`；仍出现 `vendor/runtime.js` 或 `routes.jsx` | [Prototype 写作规则](../references/prototype-writing.md) | P1（不得通过） | `structure` / affected_objects |
| 12. 零构建预览与控制台零告警 | 本地静态预览加载失败、默认页或注册路由白屏、console 存在报错或 `devcheck.js` 告警 | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype Review Skill](../skills/spm-prototype-review/SKILL.md) | P1 | `structure` / 页面或路由 |
| 13. Review 只读边界 | Review 手工修改 `src/`、`tokens.css`、`index.html` 或其他原型文件 | [Prototype Review Skill](../skills/spm-prototype-review/SKILL.md) | P1 | `structure` / 审查问题 |
| 14. 一致性脚本与人工复核边界 | 仅凭 `prototype-consistency-check.py` 退出码判通过，未结合浏览器 DOM 锚点与页面源码复核字段、状态、权限覆盖 | [Prototype Review Skill](../skills/spm-prototype-review/SKILL.md)；[Prototype 一致性检查](../scripts/python/prototype-consistency-check.py) | P1 | `consistency` / 审查问题 |
| 15. 四类 DOM 锚点与路由状态机对账 | `routes.js` 路由或 `workflow.js` 状态/动作含 Design 未定义项；`src/pages/` 缺少业务 `data-field`/`data-operation`/`data-state` 或手写 `data-page`；`src/ui/` 输出业务锚点；同一 `[data-mark-scope]` 内同类交互锚点或 `<th>`/`<dt>` 表头锚点重复 | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype 一致性检查](../scripts/python/prototype-consistency-check.py) | P1 | `consistency` / affected_objects |
| 16. 非确定性事实不硬判 | 同义表达、字段合并/拆分、复杂权限、状态转换、前置条件或异常后果被字符串匹配直接判定为已实现/冲突 | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype 一致性检查](../scripts/python/prototype-consistency-check.py) | P1 | `consistency` / 审查问题 |
| 17. 视觉验收边界清晰 | 把 DOM/样式/浏览器可观察项与信息层级、密度、品牌感觉、审美等主观项混为脚本通过，或无视觉能力却宣称视觉通过 | [视觉指南入口](../references/guidelines/Guidelines.md)；[打磨与审查](../references/guidelines/components/polish-and-review.md)；巡检 `visual` 段 | P2 | `content` / 页面或元素 |
| 18. 视觉 token 与色彩合规 | 页面写死 `#hex`、`rgb(`/`rgba(` 颜色、引用未定义 CSS 变量 `var(--xxx)`，或绕过 `tokens.css` 与 `DESIGN.md` 另起第二套主题/外部样式 | [视觉指南入口](../references/guidelines/Guidelines.md)；[体验指南规范](../references/guidelines/foundations/design-md-spec.md) | P2 | `content` / 页面或元素 |
| 19. 共享 UI 使用与行为契约 | 破坏路由、角色、状态机或 Mark 契约；`src/ui/` 轻组件输出业务锚点；为贴合 `DESIGN.md` 做的页面样式反过来覆盖业务事实 | [视觉指南入口](../references/guidelines/Guidelines.md)；[Prototype 写作规则](../references/prototype-writing.md) | P2 | `content` / 页面或元素 |
| 20. 空数据与加载态表达 | 缺少 loading、空态或错误态；空态与错误态文案混用；空态没有说明原因和下一步；页面依赖页面级 `[data-state]` 以外的临时状态开关 | [Prototype 写作规则](../references/prototype-writing.md)；[打磨与审查](../references/guidelines/components/polish-and-review.md) | P2 | `content` / 页面或动作 |
| 21. 图标与图表统一 | 图标臆造或引入外部图标库；迷你图不用内联 SVG；BI/驾驶舱交互图不用本地离线 ECharts；图表色板另起一套或走外部 CDN | [数据与图表](../references/guidelines/components/data-and-charts.md) | P2 | `content` / 页面或图表 |
| 22. 筛选形态与组件边界 | 操作型 `≤4` 项筛选拆成多行或 `≥5` 项塞单行；BI 报表缺顶置多维联动筛选条；同一操作位重复出现主次按钮 | [动作与表单](../references/guidelines/components/actions-and-forms.md)；[数据与图表](../references/guidelines/components/data-and-charts.md) | P2 | `content` / 页面或元素 |
| 23. 跨层运行时契约 | 可见操作无结果；Hash `query` 被丢弃或同路径 `query` 不更新；编辑未保存未用 `setLeaveChecker`（Hash/页签/角色切换）与 `beforeunload`；未用 `notify` 而调用原生 `alert`/`confirm`；确认未用 `<dialog>`；1440 宽度横向溢出或弹层异常 | [Prototype 写作规则](../references/prototype-writing.md)；[动作与表单](../references/guidelines/components/actions-and-forms.md) | P1 | `structure` / `content` / affected_objects |
| 24. 角色权限与状态机表达 | 无权限菜单渲染后置灰、切换角色后残留无权限页签或直达受限路由未拦截；状态机操作未走 `workflow.js` + 原生状态按钮（无权限不渲染、状态不满足不渲染，需置灰时显式声明）；自定义弹窗未设 `confirm: false` 致双确认；静默推断高影响权限或数据范围（未按角色切换实测数据差异） | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype Review Skill](../skills/spm-prototype-review/SKILL.md) | P1 | `content` / 页面或动作 |
| 25. 页面类型结构与三场景版面 | 未按 [Prototype 页面类型规范](../references/prototype-page-types.md) 与 `页面布局方案.md` 匹配操作型、分析型 BI 或态势型驾驶舱结构（分页总条数、空字段 `—`、宽表横向滚动、长文本截断、表头不折行等） | [Prototype 页面类型规范](../references/prototype-page-types.md)；[页面布局](../references/guidelines/composition/layout.md) | P2 | `content` / 页面或元素 |
| 26. 一级页面标题口径 | 有侧栏加页签形态（单侧栏 / 顶栏系统切换加侧栏）的一级页渲染了主标题、副标题或返回按钮；纯顶部导航与无侧栏全屏驾驶舱应渲染标题头却缺失；内页 `subtitle` 重述页面用途而非承载 Design 口径 | [Prototype 页面类型规范](../references/prototype-page-types.md)；[导航与壳层](../references/guidelines/components/navigation.md) | P2 | `content` / 页面或元素 |
| 27. 原型标题为项目名称 | `src/project.config.js` 的 `name`（或 `document.title`/Brand）仍为「原型系统」「项目名称」等默认占位 | [Prototype 写作规则](../references/prototype-writing.md) | P2 | `structure` / 页面或壳层 |
| 28. 原型文案面向业务（无研发解释性文字） | 原型可见界面出现面向研发的规则说明、计算公式、触发机制、实现提示横幅或解释性括号；不可见规格未交给 `spm-prototype-mark` 承载 | [Prototype 写作规则](../references/prototype-writing.md) | P1 / P2 | `content` / 页面或元素 |
| 29. 一屏一焦点与变体预算 | 同一页面出现两个及以上同权重主按钮；主次动作无区分；按钮变体超出主、中性、弱化三档或频率明显失衡 | [视觉层级](../references/guidelines/composition/hierarchy.md)；[动作与表单](../references/guidelines/components/actions-and-forms.md) | P2 | `content` / 页面或元素 |
| 30. 字号阶梯与中文行高 | 字号不在 `DESIGN.md` 声明的阶梯内；相邻层级既未跳档也无字重、颜色或间距补偿；中文标题行高不在 1.3–1.4 或正文不在 1.7–1.8（项目 `DESIGN.md` 另有规定时从其规定）；出现负字距 | [视觉层级](../references/guidelines/composition/hierarchy.md)；[体验指南规范](../references/guidelines/foundations/design-md-spec.md) | P2 | `content` / 页面或元素 |
| 31. 分组阶梯与表面亮度 | 用边框做装饰而非分组；分隔线与大间距并存；相邻两个硬分隔；浅色常规容器与画布亮度差超过 7%，深色超过 12%（Hero 与驾驶舱主区豁免未写明） | [表面与容器](../references/guidelines/composition/surfaces.md) | P2 | `content` / 页面或元素 |
| 32. 密度、间距与嵌套 | 布局间距不在 `DESIGN.md` 刻度内；组间间距不足组内的 2 倍；外内边距小于内边距；嵌套圆角不符合外减间距；卡片套卡片；靠缩字号塞入内容 | [页面布局](../references/guidelines/composition/layout.md)；[表面与容器](../references/guidelines/composition/surfaces.md) | P2 | `content` / 页面或元素 |
| 33. 控件状态齐全 | hover / active / focus-visible / disabled / loading / empty / error 缺失其一；禁用无原因；破坏性动作无二次确认或可逆动作多一次确认 | [打磨与审查](../references/guidelines/components/polish-and-review.md) | P2 | `content` / 页面或动作 |
| 34. `DESIGN.md` 一致性 | `tokens.css`、页面视觉样式或 `src/charts.js` 主题与 `output/design/体验指南/DESIGN.md` 不一致；出现第二套视觉定义 | [体验指南规范](../references/guidelines/foundations/design-md-spec.md)；[视觉指南入口](../references/guidelines/Guidelines.md) | P2 | `content` / 页面或元素 |
