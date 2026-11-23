import { useMemo } from 'react';
import { Button, Col, Row } from 'antd';
import {
  AlertOutlined,
  BarChartOutlined,
  CheckCircleOutlined,
  PlusOutlined,
  UnorderedListOutlined,
} from '@ant-design/icons';
import { navigate } from '../../shared/useHashRoute.js';
import { useRole } from '../../shared/role.jsx';
import {
  Chart,
  DataTable,
  MetricCard,
  PageFooter,
  RowActions,
  SectionCard,
  StatusTag,
  chartAxis,
  chartPalette,
} from '../../shared/ui';

const INITIAL_BILLS = [
  {
    id: 'ZD-202611-001',
    merchant: '肯德基（东区店）',
    serviceArea: '松山湖服务区',
    amount: 12800.0,
    status: 'pending',
    owner: '张工',
    dueDate: '2026-11-25',
  },
  {
    id: 'ZD-202611-002',
    merchant: '高速便利店（北区）',
    serviceArea: '南宁东服务区',
    amount: 6400.0,
    status: 'confirmed',
    owner: '李工',
    dueDate: '2026-11-26',
  },
  {
    id: 'ZD-202611-003',
    merchant: '桂味米粉旗舰店',
    serviceArea: '桂林北服务区',
    amount: 9200.5,
    status: 'settled',
    owner: '张工',
    dueDate: '2026-11-20',
  },
  {
    id: 'ZD-202611-004',
    merchant: '新能源快充驿站',
    serviceArea: '百色服务区',
    amount: 15000.0,
    status: 'rejected',
    owner: '王工',
    dueDate: '2026-11-28',
  },
];

export default function Home() {
  const role = useRole();
  const canMaintain = role.key !== 'operator';
  const visibleRows = canMaintain ? INITIAL_BILLS : INITIAL_BILLS.filter((r) => r.owner === '张工');

  const chartOption = useMemo(
    () => ({
      color: chartPalette,
      tooltip: { trigger: 'axis' },
      grid: { left: 16, right: 16, top: 24, bottom: 8, containLabel: true },
      xAxis: { type: 'category', data: ['7月', '8月', '9月', '10月', '11月'], ...chartAxis },
      yAxis: { type: 'value', ...chartAxis },
      series: [
        {
          name: '月度实收（万元）',
          type: 'line',
          smooth: true,
          data: [86, 92, 95, 108, 114],
          lineStyle: { width: 2 },
        },
      ],
    }),
    [],
  );

  const columns = [
    { title: '账单编号', dataIndex: 'id', field: '账单编号', width: 150 },
    { title: '商户名称', dataIndex: 'merchant', field: '商户名称', width: 180, valueType: 'text' },
    { title: '所属服务区', dataIndex: 'serviceArea', field: '所属服务区', width: 140 },
    { title: '应收金额', dataIndex: 'amount', field: '应收金额', width: 120, valueType: 'money' },
    {
      title: '状态',
      dataIndex: 'status',
      field: '账单状态',
      width: 110,
      render: (value) => <StatusTag flow="bill" state={value} />,
    },
    { title: '经办人', dataIndex: 'owner', field: '经办人', width: 100 },
    { title: '应收日期', dataIndex: 'dueDate', field: '应收日期', width: 120 },
    {
      title: '操作',
      key: 'actions',
      width: 150,
      fixed: 'end',
      render: (_, record) => (
        <RowActions
          items={[
            {
              key: 'detail',
              label: '查看',
              onClick: () => navigate('/detail?id=' + encodeURIComponent(record.id)),
            },
            {
              key: 'handle',
              label: '去台账',
              roles: ['admin', 'manager'],
              onClick: () => navigate('/list-query'),
            },
          ]}
        />
      ),
    },
  ];

  return (
    <>
      <Row gutter={[16, 16]}>
        <Col xs={12} md={6}>
          <MetricCard
            title="本月待确认账单"
            value={12}
            trend="up"
            trendLabel="较上月 +3"
            icon={<UnorderedListOutlined />}
          />
        </Col>
        <Col xs={12} md={6}>
          <MetricCard
            title="本月实收总额"
            value="114.6"
            suffix="万元"
            trend="up"
            trendLabel="环比 +5.5%"
            icon={<BarChartOutlined />}
          />
        </Col>
        <Col xs={12} md={6}>
          <MetricCard
            title="已核销完成"
            value={36}
            trend="up"
            trendLabel="核销率 75%"
            icon={<CheckCircleOutlined />}
          />
        </Col>
        <Col xs={12} md={6}>
          <MetricCard title="逾期预警" value={2} suffix="笔" icon={<AlertOutlined />} />
        </Col>
      </Row>

      <SectionCard title="近五月收款趋势">
        <Chart option={chartOption} height={240} />
      </SectionCard>

      <SectionCard
        title="近期待办账单"
        count={visibleRows.length}
        extra={
          <Button type="primary" icon={<PlusOutlined />} onClick={() => navigate('/form-demo')}>
            新建出库申请
          </Button>
        }
      >
        <DataTable
          rowKey="id"
          columns={columns}
          dataSource={visibleRows}
          scopeHint={{ operator: '仅显示本人经办的账单记录' }}
          pagination={false}
        />
      </SectionCard>

      <PageFooter />
    </>
  );
}
