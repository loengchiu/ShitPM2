import { RoleContext, useRole } from './ui/contexts.jsx';

export const ROLES = [
  { key: 'admin', name: '管理员' },
  { key: 'manager', name: '主管' },
  { key: 'operator', name: '一线操作员' },
];

export { RoleContext, useRole };

export function canSeeMenu(role, route) {
  return !route?.roles || !role || route.roles.includes(role.key);
}

export function canAccessRoute(role, route) {
  if (!route || !route.path || route.path === '*') return false;
  return canSeeMenu(role, route);
}
