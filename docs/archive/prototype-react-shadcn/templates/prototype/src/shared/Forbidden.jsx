import Result from '../shared/ui/primitives/result.jsx';
import { Button } from '../shared/ui/primitives/button.jsx';
import { useShell } from './ui/contexts.jsx';

export default function Forbidden() {
  const { navigate, homePath } = useShell();
  return (
    <div className="rounded-xl border border-border bg-card shadow-sm">
      <Result
        status="403"
        title="无权访问"
        description="当前角色没有该页面的访问权限，请切换角色或返回首页。"
        extra={
          <Button data-ignore-anchor="true" onClick={() => navigate(homePath || '/')}>
            返回首页
          </Button>
        }
      />
    </div>
  );
}
