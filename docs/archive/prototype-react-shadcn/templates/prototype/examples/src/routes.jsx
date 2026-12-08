import { Boxes, FileText, LayoutDashboard, ReceiptText, Settings2 } from 'lucide-react';
import Workbench from './modules/workbench/Workbench.jsx';
import BillList from './modules/bills/BillList.jsx';
import BillDetail from './modules/bills/BillDetail.jsx';
import StockRecords from './modules/stock/StockRecords.jsx';
import BatchSettle from './modules/bills/BatchSettle.jsx';
import StockApply from './modules/stock/StockApply.jsx';
import RuleForm from './modules/rules/RuleForm.jsx';
import NotFound from './shared/NotFound.jsx';

// 示例路由：仅供生成时参考「组件怎么组合」，不是模板默认版式，禁止整页复制为项目输出。
export const routes = [
  { path: '/', title: '工作台', component: Workbench, menu: true, pinned: true, icon: LayoutDashboard },
  { path: '/bills', title: '账单管理', component: BillList, menu: true, module: '收费管理', icon: ReceiptText },
  { path: '/bills/batch-settle', title: '批量核销', component: BatchSettle, menu: true, module: '收费管理', icon: ReceiptText },
  { path: '/bills/detail', title: '账单详情', component: BillDetail, menu: false, module: '收费管理' },
  { path: '/rules', title: '计费规则配置', component: RuleForm, menu: true, module: '收费管理', icon: Settings2, roles: ['admin', 'manager'] },
  { path: '/stock/records', title: '出库记录', component: StockRecords, menu: true, module: '资产管理', icon: Boxes },
  { path: '/stock/apply', title: '出库申请', component: StockApply, menu: false, module: '资产管理', icon: FileText },
  { path: '*', title: '页面不存在', component: NotFound, menu: false, icon: FileText },
];

export const moduleIcons = {
  收费管理: ReceiptText,
  资产管理: Boxes,
};

export function findRoute(path) {
  return routes.find((route) => route.path === path) || routes.find((route) => route.path === '*');
}

export function findHomeRoute(role) {
  const home = routes.find((route) => route.pinned);
  if (home && (!role || !home.roles || home.roles.includes(role.key))) return home;
  return routes.find((route) => route.menu && route.path !== '*') || null;
}

export default routes;
