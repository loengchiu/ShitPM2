import { Button, Card, Result } from 'antd';
import { navigate } from './useHashRoute.js';

export default function NotFound() {
  return (
    <Card>
      <Result
        status="404"
        title="页面不存在"
        subTitle="当前访问的页面路径无效或尚未登记。"
        extra={
          <Button type="primary" data-operation="返回首页" onClick={() => navigate('/')}>
            返回首页
          </Button>
        }
      />
    </Card>
  );
}
