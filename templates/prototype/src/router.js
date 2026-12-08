let leaveChecker = null;
let beforeUnloadInstalled = false;

export function setLeaveChecker(fn) {
  leaveChecker = typeof fn === "function" ? fn : null;
}

export function hasLeaveChecker() {
  if (!leaveChecker) return false;
  if (typeof leaveChecker.dirty === "function") return Boolean(leaveChecker.dirty());
  return true;
}

export async function confirmLeave() {
  if (!leaveChecker) return true;
  const result = await leaveChecker();
  return result !== false;
}

export function parseHash(hash = window.location.hash) {
  const raw = String(hash || "").replace(/^#/, "") || "/";
  const separator = raw.indexOf("?");
  const path = separator === -1 ? raw : raw.slice(0, separator);
  const search = separator === -1 ? "" : raw.slice(separator + 1);
  return { path: path || "/", search, hash: raw };
}

export function getLocation() {
  return parseHash(window.location.hash);
}

function normalizePath(path) {
  let next = String(path || "/").trim();
  if (next.startsWith("#")) next = next.slice(1);
  if (!next.startsWith("/")) next = `/${next}`;
  return next || "/";
}

export async function navigate(path, options = {}) {
  const next = normalizePath(path);
  const nextHash = `#${next}`;
  if (window.location.hash === nextHash) return true;
  if (!options.force && !(await confirmLeave())) return false;
  if (options.replace) {
    window.location.replace(nextHash);
  } else {
    window.location.hash = nextHash;
  }
  return true;
}

export function startRouter(onChange) {
  const handle = () => onChange(getLocation());
  window.addEventListener("hashchange", handle);
  if (!beforeUnloadInstalled) {
    beforeUnloadInstalled = true;
    window.addEventListener("beforeunload", (event) => {
      if (!hasLeaveChecker()) return;
      event.preventDefault();
      event.returnValue = "";
    });
  }
  onChange(getLocation());
  return () => window.removeEventListener("hashchange", handle);
}

export function notFoundHtml() {
  return `
    <div class="result-view" data-result="404">
      <div>
        <div class="result-code">404</div>
        <h1 class="result-title">没有找到这个页面</h1>
        <p class="result-note">地址可能已经变化，请从导航重新进入。</p>
      </div>
    </div>
  `;
}
