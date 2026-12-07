# 迭代记录说明

## 目录

- [目录约定](#目录约定)
- [版本号规则](#版本号规则)
- [迭代流程](#迭代流程)
- [历史归档](#历史归档)

`docs/iterations/` 是 ShitPM V2 的仓库维护记录，不属于运行时规则。它记录每次迭代的计划、迭代说明、执行报告和版本历史；面向用户项目的运行时行为仍以 `skills/`、`contracts/`、`references/`、`schemas/`、`templates/` 和 `USAGE.md` 为准。

## 目录约定

- `version-history.md`：版本总表，记录每个版本的类型、日期、计划、迭代说明、执行报告和状态。
- `<版本号>/plan-<版本号>.md`：迭代计划，使用 `docs/iteration-plan-template.md` 的 10 节模板。
- `<版本号>/iteration-note-<版本号>.md`：迭代说明，使用 `templates/iteration-note.md` 的双读者结构。
- `<版本号>/execution-report.md`：执行报告，按规范层、实现层、产物层记录结论和证据。

计划模板复用 [`docs/iteration-plan-template.md`](../iteration-plan-template.md)，不另建 `docs/iterations/plan-template.md`。

## 版本号规则

- 采用业内标准三段式 `主版本.次版本.修订号`。V2 主版本固定为 `2.x.y`，与 V3 的 `3.x.y` 并行隔离。
- 新迭代：次版本 +1，修订号归 0，例如 `2.1.x` → `2.2.0`。
- 修复：修订号 +1，例如 `2.1.0` → `2.1.1`。
- 版本号只在 V2 仓库内使用，不复用到 V3。
- `0.2.0`（锚定 `64ac038`）与 `0.2.1.1` 是切入三段式前的早期历史记录，原目录与版本行封存保留，不重命名；后续新迭代从 `2.2.0` 起步。

## 迭代流程

迭代必须走完整流程：起草计划（复用 [`docs/iteration-plan-template.md`](../iteration-plan-template.md)）→ 独立盲审计划 → 按审查修订 → 主人拍板确认 → 分批执行 → 三层验收收口。未经独立盲审与主人确认不得开工。

修复不写计划，直接执行，但仍须写双读者迭代说明并回填 `version-history.md`，类型写「修复」。

## 历史归档

`docs/plans/`、`docs/reports/`、`docs/wiki/` 是版本治理建立前的历史执行记录，继续按 `docs/README.md` 追溯，不迁入本目录。

`0.2.0` 与 `0.2.1.1` 是切入三段式前的早期版本记录，原目录与版本行封存保留，不重命名、不改写历史结论。
