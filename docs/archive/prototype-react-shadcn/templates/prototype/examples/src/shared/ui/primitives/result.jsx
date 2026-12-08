import { CircleAlert, CircleCheck, CircleX } from 'lucide-react';
import { cn } from '../lib/utils.js';

const RESULT_META = {
  success: { icon: CircleCheck, tone: 'text-[var(--status-success)]' },
  error: { icon: CircleX, tone: 'text-destructive' },
  warning: { icon: CircleAlert, tone: 'text-[var(--status-warning)]' },
  info: { icon: CircleAlert, tone: 'text-[var(--status-info)]' },
};

export function Result({ status = 'info', title, description, extra, className, ...props }) {
  const meta = RESULT_META[status] || null;
  const Icon = meta?.icon || CircleAlert;
  return (
    <div
      data-result={status}
      className={cn('flex flex-col items-center justify-center gap-3 px-6 py-16 text-center', className)}
      {...props}
    >
      <Icon size={44} className={cn('shrink-0', meta?.tone || 'text-muted-foreground')} />
      {title ? <h2 className="text-[20px] font-semibold leading-tight">{title}</h2> : null}
      {description ? <p className="max-w-[420px] text-[13px] text-muted-foreground">{description}</p> : null}
      {extra ? <div className="mt-2 flex flex-wrap items-center justify-center gap-2">{extra}</div> : null}
    </div>
  );
}

export default Result;
