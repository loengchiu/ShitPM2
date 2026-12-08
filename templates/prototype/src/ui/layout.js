export function actionBar(content, { page = false } = {}) {
  const attr = page ? "data-page-action-bar" : "data-action-bar";
  return `<div ${attr}>${content || ""}</div>`;
}

export function tableScroll(content) {
  return `<div data-table-scroll>${content || ""}</div>`;
}

export function rowActions(content) {
  return `<span data-row-actions>${content || ""}</span>`;
}
