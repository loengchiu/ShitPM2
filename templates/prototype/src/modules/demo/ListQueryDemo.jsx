import { useMemo, useState } from 'react';
import { Button, Col, DatePicker, Form, Input, InputNumber, Modal, Row, Select } from 'antd';
import { PlusOutlined } from '@ant-design/icons';
import { navigate } from '../../shared/useHashRoute.js';
import { useRole } from '../../shared/role.jsx';
import {
  BatchBar,
  DataTable,
  FormSection,
  PageFooter,
  QueryCard,
  RowActions,
  SectionCard,
  StatusTag,
  useFeedback,
} from '../../shared/ui';

const INITIAL_ROWS = [
  {
    id: 'ZD-202611-001',
    merchant: '肯德基（东区店）',
    serviceArea: '松山湖服务区',
    feeType: '固定租金',
    period: '2026-11',
    amount: 12800.0,
    paidAmount: 0,
    status: 'pending',
    remark: '按合同约定每月 25 日前缴纳，含基础物业服务。',
  },
  {
    id: 'ZD-202611-002',
    merchant: '高速便利店（北区）',
    serviceArea: '南宁东服务区',
    feeType: '保底加提成',
    period: '2026-11',
    amount: 6400.0,
    paidAmount: 6400.0,
    status: 'confirmed',
    remark: null,
  },
  {
    id: 'ZD-202611-003',
    merchant: '桂味米粉旗舰店',
    serviceArea: '桂林北服务区',
    feeType: '固定租金',
    period: '2026-11',
    amount: 9200.5,
    paidAmount: 9200.5,
    status: 'settled',
    remark: '对公账户已核销入账',
  },
  {
    id: 'ZD-202611-004',
    merchant: '新能源快充驿站',
    serviceArea: '百色服务区',
    feeType: '按电量分摊',
    period: '2026-10',
    amount: 15000.0,
    paidAmount: 0,
    status: 'rejected',
    remark: '抄表读数待复核',
  },
  {
    id: 'ZD-202611-005',
    merchant: '茶颜驿站（南区店）',
    serviceArea: '南宁东服务区',
    feeType: '固定租金',
    period: '2026-10',
    amount: 7600.0,
    paidAmount: 0,
    status: 'draft',
    remark: '',
  },
  {
    id: 'ZD-202611-006',
    merchant: '沿途汽修服务中心',
    serviceArea: '松山湖服务区',
    feeType: '物业管理费',
    period: '2026-10',
    amount: 11200.0,
    paidAmount: 11200.0,
    status: 'settled',
    remark: '已开具增值税普通发票',
  },
];

const SERVICE_AREAS = ['松山湖服务区', '南宁东服务区', '桂林北服务区', '百色服务区'];
const FEE_TYPES = ['固定租金', '保底加提成', '按电量分摊', '物业管理费'];
const STATUS_OPTIONS = [
  { value: 'draft', label: '草稿' },
  { value: 'pending', label: '待确认' },
  { value: 'confirmed', label: '已确认' },
  { value: 'settled', label: '已缴清' },
  { value: 'rejected', label: '已驳回' },
];

export default function ListQueryDemo() {
  const role = useRole();
  const { message } = useFeedback();
  const [queryForm] = Form.useForm();
  const [createForm] = Form.useForm();
  const [rows, setRows] = useState(INITIAL_ROWS);
  const [filters, setFilters] = useState({});
  const [page, setPage] = useState(1);
  const [selectedRowKeys, setSelectedRowKeys] = useState([]);
  const [createOpen, setCreateOpen] = useState(false);

  const visibleByRole = useMemo(() => {
    if (role.key === 'operator') {
      return rows.filter((r) => r.serviceArea === '松山湖服务区');
    }
    return rows;
  }, [rows, role.key]);

  const filteredRows = useMemo(() => {
    return visibleByRole.filter((row) => {
      if (filters.billNo && !row.id.includes(filters.billNo.trim())) return false;
      if (filters.merchant && !row.merchant.includes(filters.merchant.trim())) return false;
      if (filters.serviceArea && row.serviceArea !== filters.serviceArea) return false;
      if (filters.status && row.status !== filters.status) return false;
      if (filters.feeType && row.feeType !== filters.feeType) return false;
      if (filters.period && row.period !== filters.period.format('YYYY-MM')) return false;
      return true;
    });
  }, [visibleByRole, filters]);

  const handleSearch = (values) => {
    setFilters(values);
    setPage(1);
    setSelectedRowKeys([]);
  };

  const handleReset = () => {
    setFilters({});
    setPage(1);
    setSelectedRowKeys([]);
  };

  const handleBatchConfirm = () => {
    setRows((prev) =>
      prev.map((r) => (selectedRowKeys.includes(r.id) && r.status === 'pending' ? { ...r, status: 'confirmed' } : r)),
    );
    message.success(`已确认所选 ${selectedRowKeys.length} 条账单`);
  };

  const handleBatchReject = () => {
    setRows((prev) => prev.map((r) => (selectedRowKeys.includes(r.id) ? { ...r, status: 'rejected' } : r)));
    message.warning(`已作废 ${selectedRowKeys.length} 条账单`);
  };

  const handleCreate = async () => {
    let values;
    try {
      values = await createForm.validateFields();
    } catch {
      return;
    }
    const nextRow = {
      id: `ZD-202611-${String(rows.length + 1).padStart(3, '0')}`,
      merchant: values.merchant,
      serviceArea: values.serviceArea,
      feeType: values.feeType,
      period: values.period ? values.period.format('YYYY-MM') : '2026-11',
      amount: Number(values.amount || 0),
      paidAmount: 0,
      status: 'pending',
      remark: values.remark || null,
    };
    setRows((prev) => [nextRow, ...prev]);
    setCreateOpen(false);
    createForm.resetFields();
    setPage(1);
    message.success('已新增账单记录');
  };

  const columns = [
    { title: '账单编号', dataIndex: 'id', field: '账单编号', width: 150, fixed: 'start' },
    { title: '商户名称', dataIndex: 'merchant', field: '商户名称', width: 180, valueType: 'text' },
    { title: '所属服务区', dataIndex: 'serviceArea', field: '所属服务区', width: 140 },
    { title: '收费项目', dataIndex: 'feeType', field: '收费项目', width: 120 },
    { title: '账期', dataIndex: 'period', field: '账期', width: 100 },
    { title: '应收金额', dataIndex: 'amount', field: '应收金额', width: 120, valueType: 'money' },
    { title: '实收金额', dataIndex: 'paidAmount', field: '实收金额', width: 120, valueType: 'money' },
    {
      title: '账单状态',
      dataIndex: 'status',
      field: '账单状态',
      width: 110,
      valueType: 'status',
      flow: 'bill',
    },
    { title: '备注', dataIndex: 'remark', field: '备注', width: 200, valueType: 'text' },
    {
      title: '操作',
      key: 'actions',
      width: 170,
      fixed: 'end',
      render: (_, record) => (
        <RowActions
          items={[
            {
              key: 'view',
              label: '查看',
              onClick: () => navigate('/detail?id=' + encodeURIComponent(record.id)),
            },
            {
              key: 'confirm',
              label: '确认',
              roles: ['admin', 'manager'],
              disabled: record.status !== 'pending',
              disabledReason: '仅待确认账单可执行确认',
              onClick: () => {
                setRows((prev) => prev.map((r) => (r.id === record.id ? { ...r, status: 'confirmed' } : r)));
                message.success(`账单 ${record.id} 已确认`);
              },
            },
            {
              key: 'delete',
              label: '删除',
              danger: true,
              roles: ['admin'],
              confirm: {
                title: '确认删除该账单？',
                scope: `将永久移除账单「${record.id}」，该操作不可恢复。`,
              },
              onClick: () => {
                setRows((prev) => prev.filter((r) => r.id !== record.id));
                message.success('账单已删除');
              },
            },
          ]}
        />
      ),
    },
  ];

  return (
    <>
      <QueryCard
        form={queryForm}
        defaultCollapsed
        visibleCount={3}
        onSearch={handleSearch}
        onReset={handleReset}
        items={[
          {
            name: 'billNo',
            label: '账单编号',
            component: <Input placeholder="请输入账单编号" allowClear />,
          },
          {
            name: 'merchant',
            label: '商户名称',
            component: <Input placeholder="请输入商户名称" allowClear />,
          },
          {
            name: 'serviceArea',
            label: '所属服务区',
            component: (
              <Select
                allowClear
                placeholder="全部服务区"
                options={SERVICE_AREAS.map((v) => ({ value: v, label: v }))}
              />
            ),
          },
          {
            name: 'status',
            label: '账单状态',
            component: <Select allowClear placeholder="全部状态" options={STATUS_OPTIONS} />,
          },
          {
            name: 'feeType',
            label: '收费项目',
            component: (
              <Select
                allowClear
                placeholder="全部收费项目"
                options={FEE_TYPES.map((v) => ({ value: v, label: v }))}
              />
            ),
          },
          {
            name: 'period',
            label: '账期',
            component: <DatePicker picker="month" style={{ width: '100%' }} placeholder="请选择账期" />,
          },
        ]}
      />

      <BatchBar
        selectedCount={selectedRowKeys.length}
        onClear={() => setSelectedRowKeys([])}
        actions={[
          {
            key: 'batchConfirm',
            label: '批量确认',
            roles: ['admin', 'manager'],
            onClick: handleBatchConfirm,
          },
          {
            key: 'batchReject',
            label: '批量作废',
            danger: true,
            roles: ['admin'],
            confirm: {
              title: '确认批量作废所选账单？',
              scope: `本次共选中 ${selectedRowKeys.length} 条账单，作废后将转为已驳回状态。`,
            },
            onClick: handleBatchReject,
          },
        ]}
      />

      <SectionCard
        title="账单列表"
        count={filteredRows.length}
        extra={
          role.key !== 'operator' ? (
            <Button type="primary" icon={<PlusOutlined />} onClick={() => setCreateOpen(true)}>
              新增账单
            </Button>
          ) : null
        }
      >
        <DataTable
          rowKey="id"
          columns={columns}
          dataSource={filteredRows}
          scopeHint={{ operator: '仅显示本人负责的松山湖服务区账单' }}
          rowSelection={{
            selectedRowKeys,
            onChange: (keys) => setSelectedRowKeys(keys),
          }}
          pagination={{
            current: page,
            pageSize: 5,
            onChange: (nextPage) => setPage(nextPage),
          }}
        />
      </SectionCard>

      <Modal
        title="新增账单"
        open={createOpen}
        onOk={handleCreate}
        onCancel={() => setCreateOpen(false)}
        okText="保存账单"
        cancelText="取消"
        destroyOnHidden
      >
        <FormSection card={false}>
          <Form form={createForm} layout="vertical">
            <Row gutter={16}>
              <Col span={12}>
                <Form.Item name="merchant" label="商户名称" rules={[{ required: true, message: '请输入商户名称' }]}>
                  <Input placeholder="请输入商户名称" />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item name="serviceArea" label="所属服务区" rules={[{ required: true, message: '请选择服务区' }]}>
                  <Select placeholder="请选择服务区" options={SERVICE_AREAS.map((v) => ({ value: v, label: v }))} />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item name="feeType" label="收费项目" rules={[{ required: true, message: '请选择收费项目' }]}>
                  <Select placeholder="请选择收费项目" options={FEE_TYPES.map((v) => ({ value: v, label: v }))} />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item name="amount" label="应收金额" rules={[{ required: true, message: '请输入应收金额' }]}>
                  <InputNumber min={0} precision={2} style={{ width: '100%' }} placeholder="请输入金额" />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item name="period" label="账期">
                  <DatePicker picker="month" style={{ width: '100%' }} placeholder="请选择账期" />
                </Form.Item>
              </Col>
              <Col span={24}>
                <Form.Item name="remark" label="备注">
                  <Input.TextArea rows={2} placeholder="选填备注" />
                </Form.Item>
              </Col>
            </Row>
          </Form>
        </FormSection>
      </Modal>

      <PageFooter />
    </>
  );
}
