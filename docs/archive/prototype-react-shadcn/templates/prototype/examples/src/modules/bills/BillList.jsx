import { useMemo, useState } from 'react';
import { Download, Plus } from 'lucide-react';
import {
  DataTable,
  PageFooter,
  QueryCard,
  RowActions,
  SectionCard,
  StatusTag,
} from '../../shared/ui/index.jsx';
import { Button } from '../../shared/ui/primitives/button.jsx';
import { Input } from '../../shared/ui/primitives/input.jsx';
import { SelectControl } from '../../shared/ui/primitives/form.jsx';
import { bills, formatMoney } from '../../data/mock.js';
import { workflows } from '../../workflow.js';
import { useFeedback, useShell } from '../../shared/ui/index.jsx';

const EMPTY = { no: '', merchant: '', status: '', area: '', period: '', owner: '' };

const statusOptions = Object.entries(workflows.bill.states).map(([value, state]) => ({ value, label: state.label }));
const areaOptions = Array.from(new Set(bills.map((bill) => bill.area))).map((area) => ({ value: area, label: area }));

export default function BillList() {
  const { navigate } = useShell();
  const { message } = useFeedback();
  const [filters, setFilters] = useState(EMPTY);
  const [applied, setApplied] = useState(EMPTY);

  const filtered = useMemo(
    () =>
      bills.filter((bill) => {
        if (applied.no && !bill.no.includes(applied.no.trim())) return false;
        if (applied.merchant && !bill.merchant.includes(applied.merchant.trim())) return false;
        if (applied.status && bill.status !== applied.status) return false;
        if (applied.area && bill.area !== applied.area) return false;
        if (applied.period && bill.period !== applied.period) return false;
        if (applied.owner && !bill.owner.includes(applied.owner.trim())) return false;
        return true;
      }),
    [applied],
  );

  const columns = [
    { key: 'no', field: '账单编号', dataIndex: 'no', title: '账单编号', width: 150 },
    { key: 'merchant', field: '商户名称', dataIndex: 'merchant', title: '商户名称', ellipsis: true },
    { key: 'area', field: '所属服务区', dataIndex: 'area', title: '所属服务区', width: 130 },
    { key: 'period', field: '账期', dataIndex: 'period', title: '账期', width: 88 },
    { key: 'amount', field: '应收金额', dataIndex: 'amount', title: '应收金额（元）', width: 130, valueType: 'money' },
    { key: 'received', field: '已收金额', dataIndex: 'received', title: '已收金额（元）', width: 130, valueType: 'money' },
    {
      key: 'ratio',
      field: '回收率',
      title: '回收率',
      width: 96,
      valueType: 'percent',
      render: (_, row) => `${((row.received / row.amount) * 100).toFixed(1)}%`,
    },
    { key: 'status', field: '状态', dataIndex: 'status', title: '状态', width: 96, valueType: 'status', flow: 'bill' },
    {
      key: 'actions',
      field: '操作',
      title: '操作',
      width: 120,
      fixed: 'end',
      isAction: true,
      render: (_, row) => (
        <RowActions
          items={[
            { label: '详情', onClick: () => navigate(`/bills/detail?billId=${row.id}`) },
            ...(row.status === 'draft'
              ? [{ label: '提交', confirm: '确认提交该账单？', onClick: () => message.success('账单已提交') }]
              : []),
          ]}
        />
      ),
    },
  ];

  return (
    <div className="mx-auto w-full max-w-7xl">
      <QueryCard
        defaultCollapsed
        visibleCount={4}
        initialValues={EMPTY}
        items={[
          { name: 'no', label: '账单编号', span: 6, render: () => <Input value={filters.no} placeholder="请输入账单编号" onChange={(event) => setFilters({ ...filters, no: event.target.value })} /> },
          { name: 'merchant', label: '商户名称', span: 6, render: () => <Input value={filters.merchant} placeholder="请输入商户名称" onChange={(event) => setFilters({ ...filters, merchant: event.target.value })} /> },
          { name: 'status', label: '账单状态', span: 6, render: () => <SelectControl options={statusOptions} value={filters.status} onChange={(value) => setFilters({ ...filters, status: value })} /> },
          { name: 'area', label: '所属服务区', span: 6, render: () => <SelectControl options={areaOptions} value={filters.area} onChange={(value) => setFilters({ ...filters, area: value })} /> },
          { name: 'period', label: '账期', span: 6, render: () => <Input type="month" value={filters.period} onChange={(event) => setFilters({ ...filters, period: event.target.value })} /> },
          { name: 'owner', label: '经办人', span: 6, render: () => <Input value={filters.owner} placeholder="请输入经办人" onChange={(event) => setFilters({ ...filters, owner: event.target.value })} /> },
        ]}
        onSearch={(values) => setApplied(values)}
        onReset={() => {
          setFilters(EMPTY);
          setApplied(EMPTY);
        }}
      />

      <div className="mt-4">
        <SectionCard
          title="账单列表"
          count={filtered.length}
          extra={
            <RowActions
              items={[
                { label: '导出', operation: '导出', onClick: () => message.success('导出任务已创建') },
                { label: '新建账单', operation: '新建账单', onClick: () => message.info('新建账单字段待 Design 确认') },
              ]}
            />
          }
        >
          <DataTable
            columns={columns}
            dataSource={filtered}
            rowKey="id"
            pagination={{ pageSize: 8 }}
            emptyTitle="没有符合条件的账单"
            emptyDescription="调整查询条件后重试"
          />
        </SectionCard>
      </div>
      <PageFooter />
    </div>
  );
}
