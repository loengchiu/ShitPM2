import { useMemo, useState } from 'react';
import { ChevronDown, Home, UserRound } from 'lucide-react';
import { Button } from '../../shared/ui/primitives/button.jsx';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '../../shared/ui/primitives/dropdown-menu.jsx';
import { ROLES, canSeeMenu } from '../../shared/role.jsx';
import projectConfig from '../../project.config.js';
import appRoutes from '../../routes.jsx';

export default function AppHeader({ role, setRole, activePath, onNavigate, sidebarTrigger }) {
  const routes = appRoutes;
  const [keyword, setKeyword] = useState('');
  const menuRoutes = useMemo(
    () => routes.filter((route) => route.menu && route.path !== '*' && canSeeMenu(role, route)),
    [routes, role],
  );
  const matches = keyword.trim()
    ? menuRoutes.filter((route) => route.title.includes(keyword.trim()) || (route.module || '').includes(keyword.trim())).slice(0, 6)
    : [];

  return (
    <header className="app-shell-header sticky top-0 z-30 flex h-14 shrink-0 items-center gap-3 border-b border-border bg-background px-4">
      <div className="flex min-w-0 items-center gap-2">
        {sidebarTrigger || null}
        <div className="hidden min-w-0 flex-col md:flex">
          <span className="truncate text-[14px] font-semibold leading-tight">{projectConfig.shortName || projectConfig.name}</span>
          <span className="truncate text-[12px] text-muted-foreground">{projectConfig.name}</span>
        </div>
      </div>
      <div className="relative ml-auto w-full max-w-[280px]">
        <input
          aria-label="搜索页面"
          value={keyword}
          onChange={(event) => setKeyword(event.target.value)}
          placeholder="搜索页面"
          className="h-9 w-full rounded-md border border-input bg-background px-3 text-[13px] shadow-xs outline-none focus:ring-1 focus:ring-ring"
        />
        {matches.length > 0 ? (
          <div className="absolute left-0 top-11 z-50 w-full overflow-hidden rounded-md border border-border bg-popover p-1 shadow-md">
            {matches.map((route) => (
              <button
                key={route.path}
                type="button"
                onClick={() => {
                  setKeyword('');
                  onNavigate(route.path);
                }}
                className="flex w-full items-center gap-2 rounded-sm px-2.5 py-2 text-left text-[13px] hover:bg-accent"
              >
                <Home size={14} className="text-muted-foreground" />
                <span className="flex-1 truncate">{route.title}</span>
                <span className="text-[12px] text-muted-foreground">{route.module || ''}</span>
              </button>
            ))}
          </div>
        ) : null}
      </div>
      <div className="flex shrink-0 items-center gap-1">
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <button
              type="button"
              data-role-switch={role.name}
              className="flex h-9 cursor-pointer items-center gap-1.5 rounded-md border border-border px-2.5 text-[13px] hover:bg-accent"
            >
              <UserRound size={15} className="text-muted-foreground" />
              <span className="hidden sm:inline" data-field="当前角色">
                {role.name}
              </span>
              <ChevronDown size={13} className="text-muted-foreground" />
            </button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-[210px]">
            <DropdownMenuLabel>切换角色查看权限差异</DropdownMenuLabel>
            <DropdownMenuSeparator />
            {ROLES.map((item) => (
              <DropdownMenuItem key={item.key} data-role-option={item.key} onSelect={() => setRole(item)}>
                <span className="flex-1">{item.name}</span>
                {item.key === role.key ? <span className="text-primary">✓</span> : null}
              </DropdownMenuItem>
            ))}
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
      <span className="sr-only" data-page-path={activePath} />
    </header>
  );
}
