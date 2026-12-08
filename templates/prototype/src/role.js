export const DEFAULT_ROLES = [
  { key: "admin", name: "管理员" },
  { key: "operator", name: "普通操作员" }
];

export const ROLES = DEFAULT_ROLES;

let roles = DEFAULT_ROLES.slice();

export function configureRoles(nextRoles) {
  if (Array.isArray(nextRoles) && nextRoles.length > 0) {
    roles = nextRoles.map((role) => ({ ...role }));
  }
  return roles;
}

export function getRoles() {
  return roles.slice();
}

export function getRole(key) {
  return roles.find((role) => role.key === key) || roles[0] || null;
}

export function canSeeMenu(role, route) {
  if (!route) return false;
  return !route.roles || !role || route.roles.includes(role.key);
}

export function canAccessRoute(role, route) {
  return Boolean(route && route.path && route.path !== "*" && canSeeMenu(role, route));
}

export function forbiddenHtml() {
  return `
    <div class="result-view" data-result="403">
      <div>
        <div class="result-code">403</div>
        <h1 class="result-title">当前角色不能访问这个页面</h1>
        <p class="result-note">请切换有权限的角色，或从左侧导航进入其他页面。</p>
      </div>
    </div>
  `;
}
