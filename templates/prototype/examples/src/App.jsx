import { useCallback, useEffect, useMemo, useState } from 'react';
import AppSidebar from './components/layout/app-sidebar.jsx';
import AppHeader from './components/layout/app-header.jsx';
import WorkspaceTabs from './components/layout/workspace-tabs.jsx';
import { ROLES, canAccessRoute, canSeeMenu } from './shared/role.jsx';
import { navigate, setLeaveChecker, useHashRoute } from './shared/useHashRoute.js';
import { capTabs, createTab, loadTabs, saveTabs, tabKey } from './shared/tabs.js';
import { RoleContext, ShellContext, WorkflowContext, useFeedback } from './shared/ui/index.jsx';
import { RoleSetterContext } from './shared/role.jsx';
import { ConfirmHost } from './shared/ui/business.jsx';
import { Toaster } from './shared/ui/primitives/sonner.jsx';
import { SidebarProvider, SidebarTrigger } from './shared/ui/primitives/sidebar.jsx';
import Forbidden from './shared/Forbidden.jsx';
import NotFound from './shared/NotFound.jsx';
import projectConfig from './project.config.js';
import defaultRoutes from './routes.jsx';
import { workflows } from './workflow.js';

export default function App({ routes = defaultRoutes }) {
  const findRoute = useCallback(
    (path) => routes.find((route) => route.path === path) || routes.find((route) => route.path === '*'),
    [routes],
  );
  const findHomeRoute = useCallback(
    (role) => {
      const pinned = routes.find((route) => route.pinned && canSeeMenu(role, route));
      if (pinned) return pinned;
      return routes.find((route) => route.menu && route.path !== '*' && canSeeMenu(role, route)) || null;
    },
    [routes],
  );
  const { path, search } = useHashRoute();
  const [role, setRole] = useState(ROLES[0]);
  const [tabs, setTabs] = useState(() => loadTabs());
  const [leaveMessage, setLeaveMessage] = useState(null);
  const feedback = useFeedback();

  const homeRoute = findHomeRoute(role);
  const homePath = homeRoute ? homeRoute.path : '/';
  const matched = findRoute(path);
  const accessible = matched && matched.path !== '*' && canAccessRoute(role, matched);
  const activeRoute = accessible
    ? matched
    : matched?.path === '*'
      ? matched
      : matched
        ? { path: matched.path, title: '无权访问', component: Forbidden, menu: false }
        : { path: '*', title: '页面不存在', component: NotFound, menu: false };
  const blockedRoute = Boolean(matched && matched.path !== '*' && !accessible);
  const activeKey = tabKey(activeRoute.path);

  // 未登记的根路径跳到首页
  useEffect(() => {
    if (path === '/' && homeRoute && homeRoute.path !== '/') navigate(homeRoute.path, { force: true });
  }, [path, homeRoute]);

  useEffect(() => saveTabs(tabs), [tabs]);

  useEffect(() => {
    setLeaveChecker(() =>
      Promise.resolve(window.confirm(leaveMessage || '当前页面有未保存的修改，确定放弃并离开吗？')),
    );
  }, [leaveMessage]);

  useEffect(() => {
    const home = findHomeRoute(role);
    setTabs((prev) => {
      const next = prev.filter((tab) => {
        const route = findRoute(tab.path);
        return route && route.path !== '*' && canAccessRoute(role, route);
      });
      if (home && !next.some((tab) => tab.key === home.path)) next.unshift(createTab(home));
      if (!blockedRoute && activeRoute && activeRoute.path !== '*' && !next.some((tab) => tab.key === activeKey)) {
        next.push(createTab(activeRoute, search));
      } else if (!blockedRoute && activeRoute && activeRoute.path !== '*') {
        const index = next.findIndex((tab) => tab.key === activeKey);
        const existing = next[index];
        // 同路由换 query 时必须换掉 tab 对象，否则 setTabs 拿到同一个 prev 会跳过重渲染，
        // Page 的 search 永远停在旧值。只有换新对象才会把新 search 传给页面。
        if (existing && existing.search !== (search || '')) next[index] = { ...existing, search: search || '' };
      }
      const capped = capTabs(next, activeKey);
      const unchanged =
        capped.length === prev.length &&
        capped.every((tab, index) => tab.key === prev[index].key && tab.search === prev[index].search);
      return unchanged ? prev : capped;
    });
  }, [activeKey, activeRoute, blockedRoute, role, search, findRoute, findHomeRoute]);

  useEffect(() => {
    document.title = projectConfig.name;
  }, []);

  const handleNavigate = useCallback((nextPath) => navigate(nextPath, { force: true }), []);

  const handleCloseTab = useCallback(
    (tab) => {
      setTabs((prev) => {
        const index = prev.findIndex((item) => item.key === tab.key);
        const next = prev.filter((item) => item.key !== tab.key);
        if (tab.key === activeKey) {
          const fallback = next[index] || next[index - 1] || next[0];
          if (fallback) navigate(fallback.path, { force: true });
        }
        return next;
      });
    },
    [activeKey],
  );

  const shellValue = useMemo(
    () => ({
      isPrimaryPage: Boolean(activeRoute?.menu),
      route: activeRoute,
      projectConfig,
      navigate: handleNavigate,
      homePath,
      registerLeaveGuard: (fn) => setLeaveMessage(fn ? fn() : null),
      setRole,
    }),
    [activeRoute, homePath, handleNavigate],
  );

  return (
    <RoleContext.Provider value={role}>
      <RoleSetterContext.Provider value={setRole}>
        <WorkflowContext.Provider value={workflows}>
          <ShellContext.Provider value={shellValue}>
            <SidebarProvider>
              <AppSidebar role={role} activePath={path} onNavigate={handleNavigate} projectConfig={projectConfig} />
              <div className="flex min-h-screen min-w-0 flex-1 flex-col">
                <AppHeader
                  role={role}
                  setRole={setRole}
                  activePath={path}
                  onNavigate={handleNavigate}
                  sidebarTrigger={<SidebarTrigger className="md:size-8" />}
                />
                <WorkspaceTabs
                  tabs={tabs}
                  activeKey={activeKey}
                  onSelect={(tab) => navigate(tab.search ? `${tab.path}?${tab.search}` : tab.path, { force: true })}
                  onClose={handleCloseTab}
                />
                <main className="min-w-0 flex-1 px-4 pb-10 pt-4 md:px-6 md:pt-6">
                  {activeRoute.path === '*' ? (
                    <div className="proto-page-enter" data-page={activeRoute.title} data-primary="false">
                      <NotFound />
                    </div>
                  ) : null}
                  {blockedRoute ? (
                    <div className="proto-page-enter" data-page="无权访问" data-primary="false">
                      <Forbidden />
                    </div>
                  ) : null}
                  {tabs.map((tab) => {
                    const route = findRoute(tab.path);
                    const Page = route?.component;
                    if (!Page) return null;
                    const active = tab.key === activeKey;
                    return (
                      <div
                        key={tab.key}
                        hidden={!active}
                        className="proto-page-enter"
                        {...(active && !blockedRoute
                          ? { 'data-page': tab.title, 'data-primary': route.menu ? 'true' : 'false' }
                          : { 'data-page-inactive': tab.title })}
                      >
                        {active ? (
                          <Page search={tab.search} />
                        ) : (
                          <PageLazyMount Page={Page} search={tab.search} />
                        )}
                      </div>
                    );
                  })}
                  {tabs.length === 0 ? <div className="p-10 text-center text-[13px] text-muted-foreground">正在加载工作台…</div> : null}
                </main>
              </div>
            </SidebarProvider>
            <ConfirmHost />
            <Toaster position="top-center" richColors closeButton />
          </ShellContext.Provider>
        </WorkflowContext.Provider>
      </RoleSetterContext.Provider>
    </RoleContext.Provider>
  );
}

function PageLazyMount({ Page, search, ...rest }) {
  const [mounted, setMounted] = useState(false);
  useEffect(() => setMounted(true), []);
  if (!mounted) return null;
  return <Page search={search} {...rest} />;
}
