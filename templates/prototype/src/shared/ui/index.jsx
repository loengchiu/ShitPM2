import React, { useId, useMemo, useState } from 'react';
import {
  Alert,
  App as AntdApp,
  Badge,
  Button,
  Card,
  Col,
  Dropdown,
  Empty,
  Form,
  Row,
  Skeleton,
  Space,
  Spin,
  Table,
  Tag,
  Tooltip,
  theme,
} from 'antd';
import {
  ArrowLeftOutlined,
  DownOutlined,
  EllipsisOutlined,
  FallOutlined,
  InboxOutlined,
  RiseOutlined,
  SearchOutlined,
  UpOutlined,
} from '@ant-design/icons';
import {
  RoleContext,
  ShellContext,
  WorkflowContext,
  resolveFlow,
  useDirtyGuard,
  useRole,
  useShell,
  useWorkflows,
} from './contexts.jsx';
import DetailList from './DetailList.jsx';
import PageFooter from './PageFooter.jsx';
import { injectOperationAnchors } from './anchors.jsx';
import Chart, { chartAxis, chartPalette } from '../charts/Chart.jsx';
import { fontSizes } from '../../theme/vben.js';

export {
  RoleContext,
  useRole,
  WorkflowContext,
  useWorkflows,
  ShellContext,
  useShell,
  useDirtyGuard,
  DetailList,
  PageFooter,
  Chart,
  chartPalette,
  chartAxis,
};

export function confirmDanger(modal, options = {}) {
  const {
    title = '确认执行该操作？',
    content,
    scope,
    okText = '确认',
    cancelText = '取消',
    onOk,
    onCancel,
  } = options;
  if (!modal || typeof modal.confirm !== 'function') {
    console.warn('[规则] confirmDanger 缺少 modal 实例，请通过 useFeedback() 调用');
    return null;
  }
  return modal.confirm({
    title,
    content: content || scope || '该操作不可撤销，请确认影响范围后继续。',
    okText,
    cancelText,
    okButtonProps: { danger: true },
    onOk,
    onCancel,
  });
}

function shouldConfirmAction(action) {
  if (!action || action.confirm === false) return false;
  return Boolean(action.confirm || action.danger);
}

export function useFeedback() {
  const ctx = AntdApp.useApp();
  return {
    ...ctx,
    confirmDanger: (options) => confirmDanger(ctx.modal, options),
  };
}

const FieldControlAnchor = React.forwardRef(function FieldControlAnchor(
  { fieldName, children, ...formControlProps },
  ref,
) {
  const child = React.Children.only(children);
  const mergedProps = { ...formControlProps };
  if (ref) {
    mergedProps.ref = ref;
  }
  if (
    typeof child.props?.onChange === 'function' &&
    typeof formControlProps.onChange === 'function'
  ) {
    mergedProps.onChange = (...args) => {
      formControlProps.onChange(...args);
      child.props.onChange(...args);
    };
  }
  return (
    <div className="proto-field-control" data-field={fieldName}>
      {React.cloneElement(child, mergedProps)}
    </div>
  );
});

function injectFormFieldAnchors(nodes) {
  return React.Children.map(nodes, (child) => {
    if (!React.isValidElement(child)) return child;
    if (child.type === Form.Item) {
      const props = child.props || {};
      if (props.noStyle) return child;
      const hasName = props.name !== undefined && props.name !== null;
      const rawLabel = props.label;
      const explicitField = props.field;
      if (!hasName && rawLabel === undefined && explicitField === undefined) {
        return child;
      }
      const fieldName =
        explicitField !== undefined && explicitField !== null
          ? String(explicitField).trim()
          : typeof rawLabel === 'string'
            ? rawLabel.trim()
            : '';
      if (!fieldName) {
        console.warn('[锚点] Form.Item 缺少字符串 label，已输出空 data-field', props.name || '');
      }
      const wrappedLabel =
        rawLabel !== undefined && rawLabel !== null ? <span data-field={fieldName}>{rawLabel}</span> : undefined;
      const inner = props.children;
      let wrappedChildren = inner;
      if (hasName && React.Children.count(inner) === 1 && React.isValidElement(inner)) {
        wrappedChildren = <FieldControlAnchor fieldName={fieldName}>{inner}</FieldControlAnchor>;
      } else if (typeof inner !== 'function') {
        wrappedChildren = (
          <div className="proto-field-control" data-field={fieldName}>
            {inner}
          </div>
        );
      }
      const nextProps = wrappedLabel !== undefined ? { label: wrappedLabel } : {};
      if ('field' in props) {
        nextProps.field = undefined;
      }
      return React.cloneElement(child, nextProps, wrappedChildren);
    }
    if (child.props && child.props.children) {
      return React.cloneElement(child, {}, injectFormFieldAnchors(child.props.children));
    }
    return child;
  });
}

function renderActionDescriptors(actions, { role, modal, size, onAction } = {}) {
  const visible = (actions || []).filter((a) => !a.roles || !role || a.roles.includes(role.key));
  return visible.map((action, idx) => {
    const opName =
      action.operation !== undefined && action.operation !== null
        ? String(action.operation).trim()
        : typeof action.label === 'string'
          ? action.label.trim()
          : '';
    if (!opName) {
      console.warn('[锚点] 操作项缺少 operation/label，已输出空 data-operation');
    }
    const handleExec = () => {
      if (typeof action.onClick === 'function') {
        return action.onClick(action);
      }
      if (typeof onAction === 'function') {
        return onAction(action);
      }
      return undefined;
    };
    const onClick = () => {
      if (shouldConfirmAction(action)) {
        const cfg = typeof action.confirm === 'object' && action.confirm ? action.confirm : {};
        confirmDanger(modal, {
          title: cfg.title || `确认${action.label}？`,
          content: cfg.content || cfg.scope || `确认执行「${action.label}」？`,
          okText: cfg.okText || action.label,
          onOk: handleExec,
        });
        return;
      }
      handleExec();
    };
    const btn = (
      <Button
        key={action.key || opName || idx}
        size={size}
        type={action.type || (action.primary ? 'primary' : 'default')}
        danger={Boolean(action.danger)}
        disabled={Boolean(action.disabled)}
        loading={Boolean(action.loading)}
        icon={action.icon}
        data-operation={opName}
        onClick={onClick}
      >
        {action.label}
      </Button>
    );
    if (action.disabled && action.disabledReason) {
      return (
        <Tooltip key={action.key || opName || idx} title={action.disabledReason}>
          <span style={{ display: 'inline-block' }}>{btn}</span>
        </Tooltip>
      );
    }
    return btn;
  });
}

export function PageHeader({ prefix, title, subtitle, onBack, actions, className = '' }) {
  const { isPrimaryPage } = useShell();
  const role = useRole();
  const { modal } = AntdApp.useApp();
  const reactId = useId();

  if (isPrimaryPage) {
    console.warn(`[规则] 一级页面不渲染 PageHeader：页面名称已由左侧菜单与顶部页签表达（${title || ''}）`);
    return null;
  }

  const headingId = 'page-title-' + reactId.replace(/:/g, '');
  const subtitleId = subtitle ? headingId + '-description' : undefined;
  const renderedActions = Array.isArray(actions)
    ? renderActionDescriptors(actions, { role, modal })
    : injectOperationAnchors(actions);

  return (
    <header className={`page-head ${className}`} aria-labelledby={headingId} aria-describedby={subtitleId}>
      <div className="page-head-main">
        {prefix ? (
          <div className="page-prefix" aria-label="所属模块">
            {prefix}
          </div>
        ) : null}
        <h1 id={headingId} className="page-title">
          {title}
        </h1>
        {subtitle ? (
          <p id={subtitleId} className="page-sub">
            {subtitle}
          </p>
        ) : null}
      </div>
      <div className="page-head-actions">
        {onBack ? (
          <Button type="text" icon={<ArrowLeftOutlined />} data-operation="返回" onClick={onBack}>
            返回
          </Button>
        ) : null}
        {renderedActions}
      </div>
    </header>
  );
}

export function SectionCard({ title, count, extra, loading = false, children, className = '' }) {
  const { token } = theme.useToken();
  const role = useRole();
  const { modal } = AntdApp.useApp();

  const cardTitle =
    count !== undefined && count !== null ? (
      <Space size={8}>
        <span>{title}</span>
        <Badge
          count={count}
          showZero
          overflowCount={9999}
          style={{
            backgroundColor: token.colorFillSecondary,
            color: token.colorTextSecondary,
            boxShadow: 'none',
          }}
        />
      </Space>
    ) : (
      title
    );

  const renderedExtra = Array.isArray(extra)
    ? renderActionDescriptors(extra, { role, modal })
    : injectOperationAnchors(extra);

  const body = loading ? (
    <Spin spinning>
      <Skeleton active paragraph={{ rows: 3 }} />
    </Spin>
  ) : (
    children
  );

  return (
    <Card className={`proto-section-card ${className}`} title={cardTitle} extra={renderedExtra}>
      {body}
    </Card>
  );
}

export function MetricCard({ title, value, suffix, trend, trendLabel, icon }) {
  const { token } = theme.useToken();
  const trendColor =
    trend === 'up' ? token.colorSuccess : trend === 'down' ? token.colorError : token.colorTextSecondary;
  const TrendIcon = trend === 'up' ? RiseOutlined : trend === 'down' ? FallOutlined : null;

  return (
    <Card className="proto-metric-card">
      <div className="proto-metric-card-head">
        <span data-token-styled="true" style={{ color: token.colorTextSecondary, fontSize: token.fontSize }}>
          {title}
        </span>
        {icon ? (
          <span
            className="proto-icon-badge"
            data-token-styled="true"
            style={{ background: token.colorPrimaryBg, color: token.colorPrimary }}
          >
            {icon}
          </span>
        ) : null}
      </div>
      <div className="proto-metric-card-value" data-token-styled="true" style={{ color: token.colorTextHeading }}>
        {value}
        {suffix ? (
          <span style={{ fontSize: fontSizes.body, fontWeight: 400, marginLeft: 4 }}>{suffix}</span>
        ) : null}
      </div>
      {trendLabel ? (
        <div className="proto-metric-card-trend" data-token-styled="true" style={{ color: trendColor }}>
          {TrendIcon ? <TrendIcon style={{ marginRight: 4 }} /> : null}
          {trendLabel}
        </div>
      ) : null}
    </Card>
  );
}

export function Toolbar({
  children,
  actions,
  onSearch,
  onReset,
  searchText = '查询',
  resetText = '重置',
  primary = false,
  className = '',
}) {
  const role = useRole();
  const { modal } = AntdApp.useApp();
  const renderedActions = Array.isArray(actions)
    ? renderActionDescriptors(actions, { role, modal })
    : injectOperationAnchors(actions);
  const anchoredChildren = injectFormFieldAnchors(children);
  const hasQueryButtons = typeof onSearch === 'function' || typeof onReset === 'function';

  return (
    <div className={`proto-toolbar ${className}`}>
      <div className="proto-toolbar-main">
        {anchoredChildren}
        {hasQueryButtons ? (
          <Space size={8} className="proto-toolbar-inline-actions">
            {typeof onReset === 'function' ? (
              <Button data-operation={resetText} onClick={onReset}>
                {resetText}
              </Button>
            ) : null}
            {typeof onSearch === 'function' ? (
              <Button
                type={primary ? 'primary' : 'default'}
                color={primary ? undefined : 'primary'}
                variant={primary ? undefined : 'outlined'}
                icon={<SearchOutlined />}
                data-operation={searchText}
                onClick={onSearch}
              >
                {searchText}
              </Button>
            ) : null}
          </Space>
        ) : null}
      </div>
      {renderedActions ? <div className="proto-toolbar-actions">{renderedActions}</div> : null}
    </div>
  );
}

export function QueryCard({
  form: externalForm,
  items,
  children,
  defaultCollapsed = true,
  visibleCount = 3,
  initialValues,
  onSearch,
  onReset,
  primary = false,
  className = '',
}) {
  const [internalForm] = Form.useForm();
  const form = externalForm || internalForm;
  const [collapsed, setCollapsed] = useState(defaultCollapsed);

  let fieldNodes = [];
  if (Array.isArray(items)) {
    fieldNodes = items.map((item, idx) => (
      <Col
        key={item.name || idx}
        xs={24}
        sm={12}
        md={item.span || 8}
        style={{ display: collapsed && idx >= visibleCount ? 'none' : undefined }}
      >
        <Form.Item name={item.name} label={item.label} field={item.field} rules={item.rules}>
          {item.render ? item.render() : item.component}
        </Form.Item>
      </Col>
    ));
  } else {
    const rawChildren = React.Children.toArray(children);
    const flat =
      rawChildren.length === 1 && React.isValidElement(rawChildren[0]) && rawChildren[0].type === Row
        ? React.Children.toArray(rawChildren[0].props?.children)
        : rawChildren;
    fieldNodes = flat.map((node, idx) => {
      const hiddenStyle = collapsed && idx >= visibleCount ? { display: 'none' } : undefined;
      if (React.isValidElement(node) && node.type === Col) {
        return React.cloneElement(node, {
          key: node.key || idx,
          style: { ...node.props?.style, ...hiddenStyle },
        });
      }
      return (
        <Col key={idx} xs={24} sm={12} md={8} style={hiddenStyle}>
          {node}
        </Col>
      );
    });
  }

  const canCollapse = fieldNodes.length > visibleCount;
  const anchoredFields = injectFormFieldAnchors(fieldNodes);

  const handleSearch = () => {
    const values = form.getFieldsValue(true);
    if (typeof onSearch === 'function') {
      onSearch(values);
    }
  };

  const handleReset = () => {
    form.resetFields();
    const values = form.getFieldsValue(true);
    if (typeof onReset === 'function') {
      onReset(values);
    }
  };

  return (
    <Card className={`proto-query-card ${className}`}>
      <Form form={form} layout="vertical" initialValues={initialValues}>
        <div className="proto-query-fields">
          <Row gutter={[16, 0]}>{anchoredFields}</Row>
        </div>
        <div className="proto-query-actions">
          <Space>
            {canCollapse ? (
              <Button
                type="link"
                size="small"
                data-ignore-anchor="true"
                icon={collapsed ? <DownOutlined /> : <UpOutlined />}
                onClick={() => setCollapsed((prev) => !prev)}
              >
                {collapsed ? '展开' : '收起'}
              </Button>
            ) : null}
            <Button data-operation="重置" onClick={handleReset}>
              重置
            </Button>
            <Button
              type={primary ? 'primary' : 'default'}
              color={primary ? undefined : 'primary'}
              variant={primary ? undefined : 'outlined'}
              icon={<SearchOutlined />}
              data-operation="查询"
              onClick={handleSearch}
            >
              查询
            </Button>
          </Space>
        </div>
      </Form>
    </Card>
  );
}

function resolveColumnField(col) {
  if (col.field !== undefined && col.field !== null) {
    return String(col.field).trim();
  }
  if (typeof col.dataIndex === 'string') {
    return col.dataIndex.trim();
  }
  if (Array.isArray(col.dataIndex)) {
    return col.dataIndex.join('.').trim();
  }
  if (typeof col.title === 'string') {
    return col.title.trim();
  }
  return '';
}

function formatCellValue(val, valueType) {
  if (val === null || val === undefined || val === '') {
    return '—';
  }
  if (valueType === 'money' && typeof val === 'number' && Number.isFinite(val)) {
    return val.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }
  if (valueType === 'percent') {
    if (typeof val === 'number' && Number.isFinite(val)) {
      return `${val.toFixed(2)}%`;
    }
    if (typeof val === 'string') {
      const trimmed = val.trim();
      if (!trimmed) return '—';
      if (trimmed.endsWith('%')) return trimmed;
      const num = Number(trimmed);
      return Number.isFinite(num) ? `${num.toFixed(2)}%` : `${trimmed}%`;
    }
  }
  return val;
}

function normalizeColumns(cols) {
  if (!cols) return cols;
  return cols.map((col) => {
    if (col.children) {
      return { ...col, children: normalizeColumns(col.children) };
    }
    const isActionCol = Boolean(col.isAction || col.key === 'actions' || col.title === '操作');
    if (isActionCol) {
      const origOnCell = col.onCell;
      return {
        ...col,
        onCell: (record, rowIndex) => {
          const base = typeof origOnCell === 'function' ? origOnCell(record, rowIndex) : {};
          return { ...base, style: { whiteSpace: 'nowrap', ...(base?.style || {}) } };
        },
      };
    }

    const fieldName = resolveColumnField(col);
    if (!fieldName) {
      console.warn('[锚点] DataTable 列缺少 field/dataIndex/字符串 title，已输出空 data-field', col);
    }
    const wrappedTitle =
      typeof col.title === 'function'
        ? (...args) => <span data-field={fieldName}>{col.title(...args)}</span>
        : <span data-field={fieldName}>{col.title}</span>;

    const { valueType, flow, field: _field, render: origRender, ...restCol } = col;
    const nextCol = {
      ...restCol,
      title: wrappedTitle,
    };

    if (valueType === 'money' || valueType === 'number' || valueType === 'percent') {
      nextCol.align = col.align ?? 'right';
      const origOnCell = col.onCell;
      nextCol.onCell = (record, rowIndex) => {
        const base = typeof origOnCell === 'function' ? origOnCell(record, rowIndex) : {};
        return {
          ...base,
          style: {
            fontVariantNumeric: 'tabular-nums',
            whiteSpace: 'nowrap',
            ...(base?.style || {}),
          },
        };
      };
    }

    if (valueType === 'text' && col.ellipsis === undefined) {
      nextCol.ellipsis = { showTitle: false };
    }

    nextCol.render = (val, record, index) => {
      let content;
      if (origRender) {
        content = origRender(val, record, index);
      } else if (valueType === 'status' && flow) {
        content = <StatusTag flow={flow} state={val} />;
      } else if (valueType === 'text') {
        const formatted = formatCellValue(val, valueType);
        content =
          formatted === '—' ? (
            '—'
          ) : (
            <Tooltip title={String(formatted)}>
              <span
                style={{
                  display: 'inline-block',
                  maxWidth: '100%',
                  overflow: 'hidden',
                  textOverflow: 'ellipsis',
                  whiteSpace: 'nowrap',
                  verticalAlign: 'bottom',
                }}
              >
                {formatted}
              </span>
            </Tooltip>
          );
      } else {
        content = formatCellValue(val, valueType);
      }
      return <span data-field={fieldName}>{content}</span>;
    };

    return nextCol;
  });
}

export function DataTable({
  emptyTitle,
  emptyDescription,
  pagination,
  columns,
  dataSource,
  scopeHint,
  className = '',
  ...tableProps
}) {
  const role = useRole();

  const resolvedScopeHint =
    typeof scopeHint === 'string'
      ? scopeHint
      : scopeHint && typeof scopeHint === 'object'
        ? scopeHint[role.key]
        : '';

  const emptyText =
    emptyTitle !== undefined ? (
      <EmptyState compact icon={<InboxOutlined />} title={emptyTitle} description={emptyDescription} />
    ) : (
      <EmptyState compact icon={<InboxOutlined />} title="暂无数据" />
    );

  const normalizedPagination =
    pagination === false
      ? false
      : {
          pageSize: 10,
          showTotal: (total) => `共 ${total} 条`,
          ...pagination,
        };

  const { scroll, locale, loading: propLoading, ...restTableProps } = tableProps;
  const normalizedLocale = { ...locale, emptyText };
  const normalizedCols = useMemo(() => normalizeColumns(columns), [columns]);

  return (
    <div className="proto-data-table-wrap">
      {resolvedScopeHint ? (
        <Alert type="info" showIcon title={resolvedScopeHint} style={{ marginBottom: 12 }} />
      ) : null}
      <Table
        {...restTableProps}
        loading={propLoading}
        dataSource={dataSource}
        columns={normalizedCols}
        className={`proto-data-table ${className}`}
        scroll={scroll === undefined ? { x: 'max-content' } : scroll}
        pagination={normalizedPagination}
        locale={normalizedLocale}
      />
    </div>
  );
}

const statusColorMap = {
  success: { color: 'success', label: '成功' },
  progress: { color: 'processing', label: '进行中' },
  warning: { color: 'warning', label: '警告' },
  error: { color: 'error', label: '失败' },
  weak: { color: 'default', label: '弱状态' },
};

export function StatusTag({ flow, state, status, text, color }) {
  const workflows = useWorkflows();
  const flowObj = resolveFlow(flow, workflows);

  if (flowObj && state !== undefined && state !== null) {
    const stateStr = String(state).trim();
    const def = flowObj.states?.[stateStr];
    if (!def) {
      console.warn(`[规则] StatusTag 未在 workflow 中找到状态定义：${stateStr}`);
    }
    const tagColor = color || def?.color || 'default';
    const label = text || def?.label || stateStr || '未知状态';
    return (
      <Tag color={tagColor} bordered={false} data-state={stateStr}>
        {label}
      </Tag>
    );
  }

  const mapped = statusColorMap[status] || { color: 'default', label: text || state || '未知状态' };
  const rawState =
    state !== undefined && state !== null
      ? String(state).trim()
      : text !== undefined && text !== null
        ? String(text).trim()
        : String(mapped.label).trim();

  return (
    <Tag color={color || mapped.color} bordered={false} data-state={rawState}>
      {text || mapped.label}
    </Tag>
  );
}

export function FlowActions({ flow, record, statusKey = 'status', onAction, handlers, size, className = '' }) {
  const role = useRole();
  const workflows = useWorkflows();
  const { modal } = AntdApp.useApp();
  const flowObj = resolveFlow(flow, workflows);
  const currentState = record ? record[statusKey] : undefined;
  const stateLabel = flowObj?.states?.[currentState]?.label || currentState || '当前状态';

  const actions = (flowObj?.actions || []).filter((a) => {
    if (a.roles && !a.roles.includes(role.key)) return false;
    if (a.hideWhenDisallowed && a.from && !a.from.includes(currentState)) return false;
    return true;
  });
  if (!actions.length) return null;

  return (
    <Space size={8} wrap className={`proto-flow-actions ${className}`}>
      {actions.map((action, idx) => {
        const allowed = !action.from || action.from.includes(currentState);
        const opName = (action.operation ?? action.label ?? '').trim();
        if (!opName) {
          console.warn('[锚点] FlowActions 动作缺少 operation/label，已输出空 data-operation');
        }
        const exec = () => {
          if (handlers && typeof handlers[action.key] === 'function') {
            return handlers[action.key](record, action);
          }
          if (typeof onAction === 'function') {
            return onAction(action, record);
          }
          return undefined;
        };
        const handleClick = () => {
          if (shouldConfirmAction(action)) {
            const cfg = typeof action.confirm === 'object' && action.confirm ? action.confirm : {};
            confirmDanger(modal, {
              title: cfg.title || `确认${action.label}？`,
              content: cfg.content || cfg.scope || `执行「${action.label}」后将变更当前记录状态。`,
              okText: cfg.okText || action.label,
              onOk: exec,
            });
            return;
          }
          exec();
        };
        const btn = (
          <Button
            key={action.key || opName || idx}
            size={size}
            type={action.primary && allowed ? 'primary' : 'default'}
            danger={Boolean(action.danger)}
            disabled={!allowed}
            data-operation={opName}
            onClick={handleClick}
          >
            {action.label}
          </Button>
        );
        if (!allowed) {
          const reason = action.disabledReason || `${stateLabel}下不可执行「${action.label}」`;
          return (
            <Tooltip key={action.key || opName || idx} title={reason}>
              <span style={{ display: 'inline-block' }}>{btn}</span>
            </Tooltip>
          );
        }
        return btn;
      })}
    </Space>
  );
}

export function BatchBar({ selectedCount = 0, onClear, actions = [], className = '' }) {
  const { token } = theme.useToken();
  const role = useRole();
  const { modal } = AntdApp.useApp();

  if (!selectedCount || selectedCount <= 0) return null;

  const wrappedActions = (actions || []).map((a) => ({
    ...a,
    onClick: () => {
      const res = typeof a.onClick === 'function' ? a.onClick() : undefined;
      if (a.clearAfter !== false && typeof onClear === 'function') {
        onClear();
      }
      return res;
    },
  }));

  return (
    <div
      className={`proto-batch-bar ${className}`}
      data-token-styled="true"
      style={{
        background: token.colorPrimaryBg,
        border: `1px solid ${token.colorPrimaryBorder}`,
        borderRadius: token.borderRadiusLG,
      }}
    >
      <Space size={12}>
        <span>
          已选 <strong>{selectedCount}</strong> 项
        </span>
        {onClear ? (
          <Button type="link" size="small" data-operation="取消选择" onClick={onClear}>
            取消选择
          </Button>
        ) : null}
      </Space>
      <Space size={8} wrap>
        {renderActionDescriptors(wrappedActions, { role, modal })}
      </Space>
    </div>
  );
}

export function IconButton({ icon, danger, loading, disabled, ariaLabel, title, operation, onClick }) {
  const opName = (operation ?? ariaLabel ?? title ?? '').trim();
  return (
    <Button
      type="text"
      danger={danger}
      loading={loading}
      disabled={disabled}
      aria-label={ariaLabel}
      title={title}
      icon={icon}
      data-operation={opName}
      onClick={onClick}
    />
  );
}

export function RowActions({ items = [], maxVisible = 3, className = '' }) {
  const role = useRole();
  const { modal } = AntdApp.useApp();

  const permitted = (items || []).filter((it) => !it.roles || it.roles.includes(role.key));
  const visible = permitted.slice(0, maxVisible);
  const more = permitted.slice(maxVisible);

  const runItem = (it) => {
    if (!it || typeof it.onClick !== 'function') return;
    if (shouldConfirmAction(it)) {
      const cfg = typeof it.confirm === 'object' && it.confirm ? it.confirm : {};
      confirmDanger(modal, {
        title: cfg.title || `确认${it.label}？`,
        content: cfg.content || cfg.scope || `确认执行「${it.label}」？`,
        okText: cfg.okText || it.label,
        onOk: () => it.onClick(),
      });
      return;
    }
    it.onClick();
  };

  const menuItems = more.map((it) => {
    const opName = (it.operation ?? it.label ?? '').trim();
    return {
      key: it.key || opName,
      label: <span data-operation={opName}>{it.label}</span>,
      icon: it.icon,
      danger: it.danger,
      disabled: it.disabled,
    };
  });

  return (
    <Space size={0} wrap={false} className={`proto-row-actions ${className}`}>
      {visible.map((it) => {
        const opName = (it.operation ?? it.label ?? '').trim();
        if (!opName) {
          console.warn('[锚点] RowActions 动作缺少 operation/label，已输出空 data-operation');
        }
        const btn = (
          <Button
            key={it.key || opName}
            type="link"
            size="small"
            title={it.label}
            danger={it.danger}
            disabled={it.disabled}
            loading={it.loading}
            data-operation={opName}
            onClick={() => runItem(it)}
          >
            {it.label}
          </Button>
        );
        if (it.disabled && it.disabledReason) {
          return (
            <Tooltip key={it.key || opName} title={it.disabledReason}>
              <span style={{ display: 'inline-block' }}>{btn}</span>
            </Tooltip>
          );
        }
        return btn;
      })}
      {menuItems.length > 0 ? (
        <Dropdown
          menu={{
            items: menuItems,
            onClick: ({ key }) => {
              const target = more.find((it) => (it.key || (it.operation ?? it.label ?? '').trim()) === key);
              runItem(target);
            },
          }}
          trigger={['click']}
          placement="bottomRight"
        >
          <Button
            type="text"
            size="small"
            aria-label="更多操作"
            title="更多"
            data-ignore-anchor="true"
            icon={<EllipsisOutlined />}
          />
        </Dropdown>
      ) : null}
    </Space>
  );
}

export function FormSection({ title, extra, card = true, children, className = '' }) {
  const role = useRole();
  const { modal } = AntdApp.useApp();
  const renderedExtra = Array.isArray(extra)
    ? renderActionDescriptors(extra, { role, modal })
    : injectOperationAnchors(extra);
  const content = injectFormFieldAnchors(children);

  if (!card) {
    return (
      <div className={`proto-form-section proto-form-section-bare ${className}`}>
        {title || renderedExtra ? (
          <div className="proto-bare-section-head">
            {title ? <span className="proto-bare-section-title">{title}</span> : <span />}
            {renderedExtra ? <div className="proto-bare-section-extra">{renderedExtra}</div> : null}
          </div>
        ) : null}
        {content}
      </div>
    );
  }

  return (
    <Card className={`proto-form-section ${className}`} title={title} extra={renderedExtra}>
      {content}
    </Card>
  );
}

export function EmptyState({ icon, title, description, action, compact, className = '' }) {
  const { token } = theme.useToken();
  return (
    <Empty
      className={`proto-empty-state ${compact ? 'compact' : ''} ${className}`}
      image={
        icon ? (
          <span
            className="proto-icon-badge"
            data-token-styled="true"
            style={{ background: token.colorFillTertiary, color: token.colorTextSecondary }}
          >
            {icon}
          </span>
        ) : (
          Empty.PRESENTED_IMAGE_SIMPLE
        )
      }
      description={
        <div>
          <div data-token-styled="true" style={{ color: token.colorText, fontWeight: 500 }}>
            {title || '暂无数据'}
          </div>
          {description ? (
            <div data-token-styled="true" style={{ color: token.colorTextSecondary, marginTop: 4 }}>
              {description}
            </div>
          ) : null}
        </div>
      }
    >
      {action ? <div className="proto-empty-state-actions">{action}</div> : null}
    </Empty>
  );
}

export function ActionBar({ actions, children, footer = true, className = '' }) {
  const { token } = theme.useToken();
  const role = useRole();
  const { projectConfig } = useShell();
  const { modal } = AntdApp.useApp();
  const content = Array.isArray(actions)
    ? renderActionDescriptors(actions, { role, modal })
    : injectOperationAnchors(children);
  const footerText = footer === false ? '' : projectConfig?.copyright || '研发单位：广西计算中心';

  return (
    <div
      className={`page-action-bar ${className}`}
      data-token-styled="true"
      style={{
        background: token.colorBgContainer,
        borderTop: `1px solid ${token.colorBorderSecondary}`,
      }}
    >
      {footerText ? <div className="page-action-footer">{footerText}</div> : null}
      <div className="page-action-main">{content}</div>
    </div>
  );
}

PageHeader.__protoAnchorOwner = true;
FlowActions.__protoAnchorOwner = true;
BatchBar.__protoAnchorOwner = true;
RowActions.__protoAnchorOwner = true;
ActionBar.__protoAnchorOwner = true;
