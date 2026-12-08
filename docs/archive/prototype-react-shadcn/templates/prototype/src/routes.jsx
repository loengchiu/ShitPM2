import { FileText } from 'lucide-react';
import NotFound from './shared/NotFound.jsx';

// 路由注册表：title 必须与 Design 页面名逐字一致。
// 模板默认不带业务页面：首次生成时在 src/modules/<模块>/ 下新建页面并在此登记。
// 业务版式与组件组合的参考样例见同目录 examples/（不进入默认路由，不参与项目交付）。
// 侧栏只有菜单层级，没有分组：一级 = module；二级 = menu && !parent；三级 = menu && parent。
export const routes = [
  { path: '*', title: '页面不存在', component: NotFound, menu: false, icon: FileText },
];

export const moduleIcons = {};

export function findRoute(path) {
  return routes.find((route) => route.path === path) || routes.find((route) => route.path === '*');
}

export function findHomeRoute(role) {
  const home = routes.find((route) => route.pinned);
  if (home && (!role || !home.roles || home.roles.includes(role.key))) return home;
  return routes.find((route) => route.menu && route.path !== '*') || null;
}

export default routes;
