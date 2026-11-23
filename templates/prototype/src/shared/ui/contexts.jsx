import { createContext, useContext } from 'react';

export const RoleContext = createContext({ key: 'admin', name: '管理员' });

export function useRole() {
  return useContext(RoleContext);
}

export const DataStateContext = createContext({
  state: 'normal',
  setState: () => {},
  onRetry: () => {},
});

export function useDataState() {
  return useContext(DataStateContext);
}

export const WorkflowContext = createContext({});

export function useWorkflows() {
  return useContext(WorkflowContext);
}

export const ShellContext = createContext({
  isPrimaryPage: false,
  route: null,
  projectConfig: { name: '', copyright: '研发单位：广西计算中心' },
  navigate: () => {},
});

export function useShell() {
  return useContext(ShellContext);
}

export function resolveFlow(flow, workflows) {
  if (!flow) return null;
  if (typeof flow === 'string') {
    return (workflows && workflows[flow]) || null;
  }
  return flow;
}
