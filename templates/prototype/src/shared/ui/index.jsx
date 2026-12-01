// 业务层唯一出口：39 个具名导出（17 业务组件 + 5 hook + 7 helper + 10 高频基础件）。
// 其余 58 个基础件请按 ../../shared/ui/primitives/<name>.jsx 直引，不走桶导出。
export {
  PageHeader,
  SectionCard,
  MetricCard,
  Toolbar,
  QueryCard,
  DataTable,
  DetailList,
  StatusTag,
  FlowActions,
  BatchBar,
  RowActions,
  IconButton,
  FormSection,
  SplitWorkbench,
  ActionBar,
  EmptyState,
  PageFooter,
  confirmDanger,
} from './business.jsx';

export { RoleContext, WorkflowContext, ShellContext, useRole, useShell, useWorkflows, useDirtyGuard } from './contexts.jsx';
export { useFeedback } from './feedback.jsx';
export { Chart, chartPalette, chartAxis } from './primitives/chart.jsx';

export { Button } from './primitives/button.jsx';
export { Input } from './primitives/input.jsx';
export { Select } from './primitives/select.jsx';
export { Card } from './primitives/card.jsx';
export { Badge } from './primitives/badge.jsx';
export { Label } from './primitives/label.jsx';
export { Table } from './primitives/table.jsx';
export { Dialog } from './primitives/dialog.jsx';
export { Tabs } from './primitives/tabs.jsx';
export { Tooltip } from './primitives/tooltip.jsx';
