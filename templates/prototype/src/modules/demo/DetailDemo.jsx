import { useState } from 'react';
import { navigate } from '../../shared/useHashRoute.js';
import {
  ActionBar,
  DataTable,
  DetailList,
  FlowActions,
  PageFooter,
  PageHeader,
  SectionCard,
  StatusTag,
  useFeedback,
} from '../../shared/ui';

const PAYMENT_COLUMNS = [
  { title: '缴费账期', dataIndex: 'period', field: '缴费账期', width: 120 },
  { title: '应收金额', dataIndex: 'amount', field: '应收金额', width: 120, valueType: 'money' },
  { title: '实收金额', dataIndex: 'paid', field: '实收金额', width: 120, valueType: 'money' },
  { title: '收款日期', dataIndex: 'date', field: '收款日期', width: 130 },
  { title: '收款方式', dataIndex: 'method', field: '收款方式', width: 120 },
  {
    title: '状态',
    dataIndex: 'status',
    field: '明细状态',
    width: 110,
    valueType: 'status',
    flow: 'bill',
  },
];

const PAYMENT_RECORDS = [
  { key: 1, period: '2026-10', amount: 12800, paid: 12800, date: '2026-10-25', method: '银行转账', status: 'settled' },
  { key: 2, period: '2026-09', amount: 12800, paid: 12800, date: '2026-09-24', method: '银行转账', status: 'settled' },
  { key: 3, period: '2026-08', amount: 12800, paid: 12800, date: '2026-08-25', method: '对公转账', status: 'settled' },
];

export default function DetailDemo({ query }) {
  const { message } = useFeedback();
  const billId = query && query.get('id') ? query.get('id') : 'ZD-202611-001';
  const [record, setRecord] = useState({ id: billId, status: 'pending' });

  const baseInfo = [
    { label: '账单编号', value: record.id },
    { label: '商户名称', value: '肯德基（东区店）' },
    { label: '所属服务区', value: '松山湖服务区' },
    { label: '合同编号', value: 'HT-2026-0032' },
    { label: '租赁面积', value: '180 ㎡' },
    { label: '租赁期限', value: '2026-04-01 ~ 2027-03-31' },
    { label: '月租金', value: '12,800.00 元' },
    { label: '联系人', value: '王经理', roles: ['admin', 'manager'] },
    { label: '联系电话', value: '138****6621', roles: ['admin', 'manager'] },
    { label: '补充协议', value: null },
  ];

  const paymentInfo = [
    { label: '缴费周期', value: '按月' },
    { label: '收款方式', value: '银行转账' },
    { label: '开票类型', value: '增值税普通发票' },
    { label: '开票抬头', value: '东莞市肯德基餐饮有限公司' },
    { label: '税率', value: '6%' },
    { label: '下次应收日', value: '2026-11-25' },
  ];

  const noteInfo = [
    {
      label: '备注',
      value: '该商户为 2026 年 4 月签约商户，租金按合同约定每月 25 日前缴纳，水电费按实际用量另行结算。',
    },
  ];

  const handleFlowAction = (action) => {
    const nextStateMap = {
      submit: 'pending',
      confirm: 'confirmed',
      settle: 'settled',
      reject: 'rejected',
    };
    const nextStatus = nextStateMap[action.key];
    if (nextStatus) {
      setRecord((prev) => ({ ...prev, status: nextStatus }));
      message.success(`已执行「${action.label}」`);
    }
  };

  return (
    <>
      <PageHeader
        title="商户详情"
        subtitle={`账单编号 ${record.id} · 合同编号 HT-2026-0032`}
        onBack={() => navigate('/list-query')}
        actions={<StatusTag flow="bill" state={record.status} />}
      />

      <DetailList title="基本信息" items={baseInfo} variant="pair" />
      <DetailList title="缴费信息" items={paymentInfo} variant="pair" />

      <SectionCard title="历史收款明细">
        <DataTable columns={PAYMENT_COLUMNS} dataSource={PAYMENT_RECORDS} pagination={false} />
      </SectionCard>

      <DetailList title="补充信息" items={noteInfo} variant="text" />

      <PageFooter />

      <ActionBar>
        <FlowActions flow="bill" record={record} onAction={handleFlowAction} />
      </ActionBar>
    </>
  );
}
