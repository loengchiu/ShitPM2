# Prototype Mark 旁挂式重构执行与验收报告

> 日期：2026-11-24
> 关联计划：`D:/work/ShitPM/docs/plans/2026-11-23-prototype-mark-sidecar-plan.md`
> 总结状态：已完成（`T-1`～`T-6` 全量通过；规范层、实现层与产物层均已实测闭环，仅 `§10 O-4` 真人试读保留在范围外）

## 1. 任务完成矩阵（T-1 ～ T-6）

| 任务 | 状态 | 核心产出与改动 | 实测结论 |
|---|---|---|---|
| T-1 规范与注入契约 | 完成 | 重写 `D:/work/ShitPM/references/prototype-mark-injection.md`（254 行） | 确定旁挂三件套、可选第 4 段、开关与 HTML 回退判定；未复制 `mark.js`/`mark.css` 源码正文 |
| T-2 技能与仓库文档同步 | 完成 | 更新 `skills/spm-prototype-mark/SKILL.md`、`skills/spm-prototype/SKILL.md`、`README.md`、`USAGE.md`、`scripts/python/stage-context.py`、`templates/prototype/README.md` | 零旧 Vite/构建期引用残留；`test-resource-integrity.py` 通过 |
| T-3 旁挂运行时与本地工具 | 完成 | 新增 `templates/prototype/mark/mark.js`（887 行）、`mark.css`（354 行）；更新 `templates/prototype/index.html`、`原型工具.bat` | Playwright `verify-t3-mark.mjs` 四模式（404 / 204 / SPA HTML / 交付全交互）全通过 |
| T-4 抽取脚本去源码依赖 | 完成 | 更新 `scripts/python/prototype-mark-notes.py`、`test-prototype-mark-notes.py`（增至 13 用例） | 零属性抽取、跨次编号保留、第 4 段消歧、表单/查询 `input` 识别全通过；`test-shitpm-regression.py` 全通过 |
| T-5 真实零构建工程端到端验收 | 完成 | 在 `D:/work/ShitPM/.tmp/mark-sidecar-acceptance/` 用租金清分（7 页 300 条 1122 行，零 `notes.todo.md`）+ 垃圾费管理 `--report`（6 页 121 条 370 行）实测 | 8 路由、4 角色、QueryCard 折叠/展开、弹窗 Portal、Esc 捕获、热改刷新即见、评审静默与 25 个 `src/` SHA-256 零改动全通过 |
| T-6 打包镜像与线上部署 | 完成 | 经用户授权新建临时项目 `mark-sidecar-test`（`https://mark-sidecar-test.pages.dev`），按 `原型工具.bat` 两次部署并已删除清理 | 评审版 32 文件（`notes.md` 触发 CF SPA 回退 `200 text/html` 并被静默拒收，零角标/零报错）；交付版增量上传 1 文件共 33 文件（`200 text/markdown`，14 角标 + 41 条面板 + 浮窗正常，零报错）；`notes.todo.md`/`原型工具.bat`/`wrangler.toml` 均未上线；测试后项目已删除 |

## 2. 实测过程中发现并根治的缺陷

1. **404 `no-store` 下请求体未取消挂起**：`mark.js` 在 `!resp.ok`、`204` 与 `text/html` 早退分支补充 `resp.body.cancel()`，消除 Playwright `networkidle` 挂起。
2. **`Escape` 穿透底层 AntD 弹窗**：`mark.js` 将 `Escape` 监听改为捕获阶段并阻止传播，确保先关浮窗或索引抽屉，不连带关闭底层 `<Modal>`。
3. **切页残留抽屉遮挡**：路由切换 `state.pageName` 变化时自动复位 `state.indexOpen = false`。
4. **表单/查询区块被标为 `field` 导致双角标**：`prototype-mark-notes.py` 扩展 `INPUT_BLOCK_KEYWORDS`（`筛选/查询/表单/要素/录入`）与非列表混合区块输入控件识别（如 `审核与到账`、`多缴处理`），并在 `mark.js` 的 `field` 回退选择器排除 `.ant-form-item-label`（`!el.closest("td, .ant-form-item-label")`），根治未渲染表格列 `field` 误挂到表单标签。
5. **`QueryCard` / `Toolbar` 筛选第 4 段别名不足**：`mark.js` 的 `matchesContainerTitle` 与 `narrowScopes` 放宽至 `.proto-query-card` / `.proto-toolbar` 且匹配任意含「筛选」「查询」的第 4 段名。

## 3. 分层最终验收（对应计划 §9）

### 3.1 规范层（已完成）

- `rg -n '\?raw|npm ci|npm run build|output/prototypemark|prototype-source-check|data-pm-mark'` 扫描 `skills/`、`references/`、`contracts/`、`USAGE.md`、`README.md`、`scripts/python/stage-context.py`、`templates/prototype/` 均零命中。
- `python D:/work/ShitPM/scripts/python/test-resource-integrity.py` 通过。

### 3.2 实现层（已完成）

- `python D:/work/ShitPM/scripts/python/test-prototype-mark-notes.py`：13/13 通过。
- `python D:/work/ShitPM/scripts/python/test-shitpm-regression.py`：4 个回归层用例 + 4 个直接脚本全通过。
- `node D:/work/ShitPM/.tmp/verify-t3-mark.mjs`：模板 5 张样板页（含 `ListQueryDemo`、`DetailDemo`、`FormDemo`、`ListToolbarDemo`、`Home`）及 404/204/SPA HTML 回退全通过，`devcheckWarns=0`、`errors=0`。

### 3.3 产物层（已完成）

- `node D:/work/ShitPM/.tmp/verify-t5-sidecar.mjs`：租金清分 8 路由（`0 / 9 / 14 / 22 / 10 / 15 / 15 / 21` 初始角标，面板条目 `0 / 35 / 41 / 122 / 17 / 27 / 35 / 23`）、4 角色切换、`修正租金` 弹窗与 `Esc` 捕获、改写 `notes.md` 热更新、`204` / `text/html` 评审模式静默均通过，`devcheckWarns=0`、`errors=0`，25 个 `src/` 文件 SHA-256 与基线完全一致且零 `data-pm-mark`。
- `node D:/work/ShitPM/.tmp/verify-t6-local.mjs`：`.pages-upload` 精确剔除 `notes.todo.md` / `原型工具.bat` / `README.md` / `wrangler.toml` / `.gitignore`；`原型工具.bat:51` 本地预览在 `mark/notes.md` 存在时返回 `200 text/markdown; charset=utf-8`（`no-store`），缺失时返回 `204`（`no-store`）。
- `node D:/work/ShitPM/.tmp/verify-t6-online.mjs`（实测临时项目 `https://mark-sidecar-test.pages.dev`）：同 URL 先后部署评审版（`https://65bc4f61.mark-sidecar-test.pages.dev`，32 文件，`notes.md` 回退 `200 text/html` 被静默拦截、`rootCount=0`、`badgeCount=0`）与交付版（`https://8cd09561.mark-sidecar-test.pages.dev`，33 文件，`notes.md` 返回 `200 text/markdown`、`badgeCount=14`、`本页 41 条备注`、弹窗交互正常），均零 console error/warn，验证后已执行 `npx wrangler pages project delete mark-sidecar-test -y` 删除。
- **不在本轮范围的后续项**：真人研发/测试脱离 PRD 试读（原计划 §10 `O-4`）。
