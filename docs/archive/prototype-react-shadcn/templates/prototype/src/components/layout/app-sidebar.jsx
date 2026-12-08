import { useEffect, useMemo, useState } from 'react';
import { ChevronRight } from 'lucide-react';
import { cn } from '../../shared/ui/lib/utils.js';
import { canSeeMenu } from '../../shared/role.jsx';
import appRoutes from '../../routes.jsx';
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from '../../shared/ui/primitives/collapsible.jsx';
import {
  Sidebar,
  SidebarContent,
  SidebarGroup,
  SidebarGroupContent,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  SidebarMenuSub,
  SidebarMenuSubButton,
  SidebarMenuSubItem,
  SidebarRail,
} from '../../shared/ui/primitives/sidebar.jsx';

function buildTree(routes, role) {
  const visible = routes.filter((route) => route.menu && route.path !== '*' && canSeeMenu(role, route));
  const childrenOf = (parentPath) =>
    visible.filter((route) => route.parent === parentPath).map((route) => ({ route, children: childrenOf(route.path) }));

  const top = visible.filter((route) => !route.parent && !route.module).map((route) => ({ route, children: childrenOf(route.path) }));
  const modules = [];
  visible
    .filter((route) => !route.parent && route.module)
    .forEach((route) => {
      let item = modules.find((entry) => entry.key === route.module);
      if (!item) {
        item = { key: route.module, title: route.module, children: [] };
        modules.push(item);
      }
      item.children.push({ route, children: childrenOf(route.path) });
    });
  return top.concat(modules);
}

function nodeKey(node) {
  return node.route ? node.route.path : `module:${node.key}`;
}

function findAncestors(nodes, target, trail = []) {
  for (const node of nodes) {
    const key = nodeKey(node);
    if (node.route && node.route.path === target) return trail;
    const found = findAncestors(node.children, target, trail.concat(key));
    if (found !== null) return found;
  }
  return null;
}

function NavChildren({ children, activePath, openKeys, onToggle, onNavigate }) {
  return (
    <SidebarMenuSub>
      {children.map((child, index) =>
        child.route ? (
          <SidebarMenuSubItem key={child.route.path}>
            <SidebarMenuSubButton
              asChild
              isActive={activePath === child.route.path}
              className="cursor-pointer"
            >
              <button
                type="button"
                title={child.route.title}
                data-nav-path={child.route.path}
                onClick={() => onNavigate(child.route.path)}
              >
                {child.route.icon ? <child.route.icon /> : null}
                <span>{child.route.title}</span>
              </button>
            </SidebarMenuSubButton>
            {child.children.length > 0 ? (
              <NavChildren
                children={child.children}
                activePath={activePath}
                openKeys={openKeys}
                onToggle={onToggle}
                onNavigate={onNavigate}
              />
            ) : null}
          </SidebarMenuSubItem>
        ) : (
          <SidebarMenuSubItem key={`${child.key}-${index}`}>
            <Collapsible open={openKeys.includes(`module:${child.key}`)} onOpenChange={() => onToggle(`module:${child.key}`)}>
              <CollapsibleTrigger asChild>
                <SidebarMenuSubButton asChild>
                  <button type="button" title={child.title}>
                    <span>{child.title}</span>
                    <ChevronRight className="ml-auto transition-transform data-[state=open]:rotate-90" />
                  </button>
                </SidebarMenuSubButton>
              </CollapsibleTrigger>
              <CollapsibleContent>
                <NavChildren
                  children={child.children}
                  activePath={activePath}
                  openKeys={openKeys}
                  onToggle={onToggle}
                  onNavigate={onNavigate}
                />
              </CollapsibleContent>
            </Collapsible>
          </SidebarMenuSubItem>
        ),
      )}
    </SidebarMenuSub>
  );
}

function NavItem({ node, activePath, openKeys, onToggle, onNavigate, level = 0 }) {
  if (!node.route) {
    const key = `module:${node.key}`;
    const open = openKeys.includes(key);
    return (
      <SidebarMenuItem>
        <Collapsible open={open} onOpenChange={() => onToggle(key)}>
          <CollapsibleTrigger asChild>
            <SidebarMenuButton tooltip={node.title} className="cursor-pointer">
              <span className="flex-1 truncate text-left">{node.title}</span>
              <ChevronRight
                className={cn('ml-auto size-4 shrink-0 transition-transform', open ? 'rotate-90' : '')}
              />
            </SidebarMenuButton>
          </CollapsibleTrigger>
          <CollapsibleContent>
            <NavChildren
              children={node.children}
              activePath={activePath}
              openKeys={openKeys}
              onToggle={onToggle}
              onNavigate={onNavigate}
            />
          </CollapsibleContent>
        </Collapsible>
      </SidebarMenuItem>
    );
  }

  const { route, children } = node;
  const active = activePath === route.path;
  const key = route.path;
  const open = openKeys.includes(key);
  const Icon = route.icon;

  if (children.length === 0) {
    return (
      <SidebarMenuItem>
        <SidebarMenuButton
          asChild
          isActive={active}
          tooltip={route.title}
          className="cursor-pointer"
        >
          <button type="button" data-nav-path={route.path} onClick={() => onNavigate(route.path)}>
            {Icon ? <Icon /> : null}
            <span>{route.title}</span>
          </button>
        </SidebarMenuButton>
      </SidebarMenuItem>
    );
  }

  return (
    <SidebarMenuItem>
      <Collapsible open={open} onOpenChange={() => onToggle(key)}>
        <CollapsibleTrigger asChild>
          <SidebarMenuButton tooltip={route.title} isActive={active} className="cursor-pointer">
            {Icon ? <Icon /> : null}
            <span className="flex-1 truncate text-left">{route.title}</span>
            <ChevronRight className={cn('ml-auto size-4 shrink-0 transition-transform', open ? 'rotate-90' : '')} />
          </SidebarMenuButton>
        </CollapsibleTrigger>
        <CollapsibleContent>
          <NavChildren
            children={children}
            activePath={activePath}
            openKeys={openKeys}
            onToggle={onToggle}
            onNavigate={onNavigate}
          />
        </CollapsibleContent>
      </Collapsible>
    </SidebarMenuItem>
  );
}

export default function AppSidebar({ role, activePath, onNavigate, projectConfig }) {
  const tree = useMemo(() => buildTree(appRoutes, role), [role]);
  const [openKeys, setOpenKeys] = useState(() => tree.map(nodeKey));

  useEffect(() => {
    const ancestors = findAncestors(tree, activePath) || [];
    setOpenKeys((prev) => {
      const next = Array.from(new Set(prev.concat(ancestors)));
      return next.length === prev.length ? prev : next;
    });
  }, [activePath, tree]);

  const toggleOpen = (key) =>
    setOpenKeys((prev) => (prev.includes(key) ? prev.filter((item) => item !== key) : prev.concat(key)));

  return (
    <Sidebar collapsible="icon">
      <SidebarHeader>
        <div className="flex min-w-0 items-center gap-2 px-1 py-1 group-data-[collapsible=icon]:justify-center">
          <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md bg-primary text-[13px] font-semibold text-primary-foreground">
            {((projectConfig && (projectConfig.shortName || projectConfig.name)) || '项').slice(0, 1)}
          </div>
          <div className="min-w-0 group-data-[collapsible=icon]:hidden">
            <span className="block truncate text-[14px] font-semibold leading-tight">
              {projectConfig ? projectConfig.shortName || projectConfig.name : ''}
            </span>
          </div>
        </div>
      </SidebarHeader>
      <SidebarContent>
        <SidebarGroup>
          <SidebarGroupContent>
            <SidebarMenu aria-label="主导航">
              {tree.map((node) => (
                <NavItem
                  key={nodeKey(node)}
                  node={node}
                  activePath={activePath}
                  openKeys={openKeys}
                  onToggle={toggleOpen}
                  onNavigate={onNavigate}
                />
              ))}
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>
      </SidebarContent>
      <SidebarRail />
    </Sidebar>
  );
}
