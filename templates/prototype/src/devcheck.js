const FALLBACK_FONT_TOKENS = [
  "--text-xs", "--text-sm", "--text-base", "--text-md", "--text-lg",
  "--text-xl", "--text-2xl", "--text-3xl", "--text-kpi", "--text-display"
];

let fontTokenNames = FALLBACK_FONT_TOKENS.slice();
let fontSizeSet = new Set();
let nativeDialogCalls = [];
let installed = false;
let timer = 0;

function isVisible(el) {
  if (!el || !el.isConnected) return false;
  const style = getComputedStyle(el);
  if (style.display === "none" || style.visibility === "hidden") return false;
  return el.getClientRects().length > 0;
}

function isMarkUi(el) {
  return Boolean(el && el.closest("#proto-mark-root"));
}

function activePage() {
  return document.querySelector("[data-page]:not([hidden])");
}

function scanRoots() {
  const roots = [];
  const page = activePage();
  if (page) roots.push(page);
  document.querySelectorAll("dialog[open]").forEach((dialog) => {
    if (isVisible(dialog)) roots.push(dialog);
  });
  return roots;
}

function ownScopeElements(scope, selector) {
  return Array.from(scope.querySelectorAll(selector)).filter((el) => {
    const owner = el.closest("[data-mark-scope]");
    if (scope.matches("[data-mark-scope]")) return owner === scope;
    return owner === null;
  });
}

function groupedPrimaryButtons() {
  const groups = new Map();
  scanRoots().forEach((root) => {
    root.querySelectorAll('button[data-tone="primary"], [data-variant="primary"]').forEach((button) => {
      if (!isVisible(button)) return;
      const scope = button.closest("[data-mark-scope]") || root;
      groups.set(scope, (groups.get(scope) || 0) + 1);
    });
  });
  return groups;
}

function loadFontTokens() {
  fetch(new URL("../tokens.css", import.meta.url), { cache: "no-store" })
    .then((response) => response.ok ? response.text() : "")
    .then((text) => {
      const names = Array.from(text.matchAll(/--text-[a-z0-9-]+/gi)).map((match) => match[0]);
      if (names.length) fontTokenNames = [...new Set(names)];
      refreshFontSizeSet();
    })
    .catch(() => refreshFontSizeSet());
}

function refreshFontSizeSet() {
  const style = getComputedStyle(document.documentElement);
  fontSizeSet = new Set(
    fontTokenNames
      .map((name) => style.getPropertyValue(name).trim())
      .filter(Boolean)
  );
}

const RULES = [
  {
    id: "page-anchor",
    label: "页面锚点唯一",
    run: () => {
      const pages = document.querySelectorAll("[data-page]:not([hidden])");
      return pages.length === 1 ? null : `当前可见 [data-page] 数量为 ${pages.length}`;
    }
  },
  {
    id: "primary-title",
    label: "一级页标题符合壳层口径",
    run: () => {
      const page = activePage();
      const shell = document.querySelector("[data-shell]")?.dataset.shell || "";
      if (!page || page.dataset.primary !== "true") return null;
      const title = page.querySelector("[data-page-title]");
      const hasTitle = Boolean(title && isVisible(title));
      if (shell === "sidebar" || shell === "topbar-switch-sidebar") {
        return hasTitle ? "有侧栏加页签形态的一级页出现了页面主标题" : null;
      }
      if (shell === "topbar" || shell === "cockpit") {
        return hasTitle ? null : "纯顶部导航或无侧栏驾驶舱的一级页缺少页面标题";
      }
      return null;
    }
  },
  {
    id: "ops",
    label: "业务按钮具备操作锚点",
    run: () => {
      const missing = [];
      scanRoots().forEach((root) => {
        root.querySelectorAll("button").forEach((button) => {
          if (!isVisible(button)) return;
          if (isMarkUi(button)) return;
          if (button.closest("[data-ignore-anchor]")) return;
          if (["checkbox", "tab", "combobox", "switch", "radio"].includes(button.getAttribute("role"))) return;
          if (button.closest("[data-no-wrap-check]")) return;
          if (!button.hasAttribute("data-operation")) missing.push(button.textContent.trim().slice(0, 20));
        });
      });
      return missing.length ? `${missing.length} 个业务按钮缺少 data-operation` : null;
    }
  },
  {
    id: "fields",
    label: "表单控件具备字段锚点",
    run: () => {
      const missing = [];
      scanRoots().forEach((root) => {
        root.querySelectorAll("input:not([type='hidden']), select, textarea").forEach((control) => {
          if (!isVisible(control)) return;
          if (isMarkUi(control)) return;
          if (control.closest("[data-ignore-anchor]")) return;
          if (control.closest("[data-no-wrap-check]")) return;
          if (!control.hasAttribute("data-field")) missing.push(control.tagName.toLowerCase());
        });
      });
      return missing.length ? `${missing.length} 个表单控件缺少 data-field` : null;
    }
  },
  {
    id: "primary-button",
    label: "每个区域最多一个主按钮",
    run: () => {
      const groups = groupedPrimaryButtons();
      const bad = [...groups.entries()].filter(([, count]) => count > 1);
      if (!bad.length) return null;
      return bad.map(([scope, count]) => `${scope.getAttribute("data-mark-scope") || scope.tagName} 有 ${count} 个主按钮`).join("；");
    }
  },
  {
    id: "font-size",
    label: "字号使用 tokens.css 档位",
    run: () => {
      if (!fontSizeSet.size) return null;
      const bad = new Set();
      const roots = scanRoots();
      roots.forEach((root) => {
        root.querySelectorAll("*").forEach((el) => {
          if (el.closest("svg") || el.closest("[data-ignore-font-check]")) return;
          if (isMarkUi(el)) return;
          if (el.classList.contains("file-warning") || el.closest(".file-warning")) return;
          if (!isVisible(el)) return;
          const size = getComputedStyle(el).fontSize;
          if (size && size !== "0px" && !fontSizeSet.has(size)) bad.add(size);
        });
      });
      return bad.size ? `出现 tokens.css 档位之外字号：${[...bad].join(", ")}` : null;
    }
  },
  {
    id: "hardcode-color",
    label: "页面不写死颜色",
    run: () => {
      const bad = [];
      scanRoots().forEach((root) => {
        root.querySelectorAll("[style]").forEach((el) => {
          if (isMarkUi(el)) return;
          if (el.tagName === "CANVAS" || el.closest("[data-chart]")) return;
          const style = el.getAttribute("style") || "";
          if (/#[0-9a-f]{3,8}|rgba?\(/i.test(style)) bad.push(el.tagName.toLowerCase());
        });
      });
      return bad.length ? `${bad.length} 个元素在 style 中写死颜色` : null;
    }
  },
  {
    id: "empty-value",
    label: "空值统一为短横",
    run: () => {
      const bad = [];
      scanRoots().forEach((root) => {
        root.querySelectorAll("td [data-field], dd [data-field], td[data-field], dd[data-field]").forEach((el) => {
          if (!isVisible(el)) return;
          if (!String(el.textContent || "").trim()) bad.push(el.getAttribute("data-field"));
        });
      });
      return bad.length ? `${bad.length} 个字段为空字符串` : null;
    }
  },
  {
    id: "table-header-wrap",
    label: "表头不折行",
    run: () => {
      const bad = [];
      scanRoots().forEach((root) => {
        root.querySelectorAll("thead th").forEach((th) => {
          if (isVisible(th) && th.scrollHeight > th.clientHeight + 2) bad.push(th.textContent.trim());
        });
      });
      return bad.length ? `${bad.length} 个表头折行` : null;
    }
  },
  {
    id: "placeholder-title",
    label: "不出现占位标题",
    run: () => {
      const page = activePage();
      if (!page) return null;
      return /原型系统|项目名称/.test(page.textContent || "") ? "页面出现占位标题" : null;
    }
  },
  {
    id: "device-explain",
    label: "操作区不出现研发解释文字",
    run: () => {
      const bars = Array.from(document.querySelectorAll("[data-page-action-bar], [data-action-bar]"));
      const bad = bars.filter((bar) => isVisible(bar) && /（.*接口.*）|触发时机/.test(bar.textContent || ""));
      return bad.length ? `${bad.length} 个操作区出现研发解释文字` : null;
    }
  },
  {
    id: "role-switch",
    label: "角色切换器存在且可点击",
    run: () => {
      const trigger = document.querySelector("[data-role-switch]");
      if (!trigger) return "缺少 [data-role-switch]";
      if (!isVisible(trigger)) return "[data-role-switch] 不可见";
      if (trigger.disabled) return "[data-role-switch] 被禁用";
      const options = document.querySelectorAll("[data-role-option]");
      return options.length > 0 ? null : "缺少 [data-role-option]";
    }
  },
  {
    id: "dialog-frame",
    label: "打开的原生弹层具备三个弹层属性",
    run: () => {
      const dialogs = Array.from(document.querySelectorAll("dialog[open]"));
      for (const dialog of dialogs) {
        if (!dialog.querySelector("[data-dialog-title]")) return "打开的 dialog 缺少 data-dialog-title";
        if (!dialog.querySelector("[data-dialog-close]")) return "打开的 dialog 缺少 data-dialog-close";
        if (!dialog.querySelector("[data-dialog-footer]")) return "打开的 dialog 缺少 data-dialog-footer";
      }
      return null;
    }
  },
  {
    id: "mark-scope-unique",
    label: "同一作用域内锚点不重复",
    run: () => {
      const scopes = [activePage(), ...document.querySelectorAll("[data-mark-scope]")].filter(Boolean);
      for (const scope of scopes) {
        const fieldSelectors = [
          "th[data-field]", "th [data-field]", "dt[data-field]", "dt [data-field]",
          "dd[data-field]", "dd [data-field]", "input[data-field]", "select[data-field]",
          "textarea[data-field]", "[data-field-kind='input'][data-field]"
        ];
        const fields = ownScopeElements(scope, fieldSelectors.join(",")).filter((el) => !el.closest("td"));
        const operations = ownScopeElements(scope, "[data-operation]").filter((el) => !el.closest("td"));
        const states = ownScopeElements(scope, "[data-state]").filter((el) => !el.closest("td"));
        const check = (list, attr) => {
          const seen = new Set();
          for (const el of list) {
            const value = (el.getAttribute(attr) || "").trim();
            if (!value) continue;
            if (seen.has(value)) return `${scope.getAttribute("data-mark-scope") || "页面"} 内 ${attr}="${value}" 重复`;
            seen.add(value);
          }
          return null;
        };
        const fieldError = check(fields, "data-field");
        if (fieldError) return fieldError;
        const operationError = check(operations, "data-operation");
        if (operationError) return operationError;
        const stateError = check(states, "data-state");
        if (stateError) return stateError;
      }
      return null;
    }
  },
  {
    id: "native-dialog",
    label: "不使用原生 alert/confirm",
    run: () => nativeDialogCalls.length ? `页面调用了 ${nativeDialogCalls.length} 次原生 alert/confirm` : null
  },
  {
    id: "horizontal-overflow",
    label: "页面无横向溢出",
    run: () => {
      if (document.documentElement.scrollWidth <= window.innerWidth + 1) return null;
      return `页面横向宽度 ${document.documentElement.scrollWidth}px，超过视口 ${window.innerWidth}px`;
    }
  }
];

function runCheck() {
  const warnings = [];
  RULES.forEach((rule) => {
    try {
      const message = rule.run();
      if (message) warnings.push({ id: rule.id, label: rule.label, message });
    } catch (error) {
      warnings.push({ id: rule.id, label: rule.label, message: String(error) });
    }
  });
  return warnings;
}

function scheduleCheck() {
  window.clearTimeout(timer);
  timer = window.setTimeout(() => {
    const warnings = runCheck();
    if (warnings.length) console.warn("[devcheck] 原型自检告警", warnings);
  }, 300);
}

export function installDevCheck() {
  if (installed) return;
  installed = true;
  const originalAlert = window.alert;
  const originalConfirm = window.confirm;
  window.alert = function patchedAlert(...args) {
    nativeDialogCalls.push("alert");
    console.warn("[devcheck] 页面调用了原生 alert", ...args);
  };
  window.confirm = function patchedConfirm(...args) {
    nativeDialogCalls.push("confirm");
    console.warn("[devcheck] 页面调用了原生 confirm", ...args);
    return false;
  };
  window.__PROTO_NATIVE_ALERT__ = originalAlert;
  window.__PROTO_NATIVE_CONFIRM__ = originalConfirm;

  window.__PROTO_DEVCHECK__ = { runCheck, rules: RULES };
  window.__PROTO_DEVCHECK_RUN__ = () => runCheck().map((item) => item.message);
  loadFontTokens();
  refreshFontSizeSet();
  window.addEventListener("load", scheduleCheck, { once: true });
  window.addEventListener("hashchange", scheduleCheck);
  scheduleCheck();
}
