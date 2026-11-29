import {
  AccountBookOutlined,
  ContainerOutlined,
  HomeOutlined,
  OrderedListOutlined,
  SettingOutlined,
  UnorderedListOutlined,
} from '@ant-design/icons';
import Home from './modules/home/Home.jsx';
import ListQueryDemo from './modules/demo/ListQueryDemo.jsx';
import ListToolbarDemo from './modules/demo/ListToolbarDemo.jsx';
import FormDemo from './modules/demo/FormDemo.jsx';
import ConfigFormDemo from './modules/demo/ConfigFormDemo.jsx';
import DetailDemo from './modules/demo/DetailDemo.jsx';
import NotFound from './shared/NotFound.jsx';

// 路由注册表：页面名（title）必须与 Design 逐字一致；menu: true 为一级页面（壳层不渲染 PageHeader）
// 内页（下钻详情、多步表单等）登记为 menu: false，由列表/详情按钮跳转进入
export const routes = [
  { path: '/', title: '首页', component: Home, menu: true, module: null, pinned: true, icon: <HomeOutlined /> },
  {
    path: '/list-query',
    title: '账单管理',
    component: ListQueryDemo,
    menu: true,
    module: '收费管理',
    group: '账单台账',
    icon: <OrderedListOutlined />,
  },
  {
    path: '/config-form',
    title: '计费规则配置',
    component: ConfigFormDemo,
    menu: true,
    module: '收费管理',
    group: '规则设置',
    icon: <SettingOutlined />,
    roles: ['admin', 'manager'],
  },
  {
    path: '/list-toolbar',
    title: '出库记录',
    component: ListToolbarDemo,
    menu: true,
    module: '资产管理',
    group: '出库台账',
    icon: <UnorderedListOutlined />,
  },
  {
    path: '/detail',
    title: '商户详情',
    component: DetailDemo,
    menu: false,
    module: '收费管理',
  },
  {
    path: '/form-demo',
    title: '出库申请',
    component: FormDemo,
    menu: false,
    module: '资产管理',
  },
  { path: '*', title: '页面不存在', component: NotFound, menu: false },
];

export const groupIcons = {
  账单台账: <AccountBookOutlined />,
  规则设置: <SettingOutlined />,
  出库台账: <ContainerOutlined />,
};

export const moduleIcons = {
  收费管理: <AccountBookOutlined />,
  资产管理: <ContainerOutlined />,
};
