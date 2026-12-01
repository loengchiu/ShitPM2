# Prototype Review 检查项

> 本文件只保存 Prototype 专项检查项映射。通用审查结论、预检查、输出、独立性和停止规则见 [Review 公共执行契约](review-checklist.md)。Prototype 以 Design 集合为唯一产品事实体系；PRD 只作为冲突线索。

## 规则分层与判定口径

视觉类结论必须先判定所属层，再决定是否阻断：

- **公司底线**：页签行为与尺寸、一级页面标题口径、状态完整、可访问性、DOM 锚点、token 唯一来源与状态色映射。违反即 P1/P2，不因“项目风格”豁免。
- **项目规范**：`output/prototype/.interface-design/system.md` 声明的密度、布局偏好、品牌表达。与公司底线冲突时以公司底线为准，属 P1。
- **单页设计**：场景、骨架、区块分配、动作。仅当“等宽卡片机械堆叠、无信息主次、页面结构整页照搬示例、判断卡「本阶段不出现」的区块仍渲染、Design 标注「始终」的区块未渲染”时判为问题，属 P2，且必须指出与 Design 事实或内容不符之处，不以主观风格偏好判负。

审查者不得把项目规范或单页设计偏好写成公司底线；也不得因实现了公司底线就宣称单页设计合格。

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
| 18. 视觉 token 与色彩合规 | 页面写死 `#hex`、`rgb(`/`rgba(` 颜色、引用未定义 CSS 变量 `var(--xxx)`，或绕过 `.interface-design/system.md` 与 `src/theme/tokens.js` 引入第二套主题/外部样式覆盖 token | [Prototype 视觉规范](../references/prototype-visual-spec.md) | P2 | `content` / 页面或元素 |
| 19. 共享 UI 使用与行为契约 | 改动了锁定壳层基建文件、高频结构未复用 `src/shared/ui/`，或绕过默认行为（如 Modal/Drawer 内 `DetailList`/`FormSection` 未设 `card={false}`、`Toolbar` 含无提交按钮死表单、单字段卡片重复标题标签）；共享组件已承担能力不得误判为手写缺失 | [Prototype 写作规则](../references/prototype-writing.md) | P2 | `content` / 页面或元素 |
| 20. 空数据与加载态表达 | 页面依赖已取消的 `DataStateContext` / `stateful` 四态开关，或缺少 `loading` 与空态表达，或空态与错误态文案混用 | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype 视觉规范](../references/prototype-visual-spec.md) | P2 | `content` / 页面或动作 |
| 21. 图标与图表统一 | `lucide-react` 图标名臆造或引入其他图标库依赖；图表未用 `Chart`（ECharts）或残留旧图表命名 | [Prototype 视觉规范](../references/prototype-visual-spec.md)；[Prototype 写作规则](../references/prototype-writing.md) | P2 | `content` / 页面或图表 |
| 22. 筛选形态与组件边界 | `≤4` 筛选项放进 `QueryCard` 或 `≥5` 筛选项塞入单行 `Toolbar`；`Drawer` 按钮未放 Header 右侧或与 `ActionBar` 重复 | [Prototype 页面类型规范](../references/prototype-page-types.md)；[Prototype 写作规则](../references/prototype-writing.md) | P2 | `content` / 页面或元素 |
| 23. 跨层运行时契约 | 可见操作无结果；Form 缺少稳定 `name`/`rules`；Hash `query` 被丢弃或同路径 `query` 不更新；以 `?mode=` 替代状态机/权限判断；编辑未保存未用 `useDirtyGuard`；未使用 `useFeedback()` 而调用原生 `alert`/`confirm`；1440 宽度横向溢出或 Portal 弹层异常 | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype 视觉规范](../references/prototype-visual-spec.md) | P1 | `structure` / `content` / affected_objects |
| 24. 角色权限与状态机表达 | 无权限菜单渲染后置灰、切换角色后残留无权限页签或直达受限路由未拦截；状态机操作未走 `workflow.js` + `FlowActions`（无权限应不渲染、状态不满足不渲染（`FlowActions` 默认隐藏，需要置灰时显式传 `showWhenDisallowed`）、自定义弹窗未设 `confirm: false` 致双确认）；静默推断高影响权限或数据范围（未按角色切换实测数据差异） | [Prototype 写作规则](../references/prototype-writing.md)；[Prototype Review Skill](../skills/spm-prototype-review/SKILL.md) | P1 | `content` / 页面或动作 |
| 25. 页面类型结构与官方布局合规 | 未按 [Prototype 页面类型规范](../references/prototype-page-types.md) 匹配页型与官方结构（分页总条数、空字段 `—`、百分比未用 `valueType: 'percent'`、宽表写死过小 `scroll.x` 挤折中文、长文本省略、看板图表 ≤4 等） | [Prototype 页面类型规范](../references/prototype-page-types.md)；[Prototype 视觉规范](../references/prototype-visual-spec.md) | P2 | `content` / 页面或元素 |
| 26. 一级页面不放大标题 | 一级页面（`menu: true`）渲染了页面级主标题、副标题或返回按钮；或内页 `subtitle` 重述页面用途而非承载 Design 口径 | [Prototype 页面类型规范](../references/prototype-page-types.md) | P2 | `content` / 页面或元素 |
| 27. 原型标题为项目名称 | `src/project.config.js` 的 `name`（或 `document.title`/Brand）仍为「原型系统」「项目名称」等默认占位 | [Prototype 写作规则](../references/prototype-writing.md) | P2 | `structure` / 页面或壳层 |
| 28. 原型文案面向业务（无研发解释性文字） | 原型可见界面出现面向研发的规则说明、计算公式、触发机制、实现提示横幅或解释性括号；不可见规格未交给 `spm-prototype-mark` 承载 | [Prototype 写作规则](../references/prototype-writing.md) | P1 / P2 | `content` / 页面或元素 |
| 29. 一屏一焦点 | 同一页面出现两个及以上同权重主按钮，或主次动作无区分 | [Prototype 视觉规范](../references/prototype-visual-spec.md)；[视觉工艺](../references/prototype-visual-craft.md) | P2 | `content` / 页面或元素 |
| 30. 字号档位受控 | 出现 `12/13/14/16/18/20/24` 之外的字号，或同一区域字号超过两级（`18` 仅官方弹窗与空态标题） | [Prototype 视觉规范](../references/prototype-visual-spec.md)；[视觉工艺](../references/prototype-visual-craft.md) | P2 | `content` / 页面或元素 |
| 31. 边框使用克制 | 用边框做装饰而非分隔、容器叠边框、边框与阴影同时表达层级 | [Prototype 视觉规范](../references/prototype-visual-spec.md)；[视觉工艺](../references/prototype-visual-craft.md) | P2 | `content` / 页面或元素 |
| 32. 密度与间距成体系 | 布局间距不在 `4/8/12/16/24/32/48` 内、相邻区块间距小于块内间距、卡片套卡片、靠缩字号塞入内容 | [Prototype 视觉规范](../references/prototype-visual-spec.md)；[视觉工艺](../references/prototype-visual-craft.md) | P2 | `content` / 页面或元素 |
| 33. 控件状态齐全 | hover / active / focus / disabled / loading / empty / error 缺失其一，禁用无原因，破坏性动作无二次确认或可逆动作多一次确认 | [Prototype 视觉规范](../references/prototype-visual-spec.md)；[视觉工艺](../references/prototype-visual-craft.md) | P2 | `content` / 页面或动作 |
| 34. `system.md` 一致性 | 原型 token、组件尺寸与 `.interface-design/system.md` 不一致或缺少该文件 | [Prototype 视觉规范](../references/prototype-visual-spec.md) | P2 | `content` / 页面或元素 |
