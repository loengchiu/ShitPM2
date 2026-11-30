import { X } from 'lucide-react';
import { cn } from '../../shared/ui/lib/utils.js';

export default function WorkspaceTabs({ tabs, activeKey, onSelect, onClose }) {
  return (
    <div className="workspace-tabs flex h-10 shrink-0 items-stretch gap-1 overflow-x-auto bg-background px-4">
      {tabs.map((tab) => {
        const active = tab.key === activeKey;
        return (
          <div
            key={tab.key}
            className={cn(
              'group -mb-px flex shrink-0 items-center gap-1.5 border-b-2 px-3 text-[13px] transition-colors',
              active
                ? 'border-foreground font-medium text-foreground'
                : 'border-transparent text-muted-foreground hover:text-foreground',
            )}
          >
            <button
              type="button"
              onClick={() => onSelect(tab)}
              className="max-w-[180px] cursor-pointer truncate"
              title={tab.title}
              data-tab-path={tab.path}
            >
              {tab.title}
            </button>
            {tab.pinned ? null : (
              <button
                type="button"
                aria-label="关闭页签"
                onClick={(event) => {
                  event.stopPropagation();
                  onClose(tab);
                }}
                className={cn(
                  'flex h-4 w-4 cursor-pointer items-center justify-center rounded-sm text-muted-foreground hover:bg-muted hover:text-foreground',
                  active ? 'opacity-100' : 'opacity-0 group-hover:opacity-100',
                )}
              >
                <X size={12} />
              </button>
            )}
          </div>
        );
      })}
    </div>
  );
}
