# Prototype Mark 旁挂标注

## 目录

- 文件与运行方式
- 原生模板四处适配
- notes.md 格式
- 锚点与同名消歧
- 双态交付
- 运行时行为
- 验收清单

Mark 只改 `output/prototype/mark/notes.md`，不改页面源码、Design、PRD、`index.html` 或 `mark/mark.js`。页面源码中的业务锚点是标注挂载的唯一依据。

## 文件与运行方式

| 文件 | 作用 |
|---|---|
| `templates/prototype/mark/mark.js` | 旁挂运行时，读取 `notes.md`、匹配 DOM、绘制角标与备注面板 |
| `templates/prototype/mark/mark.css` | 角标、浮窗、索引面板样式，全部读 `tokens.css` 变量 |
| `templates/prototype/mark/notes.md` | 标注正文唯一文件 |
| `templates/prototype/index.html` | 尾部加载 `mark/mark.css` 与 `mark/mark.js` |

页面通过 `原型工具.bat` 的本地 HTTP 服务打开。直接 `file://` 打开会显示中文提示，Mark 也不能正常拉取 `notes.md`。

## 原生模板四处适配

新原生模板与旧 React/shadcn 模板的关键差异，Mark 运行时必须保持以下四处适配：

1. 页面名从 `#app [data-page]` 读取；不得硬依赖 `#root`。
2. `input` 锚点优先匹配：

```text
input[data-field], select[data-field], textarea[data-field],
[data-field-kind="input"][data-field], label [data-field],
.proto-field-control[data-field]
```

并排除 `th`、`td`。`field` 兜底排除 `input`、`select`、`textarea`、`[data-field-kind="input"]`，避免把表单控件误挂成展示字段。

3. `overlayRoots()`、`isRectBadgeable()`、`narrowScopes()` 都要识别 `dialog[open]`；弹层打开时只在可见 `<dialog>` 内匹配，遮罩下的页面角标隐藏。裁剪父容器为 `table, [data-table-scroll], dialog[open], [role=dialog]`。
4. `MutationObserver` 的 `attributeFilter` 必须包含 `style`、`class`、`data-page`、`open`、`hidden`、`data-mark-scope`，覆盖页签显隐、原生弹层开合、动态流转按钮与区块重排。

`mark.css` 不再写死纸色和主色，统一读 `tokens.css` 的 `--mark-*` 变量；浅色中后台和深色驾驶舱都能保持角标、浮窗与索引面板清晰可读。

## notes.md 格式

```md
<!-- 备注文字都在这个文件里改，保存后刷新原型即见。
     格式：# 页面名 / ## 编号 控件名 锚点 [区块或弹窗名] / ### 类别 / - 一条内容 -->

# 订单审核工作台

## 1 订单编号 input 筛选条件

### 校验
- 订单编号只允许输入 8 位数字；不足 8 位时不发起查询并提示「请输入完整订单编号」。

## 2 审核通过 action 审核弹窗

### 权限
- 普通操作员可见；非「待审核」状态不渲染该按钮。

### 结果
- 成功后订单状态改为「已通过」，列表当前行同步更新并显示成功提示。

## 3 订单审核工作台 page

### 口径
- 默认按提交时间倒序，每页 20 条；切换页签保留筛选条件。
```

字段约束：

- `# 页面名` 与路由 `title`、页面根节点 `[data-page]` 逐字一致。正常页面由 `src/app.js` 从 `route.title` 写入 `[data-page]`；只读校验器核对 `routes.js` 标题与写入机制，页面根节点值由运行时保证。
- `## 编号 控件名 锚点 [区块或弹窗名]`：编号全局唯一；控件名与 `data-field`、`data-operation` 或页面名一致；锚点只取 `field`、`input`、`action`、`page`。
- `### 类别` 只取 `口径`、`权限`、`流转`、`校验`、`结果`，按此顺序排列，无内容不写。
- 每条 `- ` 必须可转成测试断言，写明确数值、阈值、状态、枚举或条件—结果对。
- 不写画面一眼可见的布局与文案、通用交互常识、背景介绍、版本沿革和重复验收句。

## 锚点与同名消歧

Mark 按“页面名 + 控件名 + 锚点 + 可选第 4 段”匹配：

- `field`：`th [data-field]` → `dt/dd` 字段 → `td [data-field]` → 非表单控件的 `[data-field]`。
- `input`：原生 `input/select/textarea[data-field]`、`[data-field-kind="input"]`、`label [data-field]`，排除表格单元。
- `action`：`[data-operation]`，排除 `[data-ignore-anchor="true"]`。
- `page`：按页面名归入左下角面板顶部，不出角标。

同页同 `(控件名, 锚点)` 出现在不同区块或弹窗时，在标题末尾加第 4 段，值与 `[data-mark-scope]` 完全一致。默认三段；没有碰撞不加第 4 段。跨区块允许同名，同一 `[data-mark-scope]` 内不允许同类交互锚点或表头锚点重复。

## 双态交付

### 评审版：无标注

1. 确认 `output/prototype/mark/notes.md` 不存在。
2. 通过 `原型工具.bat` 本地预览，确认页面无角标、无备注面板、console 零 error。
3. 上传 Cloudflare 评审地址。

### 交付版：有标注

1. 生成并补全 `output/prototype/mark/notes.md`。
2. 刷新本地预览，确认输入控件、弹层、同名控件第 4 段、隐藏/展示标签都正常。
3. 上传同一 Cloudflare 项目覆写评审版。

同一个工程与同一个地址承载两态，不复制两份代码。上传前 `原型工具.bat` 的 `robocopy /XF` 排除 `README.md`、`wrangler.toml`、`notes.todo.md` 等工具文件。

## 运行时行为

- 启动时 `fetch('./mark/notes.md', { cache: 'no-store' })`；请求失败、HTTP 404/403、`text/html` 或 HTML 正文时静默退出，不报错。
- 左下角常驻“本页 N 条备注”按钮；面板先显示解析异常，再显示页面级条目，最后显示控件条目。
- 面板标题右侧提供“隐藏标签/展示标签”；隐藏时只隐藏角标并关闭当前浮窗与高亮框，面板仍可读。
- 弹层打开时只显示弹层内部控件角标；未打开弹层里的条目仍在面板中可读。
- 角标 `fixed` 定位，不修改目标元素 DOM；四层 `z-index` 为 9994 高亮框、9995 角标、9996 面板、9999 浮窗。
- 本地 `localhost`/`127.0.0.1` 或 `?mark=1` 才输出未命中控件告警；公开域名静默。

## 验收清单

- 原生 `<input>` 有角标且不误挂到表头。
- `<dialog>` 打开后页面角标隐藏、弹层角标出现，关闭后恢复。
- 同页跨区块同名控件按第 4 段准确消歧。
- 有 `notes.md` 显示标注，无文件时静默无角标。
- “隐藏标签/展示标签”三态可切换。
- 浅色页面与深色驾驶舱角标、浮窗、面板均可读。
