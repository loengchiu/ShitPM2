const STORAGE_KEY = 'prototype-workspace-tabs';
export const MAX_TABS = 8;

export function tabKey(path) {
  return path;
}

export function createTab(route, search = '') {
  return { key: route.path, path: route.path, title: route.title, search, pinned: Boolean(route.pinned) };
}

export function loadTabs() {
  try {
    const raw = window.sessionStorage.getItem(STORAGE_KEY);
    const parsed = raw ? JSON.parse(raw) : [];
    const tabs = Array.isArray(parsed) ? parsed.filter((tab) => tab && tab.path) : [];
    return capTabs(tabs);
  } catch {
    return [];
  }
}

export function saveTabs(tabs) {
  try {
    window.sessionStorage.setItem(STORAGE_KEY, JSON.stringify(tabs));
  } catch {
    /* 忽略存储失败 */
  }
}

// 公司规则：最多保留 MAX_TABS 个页签。超出时从最早的非固定页签开始淘汰；
// 固定页签（首页）与 keepKey（当前激活页）优先保留。
export function capTabs(tabs, keepKey) {
  if (!Array.isArray(tabs) || tabs.length <= MAX_TABS) return tabs;
  const keep = new Set();
  tabs.forEach((tab, index) => {
    if (tab.pinned || tab.key === keepKey) keep.add(index);
  });
  const result = [];
  let overflow = tabs.length - MAX_TABS;
  for (let index = 0; index < tabs.length; index += 1) {
    const tab = tabs[index];
    if (overflow > 0 && !tab.pinned && tab.key !== keepKey) {
      overflow -= 1;
      continue;
    }
    result.push(tab);
  }
  return result.slice(-MAX_TABS);
}
