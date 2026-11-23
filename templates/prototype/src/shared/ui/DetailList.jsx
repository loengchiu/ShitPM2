import { Button, Card, Descriptions, Empty, Result, Skeleton } from 'antd';
import { useDataState, useRole } from './contexts.jsx';
import { injectOperationAnchors } from './anchors.jsx';

function formatDetailValue(value) {
  if (value === null || value === undefined || value === '') {
    return '—';
  }
  return value;
}

export default function DetailList({
  title,
  extra,
  items = [],
  variant = 'pair',
  column,
  stateful = true,
  className = '',
}) {
  const role = useRole();
  const { state: dataState, onRetry } = useDataState();
  const effectiveColumn = column !== undefined ? column : variant === 'pair' ? 2 : 1;
  const listClass = variant === 'pair' ? 'detail-list' : 'detail-list-textarea';
  const effectiveState = stateful ? dataState : 'normal';
  const anchoredExtra = injectOperationAnchors(extra);

  if (effectiveState === 'loading') {
    return (
      <Card className={`${listClass}-card ${className}`} title={title} extra={anchoredExtra} style={{ marginBottom: 16 }}>
        <Skeleton active paragraph={{ rows: 3 }} />
      </Card>
    );
  }

  if (effectiveState === 'empty') {
    return (
      <Card className={`${listClass}-card ${className}`} title={title} extra={anchoredExtra} style={{ marginBottom: 16 }}>
        <Empty image={Empty.PRESENTED_IMAGE_SIMPLE} description="暂无详情数据" />
      </Card>
    );
  }

  if (effectiveState === 'error') {
    return (
      <Card className={`${listClass}-card ${className}`} title={title} extra={anchoredExtra} style={{ marginBottom: 16 }}>
        <Result
          status="error"
          title="详情加载失败"
          extra={
            <Button size="small" data-ignore-anchor="true" onClick={onRetry}>
              重新加载
            </Button>
          }
        />
      </Card>
    );
  }

  const visibleItems = (items || []).filter((it) => !it.roles || it.roles.includes(role.key));

  const descItems = visibleItems.map(({ label, field, value, children, roles: _roles, ...rest }) => {
    const rawField =
      field !== undefined && field !== null
        ? String(field).trim()
        : typeof label === 'string'
          ? label.trim()
          : '';
    if (!rawField) {
      console.warn('[锚点] DetailList 项缺少 field/label，已输出空 data-field');
    }
    const content = children !== undefined ? children : value;
    return {
      label: <span data-field={rawField}>{label}</span>,
      children: <span data-field={rawField}>{formatDetailValue(content)}</span>,
      ...rest,
    };
  });

  return (
    <Card className={`${listClass}-card ${className}`} style={{ marginBottom: 16 }}>
      <Descriptions
        className={listClass}
        title={title}
        extra={anchoredExtra}
        bordered
        column={effectiveColumn}
        items={descItems}
      />
    </Card>
  );
}
