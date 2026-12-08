import { canSeeMenu } from "./role.js";
import { icon } from "./ui/icons.js";

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function renderBrand(projectConfig) {
  return `
    <a class="brand" data-brand href="#${escapeHtml(projectConfig.homePath || "/home")}">
      <span class="brand-mark" aria-hidden="true">${icon("grid", { size: 15 })}</span>
      <span class="brand-name">${escapeHtml(projectConfig.name || "业务原型")}</span>
    </a>
  `;
}

function routeIcon(route) {
  if (route?.icon) return route.icon;
  const path = route?.path || "";
  if (route?.mode === "cockpit") return "cockpit";
  if (route?.mode === "bi") return "chart-bar";
  if (path.includes("setting")) return "settings";
  if (path.includes("order")) return "orders";
  return path === "/" || path === "/home" ? "home" : "grid";
}

function visibleMenuRoutes(routes, role) {
  return routes.filter((route) =>
    route.menu &&
    route.path !== "*" &&
    canSeeMenu(role, route)
  );
}

function renderNav(routes, role, activePath) {
  const groups = new Map();
  visibleMenuRoutes(routes, role).forEach((route) => {
    const group = route.parent || route.module || "导航";
    if (!groups.has(group)) groups.set(group, []);
    groups.get(group).push(route);
  });
  return [...groups.entries()].map(([group, groupRoutes]) => `
    <div data-nav-group="${escapeHtml(group)}">
      <div class="nav-group-title">${escapeHtml(group)}</div>
      ${groupRoutes.map((route) => `
        <button type="button" data-nav-item data-path="${escapeHtml(route.path)}" ${route.path === activePath ? 'aria-current="page"' : ""}>
          <span class="nav-icon">${icon(routeIcon(route), { size: 16 })}</span>
          <span>${escapeHtml(route.title)}</span>
        </button>
      `).join("")}
    </div>
  `).join("");
}

function renderTabs(tabs, activeKey) {
  return tabs.map((tab) => `
    <div class="tab" data-tab data-tab-key="${escapeHtml(tab.key)}" data-tab-path="${escapeHtml(tab.path + (tab.search ? `?${tab.search}` : ""))}" role="button" tabindex="0" ${tab.key === activeKey ? "data-tab-active" : ""} aria-current="${tab.key === activeKey ? "page" : "false"}">
      <span>${escapeHtml(tab.title)}</span>
      ${tab.pinned ? "" : `<button type="button" class="tab-close" data-tab-close data-ignore-anchor="true" aria-label="关闭${escapeHtml(tab.title)}">×</button>`}
    </div>
  `).join("");
}

function renderRole(roles, currentRole) {
  return `
    <button type="button" data-role-switch data-ignore-anchor="true" aria-haspopup="menu" aria-expanded="false">
      ${icon("user", { size: 16 })}
      <span>当前角色：<strong>${escapeHtml(currentRole?.name || "")}</strong></span>
      ${icon("chevron-down", { size: 14 })}
    </button>
    <div class="role-menu" data-role-menu hidden>
      ${roles.map((role) => `
        <button type="button" data-role-option data-role-key="${escapeHtml(role.key)}" data-ignore-anchor="true" aria-current="${role.key === currentRole?.key ? "true" : "false"}">
          <span>${escapeHtml(role.name)}</span>
          <span aria-hidden="true">${role.key === currentRole?.key ? "✓" : ""}</span>
        </button>
      `).join("")}
    </div>
  `;
}

function createStructure(container, state) {
  container.innerHTML = `
    <div class="proto-shell" data-shell="${escapeHtml(state.shell)}">
      <aside class="proto-sidebar" data-shell-sidebar>
        <div class="proto-sidebar-brand" data-sidebar-brand-slot></div>
        <nav class="proto-nav" data-sidebar-nav-slot aria-label="主导航"></nav>
      </aside>
      <div class="proto-workarea">
        <header class="proto-header" data-shell-header>
          <div class="proto-header-brand" data-header-brand-slot></div>
          <div class="proto-header-nav" data-header-nav-slot></div>
          <div class="proto-header-title" data-header-title></div>
          <div class="proto-header-actions" data-header-actions>
            <button type="button" class="system-switch" data-system-switch data-ignore-anchor="true">${icon("layers", { size: 16 })}<span>运营管理平台</span></button>
            <button type="button" class="btn" data-return-console data-ignore-anchor="true" hidden>${icon("arrow-left", { size: 16 })}<span>返回后台</span></button>
            <div class="proto-role" data-role-host></div>
          </div>
        </header>
        <div class="proto-tabs" data-tabs aria-label="已打开页面"></div>
        <main class="proto-main">
          <div data-page-host></div>
        </main>
        <footer class="proto-footer" data-page-footer></footer>
      </div>
    </div>
  `;
  const root = container.querySelector(".proto-shell");
  const refs = {
    root,
    sidebarBrandSlot: container.querySelector("[data-sidebar-brand-slot]"),
    sidebarNavSlot: container.querySelector("[data-sidebar-nav-slot]"),
    headerBrandSlot: container.querySelector("[data-header-brand-slot]"),
    headerNavSlot: container.querySelector("[data-header-nav-slot]"),
    headerTitle: container.querySelector("[data-header-title]"),
    headerActions: container.querySelector("[data-header-actions]"),
    systemSwitch: container.querySelector("[data-system-switch]"),
    returnConsole: container.querySelector("[data-return-console]"),
    roleHost: container.querySelector("[data-role-host]"),
    tabs: container.querySelector("[data-tabs]"),
    footer: container.querySelector("[data-page-footer]"),
    pageHost: container.querySelector("[data-page-host]"),
    brand: null,
    nav: null,
    roleMenuOpen: false
  };
  refs.brand = container.ownerDocument.createElement("div");
  refs.brand.innerHTML = renderBrand(state.projectConfig);
  refs.brand = refs.brand.firstElementChild;
  refs.sidebarBrandSlot.appendChild(refs.brand);
  refs.nav = container.ownerDocument.createElement("nav");
  refs.nav.className = "proto-nav";
  refs.nav.setAttribute("aria-label", "主导航");
  container.__PROTO_SHELL__ = refs;
  bindEvents(container, refs);
  return refs;
}

function bindEvents(container, refs) {
  container.addEventListener("click", (event) => {
    const target = event.target;
    if (!(target instanceof Element)) return;
    const closeTab = target.closest("[data-tab-close]");
    if (closeTab) {
      event.preventDefault();
      event.stopPropagation();
      container.__PROTO_HANDLERS__?.onCloseTab?.(closeTab.closest("[data-tab]")?.dataset.tabKey);
      return;
    }
    const tab = target.closest("[data-tab]");
    if (tab) {
      container.__PROTO_HANDLERS__?.onNavigate?.(tab.dataset.tabPath || tab.dataset.tabKey);
      return;
    }
    const navItem = target.closest("[data-nav-item]");
    if (navItem) {
      container.__PROTO_HANDLERS__?.onNavigate?.(navItem.dataset.path);
      return;
    }
    if (target.closest("[data-return-console]")) {
      container.__PROTO_HANDLERS__?.onNavigate?.(refs.root.dataset.homePath || "/home");
      return;
    }
    const roleSwitch = target.closest("[data-role-switch]");
    if (roleSwitch) {
      refs.roleMenuOpen = !refs.roleMenuOpen;
      const menu = refs.roleHost.querySelector("[data-role-menu]");
      if (menu) menu.hidden = !refs.roleMenuOpen;
      roleSwitch.setAttribute("aria-expanded", String(refs.roleMenuOpen));
      return;
    }
    const roleOption = target.closest("[data-role-option]");
    if (roleOption) {
      refs.roleMenuOpen = false;
      const menu = refs.roleHost.querySelector("[data-role-menu]");
      if (menu) menu.hidden = true;
      container.__PROTO_HANDLERS__?.onRoleSelect?.(roleOption.dataset.roleKey);
      return;
    }
  });
  container.addEventListener("keydown", (event) => {
    const target = event.target;
    if (!(target instanceof Element)) return;
    const tab = target.closest("[data-tab]");
    if (!tab) return;
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      container.__PROTO_HANDLERS__?.onNavigate?.(tab.dataset.tabPath || tab.dataset.tabKey);
    }
  });
  container.ownerDocument.addEventListener("click", (event) => {
    if (!refs.roleMenuOpen) return;
    const target = event.target;
    if (target instanceof Element && target.closest("[data-role-host]")) return;
    refs.roleMenuOpen = false;
    const menu = refs.roleHost.querySelector("[data-role-menu]");
    if (menu) menu.hidden = true;
    const switchButton = refs.roleHost.querySelector("[data-role-switch]");
    if (switchButton) switchButton.setAttribute("aria-expanded", "false");
  });
}

export function mount(container, state, handlers) {
  let refs = container.__PROTO_SHELL__;
  if (!refs || !refs.root.isConnected) {
    refs = createStructure(container, state);
  }
  container.__PROTO_HANDLERS__ = handlers;
  refs.root.dataset.shell = state.shell;
  refs.root.dataset.homePath = state.projectConfig.homePath || "/home";
  if (state.shell === "cockpit") refs.root.dataset.mode = "cockpit";
  else delete refs.root.dataset.mode;

  const brandWrap = container.ownerDocument.createElement("div");
  brandWrap.innerHTML = renderBrand(state.projectConfig);
  const nextBrand = brandWrap.firstElementChild;
  if (refs.brand && refs.brand.parentElement) {
    refs.brand.replaceWith(nextBrand);
  } else {
    refs.sidebarBrandSlot.appendChild(nextBrand);
  }
  refs.brand = nextBrand;
  const brandInHeader = state.shell === "topbar" || state.shell === "cockpit";
  const brandSlot = brandInHeader ? refs.headerBrandSlot : refs.sidebarBrandSlot;
  if (refs.brand && refs.brand.parentElement !== brandSlot) brandSlot.appendChild(refs.brand);
  if (brandInHeader) refs.headerBrandSlot.hidden = false;

  const navInHeader = brandInHeader;
  const navSlot = navInHeader ? refs.headerNavSlot : refs.sidebarNavSlot;
  refs.nav.innerHTML = renderNav(state.routes, state.role, state.route?.path || "");
  if (refs.nav.parentElement !== navSlot) navSlot.appendChild(refs.nav);

  refs.systemSwitch.hidden = state.shell !== "topbar-switch-sidebar";
  refs.returnConsole.hidden = state.shell !== "cockpit";
  refs.headerTitle.textContent = state.shell === "sidebar" ? (state.route?.module || "") : "";
  refs.tabs.innerHTML = renderTabs(state.tabs, state.activeKey);
  refs.tabs.hidden = state.shell === "cockpit";
  refs.roleHost.innerHTML = renderRole(state.roles, state.role);
  refs.footer.textContent = state.projectConfig.copyright || "";

  return { root: refs.root, pageHost: refs.pageHost, tabs: refs.tabs };
}
