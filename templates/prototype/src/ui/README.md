# 轻组件

这里只放不承载业务事实的纯原生界面辅助：

| 文件 | 用途 |
|---|---|
| `notify.js` | 右上角 Toast 轻提示 |
| `dialog.js` | 原生 `<dialog>` 弹层与确认框，输出 `data-dialog-title`、`data-dialog-close`、`data-dialog-footer` |
| `layout.js` | 输出 `[data-page-action-bar]`、`[data-action-bar]`、`[data-table-scroll]`、`[data-row-actions]` 的版面辅助 |
| `icons.js` | 41 个统一线框内联 SVG 图标，导出 `icon(name, { size, className })` 与 `ICON_NAMES`；零 CDN、统一 `currentColor` |

`src/ui/` 共 5 个文件（含本说明）。文件禁止输出 `data-page`、`data-field`、`data-operation`、`data-state` 四类业务锚点；图标也不承载业务语义，业务锚点只由 `src/pages/` 页面模块手写。
