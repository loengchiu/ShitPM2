// 状态机与动作权限配置：所有状态标签与业务流转按钮由此数据驱动，页面不手写颜色映射或 if/else 按钮判断。
// 生成业务原型时，states / actions / roles 必须逐条来自 Design 状态机与权限矩阵；
// 高影响权限（数据范围、审批链、谁能删谁、跨组织可见性、金额口径）未在 Design 明确时，必须先向用户确认，不得在此静默推断。

export const workflows = {
  bill: {
    states: {
      draft: { label: '草稿', color: 'default' },
      pending: { label: '待确认', color: 'warning' },
      confirmed: { label: '已确认', color: 'processing' },
      settled: { label: '已缴清', color: 'success' },
      rejected: { label: '已驳回', color: 'error' },
    },
    actions: [
      {
        key: 'submit',
        label: '提交确认',
        operation: '提交确认',
        from: ['draft', 'rejected'],
        roles: ['admin', 'manager', 'operator'],
        primary: true,
        disabledReason: '仅草稿或已驳回账单可提交确认',
      },
      {
        key: 'confirm',
        label: '确认账单',
        operation: '确认账单',
        from: ['pending'],
        roles: ['admin', 'manager'],
        primary: true,
        disabledReason: '仅待确认账单可执行确认',
      },
      {
        key: 'settle',
        label: '登记核销',
        operation: '登记核销',
        from: ['confirmed'],
        roles: ['admin', 'manager'],
        primary: true,
        disabledReason: '仅已确认账单可执行核销',
      },
      {
        key: 'reject',
        label: '驳回账单',
        operation: '驳回账单',
        from: ['pending'],
        roles: ['admin', 'manager'],
        danger: true,
        confirm: {
          title: '确认驳回该账单？',
          scope: '驳回后账单将退回经办人重新修改，当前审批记录保留。',
        },
        disabledReason: '仅待确认账单可驳回',
      },
    ],
  },
  outbound: {
    states: {
      draft: { label: '草稿', color: 'default' },
      reviewing: { label: '待审批', color: 'warning' },
      approved: { label: '已通过', color: 'success' },
      returned: { label: '已退回', color: 'error' },
    },
    actions: [
      {
        key: 'approve',
        label: '审批通过',
        operation: '审批通过',
        from: ['reviewing'],
        roles: ['admin', 'manager'],
        primary: true,
        disabledReason: '仅待审批申请可执行审批',
      },
      {
        key: 'return',
        label: '退回修改',
        operation: '退回修改',
        from: ['reviewing'],
        roles: ['admin', 'manager'],
        danger: true,
        confirm: {
          title: '确认退回出库申请？',
          scope: '退回后需由申请人补齐信息后重新提交。',
        },
        disabledReason: '仅待审批申请可退回',
      },
    ],
  },
};

export default workflows;
