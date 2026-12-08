import {
  Children,
  cloneElement,
  isValidElement,
  useCallback,
  useEffect,
  useId,
  useMemo,
  useState,
} from 'react';
import { ArrowLeft, ChevronDown, ChevronUp, Inbox, MoreHorizontal, Search, TrendingDown, TrendingUp } from 'lucide-react';
import { cn } from './lib/utils.js';
import { Button } from './primitives/button.jsx';
import { Badge } from './primitives/badge.jsx';
import { Input } from './primitives/input.jsx';
import { Label } from './primitives/label.jsx';
import { Checkbox } from './primitives/checkbox.jsx';
import { Card } from './primitives/card.jsx';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from './primitives/table.jsx';
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from './primitives/dropdown-menu.jsx';
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from './primitives/alert-dialog.jsx';
import { useRole, useShell, useWorkflows, resolveFlow } from './contexts.jsx';
import { injectOperationAnchors } from './anchors.jsx';
import * as ResizablePrimitive from 'react-resizable-panels';
import projectConfig from '../../project.config.js';

/* ---------------- 确认弹窗（全局，供 useFeedback 与业务组件共用） ---------------- */
const confirmStore = { push: null };

export function ConfirmHost() {
  const [queue, setQueue] = useState([]);
  const push = useCallback((request) => setQueue((prev) => prev.concat(request)), []);
  useEffect(() => {
    confirmStore.push = push;
    return () => {
      confirmStore.push = null;
    };
  }, [push]);

  const current = queue[0];
  const close = (result) => {
    current?.resolve(result);
    setQueue((prev) => prev.slice(1));
  };

  return (
    <AlertDialog open={Boolean(current)} onOpenChange={(open) => !open && close(false)}>
      <AlertDialogContent>
        <AlertDialogHeader>
          <AlertDialogTitle>{current?.title || '确认执行该操作？'}</AlertDialogTitle>
          <AlertDialogDescription>{current?.content}</AlertDialogDescription>
        </AlertDialogHeader>
        <AlertDialogFooter>
          <AlertDialogCancel onClick={() => close(false)}>{current?.cancelText || '取消'}</AlertDialogCancel>
          <AlertDialogAction
            className={current?.danger === false ? undefined : 'bg-destructive text-destructive-foreground hover:bg-destructive/90'}
            onClick={() => close(true)}
            data-operation={current?.okText || '确认'}
          >
            {current?.okText || '确认'}
          </AlertDialogAction>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  );
}

export function confirmDanger(options = {}) {
  const {
    title = '确认执行该操作？',
    content,
    scope,
    okText = '确认',
    cancelText = '取消',
    danger = true,
    onOk,
    onCancel,
  } = options;
  if (!confirmStore.push) {
    console.warn('[规则] confirmDanger 缺少 ConfirmHost');
    return Promise.resolve(false);
  }
  return new Promise((resolve) => {
    confirmStore.push({
      title,
      content: content || scope || '该操作不可撤销，请确认影响范围后继续。',
      okText,
      cancelText,
      danger,
      resolve: (result) => {
        if (result) onOk?.();
        else onCancel?.();
        resolve(result);
      },
    });
  });
}

function shouldConfirmAction(action) {
  if (!action || action.confirm === false) return false;
  return Boolean(action.confirm || action.danger);
}

/* ---------------- 页面标题 ---------------- */
export function PageHeader({ prefix, title, subtitle, onBack, actions, className = '' }) {
  const { isPrimaryPage } = useShell();
  const role = useRole();
  const reactId = useId();
  if (isPrimaryPage) return null;
  const headingId = `page-title-${reactId.replace(/:/g, '')}`;
  const renderedActions = Array.isArray(actions) ? renderActionDescriptors(actions, { role }) : injectOperationAnchors(actions);
  return (
    <header className={cn('page-head mb-5 flex flex-col gap-3 md:flex-row md:items-start md:justify-between', className)}>
      <div className="page-head-main min-w-0">
        {prefix ? <div className="page-prefix mb-1 text-[12px] text-muted-foreground">{prefix}</div> : null}
        <h1 id={headingId} className="page-title text-[20px] font-semibold leading-tight">
          {title}
        </h1>
        {subtitle ? <p className="page-sub mt-1 text-[13px] text-muted-foreground">{subtitle}</p> : null}
      </div>
      <div className="page-head-actions flex shrink-0 flex-wrap items-center gap-2">
        {onBack ? (
          <Button variant="ghost" size="sm" data-operation="返回" onClick={onBack}>
            <ArrowLeft size={14} />
            返回
          </Button>
        ) : null}
        {renderedActions}
      </div>
    </header>
  );
}

/* ---------------- 区块卡片 ---------------- */
export function SectionCard({ title, count, extra, loading = false, children, className = '' }) {
  const role = useRole();
  const renderedExtra = Array.isArray(extra) ? renderActionDescriptors(extra, { role }) : injectOperationAnchors(extra);
  return (
    <section
      className={cn('proto-section-card overflow-hidden rounded-xl border border-border bg-card shadow-sm', className)}
      data-mark-scope={typeof title === 'string' ? title : undefined}
    >
      {title ? (
        <div className="flex items-center justify-between gap-3 px-4 pt-4 pb-2">
          <div className="flex min-w-0 items-center gap-2">
            <h2 className="truncate text-[16px] font-semibold">{title}</h2>
            {count !== undefined && count !== null ? <Badge variant="secondary">{count}</Badge> : null}
          </div>
          {renderedExtra ? <div className="flex shrink-0 items-center gap-2">{renderedExtra}</div> : null}
        </div>
      ) : null}
      <div className={loading ? 'animate-pulse space-y-2 p-4' : 'p-0'}>{children}</div>
    </section>
  );
}

/* ---------------- 指标卡 ---------------- */
export function MetricCard({ title, value, suffix, trend, trendLabel, icon }) {
  const TrendIcon = trend === 'up' ? TrendingUp : trend === 'down' ? TrendingDown : null;
  return (
    <div className="proto-metric-card rounded-xl border border-border bg-card p-4 shadow-sm">
      <div className="proto-metric-card-head flex items-start justify-between">
        <span className="text-[13px] text-muted-foreground">{title}</span>
        {icon ? <span className="proto-icon-badge text-muted-foreground">{icon}</span> : null}
      </div>
      <div className="proto-metric-card-value mt-2 flex items-baseline gap-1 text-[24px] font-semibold leading-none">
        {value}
        {suffix ? <span className="text-[13px] font-normal text-muted-foreground">{suffix}</span> : null}
      </div>
      {trendLabel ? (
        <div
          className={cn(
            'proto-metric-card-trend mt-2 flex items-center gap-1 text-[12px]',
            trend === 'up' ? 'text-[var(--status-success)]' : trend === 'down' ? 'text-destructive' : 'text-muted-foreground',
          )}
        >
          {TrendIcon ? <TrendIcon size={13} /> : null}
          {trendLabel}
        </div>
      ) : null}
    </div>
  );
}

/* ---------------- 操作描述 ---------------- */
function renderActionDescriptors(actions, { role, size = 'sm' } = {}) {
  const visible = (actions || []).filter((a) => !a.roles || !role || a.roles.includes(role.key));
  return visible.map((action, idx) => {
    const opName = (action.operation ?? action.label ?? '').trim();
    const run = () => (typeof action.onClick === 'function' ? action.onClick(action) : undefined);
    const onClick = () => {
      if (shouldConfirmAction(action)) {
        const cfg = typeof action.confirm === 'object' && action.confirm ? action.confirm : {};
        confirmDanger({
          title: cfg.title || `确认${action.label}？`,
          content: cfg.content || cfg.scope || `确认执行「${action.label}」？`,
          okText: cfg.okText || action.label,
          onOk: run,
        });
        return;
      }
      run();
    };
    return (
      <Button
        key={action.key || opName || idx}
        size={action.size || size}
        variant={action.danger ? 'destructive' : action.primary || action.type === 'primary' ? 'default' : 'outline'}
        disabled={Boolean(action.disabled) || Boolean(action.disabledReason)}
        title={action.disabledReason || undefined}
        data-operation={opName}
        onClick={onClick}
      >
        {action.icon}
        {action.label}
      </Button>
    );
  });
}

/* ---------------- 工具栏 ---------------- */
export function Toolbar({
  children,
  actions,
  onSearch,
  onReset,
  searchText = '查询',
  resetText = '重置',
  primary = false,
  className = '',
  title = '筛选条件',
}) {
  const role = useRole();
  const renderedActions = Array.isArray(actions) ? renderActionDescriptors(actions, { role }) : injectOperationAnchors(actions);
  const hasQueryButtons = typeof onSearch === 'function' || typeof onReset === 'function';
  return (
    <div
      className={cn('proto-toolbar flex flex-wrap items-center justify-between gap-3', className)}
      data-mark-scope={title}
    >
      <div className="proto-toolbar-main flex flex-wrap items-center gap-2">
        {children}
        {hasQueryButtons ? (
          <div className="proto-toolbar-inline-actions flex items-center gap-2">
            {typeof onReset === 'function' ? (
              <Button variant="outline" size="sm" data-operation={resetText} onClick={onReset}>
                {resetText}
              </Button>
            ) : null}
            {typeof onSearch === 'function' ? (
              <Button variant={primary ? 'default' : 'outline'} size="sm" data-operation={searchText} onClick={onSearch}>
                <Search size={14} />
                {searchText}
              </Button>
            ) : null}
          </div>
        ) : null}
      </div>
      {renderedActions && renderedActions.length > 0 ? (
        <div className="proto-toolbar-actions flex flex-wrap items-center gap-2">{renderedActions}</div>
      ) : null}
    </div>
  );
}

/* ---------------- 表单字段（Form.Item 外部锚点） ---------------- */
function FieldShell({ fieldName, label, children, error, errorId, fieldId }) {
  return (
    <div className="flex flex-col gap-1.5">
      {label !== undefined ? (
        <Label htmlFor={fieldId} className="text-[13px] font-medium text-muted-foreground">
          <span data-field={fieldName}>{label}</span>
        </Label>
      ) : null}
      <div className="proto-field-control" data-field={fieldName}>
        {children}
      </div>
      {error ? (
        <p id={errorId} className="text-[12px] text-destructive" role="alert">
          {error}
        </p>
      ) : null}
    </div>
  );
}

/* ---------------- 查询卡 ---------------- */
export function QueryCard({
  form,
  items,
  children,
  defaultCollapsed = true,
  visibleCount = 3,
  initialValues,
  onSearch,
  onReset,
  primary = false,
  className = '',
  title = '查询条件',
}) {
  const [collapsed, setCollapsed] = useState(defaultCollapsed);
  const [values, setValues] = useState(initialValues || {});
  const list = useMemo(() => {
    if (Array.isArray(items)) return items;
    const flat = [];
    Children.forEach(children, (node) => {
      if (isValidElement(node) && node.props?.children) {
        Children.forEach(node.props.children, (inner) => flat.push(inner));
      } else flat.push(node);
    });
    return flat;
  }, [items, children]);

  const entries = list
    .map((node, index) => {
      if (Array.isArray(items)) {
        const descriptor = node || {};
        const name = descriptor.name ?? `field-${index}`;
        const field =
          descriptor.field !== undefined
            ? String(descriptor.field)
            : typeof descriptor.label === 'string'
              ? descriptor.label
              : '';
        return { node: null, name, field, props: descriptor };
      }
      if (!isValidElement(node)) return null;
      const props = node.props || {};
      const name = props.name ?? `field-${index}`;
      const field = props.field !== undefined ? String(props.field) : typeof props.label === 'string' ? props.label : '';
      return { node, name, field, props };
    })
    .filter(Boolean);

  const canCollapse = entries.length > visibleCount;
  const shown = collapsed ? entries.slice(0, visibleCount) : entries;

  const emit = (next) => {
    setValues(next);
    form?.setFieldsValue?.(next);
  };

  const handleSearch = () => onSearch?.(values);
  const handleReset = () => {
    const next = initialValues || {};
    setValues(next);
    form?.resetFields?.();
    onReset?.(next);
  };

  return (
    <section
      className={cn('proto-query-card rounded-xl border border-border bg-card p-4 shadow-sm', className)}
      data-mark-scope={title}
    >
      <div className="proto-query-fields grid grid-cols-1 gap-x-4 gap-y-3 md:grid-cols-2 xl:grid-cols-4">
        {shown.map(({ node, name, field, props }) => {
          const id = `query-${name}`;
          const handleChange = (event) =>
            emit({ ...values, [name]: event?.target ? event.target.value : event });
          const control =
            typeof props.render === 'function'
              ? props.render({ value: values[name] ?? '', onChange: handleChange })
              : isValidElement(node)
                ? cloneElement(node, { id, value: values[name] ?? '', onChange: handleChange })
                : node;
          return (
            <FieldShell key={name} fieldName={field} label={props.label} fieldId={id}>
              {control}
            </FieldShell>
          );
        })}
      </div>
      <div className="proto-query-actions mt-3 flex items-center justify-end gap-2">
        {canCollapse ? (
          <Button variant="link" size="sm" data-ignore-anchor="true" onClick={() => setCollapsed((prev) => !prev)}>
            {collapsed ? <ChevronDown size={14} /> : <ChevronUp size={14} />}
            {collapsed ? '展开' : '收起'}
          </Button>
        ) : null}
        <Button variant="outline" size="sm" data-operation="重置" onClick={handleReset}>
          重置
        </Button>
        <Button variant={primary ? 'default' : 'outline'} size="sm" data-operation="查询" onClick={handleSearch}>
          <Search size={14} />
          查询
        </Button>
      </div>
    </section>
  );
}

/* ---------------- 表格 ---------------- */
function resolveColumnField(col) {
  if (col.field !== undefined && col.field !== null) return String(col.field).trim();
  if (typeof col.dataIndex === 'string') return col.dataIndex.trim();
  if (Array.isArray(col.dataIndex)) return col.dataIndex.join('.').trim();
  if (typeof col.title === 'string') return col.title.trim();
  return '';
}

function readCell(record, col) {
  if (typeof col.dataIndex === 'string') return record?.[col.dataIndex];
  if (Array.isArray(col.dataIndex)) return col.dataIndex.reduce((acc, key) => acc?.[key], record);
  if (col.field) return record?.[col.field];
  if (col.key) return record?.[col.key];
  return undefined;
}

function formatCellValue(value, valueType) {
  if (value === null || value === undefined || value === '') return '—';
  if (valueType === 'money' && typeof value === 'number') {
    return value.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }
  if (valueType === 'percent') {
    const num = typeof value === 'number' ? value : Number(value);
    return Number.isFinite(num) ? `${num.toFixed(2)}%` : String(value);
  }
  return value;
}

function flattenColumns(columns = [], depth = 0) {
  return columns.flatMap((col) => {
    if (col.children?.length) {
      return [
        { ...col, headerOnly: true, depth },
        ...flattenColumns(col.children, depth + 1),
      ];
    }
    return [{ ...col, depth }];
  });
}

export function DataTable({
  emptyTitle,
  emptyDescription,
  pagination,
  columns = [],
  dataSource = [],
  scopeHint,
  className = '',
  rowKey = 'id',
  loading = false,
  rowSelection,
  scroll,
  ...tableProps
}) {
  const role = useRole();
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(pagination?.pageSize || 10);
  const resolvedScopeHint =
    typeof scopeHint === 'string' ? scopeHint : scopeHint && typeof scopeHint === 'object' ? scopeHint[role.key] : '';
  const flat = useMemo(() => flattenColumns(columns), [columns]);
  const hasGroups = flat.some((c) => c.headerOnly);
  const total = dataSource.length;
  const pageCount = Math.max(1, Math.ceil(total / pageSize));
  const pageRows = pagination === false ? dataSource : dataSource.slice((page - 1) * pageSize, page * pageSize);
  const selectedKeys = rowSelection?.selectedRowKeys || [];
  const keyOf = (record, index) => (typeof rowKey === 'function' ? rowKey(record) : record?.[rowKey] ?? index);

  const headerRows = [];
  if (hasGroups) {
    const top = [];
    columns.forEach((col) => {
      const leafCount = col.children?.length ? flattenColumns(col.children).filter((c) => !c.headerOnly).length : 1;
      top.push({ title: col.title, colSpan: leafCount, field: resolveColumnField(col) });
    });
    headerRows.push(top);
  }
  const leafCols = flat.filter((c) => !c.headerOnly);

  const empty = (
    <div className="flex flex-col items-center justify-center gap-1 py-12 text-center">
      <Inbox size={22} className="text-muted-foreground" />
      <div className="text-[13px]">{emptyTitle || '暂无数据'}</div>
      {emptyDescription ? <div className="text-[12px] text-muted-foreground">{emptyDescription}</div> : null}
    </div>
  );

  return (
    <div className={cn('proto-data-table-wrap', className)}>
      {resolvedScopeHint ? (
        <div className="mb-3 rounded-md border border-border bg-muted/40 px-3 py-2 text-[12px] text-muted-foreground">
          {resolvedScopeHint}
        </div>
      ) : null}
      <div className="proto-data-table overflow-x-auto">
        <Table>
          <TableHeader>
            {headerRows.map((row, ri) => (
              <TableRow key={`group-${ri}`} className="bg-muted/50">
                {(rowSelection ? (ri === 0 ? [{ __select: true, colSpan: 1 }] : []) : []).concat(row).map((cell, ci) =>
                  cell.__select ? (
                    <TableHead key="select" className="w-10 px-4">
                      <Checkbox
                        aria-label="全选"
                        checked={selectedKeys.length > 0 && selectedKeys.length >= total}
                        onCheckedChange={(checked) =>
                          rowSelection.onChange?.(checked ? dataSource.map((r, i) => keyOf(r, i)) : [])
                        }
                      />
                    </TableHead>
                  ) : (
                    <TableHead key={`g-${ri}-${ci}`} colSpan={cell.colSpan} className="px-4 text-[13px]">
                      <span data-field={cell.field}>{cell.title}</span>
                    </TableHead>
                  ),
                )}
              </TableRow>
            ))}
            {!hasGroups ? (
              <TableRow className="bg-muted/50">
                {rowSelection ? (
                  <TableHead className="w-10 px-4">
                    <Checkbox
                        aria-label="全选"
                        checked={selectedKeys.length > 0 && selectedKeys.length >= total}
                        onCheckedChange={(checked) =>
                          rowSelection.onChange?.(checked ? dataSource.map((r, i) => keyOf(r, i)) : [])
                        }
                      />
                  </TableHead>
                ) : null}
                {leafCols.map((col) => (
                  <TableHead
                    key={col.key || col.field || col.title}
                    className={cn(
                      'whitespace-nowrap px-4 text-[13px]',
                      col.align === 'right' && 'text-right',
                      col.align === 'center' && 'text-center',
                    )}
                    style={col.width ? { width: col.width } : undefined}
                  >
                    <span data-field={resolveColumnField(col)}>{col.title}</span>
                  </TableHead>
                ))}
              </TableRow>
            ) : null}
          </TableHeader>
          <TableBody>
            {loading ? (
              <TableRow>
                <TableCell colSpan={leafCols.length + (rowSelection ? 1 : 0)} className="py-10 text-center text-[13px] text-muted-foreground">
                  正在加载…
                </TableCell>
              </TableRow>
            ) : pageRows.length === 0 ? (
              <TableRow>
                <TableCell colSpan={leafCols.length + (rowSelection ? 1 : 0)}>{empty}</TableCell>
              </TableRow>
            ) : (
              pageRows.map((record, index) => {
                const key = keyOf(record, (page - 1) * pageSize + index);
                return (
                  <TableRow key={key}>
                    {rowSelection ? (
                      <TableCell className="w-10 px-4">
                        <Checkbox
                          aria-label="选择行"
                          checked={selectedKeys.includes(key)}
                          onCheckedChange={(checked) => {
                            const next = checked
                              ? selectedKeys.concat(key)
                              : selectedKeys.filter((item) => item !== key);
                            rowSelection.onChange?.(next);
                          }}
                        />
                      </TableCell>
                    ) : null}
                    {leafCols.map((col) => {
                      const value = readCell(record, col);
                      const content = col.render
                        ? col.render(value, record, index)
                        : col.valueType === 'status' && col.flow
                          ? <StatusTag flow={col.flow} state={value} />
                          : formatCellValue(value, col.valueType);
                      return (
                        <TableCell
                          key={col.key || col.field || col.title}
                          className={cn(
                            'px-4 py-3 text-[14px]',
                            col.align === 'right' && 'text-right tabular-nums',
                            col.align === 'center' && 'text-center',
                            col.ellipsis && 'max-w-[240px] truncate',
                          )}
                            style={
                              col.fixed === 'end'
                                ? { position: 'sticky', right: 0, background: 'var(--card)' }
                                : col.fixed === 'start'
                                  ? { position: 'sticky', left: 0, background: 'var(--card)' }
                                  : undefined
                            }
                        >
                          <span data-field={resolveColumnField(col)}>{content}</span>
                        </TableCell>
                      );
                    })}
                  </TableRow>
                );
              })
            )}
          </TableBody>
        </Table>
      </div>
      {pagination !== false ? (
        <div className="flex flex-wrap items-center justify-end gap-3 border-t border-border px-4 py-2.5 text-[12px] text-muted-foreground">
          <span>共 {total} 条</span>
          <Button variant="outline" size="sm" data-operation="上一页" disabled={page <= 1} onClick={() => setPage((p) => Math.max(1, p - 1))}>
            上一页
          </Button>
          <span>
            第 {page} / {pageCount} 页
          </span>
          <Button
            variant="outline"
            size="sm"
            data-operation="下一页"
            disabled={page >= pageCount}
            onClick={() => setPage((p) => Math.min(pageCount, p + 1))}
          >
            下一页
          </Button>
        </div>
      ) : null}
    </div>
  );
}

/* ---------------- 状态标签 ---------------- */
// 业务状态色唯一来源：CSS 语义 token（见 src/styles/global.css）。不写 Tailwind 调色板。
const STATUS_TONE = {
  success: {
    color: 'var(--status-success)',
    backgroundColor: 'var(--status-success-bg)',
    borderColor: 'var(--status-success-border)',
  },
  warning: {
    color: 'var(--status-warning)',
    backgroundColor: 'var(--status-warning-bg)',
    borderColor: 'var(--status-warning-border)',
  },
  info: {
    color: 'var(--status-info)',
    backgroundColor: 'var(--status-info-bg)',
    borderColor: 'var(--status-info-border)',
  },
  danger: {
    color: 'var(--status-danger)',
    backgroundColor: 'var(--status-danger-bg)',
    borderColor: 'var(--status-danger-border)',
  },
  muted: {
    color: 'var(--muted-foreground)',
    backgroundColor: 'var(--muted)',
    borderColor: 'var(--border)',
  },
};

function resolveToneStyle(tone) {
  if (tone && typeof tone === 'object') return tone;
  if (typeof tone === 'string') return STATUS_TONE[tone] || STATUS_TONE.muted;
  return STATUS_TONE.muted;
}

export function StatusTag({ flow, state, status, text, color }) {
  const workflows = useWorkflows();
  const flowObj = resolveFlow(flow, workflows);
  let label = text;
  let tone = color || (status ? STATUS_TONE[status] : undefined);
  let rawState = state !== undefined && state !== null ? String(state).trim() : '';
  if (flowObj && rawState) {
    const def = flowObj.states?.[rawState];
    label = label || def?.label || rawState;
    tone = tone || STATUS_TONE[def?.color || def?.tone] || STATUS_TONE.muted;
  } else {
    label = label || rawState || '未知状态';
    rawState = rawState || label;
  }
  return (
    <span
      className="data-state-tag inline-flex items-center rounded-sm border px-2 py-0.5 text-[12px]"
      style={resolveToneStyle(tone)}
      data-state={rawState}
    >
      {label}
    </span>
  );
}

/* ---------------- 主从工作台 ---------------- */
export function SplitWorkbench({
  main,
  side,
  mainSize = 64,
  minMainSize = 48,
  minSideSize = 22,
  stackAt = 960,
  gap = 'gap-6',
  className = '',
}) {
  const [stacked, setStacked] = useState(false);
  const PanelGroup = ResizablePrimitive.Group || ResizablePrimitive.PanelGroup;
  const Panel = ResizablePrimitive.Panel;
  const Handle = ResizablePrimitive.Separator || ResizablePrimitive.PanelResizeHandle;

  useEffect(() => {
    if (typeof window === 'undefined' || !window.matchMedia) return undefined;
    const query = window.matchMedia(`(max-width: ${stackAt - 1}px)`);
    const sync = () => setStacked(query.matches);
    sync();
    query.addEventListener?.('change', sync);
    return () => query.removeEventListener?.('change', sync);
  }, [stackAt]);

  if (stacked) {
    return (
      <div className={cn('proto-split-workbench flex flex-col', gap, className)} data-layout="stacked">
        <div className="min-w-0" data-slot="main">
          {main}
        </div>
        {side ? (
          <div className="min-w-0" data-slot="side">
            {side}
          </div>
        ) : null}
      </div>
    );
  }

  return (
    <PanelGroup
      direction="horizontal"
      className={cn('proto-split-workbench items-stretch', className)}
      data-layout="split"
    >
      <Panel defaultSize={mainSize} minSize={minMainSize} className="min-w-0">
        <div className={cn('flex h-full flex-col', gap)} data-slot="main">
          {main}
        </div>
      </Panel>
      {side ? (
        <>
          <Handle className="mx-3 w-px bg-border" />
          <Panel defaultSize={100 - mainSize} minSize={minSideSize} className="min-w-0">
            <div className={cn('flex h-full flex-col', gap)} data-slot="side">
              {side}
            </div>
          </Panel>
        </>
      ) : null}
    </PanelGroup>
  );
}

/* ---------------- 流程动作 ---------------- */
export function FlowActions({
  flow,
  record,
  statusKey = 'status',
  onAction,
  handlers,
  size = 'sm',
  showWhenDisallowed = false,
  className = '',
}) {
  const role = useRole();
  const workflows = useWorkflows();
  const flowObj = resolveFlow(flow, workflows);
  const current = record ? record[statusKey] : undefined;
  const actions = (flowObj?.actions || []).filter((a) => {
    if (a.roles && !a.roles.includes(role.key)) return false;
    if (!showWhenDisallowed && a.from && !a.from.includes(current)) return false;
    return true;
  });
  if (!actions.length) return null;
  return (
    <div className={cn('proto-flow-actions flex flex-wrap items-center gap-2', className)}>
      {actions.map((action, idx) => {
        const allowed = !action.from || action.from.includes(current);
        const opName = (action.operation ?? action.label ?? '').trim();
        const run = () =>
          handlers && typeof handlers[action.key] === 'function'
            ? handlers[action.key](record, action)
            : onAction?.(action, record);
        const onClick = () => {
          if (shouldConfirmAction(action)) {
            confirmDanger({
              title: `确认${action.label}？`,
              content: `执行「${action.label}」后将变更当前记录状态。`,
              okText: action.label,
              onOk: run,
            });
            return;
          }
          run();
        };
        return (
          <Button
            key={action.key || opName || idx}
            size={size}
            variant={action.danger ? 'destructive' : action.primary ? 'default' : 'outline'}
            disabled={!allowed}
            title={!allowed ? action.disabledReason || `当前状态下不可执行「${action.label}」` : undefined}
            data-operation={opName}
            onClick={onClick}
          >
            {action.label}
          </Button>
        );
      })}
    </div>
  );
}

/* ---------------- 批量操作条 ---------------- */
export function BatchBar({ selectedCount = 0, onClear, actions = [], className = '' }) {
  const role = useRole();
  if (!selectedCount || selectedCount <= 0) return null;
  const wrapped = actions.map((action) => ({
    ...action,
    onClick: () => {
      const result = action.onClick?.();
      if (action.clearAfter !== false) onClear?.();
      return result;
    },
  }));
  return (
    <div
      className={cn(
        'proto-batch-bar flex flex-wrap items-center justify-between gap-3 rounded-lg border border-primary/30 bg-primary/5 px-4 py-2.5',
        className,
      )}
      role="region"
      aria-label="批量操作"
      data-selected-count={selectedCount}
    >
      <div className="flex items-center gap-3 text-[13px]">
        <span>
          已选 <strong>{selectedCount}</strong> 项
        </span>
        {onClear ? (
          <Button variant="link" size="sm" data-operation="取消选择" onClick={onClear}>
            取消选择
          </Button>
        ) : null}
      </div>
      <div className="flex flex-wrap items-center gap-2">
        {wrapped.map((action, index) => (
          <Button
            key={action.key || action.label || index}
            size="sm"
            variant={action.danger ? 'destructive' : action.primary ? 'default' : 'outline'}
            disabled={Boolean(action.disabled)}
            data-operation={action.operation ?? action.label}
            onClick={() => {
              if (shouldConfirmAction(action)) {
                const cfg = typeof action.confirm === 'object' && action.confirm ? action.confirm : {};
                confirmDanger({
                  title: cfg.title || `确认${action.label}？`,
                  content: cfg.content || cfg.scope || `确认执行「${action.label}」？`,
                  okText: cfg.okText || action.label,
                  onOk: action.onClick,
                });
                return;
              }
              action.onClick?.();
            }}
          >
            {action.label}
          </Button>
        ))}
      </div>
    </div>
  );
}

/* ---------------- 行内操作 ---------------- */
export function RowActions({ items = [], maxVisible = 3, className = '' }) {
  const role = useRole();
  const visible = items.filter((item) => !item.roles || item.roles.includes(role.key));
  if (!visible.length) return null;
  const primary = visible.slice(0, maxVisible);
  const rest = visible.slice(maxVisible);
  const run = (item) => {
    if (item.confirm) {
      confirmDanger({ title: `确认${item.label}？`, content: item.confirm === true ? `确认执行「${item.label}」？` : item.confirm, okText: item.label, onOk: item.onClick });
    } else {
      item.onClick?.();
    }
  };
  return (
    <div className={cn('proto-row-actions flex items-center gap-1', className)}>
      {primary.map((item) => (
        <Button
          key={item.label}
          variant="link"
          size="sm"
          className={item.danger ? 'text-destructive' : undefined}
          data-operation={item.operation ?? item.label}
          onClick={() => run(item)}
        >
          {item.label}
        </Button>
      ))}
      {rest.length ? (
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" size="icon" aria-label="更多操作">
              <MoreHorizontal size={15} />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end">
            {rest.map((item) => (
              <DropdownMenuItem key={item.label} onSelect={() => run(item)}>
                <span data-operation={item.operation ?? item.label}>{item.label}</span>
              </DropdownMenuItem>
            ))}
          </DropdownMenuContent>
        </DropdownMenu>
      ) : null}
    </div>
  );
}

/* ---------------- 图标按钮 ---------------- */
export function IconButton({ icon, danger, loading, disabled, ariaLabel, title, operation, onClick }) {
  const opName = (operation ?? ariaLabel ?? title ?? '').trim();
  return (
    <Button
      variant="ghost"
      size="icon"
      className={danger ? 'text-destructive' : undefined}
      disabled={Boolean(disabled) || Boolean(loading)}
      aria-label={ariaLabel || title || opName}
      title={title || ariaLabel}
      data-operation={opName}
      onClick={onClick}
    >
      {icon}
    </Button>
  );
}

/* ---------------- 表单区块 ---------------- */
export function FormSection({ title, extra, card = true, children, className = '' }) {
  const body = (
    <>
      {title || extra ? (
        <div className="mb-3 flex items-center justify-between gap-2">
          <h2 className="text-[16px] font-semibold" data-mark-scope={title}>
            {title}
          </h2>
          {extra ? <div className="flex shrink-0 items-center gap-2">{extra}</div> : null}
        </div>
      ) : null}
      <div className="proto-form-section-body flex flex-col gap-4">{children}</div>
    </>
  );
  if (!card) return <div className={cn('proto-form-section', className)}>{body}</div>;
  return (
    <section className={cn('proto-form-section rounded-xl border border-border bg-card p-6 shadow-sm', className)}>
      {body}
    </section>
  );
}

/* ---------------- 底部操作栏 ---------------- */
export function ActionBar({ actions, children, footer, className = '' }) {
  const role = useRole();
  const rendered = Array.isArray(actions) ? renderActionDescriptors(actions, { role }) : injectOperationAnchors(actions);
  return (
    <div
      className={cn(
        'page-action-bar mt-6 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-border bg-card px-4 py-3 shadow-sm',
        className,
      )}
    >
      <div className="flex flex-wrap items-center gap-2 text-[13px] text-muted-foreground">{footer}</div>
      <div className="flex flex-wrap items-center gap-2">
        {children}
        {rendered}
      </div>
    </div>
  );
}

/* ---------------- 空态 ---------------- */
export function EmptyState({ icon, title = '暂无数据', description, action, compact = false }) {
  return (
    <div
      className={cn(
        'flex flex-col items-center justify-center gap-2 rounded-lg border border-dashed border-border text-center',
        compact ? 'py-8' : 'py-14',
      )}
    >
      <span className="text-muted-foreground">{icon || <Inbox size={22} />}</span>
      <div className="text-[13px]">{title}</div>
      {description ? <div className="text-[12px] text-muted-foreground">{description}</div> : null}
      {action}
    </div>
  );
}

/* ---------------- 页脚 ---------------- */
export function PageFooter({ text }) {
  const { projectConfig: config } = useShell();
  const label = text || config?.copyright || projectConfig.copyright;
  return (
    <div className="page-footer mt-8 border-t border-border pt-4 text-[12px] text-muted-foreground">{label}</div>
  );
}

/* ---------------- 详情列表 ---------------- */
function formatDetailValue(value) {
  if (value === null || value === undefined || value === '') return '—';
  return value;
}

export function DetailList({
  title,
  extra,
  items = [],
  variant = 'pair',
  column,
  card = true,
  loading = false,
  emptyDisplay = false,
  emptyText = '暂无详情数据',
  className = '',
}) {
  const role = useRole();
  const effectiveColumn = column !== undefined ? column : variant === 'pair' ? 2 : 1;
  const listClass = variant === 'pair' ? 'detail-list' : 'detail-list-textarea';
  const anchoredExtra = injectOperationAnchors(extra);
  const visible = items.filter((item) => !item.roles || item.roles.includes(role.key));
  const emptyVisible = loading || visible.length > 0 || emptyDisplay;

  const content = loading ? (
    <div className="space-y-2 p-4">
      {Array.from({ length: 3 }).map((_, index) => (
        <div key={index} className="h-4 w-full animate-pulse rounded bg-muted" />
      ))}
    </div>
  ) : visible.length === 0 ? (
    <div className="p-4">
      <EmptyState compact title={emptyText} />
    </div>
  ) : (
    <dl
      className={cn(
        'grid gap-x-6 gap-y-3 p-4',
        effectiveColumn === 1 ? 'grid-cols-1' : 'grid-cols-1 md:grid-cols-2',
        listClass,
      )}
    >
      {visible.map((item, index) => {
        const field =
          item.field !== undefined && item.field !== null
            ? String(item.field)
            : typeof item.label === 'string'
              ? item.label
              : '';
        const wide = item.span === 2 || item.span === '2';
        return (
          <div
            key={field || index}
            className={cn('flex flex-col gap-0.5', wide && effectiveColumn > 1 && 'md:col-span-2')}
          >
            <dt className="text-[12px] text-muted-foreground">
              <span data-field={field}>{item.label}</span>
            </dt>
            <dd className={cn('text-[14px] break-words', variant === 'textarea' && 'whitespace-pre-wrap')}>
              <span data-field={field}>{formatDetailValue(item.children !== undefined ? item.children : item.value)}</span>
            </dd>
          </div>
        );
      })}
    </dl>
  );

  const wrapperClass = card ? `${listClass}-card` : `${listClass}-bare`;
  if (!card) {
    if (!emptyVisible) return null;
    return (
      <div className={cn('proto-detail-list', wrapperClass, className)}>
        {title ? <div className="mb-2 text-[16px] font-semibold">{title}</div> : null}
        {content}
      </div>
    );
  }
  if (!emptyVisible) return null;
  return (
    <section
      className={cn('proto-detail-list rounded-xl border border-border bg-card shadow-sm', wrapperClass, className)}
      data-mark-scope={typeof title === 'string' ? title : undefined}
    >
      {title ? (
        <div className="flex items-center justify-between gap-2 border-b border-border px-4 py-3">
          <h2 className="text-[16px] font-semibold">{title}</h2>
          {anchoredExtra ? <div className="flex items-center gap-2">{anchoredExtra}</div> : null}
        </div>
      ) : null}
      {content}
    </section>
  );
}

export default {
  PageHeader,
  SectionCard,
  MetricCard,
  Toolbar,
  QueryCard,
  DataTable,
  DetailList,
  StatusTag,
  FlowActions,
  BatchBar,
  RowActions,
  IconButton,
  FormSection,
  SplitWorkbench,
  ActionBar,
  EmptyState,
  PageFooter,
};
