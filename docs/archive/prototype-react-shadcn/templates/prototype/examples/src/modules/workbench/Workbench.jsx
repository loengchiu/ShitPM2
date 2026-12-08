import { CalendarClock, CircleDollarSign, ReceiptText, TriangleAlert } from 'lucide-react';
import { Badge } from '../../shared/ui/primitives/badge.jsx';
import { Button } from '../../shared/ui/primitives/button.jsx';
import { Chart, chartAxis, chartPalette } from '../../shared/ui/primitives/chart.jsx';
import { useShell, MetricCard, PageFooter, SectionCard, Toolbar } from '../../shared/ui/index.jsx';
import { bills, formatMoney, todos, trend } from '../../data/mock.js';

const TODO_TONE = { warning: 'secondary', info: 'outline', danger: 'destructive' };

const trendOption = {
  color: chartPalette,
  grid: { left: 8, right: 8, top: 16, bottom: 8, containLabel: true },
  tooltip: { trigger: 'axis' },
  xAxis: { type: 'category', data: trend.map((item) => item.month), ...chartAxis },
  yAxis: { type: 'value', name: '万元', ...chartAxis },
  series: [
    {
      type: 'line',
      smooth: true,
      symbolSize: 6,
      data: trend.map((item) => item.value),
      areaStyle: { opacity: 0.08 },
    },
  ],
};

const mixOption = {
  color: chartPalette,
  grid: { left: 8, right: 8, top: 16, bottom: 8, containLabel: true },
  tooltip: { trigger: 'axis' },
  xAxis: { type: 'category', data: ['松山湖', '南宁东', '钦州', '北海'], ...chartAxis },
  yAxis: { type: 'value', ...chartAxis },
  series: [{ type: 'bar', barWidth: 22, data: [86, 64, 42, 28] }],
};

const pieOption = {
  color: chartPalette,
  tooltip: { trigger: 'item' },
  legend: { bottom: 0, textStyle: { fontSize: 12, color: chartAxis.axisLabel.color } },
  series: [
    {
      type: 'pie',
      radius: ['46%', '68%'],
      center: ['50%', '44%'],
      label: { show: false },
      data: [
        { name: '已缴清', value: 62 },
        { name: '已确认', value: 18 },
        { name: '待确认', value: 12 },
        { name: '已驳回', value: 5 },
        { name: '草稿', value: 3 },
      ],
    },
  ],
};

export default function Workbench() {
  const { navigate } = useShell();
  const pending = bills.filter((bill) => bill.status === 'pending').length;
  const receivable = bills.reduce((sum, bill) => sum + (bill.amount - bill.received), 0);

  return (
    <div className="mx-auto w-full max-w-7xl">
      <Toolbar
        title="快捷入口"
        actions={[
          { label: '新建账单', primary: true, onClick: () => navigate('/bills') },
          { label: '批量核销', onClick: () => navigate('/bills/batch-settle') },
          { label: '出库申请', onClick: () => navigate('/stock/apply') },
        ]}
      />
      <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard title="本月应收" value="14.87" suffix="万元" trend="up" trendLabel="较上月 +8.2%" icon={<CircleDollarSign size={16} />} />
        <MetricCard title="待确认账单" value={pending} suffix="笔" trendLabel="最早一笔已滞留 2 天" icon={<ReceiptText size={16} />} />
        <MetricCard title="累计欠费" value={formatMoney(receivable)} suffix="元" trendLabel="涉及 4 家商户" icon={<TriangleAlert size={16} />} />
        <MetricCard title="平均核销周期" value="6.4" suffix="天" trend="down" trendLabel="较上月 -0.8 天" icon={<CalendarClock size={16} />} />
      </div>

      <div className="mt-4 grid grid-cols-1 gap-4 xl:grid-cols-3">
        <SectionCard title="近 6 个月回款趋势" className="xl:col-span-2">
          <div className="p-4">
            <Chart option={trendOption} height={260} />
          </div>
        </SectionCard>
        <SectionCard title="账单状态分布">
          <div className="p-4">
            <Chart option={pieOption} height={260} />
          </div>
        </SectionCard>
      </div>

      <div className="mt-4 grid grid-cols-1 gap-4 xl:grid-cols-3">
        <SectionCard title="各服务区应收" className="xl:col-span-2">
          <div className="p-4">
            <Chart option={mixOption} height={220} />
          </div>
        </SectionCard>
        <SectionCard title="待办事项">
          <div className="flex flex-col gap-2 p-4">
            {todos.map((todo) => (
              <Button
                key={todo.id}
                type="button"
                variant="ghost"
                operation={todo.title}
                data-no-wrap-check
                onClick={() => navigate(todo.path)}
                className="flex h-auto cursor-pointer items-start justify-start gap-2 whitespace-normal rounded-md border border-border p-2.5 text-left hover:bg-accent"
              >
                <Badge variant={TODO_TONE[todo.level] || 'secondary'} className="mt-0.5 shrink-0">
                  {todo.level === 'danger' ? '紧急' : todo.level === 'warning' ? '待办' : '提示'}
                </Badge>
                <span className="min-w-0">
                  <span className="block text-[13px]">{todo.title}</span>
                  <span className="mt-0.5 block text-[12px] text-muted-foreground">{todo.desc}</span>
                </span>
              </Button>
            ))}
          </div>
        </SectionCard>
      </div>

      <div className="mt-4">
        <SectionCard title="最近账单" count={bills.length} extra={<Button variant="link" size="sm" onClick={() => navigate('/bills')}>查看全部</Button>}>
          <div className="divide-y divide-border">
            {bills.slice(0, 5).map((bill) => (
              <Button
                key={bill.id}
                type="button"
                variant="ghost"
                operation="查看账单"
                data-no-wrap-check
                onClick={() => navigate(`/bills/detail?billId=${bill.id}`)}
                className="flex h-auto w-full items-center justify-between gap-3 whitespace-normal px-4 py-3 text-left hover:bg-accent"
              >
                <span className="min-w-0">
                  <span className="block truncate text-[14px]">{bill.merchant}</span>
                  <span className="text-[12px] text-muted-foreground">{bill.no} · {bill.period}</span>
                </span>
                <span className="shrink-0 tabular-nums text-[14px]">{formatMoney(bill.amount)}</span>
              </Button>
            ))}
          </div>
        </SectionCard>
      </div>
      <PageFooter />
    </div>
  );
}
