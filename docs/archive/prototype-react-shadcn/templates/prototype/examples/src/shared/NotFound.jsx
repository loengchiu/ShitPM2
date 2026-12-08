import Result from '../shared/ui/primitives/result.jsx';
import { Button } from '../shared/ui/primitives/button.jsx';
import { useShell } from './ui/contexts.jsx';

export default function NotFound() {
  const { navigate, homePath } = useShell();
  return (
    <div className="rounded-xl border border-border bg-card shadow-sm">
      <Result
        status="404"
        title="页面不存在"
        description="当前访问的页面路径无效或尚未登记。"
        extra={
          <Button data-ignore-anchor="true" onClick={() => navigate(homePath || '/')}>
            返回首页
          </Button>
        }
      />
    </div>
  );
}
