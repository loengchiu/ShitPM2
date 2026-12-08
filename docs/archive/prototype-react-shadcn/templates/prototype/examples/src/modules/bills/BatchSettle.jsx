import { useState } from 'react';
import { BatchBar, DataTable, PageFooter, SectionCard } from '../../shared/ui/index.jsx';
import { bills, formatMoney } from '../../data/mock.js';
import { useFeedback } from '../../shared/ui/index.jsx';

export default function BatchSettle() {
  const { message } = useFeedback();
  const [selected, setSelected] = useState(['b-002', 'b-003']);
  const candidates = bills.filter((bill) => ['pending', 'confirmed'].includes(bill.status));
  const total = candidates.filter((bill) => selected.includes(bill.id)).reduce((sum, bill) => sum + (bill.amount - bill.received), 0);

  const columns = [
    { key: 'no', field: '账单编号', dataIndex: 'no', title: '账单编号', width: 150 },
    { key: 'merchant', field: '商户名称', dataIndex: 'merchant', title: '商户名称', ellipsis: true },
    { key: 'area', field: '所属服务区', dataIndex: 'area', title: '所属服务区', width: 130 },
    { key: 'amount', field: '应收金额', dataIndex: 'amount', title: '应收金额（元）', width: 130, valueType: 'money' },
    {
      key: 'unpaid',
      field: '待核销金额',
      title: '待核销金额（元）',
      width: 150,
      valueType: 'money',
      render: (_, row) => formatMoney(row.amount - row.received),
    },
    { key: 'owner', field: '经办人', dataIndex: 'owner', title: '经办人', width: 96 },
  ];

  return (
    <div className="mx-auto w-full max-w-7xl">
      <SectionCard title="待核销账单" count={candidates.length}>
        <div className="px-4 pt-3">
          <BatchBar
            selectedCount={selected.length}
            onClear={() => setSelected([])}
            actions={[
              {
                label: '批量核销',
                primary: true,
                confirm: {
                  title: '确认批量核销？',
                  content: `将核销 ${selected.length} 笔账单，合计 ${formatMoney(total)} 元，核销后不可撤销。`,
                },
                onClick: () => {
                  message.success(`已核销 ${selected.length} 笔账单`);
                  setSelected([]);
                },
              },
            ]}
          />
        </div>
        <DataTable
          columns={columns}
          dataSource={candidates}
          rowKey="id"
          pagination={{ pageSize: 8 }}
          rowSelection={{ selectedRowKeys: selected, onChange: setSelected }}
          emptyTitle="暂无待核销账单"
        />
      </SectionCard>
      <PageFooter />
    </div>
  );
}
