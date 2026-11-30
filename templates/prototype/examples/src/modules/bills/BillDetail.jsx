import { useState } from 'react';
import { PageFooter, PageHeader, SectionCard, DetailList, StatusTag, FlowActions } from '../../shared/ui/index.jsx';
import { Button } from '../../shared/ui/primitives/button.jsx';
import { billItems, billLogs, bills, findBill, formatMoney } from '../../data/mock.js';
import { useFeedback, useShell } from '../../shared/ui/index.jsx';

export default function BillDetail({ search }) {
  const { navigate } = useShell();
  const { message } = useFeedback();
  const params = new URLSearchParams(search || '');
  const initial = findBill(params.get('billId'));
  const [record, setRecord] = useState(initial);

  const handleAction = (action) => {
    setRecord((prev) => ({ ...prev, status: action.next || prev.status }));
    message.success(action.successMessage || `${action.label}成功`);
  };

  return (
    <div className="mx-auto w-full max-w-5xl">
      <PageHeader
        prefix="收费管理"
        title="账单详情"
        subtitle={`${record.no} · ${record.period} 账期`}
        onBack={() => navigate('/bills')}
        actions={[{ label: '导出账单', onClick: () => message.success('账单已导出') }]}
      />

      <div className="flex flex-col gap-4">
        <SectionCard title="账单概况" extra={<StatusTag flow="bill" state={record.status} />}>
          <DetailList
            card={false}
            items={[
              { label: '账单编号', field: '账单编号', value: record.no },
              { label: '商户名称', field: '商户名称', value: record.merchant },
              { label: '所属服务区', field: '所属服务区', value: record.area },
              { label: '账期', field: '账期', value: record.period },
              { label: '应收金额', field: '应收金额', value: `${formatMoney(record.amount)} 元` },
              { label: '已收金额', field: '已收金额', value: `${formatMoney(record.received)} 元` },
              { label: '经办人', field: '经办人', value: record.owner },
              { label: '最后更新', field: '最后更新', value: record.updatedAt },
            ]}
          />
        </SectionCard>

        <SectionCard title="费用明细" count={billItems.length}>
          <DetailList
            card={false}
            variant="textarea"
            items={billItems.map((item) => ({
              label: item.name,
              field: item.name,
              value: `${item.basis} · ${formatMoney(item.amount)} 元`,
            }))}
          />
        </SectionCard>

        <SectionCard title="流转记录" count={billLogs.length}>
          <ol className="flex flex-col gap-3 p-4">
            {billLogs.map((log) => (
              <li key={log.id} className="flex gap-3">
                <span className="mt-1 h-2 w-2 shrink-0 rounded-full bg-primary" />
                <div className="min-w-0 text-[13px]">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-medium">{log.action}</span>
                    <span className="text-[12px] text-muted-foreground">{log.time}</span>
                    <span className="text-[12px] text-muted-foreground">{log.user}</span>
                  </div>
                  <div className="text-[12px] text-muted-foreground">{log.note}</div>
                </div>
              </li>
            ))}
          </ol>
        </SectionCard>

        <div className="page-action-bar flex flex-wrap items-center justify-between gap-3 rounded-xl border border-border bg-card px-4 py-3 shadow-sm">
          <div className="flex items-center gap-2 text-[13px] text-muted-foreground">
            当前状态
            <StatusTag flow="bill" state={record.status} />
          </div>
          <FlowActions flow="bill" record={record} onAction={handleAction} size="sm" />
        </div>
      </div>
      <PageFooter />
    </div>
  );
}
