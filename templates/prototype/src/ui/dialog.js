function appendContent(target, content) {
  if (content instanceof Node) {
    target.appendChild(content);
  } else if (typeof content === "string") {
    target.innerHTML = content;
  }
}

export function openModal({
  title,
  body = "",
  footer = "",
  onMount
}) {
  const dialog = document.createElement("dialog");
  dialog.className = "dialog";
  dialog.setAttribute("role", "dialog");
  dialog.setAttribute("aria-modal", "true");

  const head = document.createElement("div");
  head.className = "dialog-head";
  const heading = document.createElement("h2");
  heading.className = "dialog-title";
  heading.setAttribute("data-dialog-title", "");
  heading.textContent = title || "操作";
  const closeButton = document.createElement("button");
  closeButton.type = "button";
  closeButton.className = "dialog-close";
  closeButton.setAttribute("data-dialog-close", "");
  closeButton.setAttribute("data-ignore-anchor", "true");
  closeButton.setAttribute("aria-label", "关闭");
  closeButton.textContent = "×";
  head.append(heading, closeButton);

  const bodyEl = document.createElement("div");
  bodyEl.className = "dialog-body";
  appendContent(bodyEl, body);

  const footerEl = document.createElement("div");
  footerEl.className = "dialog-footer";
  footerEl.setAttribute("data-dialog-footer", "");
  appendContent(footerEl, footer);

  dialog.append(head, bodyEl, footerEl);
  document.body.appendChild(dialog);

  let closed = false;
  const close = (value) => {
    if (closed) return;
    closed = true;
    if (dialog.open) dialog.close();
    dialog.remove();
    if (typeof value !== "undefined") {
      dialog.__resolve?.(value);
    }
  };

  closeButton.addEventListener("click", () => close(false));
  dialog.addEventListener("cancel", (event) => {
    event.preventDefault();
    close(false);
  });
  dialog.addEventListener("click", (event) => {
    if (event.target === dialog) close(false);
  });

  dialog.showModal();
  if (typeof onMount === "function") onMount({ dialog, body: bodyEl, footer: footerEl, close });
  return { dialog, body: bodyEl, footer: footerEl, close };
}

export function confirmDialog({
  title = "请确认",
  message = "确认继续吗？",
  confirmText = "确认",
  cancelText = "取消",
  tone = "primary"
}) {
  return new Promise((resolve) => {
    let settled = false;
    const finish = (value) => {
      if (settled) return;
      settled = true;
      resolve(value);
    };
    const footer = document.createElement("div");
    const cancel = document.createElement("button");
    cancel.type = "button";
    cancel.className = "btn";
    cancel.setAttribute("data-ignore-anchor", "true");
    cancel.textContent = cancelText;
    const confirm = document.createElement("button");
    confirm.type = "button";
    confirm.className = "btn";
    confirm.dataset.tone = tone === "danger" ? "danger" : "primary";
    confirm.setAttribute("data-ignore-anchor", "true");
    confirm.textContent = confirmText;
    footer.append(cancel, confirm);

    const { dialog, close } = openModal({
      title,
      body: `<p>${String(message)}</p>`,
      footer
    });
    cancel.addEventListener("click", () => {
      finish(false);
      close(false);
    });
    confirm.addEventListener("click", () => {
      finish(true);
      close(true);
    });
    dialog.addEventListener("close", () => finish(false));
  });
}
