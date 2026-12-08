import { createRoot } from 'react-dom/client';
import App from './App.jsx';
import projectConfig from './project.config.js';
import { installDevCheck } from './shared/devcheck.js';

document.title = projectConfig.name;
installDevCheck();

createRoot(document.getElementById('root')).render(<App />);
