import { projectConfig } from "./project.config.js";
import { pages, routes, findRoute, findHomeRoute } from "./routes.js";
import {
  configureRoles,
  getRole,
  getRoles,
  canAccessRoute,
  forbiddenHtml
} from "./role.js";
import {
  startRouter,
  getLocation,
  navigate as routerNavigate,
  setLeaveChecker as setRouterLeaveChecker,
  confirmLeave,
  notFoundHtml
} from "./router.js";
import { mount as mountShell } from "./shell.js";
import { notify } from "./ui/notify.js";
import { confirmDialog, openModal } from "./ui/dialog.js";
import { installDevCheck } from "./devcheck.js";
import { workflows } from "./workflow.js";

const STORAGE_TABS = "prototype-workspace-tabs";
const STORAGE_ROLE = "prototype-role";
const MAX_TABS = 8;

let appRoot = null;
let pageHost = null;
let resultHost = null;
let currentInstance = null;

const state = {
  roles: [],
  role: null,
  tabs: [],
  activeKey: "",
  location: { path: "/", search: "" }
};

const instances = new Map();

function tabForRoute(route, search = "") {
  return {
    key: route.path,
    path: route.path,
    title: route.title,
    search,
    pinned: Boolean(route.pinned)
  };
}

function capTabs(tabs, activeKey) {
  const next = tabs.slice();
  while (next.length > MAX_TABS) {
    const index = next.findIndex((tab) => !tab.pinned && tab.key !== activeKey);
    if (index === -1) break;
    next.splice(index, 1);
  }
  return next;
}

function loadTabs() {
  try {
    const raw = window.sessionStorage.getItem(STORAGE_TABS);
    const parsed = raw ? JSON.parse(raw) : [];
    if (!Array.isArray(parsed)) return [];
    return parsed
      .filter((tab) => tab && typeof tab.path === "string")
      .map((tab) => ({
        key: tab.path,
        path: tab.path,
        title: tab.title || tab.path,
        search: tab.search || "",
        pinned: Boolean(tab.pinned)
      }));
  } catch {
    return [];
  }
}

function saveTabs() {
  try {
    window.sessionStorage.setItem(STORAGE_TABS, JSON.stringify(state.tabs));
  } catch {
    /* 存储受限时不影响原型运行 */
  }
}

function ensureHomeTab() {
  const home = findHomeRoute(state.role);
  if (!home) return;
  const existing = state.tabs.find((tab) => tab.key === home.path);
  if (existing) {
    existing.pinned = true;
    existing.title = home.title;
    return;
  }
  state.tabs.unshift(tabForRoute(home));
}

function ensureTab(route, search) {
  const existing = state.tabs.find((tab) => tab.key === route.path);
  if (existing) {
    existing.title = route.title;
    existing.search = search || "";
    existing.pinned = Boolean(route.pinned);
  } else {
    state.tabs.push(tabForRoute(route, search));
  }
  state.tabs = capTabs(state.tabs, route.path);
}

function removeTab(key) {
  state.tabs = state.tabs.filter((tab) => tab.key !== key);
  const instance = instances.get(key);
  if (instance) {
    instance.container.remove();
    instances.delete(key);
  }
}

function getActiveInstance() {
  return currentInstance;
}

function syncLeaveChecker() {
  const checker = async () => {
    const instance = getActiveInstance();
    if (!instance || typeof instance.leaveChecker !== "function") return true;
    const result = await instance.leaveChecker();
    return result !== false;
  };
  checker.dirty = () => {
    const instance = getActiveInstance();
    return Boolean(instance && typeof instance.leaveChecker === "function");
  };
  setRouterLeaveChecker(checker);
}

function buildContext(route, instance) {
  return {
    route,
    search: state.location.search,
    role: state.role,
    roles: state.roles,
    navigate: (path) => routerNavigate(path),
    setLeaveChecker: (fn) => {
      instance.leaveChecker = typeof fn === "function" ? fn : null;
      syncLeaveChecker();
    },
    notify,
    confirmDialog,
    openModal,
    workflows,
    isActive: () => state.activeKey === route.path,
    getSearch: () => state.location.search,
    getRole: () => state.role,
    refresh: () => render()
  };
}

function createInstance(route) {
  const container = document.createElement("div");
  container.className = "proto-page-instance";
  container.hidden = true;
  pageHost.appendChild(container);
  const body = document.createElement("div");
  body.className = "proto-page-body";
  container.appendChild(body);

  const instance = {
    key: route.path,
    route,
    container,
    body,
    module: pages[route.page] || null,
    search: null,
    roleKey: null,
    leaveChecker: null,
    ctx: null
  };
  instance.ctx = buildContext(route, instance);

  if (!instance.module) {
    body.innerHTML = `
      <div class="result-view" data-result="500">
        <div>
          <div class="result-code">缺少页面</div>
          <h1 class="result-title">没有找到页面模块</h1>
          <p class="result-note">请在 routes.js 中检查 page 名称，并在 pages 映射中登记页面模块。</p>
        </div>
      </div>
    `;
  } else if (typeof instance.module.mount === "function") {
    instance.module.mount(body, instance.ctx);
    instance.search = state.location.search;
    instance.roleKey = state.role.key;
  }
  instances.set(route.path, instance);
  return instance;
}

function remountInstance(instance) {
  instance.leaveChecker = null;
  instance.body.innerHTML = "";
  instance.ctx.search = state.location.search;
  instance.ctx.role = state.role;
  if (instance.module && typeof instance.module.mount === "function") {
    instance.module.mount(instance.body, instance.ctx);
  }
  instance.search = state.location.search;
  instance.roleKey = state.role.key;
}

function hideAllPages() {
  instances.forEach((instance) => {
    instance.container.hidden = true;
    instance.container.removeAttribute("data-page");
    instance.container.removeAttribute("data-mode");
    instance.container.removeAttribute("data-primary");
    instance.container.setAttribute("data-page-inactive", instance.route.title);
  });
  if (resultHost) {
    resultHost.hidden = true;
    resultHost.innerHTML = "";
    resultHost.removeAttribute("data-page");
    resultHost.removeAttribute("data-mode");
    resultHost.removeAttribute("data-primary");
    resultHost.removeAttribute("data-result");
  }
}

function showResult(kind, matched, shell) {
  const isForbidden = kind === "403";
  resultHost.hidden = false;
  resultHost.setAttribute("data-page", isForbidden ? "无权访问" : "页面不存在");
  resultHost.setAttribute("data-mode", matched?.mode || "operate");
  resultHost.setAttribute("data-primary", "false");
  resultHost.setAttribute("data-result", kind);
  resultHost.innerHTML = isForbidden ? forbiddenHtml() : notFoundHtml();
  currentInstance = null;
  syncLeaveChecker();
  document.title = `${isForbidden ? "无权访问" : "页面不存在"} · ${projectConfig.name}`;
}

function renderPage(activeRoute, matched, forbidden, notFound, shell) {
  hideAllPages();
  if (forbidden) {
    state.activeKey = matched?.path || state.location.path;
    showResult("403", matched, shell);
    return;
  }
  if (notFound || !activeRoute) {
    state.activeKey = matched?.path || state.location.path;
    showResult("404", matched, shell);
    return;
  }

  state.activeKey = activeRoute.path;
  let instance = instances.get(activeRoute.path);
  if (!instance) instance = createInstance(activeRoute);
  if (instance.roleKey !== state.role.key) {
    remountInstance(instance);
  } else if (instance.search !== state.location.search) {
    instance.ctx.search = state.location.search;
    if (instance.module && typeof instance.module.update === "function") {
      instance.module.update(instance.body, instance.ctx);
      instance.search = state.location.search;
    } else {
      remountInstance(instance);
    }
  }

  instance.container.hidden = false;
  instance.container.setAttribute("data-page", activeRoute.title);
  instance.container.setAttribute("data-mode", activeRoute.mode || "operate");
  instance.container.setAttribute("data-primary", activeRoute.menu ? "true" : "false");
  instance.container.removeAttribute("data-page-inactive");
  resultHost.hidden = true;
  currentInstance = instance;
  syncLeaveChecker();
  if (instance.module && typeof instance.module.activate === "function") {
    instance.module.activate(instance.body, instance.ctx);
  }
  document.title = `${activeRoute.title} · ${projectConfig.name}`;
}

function render() {
  const matched = findRoute(state.location.path);
  const notFound = !matched || matched.path === "*";
  const forbidden = Boolean(matched && matched.path !== "*" && !canAccessRoute(state.role, matched));
  const activeRoute = matched && matched.path !== "*" && !forbidden ? matched : null;

  ensureHomeTab();
  if (activeRoute) ensureTab(activeRoute, state.location.search);
  state.tabs = capTabs(state.tabs, activeRoute?.path || state.activeKey);

  const shell = activeRoute
    ? (activeRoute.shell || (activeRoute.mode === "cockpit" ? "cockpit" : projectConfig.defaultShell || "sidebar"))
    : "sidebar";

  const shellResult = mountShell(appRoot, {
    shell,
    mode: activeRoute?.mode || matched?.mode || "operate",
    route: activeRoute || matched,
    routes,
    role: state.role,
    roles: state.roles,
    tabs: state.tabs,
    activeKey: activeRoute?.path || state.activeKey,
    projectConfig
  }, {
    onNavigate: (path) => routerNavigate(path),
    onCloseTab: (key) => closeTab(key),
    onRoleSelect: (key) => switchRole(key)
  });

  if (pageHost !== shellResult.pageHost) {
    pageHost = shellResult.pageHost;
    instances.clear();
    resultHost = document.createElement("div");
    resultHost.className = "result-host";
    resultHost.hidden = true;
    pageHost.appendChild(resultHost);
  }

  renderPage(activeRoute, matched, forbidden, notFound, shell);
  saveTabs();
}

async function closeTab(key) {
  if (!key) return;
  if (!(await confirmLeave())) return;
  const wasActive = state.activeKey === key;
  const index = state.tabs.findIndex((tab) => tab.key === key);
  removeTab(key);
  if (wasActive) {
    const fallback = state.tabs[index] || state.tabs[index - 1] || state.tabs[0] || null;
    const home = findHomeRoute(state.role);
    const target = fallback
      ? `${fallback.path}${fallback.search ? `?${fallback.search}` : ""}`
      : (home?.path || "/");
    await routerNavigate(target, { force: true });
  } else {
    render();
  }
  saveTabs();
}

async function switchRole(key) {
  const nextRole = getRole(key);
  if (!nextRole || !state.role || nextRole.key === state.role.key) return;
  if (!(await confirmLeave())) return;
  state.role = nextRole;
  try {
    window.localStorage.setItem(STORAGE_ROLE, nextRole.key);
  } catch {
    /* 存储受限时只在当前会话生效 */
  }
  state.tabs = state.tabs.filter((tab) => {
    const route = routes.find((item) => item.path === tab.path);
    return route && canAccessRoute(nextRole, route);
  });
  ensureHomeTab();
  state.tabs = capTabs(state.tabs, state.activeKey);
  instances.forEach((instance, path) => {
    const route = routes.find((item) => item.path === path);
    if (!route || !canAccessRoute(nextRole, route)) {
      instance.container.remove();
      instances.delete(path);
    }
  });
  const currentRoute = findRoute(state.location.path);
  const canStay = currentRoute && currentRoute.path !== "*" && canAccessRoute(nextRole, currentRoute);
  if (!canStay) {
    const home = findHomeRoute(nextRole);
    await routerNavigate(home?.path || "/", { force: true });
  } else {
    render();
  }
  saveTabs();
}

function mountApp() {
  if (window.location.protocol === "file:") return;
  appRoot = document.getElementById("app");
  if (!appRoot) return;

  configureRoles(projectConfig.roles);
  state.roles = getRoles();
  let storedRole = null;
  try {
    storedRole = window.localStorage.getItem(STORAGE_ROLE);
  } catch {
    storedRole = null;
  }
  state.role = getRole(storedRole) || state.roles[0];
  state.tabs = loadTabs().filter((tab) => {
    const route = findRoute(tab.path);
    return route && route.path !== "*" && canAccessRoute(state.role, route);
  });
  ensureHomeTab();
  state.tabs = capTabs(state.tabs, "");

  const initial = getLocation();
  const home = findHomeRoute(state.role);
  if ((!window.location.hash || initial.path === "/") && home) {
    window.history.replaceState(null, "", `#${home.path}`);
  }

  startRouter((location) => {
    state.location = location;
    render();
  });
  installDevCheck();

  window.__PROTO_APP__ = {
    getState: () => ({
      role: state.role,
      roles: state.roles,
      tabs: state.tabs.map((tab) => ({ ...tab })),
      activeKey: state.activeKey,
      location: { ...state.location }
    }),
    navigate: routerNavigate,
    closeTab,
    switchRole,
    render
  };
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", mountApp, { once: true });
} else {
  mountApp();
}

export { mountApp };
