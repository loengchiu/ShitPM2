// 运行时规范自检（仅本地预览 localhost / 127.0.0.1 或 URL 带 ?devcheck=1 时激活；线上托管默认静默）

const EXPLANATION_PARENS_RE =
  /[（(][^）)\n]*(?:公式|自动|触发|后台|复核|口径|计算规则|状态流转|审批流|系统生成|系统自动|后端|联动)[^）)\n]*[）)]/;
const EXPLANATION_PREFIX_RE = /(?:^|[\s\n])(?:说明|角色职责|入口|去向)\s*[：:]/;
const FIELD_HINT_PARENS_RE = /[（(](?:必填|只读|选填说明|自动计算)[）)]/;
const INLINE_COLOR_RE =
  /(?:^|;)\s*(?:color|background(?:-color)?|border(?:-(?:top|right|bottom|left))?(?:-color)?|fill|stroke)\s*:\s*[^;]*(?:#[0-9a-fA-F]{3,8}\b|rgba?\s*\()/i;
const PLACEHOLDER_TITLE_RE = /^(?:项目名称|原型系统|加载中\.\.\.|Vite\s*\+\s*React)$/;

export function isDevCheckEnabled() {
  try {
    const params = new URLSearchParams(window.location.search || '');
    if (params.get('devcheck') === '0') return false;
    if (params.get('devcheck') === '1') return true;
    const host = window.location.hostname;
    return host === 'localhost' || host === '127.0.0.1' || host === '';
  } catch {
    return false;
  }
}

function isElementVisible(el) {
  if (!el || el.nodeType !== 1) return false;
  if (el.closest('[data-devcheck-ignore="true"], .ant-tabs-tabpane-hidden')) return false;
  const style = window.getComputedStyle(el);
  if (style.display === 'none' || style.visibility === 'hidden' || style.opacity === '0') {
    return false;
  }
  const rect = el.getBoundingClientRect();
  return rect.width > 0 && rect.height > 0;
}

function isInPopup(el) {
  return Boolean(el.closest('.ant-modal, .ant-drawer, .ant-popover, .ant-popconfirm, .ant-tooltip, .ant-dropdown'));
}

function shouldSkipColorElement(el) {
  if (el.getAttribute('data-token-styled') === 'true') return true;
  if (el.closest('[role="img"], svg, .ant-badge-count, .ant-progress, .ant-tabs-ink-bar, .ant-spin, .ant-skeleton')) {
    return true;
  }
  if (
    el.classList.contains('ant-table-cell-fix-left') ||
    el.classList.contains('ant-table-cell-fix-right') ||
    el.classList.contains('ant-table-cell-fix-start') ||
    el.classList.contains('ant-table-cell-fix-end')
  ) {
    return true;
  }
  return false;
}

function getRangeLineCount(el) {
  const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
  const tops = new Set();
  let node;
  while ((node = walker.nextNode())) {
    if (!node.nodeValue || !node.nodeValue.trim()) continue;
    const range = document.createRange();
    range.selectNodeContents(node);
    const rects = range.getClientRects();
    for (const r of rects) {
      if (r.width > 0 && r.height > 0) {
        tops.add(Math.round(r.top / 6));
      }
    }
  }
  return tops.size;
}

export function runDevCheckOnce(warnedSet) {
  if (!isDevCheckEnabled()) return [];
  const warnings = [];
  const pageRoot = document.querySelector('[data-page]');
  const pageName = pageRoot ? pageRoot.getAttribute('data-page') || '' : '';
  const routeKey = `${window.location.hash || '#/'}:${pageName}`;

  const report = (ruleId, detail) => {
    const entry = `[规则 ${ruleId}] ${pageName || '当前页'}：${detail}`;
    warnings.push(entry);
    const sig = `${routeKey}|${ruleId}|${detail}`;
    if (!warnedSet || !warnedSet.has(sig)) {
      if (warnedSet) warnedSet.add(sig);
      console.warn(entry);
    }
  };

  // 10. 占位标题
  const docTitle = (document.title || '').trim();
  if (!docTitle || PLACEHOLDER_TITLE_RE.test(docTitle) || /项目名称|原型系统/.test(docTitle)) {
    report(10, `document.title 使用了占位标题「${docTitle}」，请修改 src/project.config.js`);
  }
  const brandText = (document.querySelector('.brand span')?.textContent || '').trim();
  if (brandText && (PLACEHOLDER_TITLE_RE.test(brandText) || /项目名称|原型系统/.test(brandText))) {
    report(10, `顶栏 Brand 使用了占位名称「${brandText}」，请修改 src/project.config.js`);
  }

  if (!pageRoot) {
    report(11, '页面根节点缺少 [data-page] 锚点');
    return warnings;
  }

  // 1. 一级页面出现页面级标题
  if (pageRoot.getAttribute('data-primary') === 'true') {
    const badHeadings = [...pageRoot.querySelectorAll('.page-title, h1')].filter(
      (el) => isElementVisible(el) && !isInPopup(el),
    );
    if (badHeadings.length > 0) {
      report(1, `一级页面不得渲染页面级标题（发现「${badHeadings[0].textContent.trim()}」），应由左侧菜单与顶部页签表达`);
    }
  }

  // 2. 研发解释文字
  const textWalker = document.createTreeWalker(pageRoot, NodeFilter.SHOW_TEXT);
  let tNode;
  while ((tNode = textWalker.nextNode())) {
    const val = (tNode.nodeValue || '').trim();
    if (!val) continue;
    const parent = tNode.parentElement;
    if (!parent || ['SCRIPT', 'STYLE', 'NOSCRIPT'].includes(parent.tagName)) continue;
    if (parent.closest('[data-devcheck-ignore="true"], .ant-tooltip, .ant-popover')) continue;
    if (!isElementVisible(parent)) continue;
    const m =
      val.match(EXPLANATION_PARENS_RE) ||
      val.match(EXPLANATION_PREFIX_RE) ||
      val.match(FIELD_HINT_PARENS_RE);
    if (m) {
      report(2, `发现疑似研发解释文案「${m[0].trim()}」，请改为业务用户语言或迁至标注`);
    }
  }

  // 3. 写死颜色
  const popupStyled = [...document.querySelectorAll('.ant-modal, .ant-drawer')]
    .filter((popup) => isElementVisible(popup))
    .flatMap((popup) => [...popup.querySelectorAll('[style]')]);
  const styledEls = new Set([...pageRoot.querySelectorAll('[style]'), ...popupStyled]);
  for (const el of styledEls) {
    if (shouldSkipColorElement(el)) continue;
    const rawStyle = el.getAttribute('style') || '';
    if (INLINE_COLOR_RE.test(rawStyle)) {
      report(3, `元素 <${el.tagName.toLowerCase()}> 内联 style 写死了颜色（${rawStyle.slice(0, 60)}），请改用 theme.useToken()`);
    }
    const varMatches = rawStyle.match(/var\(\s*(--[A-Za-z0-9_-]+)/g);
    if (varMatches) {
      const elStyle = window.getComputedStyle(el);
      for (const m of varMatches) {
        const varName = m.replace(/^var\(\s*/, '').trim();
        if (!elStyle.getPropertyValue(varName).trim()) {
          report(3, `元素 <${el.tagName.toLowerCase()}> 引用了未定义 CSS 变量「${varName}」，请改用 theme.useToken()`);
        }
      }
    }
  }

  // 4. 一视图多个主按钮
  const primaryBtns = [...pageRoot.querySelectorAll('.ant-btn-primary')].filter(
    (btn) => isElementVisible(btn) && !isInPopup(btn),
  );
  if (primaryBtns.length > 1) {
    const names = primaryBtns.map((b) => b.textContent.trim()).join('、');
    report(4, `当前视图同时出现 ${primaryBtns.length} 个可见主按钮（${names}），每视图应至多保留 1 个主按钮`);
  }

  // 5. 空值占位不统一
  const cellSelector =
    '.ant-table-tbody > tr:not(.ant-table-measure-row):not(.ant-table-placeholder) > td:not(.ant-table-selection-column), .ant-descriptions-item-content';
  const popupCells = [...document.querySelectorAll('.ant-modal, .ant-drawer')]
    .filter((popup) => isElementVisible(popup))
    .flatMap((popup) => [...popup.querySelectorAll(cellSelector)]);
  const dataCells = new Set([...pageRoot.querySelectorAll(cellSelector), ...popupCells]);
  for (const cell of dataCells) {
    if (!isElementVisible(cell)) continue;
    if (
      cell.querySelector(
        '.ant-tag, .ant-badge, .ant-btn, button, a, input, select, img, svg, .ant-progress, .ant-empty, .ant-skeleton, .proto-row-actions',
      )
    ) {
      continue;
    }
    const txt = (cell.textContent || '').trim();
    if (txt === '' || txt === '未填写' || txt === '-') {
      report(5, `单元格空值占位不统一（发现「${txt || '<空>'}」），请使用 DataTable/DetailList 统一展示为「—」`);
    }
  }

  // 6. 横向溢出
  if (window.innerWidth >= 1200 && document.documentElement.scrollWidth > document.documentElement.clientWidth + 1) {
    report(
      6,
      `页面在当前视口宽度下发生横向溢出（scrollWidth=${document.documentElement.scrollWidth} > clientWidth=${document.documentElement.clientWidth}）`,
    );
  }
  for (const wrapper of pageRoot.querySelectorAll('.ant-table-wrapper')) {
    const container = wrapper.querySelector('.ant-table-content') || wrapper.querySelector('.ant-table-body');
    const table = container ? container.querySelector('table') : null;
    if (container && table && table.scrollWidth > container.clientWidth + 2) {
      const ov = window.getComputedStyle(container).overflowX;
      if (ov !== 'auto' && ov !== 'scroll') {
        report(6, '表格宽度超出容器但未启用横向滚动，请为 DataTable 保留 scroll={{ x: "max-content" }}');
      }
    }
  }

  // 7. 表头换行
  for (const th of pageRoot.querySelectorAll('.ant-table-thead th:not(.ant-table-selection-column)')) {
    if (!isElementVisible(th)) continue;
    if (th.colSpan > 1) continue;
    if (getRangeLineCount(th) > 1) {
      report(7, `表头「${th.textContent.trim()}」发生换行，请精简列标题或设置列宽`);
    }
  }

  // 12. 表体短值单元格竖向折行（列被挤窄，短文本折成多行）
  const bodyCellSelector =
    '.ant-table-tbody > tr:not(.ant-table-measure-row):not(.ant-table-placeholder):not(.ant-table-expanded-row) > td:not(.ant-table-selection-column)';
  for (const cell of document.querySelectorAll(bodyCellSelector)) {
    if (!isElementVisible(cell)) continue;
    if (cell.querySelector('[data-operation]')) continue;
    if (
      cell.querySelector(
        '.ant-tag, .ant-badge, .ant-space, .ant-btn, button, a, input, select, textarea, img, svg, .ant-progress, .ant-empty, .ant-skeleton, .proto-row-actions',
      )
    ) {
      continue;
    }
    const bodyText = (cell.textContent || '').trim();
    if (!bodyText || bodyText.length > 12) continue;
    if (getRangeLineCount(cell) > 1) {
      report(12, `表格单元格「${bodyText}」仅 ${bodyText.length} 字却折成多行，请调整该列列宽或改为单行省略展示`);
    }
  }

  // 8. 筛选形态
  for (const qc of pageRoot.querySelectorAll('.proto-query-card')) {
    const count = qc.querySelectorAll('.proto-query-fields .ant-form-item').length;
    if (count > 0 && count <= 4) {
      report(8, `QueryCard 内筛选项仅 ${count} 个（≤4），请改用 Toolbar 轻量筛选`);
    }
  }
  for (const tb of pageRoot.querySelectorAll('.proto-toolbar')) {
    const count = tb.querySelectorAll('.proto-toolbar-main .ant-form-item').length;
    if (count >= 5) {
      report(8, `Toolbar 内筛选项达 ${count} 个（≥5），请改用 QueryCard 独立搜索卡`);
    }
  }

  // 9. 禁用输入框冒充只读
  const isDetailPage =
    Boolean(pageRoot.querySelector('.detail-list, .detail-list-textarea')) ||
    pageName.includes('详情');
  if (isDetailPage) {
    const disabledInputs = [
      ...pageRoot.querySelectorAll(
        'input:disabled, textarea:disabled, .ant-select-disabled, .ant-picker-disabled, .ant-input-number-disabled',
      ),
    ].filter(
      (el) =>
        isElementVisible(el) &&
        !isInPopup(el) &&
        !el.closest('.proto-query-card, .proto-toolbar, .ant-pagination'),
    );
    if (disabledInputs.length > 0) {
      report(9, '详情类页面不得用禁用输入框冒充只读，请改用 DetailList 文本展示');
    }
  }
  for (const popup of document.querySelectorAll('.ant-modal, .ant-drawer')) {
    if (!isElementVisible(popup)) continue;
    const popupDisabled = [
      ...popup.querySelectorAll(
        'input:disabled, textarea:disabled, .ant-select-disabled, .ant-picker-disabled, .ant-input-number-disabled',
      ),
    ].filter((el) => isElementVisible(el) && !el.closest('.ant-pagination'));
    if (popupDisabled.length >= 2) {
      report(9, '弹窗或抽屉内存在多个禁用输入框，只读展示请改用 DetailList card={false}');
    }
  }

  // 11. 锚点缺失或重复
  const allPages = document.querySelectorAll('[data-page]');
  if (allPages.length !== 1 || !pageName.trim()) {
    report(11, `页面 [data-page] 必须唯一且非空（当前数量=${allPages.length}）`);
  }

  for (const el of pageRoot.querySelectorAll('[data-field=""], [data-operation=""], [data-state=""]')) {
    if (isElementVisible(el)) {
      report(11, `元素 <${el.tagName.toLowerCase()}> 存在空锚点属性，请补充字段名/动作名/状态名`);
    }
  }

  for (const thead of pageRoot.querySelectorAll('.ant-table-thead')) {
    const seen = new Set();
    for (const f of thead.querySelectorAll('th [data-field]')) {
      const v = (f.getAttribute('data-field') || '').trim();
      if (!v) continue;
      if (seen.has(v)) {
        report(11, `同一表格表头出现重复 data-field「${v}」`);
      }
      seen.add(v);
    }
  }

  for (const box of document.querySelectorAll(
    '.detail-list-card, .detail-list-bare, .detail-list-textarea-card, .detail-list-textarea-bare, .proto-form-section, .proto-query-card',
  )) {
    if (!isElementVisible(box)) continue;
    const seen = new Set();
    const labels = box.querySelectorAll('.ant-descriptions-item-label [data-field], .ant-form-item-label [data-field]');
    for (const lbl of labels) {
      const v = (lbl.getAttribute('data-field') || '').trim();
      if (!v) continue;
      if (seen.has(v)) {
        report(11, `同一区块出现重复 data-field「${v}」`);
      }
      seen.add(v);
    }
  }

  for (const bar of pageRoot.querySelectorAll('.page-head-actions, .page-action-bar, .proto-flow-actions, .proto-batch-bar, .proto-toolbar-actions')) {
    const seen = new Set();
    for (const op of bar.querySelectorAll('[data-operation]')) {
      if (!isElementVisible(op)) continue;
      const v = (op.getAttribute('data-operation') || '').trim();
      if (!v) continue;
      if (seen.has(v)) {
        report(11, `同一操作区域出现重复 data-operation「${v}」`);
      }
      seen.add(v);
    }
  }

  const manifest = window.__DESIGN_ANCHOR_MANIFEST__;
  if (manifest && typeof manifest === 'object' && manifest.pages && manifest.pages[pageName]) {
    const spec = manifest.pages[pageName];
    const domFields = new Set([...pageRoot.querySelectorAll('[data-field]')].map((e) => e.getAttribute('data-field')));
    const domOps = new Set([...pageRoot.querySelectorAll('[data-operation]')].map((e) => e.getAttribute('data-operation')));
    for (const f of spec.fields || []) {
      if (!domFields.has(f)) {
        report(11, `Design 字段「${f}」在当前页面 DOM 中未找到对应 [data-field]`);
      }
    }
    for (const op of spec.operations || []) {
      if (!domOps.has(op)) {
        report(11, `Design 操作「${op}」在当前页面 DOM 中未找到对应 [data-operation]`);
      }
    }
  }

  return warnings;
}

export function installDevCheck() {
  if (!isDevCheckEnabled()) return () => {};
  if (window.__PROTO_DEVCHECK_INSTALLED__) return window.__PROTO_DEVCHECK_RUN__ || (() => []);

  const warnedSet = new Set();
  const origAlert = window.alert.bind(window);
  const origConfirm = window.confirm.bind(window);

  window.alert = (msg) => {
    console.warn('[规则 13] 禁止使用原生 window.alert，请改用 useFeedback().message / modal');
    return origAlert(msg);
  };
  window.confirm = (msg) => {
    console.warn('[规则 13] 禁止使用原生 window.confirm，请改用 useFeedback().confirmDanger');
    return origConfirm(msg);
  };

  let timer = null;
  const schedule = () => {
    if (timer) window.clearTimeout(timer);
    timer = window.setTimeout(() => runDevCheckOnce(warnedSet), 160);
  };

  const observer = new MutationObserver(schedule);
  const root = document.body || document.getElementById('root');
  observer.observe(root, { childList: true, subtree: true, attributes: true, attributeFilter: ['data-page', 'data-primary', 'style'] });
  window.addEventListener('hashchange', () => {
    warnedSet.clear();
    schedule();
  });
  schedule();

  window.__PROTO_DEVCHECK_INSTALLED__ = true;
  window.__PROTO_DEVCHECK_RUN__ = () => runDevCheckOnce(null);
  return window.__PROTO_DEVCHECK_RUN__;
}
