// 状态机与动作权限：状态标签、颜色和流转按钮全部由此数据驱动，页面不写 if/else 按钮判断。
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
