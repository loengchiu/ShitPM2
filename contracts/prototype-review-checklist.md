# Prototype Review 检查项

> 本文件只保存 Prototype 专项检查项映射。通用审查结论、预检查、输出、独立性和停止规则见 [Review 公共执行契约](review-checklist.md)。Prototype 以 Design 集合为唯一产品事实体系；PRD 只作为冲突线索。

## 检查项映射

| 检查项 | 触发证据 | 权威规则来源 | 默认严重度 | 输出位置 |
| --- | --- | --- | --- | --- |
| 1. 页面覆盖逐项输出 | 没有从 Design 页面清单逐项给出 `存在 / 缺失 / 幻觉` 结果 | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype shell 规则](../references/prototype-shell.md) | P1 | `content` / 页面覆盖表 |
| 2. 页面缺失和幻觉分级 | Design 页面缺失率超过 50%，或 Prototype 出现 Design 未定义页面 | [Prototype 写作规则](../references/prototype-writing.md) | P0（超过 50%）/ P1（其他） | `consistency` / affected_objects |
| 3. 页面结构和共享 shell 可用 | 多页面任务中导航、共享布局、激活状态、路由或空白页防护失效 | [Prototype shell 规则](../references/prototype-shell.md) | P1 | `structure` / 页面或路由 |
| 4. 核心状态和主路径可观察 | Design 要求的状态、交互主路径、关键结果或反馈在原型中不可观察 | [Prototype 写作规则](../references/prototype-writing.md) | P1 | `content` / 页面或动作 |
| 5. 角色权限和操作限制可观察 | 角色差异、按钮权限、字段限制或敏感操作限制缺失/冲突 | [Prototype 写作规则](../references/prototype-writing.md) | P1 | `consistency` / 页面或动作 |
| 6. 不引入 Design 未授权高影响行为 | 原型新增页面、状态、权限分支、业务规则、流程、模块边界或跨系统责任 | [Prototype 写作规则](../references/prototype-writing.md)；[同步修复传播规则](fix-propagation-rules.md) | P1 | `consistency` / affected_objects |
| 7. 不静默拍板待确认事实 | Design 的待确认问题在原型中被当成确定行为展示 | [Prototype 写作规则](../references/prototype-writing.md) | P1 | `consistency` / affected_objects |
| 8. Design 优先于 PRD | Prototype 与 PRD/Design 冲突时以 Design 为准，不能使用 PRD 覆盖 Design | [Prototype 写作规则](../references/prototype-writing.md) | P1 | `consistency` / 审查问题 |
| 9. 异常路径和关键反馈可讨论 | 网络、权限、空数据、失败、限制或恢复路径没有可观察表达 | [Prototype 写作规则](../references/prototype-writing.md) | P1 | `content` / 页面或动作 |
| 10. 表现问题与语义问题分离 | 视觉布局问题与产品事实冲突被混在同一修改项，或 Review 自行修复语义 | [Prototype 写作规则](../references/prototype-writing.md)；[同步修复传播规则](fix-propagation-rules.md) | P2 | `content` / 审查问题 |
| 11. 源码工程完整 | 只有 dist/compiled.js 没有 src；package.json、构建脚本或路由注册表缺失；src 引用 dist 或 prototype-p0；存在 module-*.compiled.js 补丁链 | [Prototype 源码工程检查](../scripts/python/prototype-source-check.py) | P1（不得通过） | `structure` / affected_objects |
| 12. 构建与构建预览可用 | `npm run build` 失败；构建预览中默认页或注册路由白屏、console 报错 | [Prototype 写作规则](../references/prototype-writing.md) | P1 | `structure` / 页面或路由 |
| 13. Review 只读边界 | Review 手工修改 src、dist 或其他原型文件，或把构建产物当作修改输入 | [Prototype 写作规则](../references/prototype-writing.md) | P1 | `structure` / 审查问题 |
| 14. 一致性结果分层处理 | 只记录脚本退出码，或把 `possible_omissions` / `needs_semantic_judgment` 当成自动通过 | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype Review Skill](../skills/spm-prototype-review/SKILL.md) | P1 | `consistency` / 审查问题 |
| 15. 显式事实锚点与路由对账 | 未授权 `data-page/data-block/data-field/data-operation/data-state` 或未登记路由；Design 页面只有同名文本但无可确认路由；路由标题改写或 `element` 写法需结合组件与运行时判断，不得仅凭标题差异阻断；antd `columns` 数组对象不是 JSX 标签，其字段缺 `data-field` 锚点由 Review 结合源码逐项判断，不自动判「未授权」也不把配置对象里的伪锚点字符串当事实 | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype 一致性检查](../scripts/python/prototype-consistency-check.py) | P1 | `consistency` / affected_objects |
| 16. 非确定性事实不硬判 | 同义表达、字段合并/拆分、复杂权限、状态转换、前置条件或异常后果被字符串匹配直接判定为已实现/冲突 | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype 一致性检查](../scripts/python/prototype-consistency-check.py) | P1 | `consistency` / 审查问题 |
| 17. 视觉验收边界清晰 | 把 DOM/样式/浏览器可观察项与信息层级、密度、品牌感觉、审美等主观项混为脚本通过，或无视觉能力却宣称视觉通过 | [Prototype 视觉规范](../references/prototype-visual-spec.md) | P2 | `content` / 页面或元素 |
| 18. 视觉事实源被读取执行 | 页面视觉值、页面骨架未按 [Prototype 视觉规范](../references/prototype-visual-spec.md) 与 `src/theme/` 对应主题执行，页面现场拍值；或第三方组件自带视觉基线覆盖主题（antd 默认蓝 `#1677ff` 泄漏、页面自带 `theme` 常量、引入外部样式表） | [Prototype 视觉规范](../references/prototype-visual-spec.md)；[Prototype 写作规则](../references/prototype-writing.md) | P2 | `content` / 页面或元素 |
| 19. 共享 UI 使用与行为契约 | 高频结构未合理复用 `src/shared/ui/`，或页面绕过/静默破坏共享组件默认行为；共享组件已承担默认行为时（如 DetailList 空值、DataTable 默认滚动），页面不再重复手写属正常表现，不得判为缺陷；共享组件不适用时允许合理回退原生组件 | [Prototype 视觉规范](../references/prototype-visual-spec.md) | P2 | `content` / 页面或元素 |
| 20. 状态矩阵可观察 | 视觉规范组件状态矩阵中的 default/hover/focus/active/selected/disabled/readonly/loading/empty/error/forbidden 有应有状态不可观察，或仍用“（只读）/（必填）”文字代替 UI 状态 | [Prototype 视觉规范](../references/prototype-visual-spec.md) | P2 | `content` / 页面或动作 |
| 21. 图标与图表统一 | 图标未经 `src/shared/icons/` 再导出取用：直接 import `@ant-design/icons` 或残留其他图标库依赖；图标名臆造（未对照官方导出清单）。图表残留 Arco 色板 / 主题命名，未用 `shared/charts/` 封装 | [Prototype 视觉规范](../references/prototype-visual-spec.md) | P2 | `content` / 页面或图表 |
| 22. 组件行为规范执行 | 适用组件行为边界未满足；页面重复复制共享 UI 已承担的实现，或破坏/绕过其默认行为；共享组件已封装默认行为时页面直接复用不得误判为手写缺失；以真实源码场景、调用参数和浏览器证据判断，不凭简单字符串搜索命中判定 | [组件行为规范](../references/prototype-component-behavior.md)；[Prototype 视觉规范](../references/prototype-visual-spec.md) | P2 | `content` / 页面或元素 |
| 23. 跨层运行时契约 | 可见操作无结果；Form 缺少稳定 name/rules 或页面外 ActionBar 未真实提交/重置；Hash query 被丢弃或同路径 query 不更新；row/action/menu/field 以文案或下标作身份；共享 wrapper 静默丢失 locale/scroll/pagination；Modal/message/notification 未使用统一上下文；Portal、Sider 遮罩、sticky ActionBar 或 <576/576–991/≥992/≥1200 边界组合失效 | [Prototype 写作规则](../references/prototype-writing.md)；[组件行为规范](../references/prototype-component-behavior.md)；[Prototype 视觉规范](../references/prototype-visual-spec.md) | P1 | `structure` / `content` / affected_objects |
| 24. 角色权限表达规范执行 | 角色切换器形态或四级权限表达不符合 [Prototype 角色权限规范](../references/prototype-role-permission.md)：无权限菜单渲染后置灰、无权限按钮/字段用文字标注代替真实控件状态、数据范围无示意行、高影响权限被静默推断 | [Prototype 角色权限规范](../references/prototype-role-permission.md)；[Prototype 写作规则](../references/prototype-writing.md) | P1 | `content` / 页面或动作 |
| 25. 页面类型结构与官方尺寸合规 | 页面结构未按 [Prototype 页面类型规范](../references/prototype-page-types.md) 命中类型的标准结构与必须项执行（分页与总条数、筛选折叠、卡头徽章、空字段 `—`、长文本省略、返回位置等；空字段由共享层自动格式化为 `—` 视为达标）；主题文件含非颜色 token 覆盖，或页面写死尺寸 / 阴影 / 字体偏离官方默认 | [Prototype 页面类型规范](../references/prototype-page-types.md)；[Prototype 视觉规范](../references/prototype-visual-spec.md) | P2 | `content` / 页面或元素 |
| 26. 一级页面不放大标题 | 一级页面（菜单 / 壳层页签可直达）渲染了页面级主标题、副标题或右上返回，重复壳层已表达的页面名；或内页的 `subtitle` 只是在重述页面用途而非承载 Design 口径。判定按 [Prototype 页面类型规范](../references/prototype-page-types.md) §一「一级页面与内页的标题口径」，该节为唯一权威；官方 `layout.md` 页面标题区要求不适用于一级页面 | [Prototype 页面类型规范](../references/prototype-page-types.md)；[Prototype 视觉规范](../references/prototype-visual-spec.md) | P2 | `content` / 页面或元素 |
| 27. 原型标题为项目名称 | `index.html` 的 `<title>` 或 `src/App.jsx` 壳层 Brand 仍为「原型系统」「项目名称」等默认占位，未设为真实项目名称 | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype 页面类型规范](../references/prototype-page-types.md) §一 | P2 | `structure` / 页面或壳层 |
| 28. 原型文案面向业务（无研发解释性文字） | 原型可见界面出现面向研发的规则说明、计算公式、触发机制解释、系统处理提示条或解释性括号（如“（待财务复核）”“（公式：…）”“说明：未提交数据不计入累计”等）；不可见规格未走 `spm-prototype-mark` 标注浮窗而直接写在正式原型界面上 | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype 页面类型规范](../references/prototype-page-types.md) §一 | P1 / P2 | `content` / 页面或元素 |
