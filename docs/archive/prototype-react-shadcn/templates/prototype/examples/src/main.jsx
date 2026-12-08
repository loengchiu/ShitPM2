// 示例入口：与模板 src/main.jsx 相同的零构建外壳，仅路由来自 ./routes.jsx。
import { createRoot } from 'react-dom/client';
import App from './App.jsx';
import projectConfig from './project.config.js';
import { installDevCheck } from './shared/devcheck.js';
import routes from './routes.jsx';

document.title = projectConfig.name;
installDevCheck();

createRoot(document.getElementById('root')).render(<App routes={routes} />);
