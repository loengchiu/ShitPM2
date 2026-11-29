import { createRoot } from 'react-dom/client';
import { App as AntdApp, ConfigProvider } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import App from './App.jsx';
import projectConfig from './project.config.js';
import { installDevCheck } from './shared/devcheck.js';
import { applyCssVars, vbenTheme } from './theme/vben.js';

document.title = projectConfig.name;
// 首屏渲染前写入视觉 token 变量，保证 global.css 里的壳层尺寸与颜色始终有值
applyCssVars();
installDevCheck();

createRoot(document.getElementById('root')).render(
  <ConfigProvider locale={zhCN} theme={vbenTheme}>
    <AntdApp>
      <App />
    </AntdApp>
  </ConfigProvider>,
);
