// 状态机与动作权限：状态标签、颜色和流转按钮全部由此数据驱动，页面不写 if/else 按钮判断。
//
// 与 Design 的映射约定（详见 references/prototype-writing.md）：
// - 每个 flow 的 label 等于 Design 的「所属对象」。同名对象跨模块时补可选 module 字段消歧，
//   例如 module: '账单管理'。新 8+7 项目必须保证 label 在项目内唯一，或每个同名 flow 都写 module。
// - states 的键逐字复用状态清单的「英文键」；actions[].label 逐字复用流转表的「动作名」。
//   禁止把 bs_draft 缩写成 draft，也禁止把「提交确认」改写成「提交」。
// - 通用界面动作（查询 / 重置 / 返回 / 取消 / 保存 / 查看 / 新建 / 编辑 / 导出）不属于状态机动作，
//   不参与逐字校验。
// - 同一对象的多个状态机合并成一个比较集合；一个 flow 只能映射一个对象，多个对象共用流程时拆成多个 flow。
export const workflows = {
  bill: {
    label: '账单',
    states: {
      draft: { label: '草稿', tone: 'muted' },
      pending: { label: '待确认', tone: 'warning' },
      confirmed: { label: '已确认', tone: 'info' },
      settled: { label: '已缴清', tone: 'success' },
      rejected: { label: '已驳回', tone: 'danger' },
    },
    actions: [
      { key: 'submit', label: '提交确认', from: ['draft', 'rejected'], roles: ['admin', 'manager', 'operator'], primary: true, next: 'pending', successMessage: '账单已提交确认', disabledReason: '仅草稿或已驳回账单可提交确认' },
      { key: 'confirm', label: '确认账单', from: ['pending'], roles: ['admin', 'manager'], primary: true, next: 'confirmed', successMessage: '账单已确认', disabledReason: '仅待确认账单可执行确认' },
      { key: 'settle', label: '登记核销', from: ['confirmed'], roles: ['admin', 'manager'], primary: true, next: 'settled', successMessage: '账单已核销', disabledReason: '仅已确认账单可执行核销' },
      { key: 'reject', label: '驳回', from: ['pending'], roles: ['admin', 'manager'], danger: true, confirm: '确认驳回该账单？驳回后可修改并重新提交。', next: 'rejected', successMessage: '账单已驳回', disabledReason: '仅待确认账单可驳回' },
    ],
  },
  stock: {
    label: '出库申请',
    states: {
      draft: { label: '草稿', tone: 'muted' },
      submitted: { label: '已提交', tone: 'warning' },
      approved: { label: '已审批', tone: 'success' },
    },
    actions: [
      { key: 'submit', label: '提交申请', from: ['draft'], roles: ['admin', 'manager', 'operator'], primary: true, next: 'submitted', successMessage: '申请已提交' },
      { key: 'approve', label: '审批通过', from: ['submitted'], roles: ['admin', 'manager'], primary: true, next: 'approved', successMessage: '申请已审批' },
    ],
  },
};

export function getWorkflow(key) {
  return workflows[key];
}

export function getStateMeta(workflowKey, state) {
  const workflow = workflows[workflowKey];
  return (workflow && workflow.states[state]) || { label: state || '未知', tone: 'muted' };
}

export function getAvailableActions(workflowKey, state, roleKey) {
  const workflow = workflows[workflowKey];
  if (!workflow) return [];
  return workflow.actions
    .filter((action) => action.from.includes(state))
    .map((action) => ({ ...action, allowed: !action.roles || action.roles.includes(roleKey) }));
}

export default workflows;
