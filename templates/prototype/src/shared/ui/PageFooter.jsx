import { useShell } from './contexts.jsx';

export default function PageFooter({ text }) {
  const { projectConfig } = useShell();
  const label = text || (projectConfig && projectConfig.copyright) || '研发单位：广西计算中心';
  return <div className="page-footer">{label}</div>;
}
