let host = null;

function ensureHost() {
  if (host && host.isConnected) return host;
  host = document.createElement("div");
  host.className = "toast-host";
  host.setAttribute("data-toast-host", "");
  document.body.appendChild(host);
  return host;
}

export function notify(message, tone = "info") {
  const toast = document.createElement("div");
  toast.className = "toast";
  toast.dataset.tone = tone;
  toast.setAttribute("role", "status");
  toast.textContent = String(message || "");
  ensureHost().appendChild(toast);
  window.setTimeout(() => {
    toast.remove();
  }, 3200);
  return toast;
}
