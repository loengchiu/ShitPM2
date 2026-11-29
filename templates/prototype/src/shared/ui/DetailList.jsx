import { Card, Descriptions, Empty, Skeleton } from 'antd';
import { useRole } from './contexts.jsx';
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
  card = true,
  loading = false,
  className = '',
}) {
  const role = useRole();
  const effectiveColumn = column !== undefined ? column : variant === 'pair' ? 2 : 1;
  const listClass = variant === 'pair' ? 'detail-list' : 'detail-list-textarea';
  const colClass = variant === 'pair' && typeof effectiveColumn === 'number'
    ? ` detail-list-cols-${effectiveColumn}`
    : '';
  const anchoredExtra = injectOperationAnchors(extra);
  const wrapCard = (content, useCardHeader = true) =>
    card ? (
      <Card
        className={`${listClass}-card ${className}`}
        title={useCardHeader ? title : undefined}
        extra={useCardHeader ? anchoredExtra : undefined}
      >
        {content}
      </Card>
    ) : (
      <div className={`${listClass}-bare ${className}`}>{content}</div>
    );

  if (loading) {
    return wrapCard(<Skeleton active paragraph={{ rows: 3 }} />);
  }

  if (!items || items.length === 0) {
    return wrapCard(<Empty image={Empty.PRESENTED_IMAGE_SIMPLE} description="暂无详情数据" />);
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

  if (effectiveColumn > 1 && descItems.length > 0 && descItems.every((item) => typeof item.span !== 'string')) {
    const totalSpan = descItems.reduce((sum, item) => sum + (Number(item.span) || 1), 0);
    const remainder = totalSpan % effectiveColumn;
    const lastIndex = descItems.length - 1;
    if (remainder !== 0 && descItems[lastIndex].span === undefined) {
      descItems[lastIndex] = { ...descItems[lastIndex], span: effectiveColumn - remainder + 1 };
    }
  }

  return wrapCard(
    <Descriptions
      className={`${listClass}${colClass}`}
      title={card ? undefined : title}
      extra={card ? undefined : anchoredExtra}
      column={effectiveColumn}
      colon={false}
      items={descItems}
    />,
    true,
  );
}
