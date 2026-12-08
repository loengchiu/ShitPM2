# Prototype 视觉规范（shadcn 口径）

## 规则分层与优先级

本规范中的规则分三层，优先级从高到低。低层不得违反高层，冲突时以高层为准。

1. **公司底线（不可覆盖）**：页签行为与尺寸、一级页面标题口径、状态完整、可访问性、DOM 锚点、token 唯一来源与四类状态色映射。项目与页面都必须遵守。
2. **项目规范（可声明覆盖表现偏好）**：密度、布局偏好、品牌表达。项目只能在 `output/prototype/.interface-design/system.md` 内声明，且不得覆盖公司底线。
3. **单页设计（页面自主）**：场景、骨架、区块分配、动作、图表位置与数量由 Design 事实与本页内容决定，不复用固定版式（四项判断的填写要求见 `prototype-visual-craft.md`「页面设计判断」）。单页设计自由不等于可以违反第 1、2 层。

判断归属：一条规则若“换了项目也不该变”，属公司底线；“项目可以有自己风格”属项目规范；“取决于这页要讲什么”属单页设计。

## 唯一数值源

`output/prototype/.interface-design/system.md` 是视觉数值唯一权威；模板默认版本随 `templates/prototype/.interface-design/system.md` 交付。业务页面与 `global.css` 只读 system.md 与 CSS 变量，不写死 `#hex`/`rgb()`/`rgba()`，不引用未定义变量。

- 字体：`system-ui / PingFang SC / Microsoft YaHei / Noto Sans SC`；字重 400 正文、500 标签与按钮、600 标题，禁止 700 及以上。
- 字号：官方 v4 源码档位为 `12 / 14 / 16 / 18 / 20 / 24`（`text-xs/sm/base/lg/xl/2xl`）。业务页面额外使用 `13`（中文表头与标签）与 `12`（辅助信息），合计 `12 / 13 / 14 / 16 / 18 / 20 / 24`。`18` 只出现在官方 `dialog` / `alert-dialog` / `empty` 标题，业务页面不新增使用。
- 间距：布局档位 `4 / 8 / 12 / 16 / 24 / 32 / 48`；控件内部允许 6（`py-1.5`）与 10（`px-2.5`），只用于按钮/输入框/下拉项/页签自身内边距。
- 圆角：官方 v4 以 `--radius: 0.625rem`（10px）推导，`--radius-sm/md/lg/xl/2xl/3xl` = `6/8/10/14/18/22px`。业务层只使用 `sm/md/lg/xl` 四档：标签角标 6、控件 8、次级容器 10、卡片与浮层 14，不写 `rounded-[4px]` 这类硬编码。`rounded-full` 只给头像、Switch、Progress、圆点。
- 深度策略：边框为主 + 四级阴影。控件 `shadow-xs`、卡片 `border + shadow-sm`、下拉浮层 `border + shadow-md`、弹窗 `shadow-lg`；`shadow-xl/2xl` 为 0；同容器不同时叠重阴影与边框。
- 壳层尺寸：侧栏 256、顶栏 56、页签栏 40、内容 `max-w-7xl`、页面内边距 16/24。

## 页签层级

- 顶栏白底，底边 `1px solid var(--border)` 不透明。
- 页签栏白底，底边 `color-mix(in oklab, var(--border) 45%, transparent)`。
- 页签栏高 40；页签项纵向撑满页签栏（不单独设 32 高度），圆角 6、左右内边距 12、字号 13；非激活 `--muted-foreground` 400，激活 `--foreground` 500，底部 2px `--foreground` 指示条贴底 `-mb-px`。
- 会话恢复：页签集合在 `sessionStorage` 持久，刷新后恢复；最多保留 8 个页签，超出时从最早的非固定页签开始淘汰；超长标题在 180px 处截断并以 `title` 提供全文。
- 关闭按钮 16×16，仅激活或 hover 显示；固定首页签无关闭。
- 页签栏与内容区之间不画第三条线，内容区顶部留 16。

## 表格边距

- 表格卡片 `padding: 0`，表头与表体同列同 padding（上下 12、左右 16，首末列同为 16）。
- 表头 `--muted/50` 背景、13px/500 `--muted-foreground`；表体 14px/400，行高 ≥44，分隔线 `1px var(--border)/60`。
- 卡片标题左内边距 16，与首列左边界对齐；查询卡、表格卡、页脚左边界同为内容区 x=24。

## 页面骨架

- 菜单页无标题；内页有标题 + 返回。页面不强制固定骨架，区块顺序与操作位置由本页主任务与内容决定（见 `prototype-visual-craft.md`「页面设计判断」）。
- 页面级操作位置按页型放置，不统一压到底部：列表页把新建/导出等操作放卡片头部右上（对应 shadcn `CardAction`）；多步骤长流程表单才用底部 `ActionBar` 承载提交/取消。页签栏与页脚署名是公司壳层，不是每页必带的版式。
- 一屏一个主按钮；同级标题不超过 3 个；强调色块不超过 2 处。

## 验收与维护

- 可观察项由 `devcheck.js` 与 `prototype-inspect.mjs` 的 `visual` 段确认；信息层级与审美仍需人工验收。
- 改动 `src/shared/**`、`src/styles/global.css` 或 `src/theme/tokens.js` 后重跑 `node $BUNDLE/scripts/prototype-runtime-builder/build.mjs` 重建 `vendor/runtime.js`。
