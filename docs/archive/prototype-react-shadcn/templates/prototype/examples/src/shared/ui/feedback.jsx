import { toast } from 'sonner';
import { confirmDanger as runConfirmDanger } from './business.jsx';

export function useFeedback() {
  const message = {
    success: (content) => toast.success(content),
    error: (content) => toast.error(content),
    info: (content) => toast.info(content),
    warning: (content) => toast.warning(content),
    loading: (content) => {
      const id = toast.loading(content);
      return { close: () => toast.dismiss(id) };
    },
  };
  return {
    message,
    notification: {
      open: ({ title, description }) => toast(title || description || ''),
    },
    modal: {
      confirm: (options) => runConfirmDanger(options),
    },
    confirmDanger: (options) => runConfirmDanger(options),
  };
}
