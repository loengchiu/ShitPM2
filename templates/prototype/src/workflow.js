import { notify } from "./ui/notify.js";
import { confirmDialog } from "./ui/dialog.js";

export const workflows = {
  order: {
    label: "订单",
    states: {
      pending: { label: "待审核", tone: "warning" },
      approved: { label: "已通过", tone: "success" },
      rejected: { label: "已驳回", tone: "danger" },
      closed: { label: "已关闭", tone: "muted" }
    },
    actions: [
      {
        key: "approve",
        label: "审核通过",
        from: ["pending"],
        roles: ["admin", "operator"],
        primary: true,
        next: "approved",
        successMessage: "订单已审核通过"
      },
      {
        key: "reject",
        label: "驳回订单",
        from: ["pending"],
        roles: ["admin"],
        danger: true,
        confirm: "确认驳回这笔订单？驳回后需要重新提交。",
        next: "rejected",
        successMessage: "订单已驳回"
      },
      {
        key: "close",
        label: "关闭订单",
        from: ["approved", "rejected"],
        roles: ["admin"],
        confirm: false,
        next: "closed",
        successMessage: "订单已关闭"
      }
    ]
  }
};

export function getWorkflow(key) {
  return workflows[key] || null;
}

export function getStateMeta(workflowKey, state) {
  const workflow = getWorkflow(workflowKey);
  return (workflow && workflow.states[state]) || { label: state || "未知", tone: "muted" };
}

export function getAvailableActions(workflowKey, state, roleKey) {
  const workflow = getWorkflow(workflowKey);
  if (!workflow) return [];
  return workflow.actions
    .filter((action) => action.from.includes(state))
    .map((action) => ({
      ...action,
      allowed: !action.roles || action.roles.includes(roleKey)
    }));
}

export async function runAction({
  workflowKey,
  actionKey,
  record,
  roleKey,
  onExecute
}) {
  const workflow = getWorkflow(workflowKey);
  const action = workflow && workflow.actions.find((item) => item.key === actionKey);
  if (!workflow || !action || !record) return false;
  if (!action.from.includes(record.state)) return false;
  if (action.roles && !action.roles.includes(roleKey)) return false;

  if (action.confirm !== false) {
    const ok = await confirmDialog({
      title: action.label,
      message: action.confirm || `确认执行「${action.label}」？`,
      confirmText: action.label,
      tone: action.danger ? "danger" : "primary"
    });
    if (!ok) return false;
  }

  if (typeof onExecute === "function") await onExecute(action);
  if (action.next) record.state = action.next;
  if (action.successMessage) notify(action.successMessage, "success");
  return true;
}
