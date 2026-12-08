<!-- context:polish-and-review:start -->
# 打磨与审查

## 情境

页面写完后自检，或做原型 Review 时。

## 做什么

- 全交互状态覆盖：default / hover / focus-visible / active / disabled / loading / error；数据覆盖 loading / empty / error / success。
- 空态说明“为什么空、下一步做什么”；错误态给重试入口，不暴露技术原文；禁用说明原因。
- 破坏性动作二次确认，可逆动作不确认；自定义弹窗未设 `confirm: false` 不得再叠加系统确认。
- 极值字符串固定压测：`Samantha Parker-Wilkinson`、`Wednesday`、`September`、`30/04/2044`、`Action required / High priority / In progress`、`Invoice_History_With_Tax_Adjustments_2019-2025_Export.csv`。
- 证据表格式：严重度、位置、修改前、修改后、原因；每个问题带 `path:line` 或页面位置。
- 最便宜修法顺序：删除 → 用平台原生 → 复用已有 → 改对值 → 新增。新增一个“删除能解决”的东西本身就是问题。
- 变更三态：本次引入、回归、既有问题；只报本次改动造成的，回归从删掉的行里读。
- 结论只有两种：有高风险就阻断，没有高风险就通过；中低风险留作待办，不凑数。

## 避免什么

- 只截一张图就宣布视觉通过，或只跑脚本退出 0 就宣布审美通过。
- 把个人偏好的密度、圆角、语气写成缺陷。
- 一次报三十条叶子问题，却不合并根因。

## 为什么

先修断任务和丢数据，再修状态和层级，最后才是动效和清理；证据和便宜修法让 Review 可执行、可回退。
<!-- context:polish-and-review:end -->
