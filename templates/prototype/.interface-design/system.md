# Prototype 视觉系统（shadcn）

## Direction

浅色业务后台：边框为主 + 微阴影，信息密度中高，读写分离。菜单页无标题，内页标题 + 返回，页面级操作在底部操作栏。

## Tokens

### Spacing

布局间距：`4 / 8 / 12 / 16 / 24 / 32 / 48`。控件内部：`6`（`py-1.5`）、`10`（`px-2.5`）。

### Colors

语义 token 定义在 `src/styles/global.css`：`--background`、`--foreground`、`--card`、`--primary`、`--muted`、`--accent`、`--destructive`、`--border`、`--input`、`--ring`、`--chart-1..5`。源码不写十六进制色值。

### Radius

`--radius: 0.625rem`，由 `calc()` 推导：`--radius-sm: 6px`（标签角标）、`--radius-md: 8px`（控件）、`--radius-lg: 10px`（次级容器）、`--radius-xl: 14px`（卡片与浮层）。`rounded-full` 仅头像、Switch、Progress、圆点。

### Typography

字体：`system-ui / PingFang SC / Microsoft YaHei / Noto Sans SC`。字号：`12 / 13 / 14 / 16 / 18 / 20 / 24`，其中 `18` 仅官方 `dialog` / `alert-dialog` / `empty` 标题使用。字重：400 / 500 / 600。

## Patterns

- Button：`default` 主操作（每屏 ≤1）、`outline` 次要、`ghost` 图标与行内、`destructive` 危险。
- Card：`border + shadow-sm`，卡片内不再套带边框卡片。
- Table：卡片 `padding: 0`，表头与表体同列同 padding；表头 `--muted/50`，行高 ≥44。
- Form：垂直布局，标签 13px/500；错误提示在控件下方，`aria-invalid` 与 `aria-describedby` 同步。

## Decisions

| 日期 | 决策 | 理由 |
|---|---|---|
| 2026-11-30 | 全量切换 shadcn/Radix，旧控件库只留 git 历史 | 组件与 token 统一，零构建可编辑 |
| 2026-11-30 | barrel 只导出 38 项，其余直引 `primitives/` | 控制首屏 Babel 编译量 |
| 2026-11-30 | 壳层 256 / 56 / 40 | 与 shadcn-admin 视觉对齐 |
| 2026-11-30 | 字号与圆角以官方 v4 源码实测为准（18px 标题、6/8/10/14 圆角） | 用户要求全量对齐 v4，规范随源码更新，不反向改组件 |
