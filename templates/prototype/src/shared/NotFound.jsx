import { Button, Card, Result } from 'antd';
import { useShell } from './ui/contexts.jsx';

export default function NotFound() {
  const { navigate, homePath } = useShell();
  return (
    <Card>
      <Result
        status="404"
        title="页面不存在"
        subTitle="当前访问的页面路径无效或尚未登记。"
        extra={
          <Button type="primary" data-ignore-anchor="true" onClick={() => navigate(homePath || '/')}>
            返回首页
          </Button>
        }
      />
    </Card>
  );
}
