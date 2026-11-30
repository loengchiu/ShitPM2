import { createContext, useContext, useEffect } from 'react';

export const RoleContext = createContext({ key: 'admin', name: '管理员' });
export const RoleSetterContext = createContext(() => {});

export function useRole() {
  return useContext(RoleContext);
}

export function useRoleSetter() {
  return useContext(RoleSetterContext);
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
  homePath: '/',
  registerLeaveGuard: null,
  setRole: () => {},
});

export function useShell() {
  return useContext(ShellContext);
}

export function useDirtyGuard(dirty, message = '当前页面有未保存的修改，确定放弃并离开吗？') {
  const { registerLeaveGuard, navigate } = useShell();
  useEffect(() => {
    if (typeof registerLeaveGuard !== 'function') return undefined;
    if (!dirty) {
      registerLeaveGuard(null);
      return undefined;
    }
    registerLeaveGuard(() => message);
    return () => registerLeaveGuard(null);
  }, [dirty, message, registerLeaveGuard]);
  return { requestNavigation: navigate };
}

export function resolveFlow(flow, workflows) {
  if (!flow) return null;
  if (typeof flow === 'string') return (workflows && workflows[flow]) || null;
  return flow;
}
