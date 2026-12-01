# Prototype 结构先验修复执行报告

> 日期：2026-11-30  
> 依据：`docs/plans/2026-11-30-prototype-structure-prior-iteration-plan.md`  
> 状态：T-0～T-6 执行完成；T-4 经用户确认通过

## 1. 改动

### 实现层

- `templates/prototype/src/shared/ui/business.jsx`
  - `FlowActions` 默认隐藏当前状态不可执行的动作；新增 `showWhenDisallowed` 显式保留置灰。
  - `FlowActions` 的 `primary` 动作恢复主按钮样式。
  - `DetailList` 新增 `emptyDisplay`、`emptyText`；空数据默认不渲染空卡。
  - 新增 `SplitWorkbench`，提供主区、侧区、窄屏堆叠。
- `templates/prototype/src/shared/ui/index.jsx`
  - 导出 `SplitWorkbench`，业务层具名导出 38→39。
- `templates/prototype/src/shared/ui/manifest.js`
  - 新增 `SplitWorkbench` 索引；补充 `emptyDisplay`、`emptyText`、`showWhenDisallowed`。
- `templates/prototype/src/shared/ui/primitives/resizable.jsx`
  - 兼容 `react-resizable-panels` 实际导出的 `PanelGroup`、`PanelResizeHandle`。
- `templates/prototype/examples/src/shared/ui/`
  - 同步以上 4 个文件。
- `templates/prototype/vendor/runtime.js`
  - 已执行重建；`git hash-object` 与仓库索引一致，无内容差异。

### 规范层

- `skills/spm-prototype/SKILL.md`
  - 详情页按审核类、档案类分流；补充 `SplitWorkbench`、`emptyDisplay`、`showWhenDisallowed` 契约。
- `references/prototype-page-types.md`
  - 对象详情页增加审核类与档案类组合。
- `references/prototype-visual-craft.md`
  - 判断卡改为场景、骨架、区块分配、动作四项填空。

## 2. 验证

### T-0

- 租金详情“待服务中心审核”：可见动作由 6 个降为 1 个主按钮。
- 点击后状态转“待财务确认应收”，按钮切换为“确认应收”。
- `BillDetail` 回归：`pending` 2 个动作、`confirmed` 1 个、`settled` 0 个；无置灰按钮。
- `DetailList` 空数据默认不输出 DOM；显式 `emptyDisplay` 正常显示空态。
- console error：0。

### T-1

- 1440：主区 733px、侧区 378px，首屏两种宽度。
- 1280：主区 628px、侧区 323px，首屏两种宽度。
- 390：自动上下堆叠，无横向溢出。

### T-4 独立生成

三组独立线程分别生成；组 3 按用户要求停止，不作为通过样本。有效样本统一在 1440x900 复测：

| 组 | 首屏宽度种类 | 主区占比 | 动作 | 收入确认记录 | console error |
|---|---|---|---|---|---|
| 1 | 2 | 54.01% | 通过 + 驳回 | 未渲染 | 0 |
| 2 | 2 | 50.92% | 通过 + 驳回 | 未渲染 | 0 |
| 3 | 已停止 | — | 通过 + 驳回 | 已渲染 | 0 |

结论：组 3 按用户要求停止，不再重跑，不计入通过样本。以有效样本组 1、组 2 判定，结构类判据达到“至少 2 次”门槛；动作集合语义一致；无新增业务事实。用户于 2026-11-30 确认 T-4 通过。

### T-5 / T-6

- 规范 diff 已核对，`git diff --check` 通过。
- 审核类与档案类详情骨架不同：审核类首屏两种宽度，档案类单列。
- 列表页、表单页无 `SplitWorkbench` 漂移。
- 模板示例全路由巡检：8 路由、3 角色、0 console error、0 issue。

## 3. 保留问题

1. 组 3 已停止，不纳入通过样本；其已渲染「收入确认记录」，保留为停止时的已知偏差。
2. “未参与者 10 秒内说出唯一动作”未执行，由用户判断替代。
3. 组 1 表格 `data-field` 使用英文 `dataIndex`，违反中文锚点规则。
4. 三组驳回按钮文案不一致：“服务中心审核驳回” / “服务中心驳回”。
5. T-4 通过口径是结构可行性，不代表生成器已全面稳定。

## 4. 未改动

- 未修改任何真实项目 `output/prototype/`。
- 未修改 Design、PRD、业务字段、状态机语义、角色权限。
- 未修改 `templates/prototype/src/workflow.js` 的示例动作定义。
- 未执行 `git commit`、`git push`、`git reset`、`git checkout`。

## 5. 证据

- 汇总：`.tmp/prototype-structure-prior-r2-independent-summary.md`
- 独立生成：`.tmp/prototype-structure-prior-r2-independent-1/2/3`
- T-0/T-1 截图：`.tmp/prototype-structure-prior-t0/shots-t0-before`、`.tmp/prototype-structure-prior-t0/shots-t0-after`
- T-6 截图：`.tmp/prototype-structure-prior-final/shots`
- 模板示例巡检：`.tmp/prototype-structure-prior-final/template-examples-shots/report.json`
