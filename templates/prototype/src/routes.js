import home from "./pages/home.js";

export const pages = {
  home
};

export const routes = [
  {
    path: "/home",
    title: "工作台",
    page: "home",
    menu: true,
    module: "工作台",
    parent: null,
    roles: null,
    pinned: true,
    mode: "operate",
    icon: "home",
    shell: "sidebar"
  },
  {
    path: "*",
    title: "页面不存在",
    page: null,
    menu: false,
    module: null,
    parent: null,
    roles: null,
    pinned: false,
    mode: "operate",
    shell: null
  }
];

export function findRoute(path) {
  return routes.find((route) => route.path === path) || routes.find((route) => route.path === "*");
}

export function findHomeRoute(role) {
  const isVisible = (route) =>
    route.menu &&
    route.path !== "*" &&
    (!route.roles || !role || route.roles.includes(role.key));
  return routes.find((route) => route.pinned && isVisible(route)) ||
    routes.find(isVisible) ||
    null;
}

export default routes;
