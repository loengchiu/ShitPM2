import { useState } from 'react';
import { Download } from 'lucide-react';
import { ActionBar, DataTable, PageFooter, SectionCard, StatusTag, Toolbar } from '../../shared/ui/index.jsx';
import { Button } from '../../shared/ui/primitives/button.jsx';
import { Input } from '../../shared/ui/primitives/input.jsx';
import { Tabs, TabsList, TabsTrigger } from '../../shared/ui/primitives/tabs.jsx';
import { structures } from '../../data/mock.js';
import { useFeedback } from '../../shared/ui/index.jsx';

const columns = [
  { key: 'no', field: '出库单号', dataIndex: 'no', title: '出库单号', width: 160 },
  { key: 'asset', field: '资产名称', dataIndex: 'asset', title: '资产名称', ellipsis: true },
  { key: 'area', field: '所属服务区', dataIndex: 'area', title: '所属服务区', width: 130 },
  { key: 'keeper', field: '领用人', dataIndex: 'keeper', title: '领用人', width: 96 },
  { key: 'outAt', field: '出库时间', dataIndex: 'outAt', title: '出库时间', width: 160 },
  {
    key: 'state',
    field: '状态',
    dataIndex: 'state',
    title: '状态',
    width: 96,
    valueType: 'status',
    render: (value) => (
      <StatusTag status={value === '已出库' ? 'success' : 'warning'} text={value} />
    ),
  },
];

export default function StockRecords() {
  const { message } = useFeedback();
  const [tab, setTab] = useState('all');
  const [keyword, setKeyword] = useState('');
  const [applied, setApplied] = useState('');

  const rows = structures.filter((item) => {
    if (tab === 'pending' && item.state !== '待归还') return false;
    if (applied && !item.asset.includes(applied) && !item.no.includes(applied)) return false;
    return true;
  });

  return (
    <div className="mx-auto w-full max-w-7xl">
      <SectionCard title="出库记录" count={rows.length}>
        <div className="border-b border-border px-4 pt-3">
          <Tabs value={tab} onValueChange={setTab}>
            <TabsList>
              <TabsTrigger value="all">全部记录</TabsTrigger>
              <TabsTrigger value="pending">待归还</TabsTrigger>
            </TabsList>
          </Tabs>
        </div>
        <div className="px-4 py-3">
          <Toolbar
            onSearch={() => setApplied(keyword)}
            onReset={() => {
              setKeyword('');
              setApplied('');
            }}
          >
            <Input
              className="w-[240px]"
              placeholder="搜索出库单号或资产名称"
              value={keyword}
              onChange={(event) => setKeyword(event.target.value)}
            />
          </Toolbar>
        </div>
        <DataTable columns={columns} dataSource={rows} rowKey="id" pagination={{ pageSize: 8 }} emptyTitle="暂无出库记录" />
      </SectionCard>

      <ActionBar
        actions={[{ label: '导出记录', icon: <Download size={14} />, onClick: () => message.success('出库记录已导出') }]}
      />
      <PageFooter />
    </div>
  );
}
