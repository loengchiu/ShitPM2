# 原型（Prototype）

## 用户操作

请双击 `原型工具.bat`，按数字选择操作：

1. 本地预览
2. 上传到 Cloudflare（需先由 AI 配置 `wrangler.toml`）
0. 退出

全程无需安装 `node_modules`，也无需执行构建命令。

## 目录说明（面向 AI）

- `index.html`：零构建入口与多文件 `.jsx` 模块加载器
- `vendor/`：预打包运行时（`runtime.js` + `babel.min.js`），禁止手动修改
- `src/project.config.js`：项目名称与页脚版权配置
- `src/routes.jsx`：路由与一级/内页归属配置
- `src/workflow.js`：状态机状态标签与流转动作配置
- `src/modules/`：业务页面模块（直接编写 `.jsx`，保存即生效）
- `examples/`：业务版式与组件组合参考样例（工作台、列表、批量、详情、分组表单、多步表单）。**只读参考，不进入默认路由、不参与项目交付**；首次生成复制模板后应整体删除 `examples/`。
  - 独立预览：把本地服务根指向 `examples/`（其内部自带 `index.html`、`vendor/`、`shared/`、`styles/`），即可看到 7 个示例页。
- `src/shared/devcheck.js`：本地预览期 DOM 规则自检（仅 `localhost`/`127.0.0.1` 或 `?devcheck=1` 激活）
- `mark/`：旁挂规格标注运行时（`mark.js` + `mark.css`）；存在 `mark/notes.md` 时自动显示规格角标与面板，缺失时静默不加载
- `notes.todo.md`：标注抽取缺口清单（供本地补写核对，`原型工具.bat` 上传时自动排除）
- `wrangler.toml`：由 AI 在用户确认项目名后生成（`name = "..."`）
