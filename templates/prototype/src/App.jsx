import { useEffect, useMemo, useState } from 'react';
import { Avatar, Dropdown, Layout, Menu, Select, Space, Tabs, theme } from 'antd';
import { routes, groupIcons, moduleIcons } from './routes.jsx';
import { navigate, useHashRoute } from './shared/useHashRoute.js';
import { ROLES, canSeeMenu } from './shared/role.jsx';
import projectConfig from './project.config.js';
import workflows from './workflow.js';
import { DataStateContext, RoleContext, ShellContext, WorkflowContext } from './shared/ui';

const { Header, Sider, Content } = Layout;

const moduleList = [];
routes.forEach((r) => {
  if (r.menu && r.module && !moduleList.some((m) => m.key === r.module)) {
    moduleList.push({ key: r.module, title: r.module, icon: moduleIcons[r.module] });
  }
});

const HOME_TAB = { key: '/', title: '首页' };
const DATA_STATE_OPTIONS = [
  { value: 'normal', label: '正常' },
  { value: 'empty', label: '空' },
  { value: 'loading', label: '加载' },
  { value: 'error', label: '失败' },
];

function buildMenuItems(module, role) {
  const items = [];
  routes
    .filter((r) => r.menu && r.module === module && canSeeMenu(role, r))
    .forEach((r) => {
      if (r.group) {
        let sub = items.find((i) => i.key === r.group);
        if (!sub) {
          sub = { key: r.group, label: r.group, icon: groupIcons[r.group], children: [] };
          items.push(sub);
        }
        sub.children.push({ key: r.path, label: r.title, icon: r.icon });
      } else {
        items.push({ key: r.path, label: r.title, icon: r.icon });
      }
    });
  return items;
}

export default function App() {
  const { token } = theme.useToken();
  const { path, query } = useHashRoute(routes);
  const [activeModule, setActiveModule] = useState(moduleList[0]?.key || null);
  const [tabs, setTabs] = useState([HOME_TAB]);
  const [role, setRole] = useState(ROLES[0]);
  const [dataState, setDataState] = useState('normal');

  const activeRoute = useMemo(
    () => routes.find((r) => r.path === path) || routes.find((r) => r.path === '*'),
    [path],
  );

  const isPrimaryPage = Boolean(activeRoute && activeRoute.menu);

  useEffect(() => {
    if (activeRoute && activeRoute.path !== '*' && !activeRoute.pinned && !tabs.some((t) => t.key === path)) {
      setTabs((prev) => [...prev, { key: path, title: activeRoute.title }]);
    }
  }, [path, activeRoute, tabs]);

  useEffect(() => {
    if (activeRoute?.module) {
      setActiveModule(activeRoute.module);
    }
  }, [activeRoute]);

  const switchModule = (m) => {
    setActiveModule(m.key);
    const first = routes.find((r) => r.menu && r.module === m.key && canSeeMenu(role, r));
    if (first) navigate(first.path);
  };

  const closeTab = (key) => {
    if (key === '/') return;
    setTabs((prev) => {
      const idx = prev.findIndex((t) => t.key === key);
      const next = prev.filter((t) => t.key !== key);
      if (key === path && next.length) {
        const neighbor = next[Math.max(0, idx - 1)];
        navigate(neighbor.key);
      }
      return next;
    });
  };

  const menuItems = buildMenuItems(activeModule, role);
  const Page = activeRoute.component;

  const roleMenu = {
    items: ROLES.map((r) => ({ key: r.key, label: r.name })),
    selectedKeys: [role.key],
    onClick: ({ key }) => {
      const found = ROLES.find((r) => r.key === key);
      if (found) setRole(found);
    },
  };

  const dataStateContextValue = useMemo(
    () => ({
      state: dataState,
      setState: setDataState,
      onRetry: () => setDataState('normal'),
    }),
    [dataState],
  );

  const shellContextValue = useMemo(
    () => ({
      isPrimaryPage,
      route: activeRoute,
      projectConfig,
      navigate,
    }),
    [isPrimaryPage, activeRoute],
  );

  return (
    <RoleContext.Provider value={role}>
      <DataStateContext.Provider value={dataStateContextValue}>
        <WorkflowContext.Provider value={workflows}>
          <ShellContext.Provider value={shellContextValue}>
            <Layout style={{ minHeight: '100vh', background: token.colorBgLayout }}>
              <Header
                className="app-header"
                data-token-styled="true"
                style={{
                  position: 'fixed',
                  top: 0,
                  left: 0,
                  right: 0,
                  zIndex: 100,
                  background: token.colorBgContainer,
                  color: token.colorText,
                  borderBottom: `1px solid ${token.colorBorderSecondary}`,
                }}
              >
                <div className="brand">
                  <img src="./public/logo.png" alt="logo" className="brand-logo" />
                  <span>{projectConfig.name}</span>
                </div>
                <div className="module-tabs">
                  {moduleList.map((m) => {
                    const active = m.key === activeModule;
                    return (
                      <button
                        key={m.key}
                        type="button"
                        className={`module-tab${active ? ' active' : ''}`}
                        data-token-styled="true"
                        style={{
                          color: active ? token.colorPrimary : token.colorTextSecondary,
                          background: active ? token.colorPrimaryBg : 'transparent',
                          fontWeight: active ? 600 : 400,
                        }}
                        onClick={() => switchModule(m)}
                      >
                        {m.icon}
                        <span>{m.title}</span>
                      </button>
                    );
                  })}
                </div>
                <Space size={16} align="center">
                  <Space size={6} align="center" data-devcheck-ignore="true">
                    <span data-token-styled="true" style={{ fontSize: 12, color: token.colorTextSecondary }}>
                      数据状态
                    </span>
                    <Select
                      size="small"
                      aria-label="数据状态"
                      value={dataState}
                      onChange={setDataState}
                      options={DATA_STATE_OPTIONS}
                      style={{ width: 82 }}
                    />
                  </Space>
                  <Dropdown menu={roleMenu} trigger={['click']}>
                    <Space className="user-info" style={{ cursor: 'pointer' }}>
                      <Avatar
                        size="small"
                        data-token-styled="true"
                        style={{ background: token.colorPrimary }}
                      >
                        {role.name.charAt(0)}
                      </Avatar>
                      <span>{role.name}</span>
                    </Space>
                  </Dropdown>
                </Space>
              </Header>
              <Sider
                theme="light"
                width={240}
                data-token-styled="true"
                style={{
                  position: 'fixed',
                  top: 56,
                  left: 0,
                  bottom: 0,
                  overflowY: 'auto',
                  background: token.colorBgContainer,
                  borderRight: `1px solid ${token.colorBorderSecondary}`,
                  zIndex: 90,
                }}
              >
                <Menu
                  mode="inline"
                  selectedKeys={[path]}
                  defaultOpenKeys={Object.keys(groupIcons)}
                  items={menuItems}
                  onClick={({ key }) => navigate(key)}
                  style={{ borderInlineEnd: 'none', background: 'transparent', height: '100%' }}
                />
              </Sider>
              <div
                className="page-tabs-bar"
                data-token-styled="true"
                style={{
                  position: 'fixed',
                  top: 56,
                  left: 240,
                  right: 0,
                  zIndex: 95,
                  background: token.colorBgContainer,
                  borderBottom: `1px solid ${token.colorBorderSecondary}`,
                }}
              >
                <Tabs
                  type="editable-card"
                  hideAdd
                  size="small"
                  activeKey={path}
                  onChange={navigate}
                  onEdit={(key, action) => {
                    if (action === 'remove') closeTab(key);
                  }}
                  items={tabs.map((t) => ({ key: t.key, label: t.title, closable: t.key !== '/' }))}
                />
              </div>
              <Content
                className="content-wrap"
                data-token-styled="true"
                style={{ background: token.colorBgLayout }}
              >
                <div
                  className="page-content"
                  data-page={activeRoute.title}
                  data-primary={isPrimaryPage ? 'true' : 'false'}
                >
                  <Page query={query} {...(activeRoute.placeholder ? { placeholder: activeRoute.placeholder } : {})} />
                </div>
              </Content>
            </Layout>
          </ShellContext.Provider>
        </WorkflowContext.Provider>
      </DataStateContext.Provider>
    </RoleContext.Provider>
  );
}
