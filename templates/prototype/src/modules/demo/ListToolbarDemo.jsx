import { useMemo, useState } from 'react';
import { Button, Form, Input, Select, Tabs } from 'antd';
import { PlusOutlined } from '@ant-design/icons';
import { navigate } from '../../shared/useHashRoute.js';
import { useRole } from '../../shared/role.jsx';
import {
  DataTable,
  PageFooter,
  RowActions,
  SectionCard,
  Toolbar,
  useFeedback,
} from '../../shared/ui';

const INITIAL_RECORDS = [
  {
    id: 'CK-202611-001',
    category: '固定资产',
    dept: '工程维修部',
    applicant: '张工',
    qty: 4,
    applyDate: '2026-11-20',
    status: 'reviewing',
  },
  {
    id: 'CK-202611-002',
    category: '低值易耗品',
    dept: '物业管理部',
    applicant: '李工',
    qty: 30,
    applyDate: '2026-11-19',
    status: 'approved',
  },
  {
    id: 'CK-202611-003',
    category: '办公用品',
    dept: '综合管理部',
    applicant: '王工',
    qty: 12,
    applyDate: '2026-11-18',
    status: 'returned',
  },
  {
    id: 'CK-202611-004',
    category: '固定资产',
    dept: '安全保卫部',
    applicant: '张工',
    qty: 2,
    applyDate: '2026-11-16',
    status: 'draft',
  },
];

const STATUS_TABS = [
  { key: 'all', label: '全部' },
  { key: 'reviewing', label: '待审批' },
  { key: 'approved', label: '已通过' },
  { key: 'returned', label: '已退回' },
];

export default function ListToolbarDemo() {
  const role = useRole();
  const { message } = useFeedback();
  const [rows, setRows] = useState(INITIAL_RECORDS);
  const [activeTab, setActiveTab] = useState('all');
  const [categoryFilter, setCategoryFilter] = useState();
  const [deptFilter, setDeptFilter] = useState();
  const [keyword, setKeyword] = useState('');
  const [page, setPage] = useState(1);

  const filteredRows = useMemo(() => {
    return rows.filter((r) => {
      if (role.key === 'operator' && r.applicant !== '张工') return false;
      if (activeTab !== 'all' && r.status !== activeTab) return false;
      if (categoryFilter && r.category !== categoryFilter) return false;
      if (deptFilter && r.dept !== deptFilter) return false;
      if (keyword && !r.id.includes(keyword.trim()) && !r.applicant.includes(keyword.trim())) return false;
      return true;
    });
  }, [rows, role.key, activeTab, categoryFilter, deptFilter, keyword]);

  const handleTabChange = (key) => {
    setActiveTab(key);
    setPage(1);
  };

  const columns = [
    { title: '申请单号', dataIndex: 'id', field: '申请单号', width: 150 },
    { title: '资产类别', dataIndex: 'category', field: '资产类别', width: 120 },
    { title: '使用部门', dataIndex: 'dept', field: '使用部门', width: 130 },
    { title: '申请人', dataIndex: 'applicant', field: '申请人', width: 100 },
    { title: '出库数量', dataIndex: 'qty', field: '出库数量', width: 100, valueType: 'number' },
    { title: '申请日期', dataIndex: 'applyDate', field: '申请日期', width: 120 },
    { title: '审批状态', dataIndex: 'status', field: '审批状态', width: 110, valueType: 'status', flow: 'outbound' },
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
              onClick: () => navigate('/form-demo?mode=view&id=' + encodeURIComponent(record.id)),
            },
            {
              key: 'approve',
              label: '审批通过',
              roles: ['admin', 'manager'],
              disabled: record.status !== 'reviewing',
              disabledReason: '仅待审批记录可执行审批',
              onClick: () => {
                setRows((prev) => prev.map((r) => (r.id === record.id ? { ...r, status: 'approved' } : r)));
                message.success(`申请单 ${record.id} 已审批通过`);
              },
            },
            {
              key: 'delete',
              label: '删除',
              danger: true,
              roles: ['admin'],
              confirm: {
                title: '确认删除出库记录？',
                scope: `将移除申请单「${record.id}」。`,
              },
              onClick: () => {
                setRows((prev) => prev.filter((r) => r.id !== record.id));
                message.success('记录已删除');
              },
            },
          ]}
        />
      ),
    },
  ];

  return (
    <>
      <SectionCard title="出库申请台账" count={filteredRows.length}>
        <Tabs activeKey={activeTab} onChange={handleTabChange} items={STATUS_TABS} />
        <Toolbar
          actions={
            <Button type="primary" icon={<PlusOutlined />} onClick={() => navigate('/form-demo')}>
              新增出库
            </Button>
          }
        >
          <Form layout="inline">
            <Form.Item label="资产类别" name="category">
              <Select
                allowClear
                placeholder="全部类别"
                style={{ width: 140 }}
                value={categoryFilter}
                onChange={(val) => {
                  setCategoryFilter(val);
                  setPage(1);
                }}
                options={['固定资产', '低值易耗品', '办公用品'].map((v) => ({ value: v, label: v }))}
              />
            </Form.Item>
            <Form.Item label="使用部门" name="dept">
              <Select
                allowClear
                placeholder="全部部门"
                style={{ width: 140 }}
                value={deptFilter}
                onChange={(val) => {
                  setDeptFilter(val);
                  setPage(1);
                }}
                options={['工程维修部', '物业管理部', '综合管理部', '安全保卫部'].map((v) => ({ value: v, label: v }))}
              />
            </Form.Item>
            <Form.Item label="关键词" name="keyword">
              <Input.Search
                allowClear
                placeholder="单号或申请人"
                style={{ width: 180 }}
                value={keyword}
                onChange={(e) => {
                  setKeyword(e.target.value);
                  setPage(1);
                }}
              />
            </Form.Item>
          </Form>
        </Toolbar>

        <DataTable
          rowKey="id"
          columns={columns}
          dataSource={filteredRows}
          scopeHint={{ operator: '仅显示本人发起的出库申请' }}
          pagination={{
            current: page,
            pageSize: 5,
            onChange: (nextPage) => setPage(nextPage),
          }}
        />
      </SectionCard>

      <PageFooter />
    </>
  );
}
