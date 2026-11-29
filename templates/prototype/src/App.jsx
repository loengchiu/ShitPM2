import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import {
  App as AntdApp,
  Avatar,
  Breadcrumb,
  Button,
  Card,
  Dropdown,
  Layout,
  Menu,
  Result,
  Space,
  Tabs,
  theme,
} from 'antd';
import { routes, groupIcons, moduleIcons } from './routes.jsx';
import { confirmLeave, navigate, setLeaveChecker, useHashRoute } from './shared/useHashRoute.js';
import { ROLES, canAccessRoute, canSeeMenu } from './shared/role.jsx';
import projectConfig from './project.config.js';
import workflows from './workflow.js';
import { RoleContext, ShellContext, WorkflowContext } from './shared/ui';
import { shell } from './theme/vben.js';

const { Header, Sider, Content } = Layout;

const moduleList = [];
routes.forEach((r) => {
  if (r.menu && r.module && !moduleList.some((m) => m.key === r.module)) {
    moduleList.push({ key: r.module, title: r.module, icon: moduleIcons[r.module] });
  }
});

const HOME_ROUTE = routes.find((r) => r.path === '/' && r.menu);

// 模块与分组收进侧栏一棵菜单（模块 → 分组 → 页面），顶栏不再承担模块切换
function buildSidebarItems(role) {
  const items = [];
  routes
    .filter((r) => r.menu && !r.module && canSeeMenu(role, r))
    .forEach((r) => items.push({ key: r.path, label: r.title, icon: r.icon }));
  moduleList.forEach((m) => {
    const moduleRoutes = routes.filter((r) => r.menu && r.module === m.key && canSeeMenu(role, r));
    if (moduleRoutes.length === 0) return;
    const children = [];
    moduleRoutes.forEach((r) => {
      if (r.group) {
        const groupKey = `${m.key}/${r.group}`;
        let sub = children.find((item) => item.key === groupKey);
        if (!sub) {
          sub = { key: groupKey, label: r.group, icon: groupIcons[r.group], children: [] };
          children.push(sub);
        }
        sub.children.push({ key: r.path, label: r.title, icon: r.icon });
      } else {
        children.push({ key: r.path, label: r.title, icon: r.icon });
      }
    });
    items.push({ key: `module:${m.key}`, label: m.title, icon: moduleIcons[m.key], children });
  });
  return items;
}

export default function App() {
  const { token } = theme.useToken();
  const { modal } = AntdApp.useApp();
  const { path, query } = useHashRoute(routes);
  const [role, setRole] = useState(ROLES[0]);
  const [tabs, setTabs] = useState(() =>
    HOME_ROUTE ? [{ key: '/', title: HOME_ROUTE.title, pinned: Boolean(HOME_ROUTE.pinned) }] : [],
  );
  const leaveMessageRef = useRef(null);

  const registerLeaveGuard = useCallback((getter) => {
    leaveMessageRef.current = typeof getter === 'function' ? getter : null;
  }, []);

  const confirmDiscard = useCallback(() => {
    if (typeof leaveMessageRef.current !== 'function') return Promise.resolve(true);
    const msg = leaveMessageRef.current();
    if (!msg) return Promise.resolve(true);
    return new Promise((resolve) => {
      modal.confirm({
        title: '确认离开当前页面？',
        content: typeof msg === 'string' ? msg : '当前页面有未保存的修改，确定放弃并离开吗？',
        okText: '放弃并离开',
        cancelText: '继续编辑',
        okButtonProps: { danger: true },
        onOk: () => resolve(true),
        onCancel: () => resolve(false),
      });
    });
  }, [modal]);

  useEffect(() => {
    setLeaveChecker(confirmDiscard);
    return () => setLeaveChecker(null);
  }, [confirmDiscard]);

  const visibleModules = useMemo(
    () => moduleList.filter((m) => routes.some((r) => r.menu && r.module === m.key && canAccessRoute(role, r))),
    [role],
  );

  const firstAccessibleRoute = useMemo(
    () =>
      routes.find((r) => r.menu && canAccessRoute(role, r)) ||
      routes.find((r) => r.path !== '*' && canAccessRoute(role, r)) ||
      null,
    [role],
  );
  const homePath = firstAccessibleRoute ? firstAccessibleRoute.path : '/';

  const activeRoute = useMemo(
    () => routes.find((r) => r.path === path) || routes.find((r) => r.path === '*'),
    [path],
  );

  const isPrimaryPage = Boolean(activeRoute && activeRoute.menu);
  const isForbidden = Boolean(activeRoute && activeRoute.path !== '*' && !canAccessRoute(role, activeRoute));

  useEffect(() => {
    if (path === '/' && !HOME_ROUTE && firstAccessibleRoute && firstAccessibleRoute.path !== '/') {
      navigate(firstAccessibleRoute.path, { force: true });
    }
  }, [path, firstAccessibleRoute]);

  useEffect(() => {
    if (
      activeRoute &&
      activeRoute.path !== '*' &&
      activeRoute.menu &&
      canAccessRoute(role, activeRoute)
    ) {
      setTabs((prev) => {
        if (prev.some((t) => t.key === path)) return prev;
        return [...prev, { key: path, title: activeRoute.title, pinned: Boolean(activeRoute.pinned) }];
      });
    }
  }, [path, activeRoute, role]);

  const sidebarItems = useMemo(() => buildSidebarItems(role), [role]);

  // 当前路由所在的模块与分组保持展开；首页等无模块页面默认展开第一个可见模块
  const routeOpenKeys = useMemo(() => {
    const keys = [];
    if (activeRoute?.module) {
      keys.push(`module:${activeRoute.module}`);
      if (activeRoute.group) keys.push(`${activeRoute.module}/${activeRoute.group}`);
    } else if (visibleModules[0]) {
      keys.push(`module:${visibleModules[0].key}`);
    }
    return keys;
  }, [activeRoute, visibleModules]);

  const [openKeys, setOpenKeys] = useState(routeOpenKeys);
  useEffect(() => {
    setOpenKeys((prev) => [...new Set([...prev, ...routeOpenKeys])]);
  }, [routeOpenKeys]);

  const breadcrumbItems = useMemo(() => {
    const items = [];
    if (activeRoute?.module) items.push({ title: activeRoute.module });
    if (activeRoute?.group) items.push({ title: activeRoute.group });
    if (activeRoute) items.push({ title: activeRoute.title });
    return items;
  }, [activeRoute]);

  const closeTab = async (key) => {
    const target = tabs.find((t) => t.key === key);
    if (target?.pinned || tabs.length <= 1) return;
    if (key === path) {
      const ok = await confirmLeave();
      if (!ok) return;
    }
    const idx = tabs.findIndex((t) => t.key === key);
    const next = tabs.filter((t) => t.key !== key);
    setTabs(next);
    if (key === path && next.length) {
      const neighbor = next[Math.max(0, idx - 1)];
      navigate(neighbor.key, { force: true });
    }
  };

  const Page = activeRoute.component;

  const roleMenu = {
    items: ROLES.map((r) => ({ key: r.key, label: r.name })),
    selectedKeys: [role.key],
    onClick: async ({ key }) => {
      const found = ROLES.find((r) => r.key === key);
      if (!found || found.key === role.key) return;
      const nextAllowed = tabs.filter((t) => {
        const r = routes.find((item) => item.path === t.key);
        return r && canAccessRoute(found, r);
      });
      const currentAllowed = activeRoute && activeRoute.path !== '*' && canAccessRoute(found, activeRoute);
      const fallbackRoute =
        routes.find((r) => r.menu && canAccessRoute(found, r)) ||
        routes.find((r) => r.path !== '*' && canAccessRoute(found, r));
      if (!currentAllowed) {
        const ok = await confirmLeave();
        if (!ok) return;
      }
      setRole(found);
      if (nextAllowed.length > 0) {
        setTabs(nextAllowed);
      } else if (fallbackRoute) {
        setTabs([{ key: fallbackRoute.path, title: fallbackRoute.title, pinned: Boolean(fallbackRoute.pinned) }]);
      } else {
        setTabs([]);
      }
      if (!currentAllowed) {
        const targetPath = nextAllowed[nextAllowed.length - 1]?.key || fallbackRoute?.path;
        if (targetPath) navigate(targetPath, { force: true });
      }
    },
  };

  const shellContextValue = useMemo(
    () => ({
      isPrimaryPage,
      route: activeRoute,
      projectConfig,
      navigate,
      homePath,
      registerLeaveGuard,
    }),
    [isPrimaryPage, activeRoute, homePath, registerLeaveGuard],
  );

  return (
    <RoleContext.Provider value={role}>
      <WorkflowContext.Provider value={workflows}>
        <ShellContext.Provider value={shellContextValue}>
          <Layout style={{ minHeight: '100vh', background: token.colorBgLayout }}>
            <Sider
              theme="light"
              width={shell.sidebar}
              className="app-sider"
              data-token-styled="true"
              style={{
                position: 'fixed',
                top: 0,
                left: 0,
                bottom: 0,
                overflowY: 'auto',
                background: token.colorBgContainer,
                borderRight: `1px solid ${token.colorBorderSecondary}`,
                zIndex: 100,
              }}
            >
              <div className="brand" data-token-styled="true" style={{ borderBottom: `1px solid ${token.colorBorderSecondary}` }}>
                <img src="./public/logo.png" alt="logo" className="brand-logo" />
                <span>{projectConfig.name}</span>
              </div>
              <Menu
                className="app-menu"
                mode="inline"
                inlineIndent={16}
                selectedKeys={[path]}
                openKeys={openKeys}
                onOpenChange={setOpenKeys}
                items={sidebarItems}
                onClick={({ key }) => {
                  if (key.startsWith('module:') || key.includes('/')) return;
                  navigate(key);
                }}
                style={{ borderInlineEnd: 'none', background: 'transparent' }}
              />
            </Sider>
            <Header
              className="app-header"
              data-token-styled="true"
              style={{
                position: 'fixed',
                right: 0,
                zIndex: 90,
                background: token.colorBgContainer,
                color: token.colorText,
                borderBottom: `1px solid ${token.colorBorderSecondary}`,
              }}
            >
              <div className="header-crumb">
                <Breadcrumb items={breadcrumbItems} />
              </div>
              <Dropdown menu={roleMenu} trigger={['click']}>
                <Space className="user-info" style={{ cursor: 'pointer' }}>
                  <Avatar size="small" data-token-styled="true" style={{ background: token.colorPrimary }}>
                    {role.name.charAt(0)}
                  </Avatar>
                  <span>{role.name}</span>
                </Space>
              </Dropdown>
            </Header>
            <div
              className="page-tabs-bar"
              data-token-styled="true"
              style={{
                position: 'fixed',
                right: 0,
                zIndex: 80,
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
                items={tabs.map((t) => ({
                  key: t.key,
                  label: t.title,
                  closable: !t.pinned && tabs.length > 1,
                }))}
              />
            </div>
            <Content className="content-wrap" data-token-styled="true" style={{ background: token.colorBgLayout }}>
              <div
                className="page-content"
                data-page={activeRoute.title}
                data-primary={isPrimaryPage ? 'true' : 'false'}
              >
                {isForbidden ? (
                  <Card>
                    <Result
                      status="403"
                      title="无权限访问"
                      subTitle={`当前角色「${role.name}」无权访问「${activeRoute.title}」。`}
                      extra={
                        <Button type="primary" data-ignore-anchor="true" onClick={() => navigate(homePath)}>
                          返回首页
                        </Button>
                      }
                    />
                  </Card>
                ) : (
                  <Page query={query} {...(activeRoute.placeholder ? { placeholder: activeRoute.placeholder } : {})} />
                )}
              </div>
            </Content>
          </Layout>
        </ShellContext.Provider>
      </WorkflowContext.Provider>
    </RoleContext.Provider>
  );
}
