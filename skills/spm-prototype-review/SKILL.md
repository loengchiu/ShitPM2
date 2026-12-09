---
name: spm-prototype-review
description: "Prototype Review：独立审查零构建原生 Prototype 的文件结构、浏览器预览、DOM 锚点、Design 一致性、状态权限表达与三场景版面。触发于用户要求审查 Prototype；只输出独立第二意见，不修改、修复或推进。"
---

## 目的与边界

Review 是独立第二意见。事实基线是被审 Prototype 登记的 Design 依据；读取当前项目的 `output/design/`、`output/prototype/`、`.workflow/`，以及 `$BUNDLE/contracts/`、`$BUNDLE/scripts/python/` 和契约指向的 references。

- 只读：不手工编辑 `src/`、`tokens.css`、`index.html`、`mark/` 或任何原型文件；只可启停本地只读静态服务用于浏览器检查。
- 不自动修复、不确认、不推进，也不调用 `spm-fix`。
- PRD 只作冲突参考；不要求 metadata、`pages.json` 或 Review 产物。
- 每条问题按 `$BUNDLE/contracts/review-checklist.md` 标 `red`、`risk` 或 `decision`；无法判断时标 `risk` 未评估。
- 高风险项写入缺陷表并标 P0；未覆盖范围写入覆盖摘要。

## 审查顺序

1. **结构与输入**：读取 `.workflow/provenance/prototype.json` 的 `design_inputs`、Design 修改状态、`output/prototype/` 入口与模板边界。
   - 完成条件：Design 依据与原型源可读；存在 `index.html`、`tokens.css`、`src/base.css`、`src/app.js`、`src/routes.js`、`src/workflow.js`、`src/role.js`、`原型工具.bat`。
   - 含 BI/驾驶舱图时核对 `assets/echarts.min.js`；旧 `dist/` 或缺 `src/` 记 structure P1。
   - 检测到 `routes.jsx` + `vendor/runtime.js` 时按 D-5 停止业务判断，提示 2.1.x 旧模板项目需人工决定迁移。

2. **浏览器与控制台**：运行 `node $BUNDLE/scripts/prototype-inspect.mjs --project-root .`（多状态详情可加 `--extra-routes`）。记录默认首跳、全部注册路由、全角色、关键弹层、console error、`devcheck.js` 告警、1440×900 横向溢出。
   - 看图策略：`issues` 非空只看各条 `screenshot`；为空按页型最多抽看 3 张，不退化全量看图。
   - 完成条件：白屏、路由失败、console error 与 `devcheck.js` 告警记录完整；页面加载失败按 structure P1 处理并停止后续业务语义审查。

3. **确定性一致性**：

```text
python $BUNDLE/scripts/python/prototype-consistency-check.py --project-root .
```

`deterministic_conflicts` 标 `red`。脚本检查 `routes.js` 页面名、`workflow.js` 状态/动作与 `设计集清单.json` 授权集合，以及 `src/pages/` 的业务锚点。字段、操作、状态落位仍须结合浏览器 DOM 与页面源码人工复核。

4. **规范与清单**：运行 `python $BUNDLE/scripts/python/context-pack.py --bundle-root $BUNDLE --project-root . --stage review --pass prototype` 获得 `review-protocol-core` + `review-protocol-fusion`；公共 `review-checklist.md` 与 `contracts/prototype-review-checklist.md`、`prototype-writing`、`page-types`、`mark-injection` 按文件读取。上游同步字段只写短引用名，格式以 `review-protocol` 的 `review-grading` 为准，不在本 Skill 重复定义。

5. **Design 逐页对账**：从 Design 页面清单提取全部页面，与 `src/routes.js` 对照“存在 / 缺失 / 幻觉”；结合 DOM 锚点和页面源码核对字段、状态、主路径、权限、操作限制、异常反馈与高影响未授权行为。每页必须有明确结论或待决策标记。

6. **六条专项检查**：
   - ① 角色与状态机：`[data-role-switch]` 可点、`[data-role-option]` 全覆盖；切换后无权限页签清理；受限路由 403；无权限菜单与按钮隐藏不置灰；`workflow.js` + 原生状态按钮；`confirm: false` 防双确认；只读不用禁用输入框；按角色实测数据范围差异。
   - ② 视觉与壳层：`tokens.css` 是唯一变量源；无硬编码 `#hex`/`rgb()`/`rgba()`；字号来自 `--text-*`；四种壳层按 D-4 判一级页标题；`[data-shell-header]`、`[data-brand]`、`[data-page-footer]` 稳定输出。
   - ③ 三场景版面：操作型、分析型 BI、态势驾驶舱分别有对应结构；BI 有顶置联动筛选、KPI 矩阵与主辅图非对称；驾驶舱无侧栏、深色、大 KPI 焦点、绝对定位浮层带 `[data-overlay]`。
   - ④ DOM 锚点：`data-page` 仅由 `app.js` 输出；`src/ui/` 无业务锚点；同 `[data-mark-scope]` 内同类交互锚点和表头锚点不重复；跨区块同名允许；表格体重复允许。
   - ⑤ 文案与项目名：`project.config.js` 为真实项目名，非“原型系统”“项目名称”；页面无研发解释、公式、触发时机、实现提示或解释性括号。
   - ⑥ 跨层运行时：可见操作有结果；Hash query 更新；脏表单 `setLeaveChecker` 覆盖三入口并与 `beforeunload` 互补；无原生 `alert`/`confirm`；弹层为 `<dialog>` 且三个 `data-dialog-*` 齐全；页签刷新恢复与第 9 个淘汰；1440×900 无横向溢出。

7. **证据表与最便宜修法**：每条 P0/P1 写位置、修改前、修改后、原因与证据；修法按“删 → 原生 → 复用 → 调值 → 加”排序。变更三态分开标：本次引入、回归、既有问题；只把本次改动造成的算回归。

8. **写入 Review**：按公共契约写 `.workflow/reviews/prototype-review-N.md`，包含逐页结果、问题分级、证据与上游同步信息；覆盖摘要记录核心状态路径与角色权限显隐的核对结果；输出后停止。

## 失败与不可宣布

- 一致性脚本 0 冲突、巡检退出 `0`、静态服务可访问，都不能宣布业务语义、视觉审美或真实交互通过。
- Design 待确认事实被当成确定行为时只报告并设 `needs_upstream_sync`，不在 Review 内拍板。
- 脚本、预览或共享依据失败时保留原始错误，不把退出码包装成质量证明。
