# Prototype 模板组件与官方 shadcn V4 一致性结论

> 日期：2026-11-30
> 性质：证据固化报告。把 `.tmp/prototype-shadcn-execution-log.md` 中的组件一致性结论固化为可长期引用的仓库内证据，避免结论唯一来源落在临时目录。
> 原始记录：`D:/work/ShitPM/.tmp/prototype-shadcn-execution-log.md`「组件逐字核对（只改 import，其余逐行比对）」段（:153-158）。

## 结论

- `templates/prototype/src/shared/ui/primitives/` 本地组件共 68 个文件；其中 61 件在官方 `apps/v4/registry/new-york-v4/ui/` 有对应源文件。
- 61 件中 57 件去 import 后与官方逐字一致。
- `code-block` / `questionnaire` / `trace` 属 v4+base 版本，class 串核对一致。
- `sonner` 仅主题读取实现不同：官方用 `next-themes` 读主题，本地以 `MutationObserver` 读 `.dark`；class 与 CSS 变量映射一致。
- 68 − 61 = 7 件无官方对应或属本地自建/兼容层，与 2026-11-30 分层计划 §1.1 的自建口径相符。

## 口径与边界

- 逐字比对口径：TypeScript 由 Babel 擦除、`cn` 与 `radix-ui` import 路径改写后，去 import 逐行 diff；来源为 2026-11-30 shadcn 全量替换执行时的逐行比对，本报告为固化转述，未重新逐行 diff。
- 2026-11-30 分层计划审计时复检两项：primitives 目录文件计数为 68；`.tmp` 日志 :156/:158 记载的 61/57 数字与上述结论一致。
- 「哪 7 件无官方对应」的具体清单未在本报告中固化，以执行日志原始比对表为准。
