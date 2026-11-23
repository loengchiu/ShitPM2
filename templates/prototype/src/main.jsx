import { createRoot } from 'react-dom/client';
import { App as AntdApp, ConfigProvider } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import App from './App.jsx';
import projectConfig from './project.config.js';
import { installDevCheck } from './shared/devcheck.js';

document.title = projectConfig.name;
installDevCheck();

createRoot(document.getElementById('root')).render(
  <ConfigProvider locale={zhCN}>
    <AntdApp>
      <App />
    </AntdApp>
  </ConfigProvider>,
);
