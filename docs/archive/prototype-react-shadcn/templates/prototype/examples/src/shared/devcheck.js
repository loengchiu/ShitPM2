// 开发自检：只在浏览器控制台提示，不阻断渲染。选择器全部基于 data-* 与 shadcn 类名。
const FONT_SIZES = ['12px', '13px', '14px', '16px', '18px', '20px', '24px'];
const RULES = [
  {
    id: 'page-anchor',
    label: '页面锚点唯一',
    run: () => {
      const pages = document.querySelectorAll('[data-page]:not([hidden])');
      if (pages.length !== 1) return `当前可见 [data-page] 数量为 ${pages.length}`;
      return null;
    },
  },
  {
    id: 'primary-title',
    label: '菜单页不渲染页面标题',
    run: () => {
      const page = document.querySelector('[data-page]:not([hidden])');
      if (!page || page.getAttribute('data-primary') !== 'true') return null;
      return page.querySelector('.page-title') ? '菜单页出现了 .page-title' : null;
    },
  },
  {
    id: 'ops',
    label: '按钮具备操作锚点',
    run: () => {
      const page = document.querySelector('[data-page]:not([hidden])');
      if (!page) return null;
      const buttons = Array.from(page.querySelectorAll('button')).filter(
        (el) =>
          !el.closest('[data-ignore-anchor]') &&
          el.getAttribute('role') !== 'checkbox' &&
          el.getAttribute('role') !== 'tab' &&
          el.getAttribute('role') !== 'combobox' &&
          el.getAttribute('role') !== 'switch' &&
          el.getAttribute('role') !== 'radio' &&
          !el.closest('[data-no-wrap-check]'),
      );
      const missing = buttons.filter((el) => !el.hasAttribute('data-operation'));
      return missing.length ? `${missing.length} 个按钮缺少 data-operation` : null;
    },
  },
  {
    id: 'fields',
    label: '字段具备字段锚点',
    run: () => {
      const page = document.querySelector('[data-page]:not([hidden])');
      if (!page) return null;
      const labelled = page.querySelectorAll('.proto-field-control');
      const missing = Array.from(labelled).filter((el) => !el.getAttribute('data-field'));
      return missing.length ? `${missing.length} 个字段控件缺少 data-field` : null;
    },
  },
  {
    id: 'font-size',
    label: '字号只使用官方档位',
    run: () => {
      const page = document.querySelector('[data-page]:not([hidden])');
      if (!page) return null;
      const bad = new Set();
      page.querySelectorAll('*').forEach((el) => {
        const size = getComputedStyle(el).fontSize;
        if (!FONT_SIZES.includes(size)) bad.add(size);
      });
      return bad.size ? `出现官方档位之外字号：${Array.from(bad).join(', ')}` : null;
    },
  },
  {
    id: 'hardcode-color',
    label: '不写死颜色',
    run: () => {
      const page = document.querySelector('[data-page]:not([hidden])');
      if (!page) return null;
      const bad = Array.from(page.querySelectorAll('[style*="#"]')).slice(0, 1);
      return bad.length ? '存在内联十六进制颜色' : null;
    },
  },
  {
    id: 'primary-button',
    label: '一屏一个主按钮',
    run: () => {
      const page = document.querySelector('[data-page]:not([hidden])');
      if (!page) return null;
      const primary = page.querySelectorAll('button.bg-primary.text-primary-foreground');
      return primary.length > 1 ? `主按钮数量为 ${primary.length}` : null;
    },
  },
  {
    id: 'empty-value',
    label: '空值统一为短横',
    run: () => {
      const page = document.querySelector('[data-page]:not([hidden])');
      if (!page) return null;
      const bad = Array.from(page.querySelectorAll('td [data-field], dd [data-field]')).filter(
        (el) => el.textContent.trim() === '',
      );
      return bad.length ? `${bad.length} 个字段为空字符串` : null;
    },
  },
  {
    id: 'horizontal-overflow',
    label: '页面无横向溢出',
    run: () => {
      const page = document.querySelector('[data-page]:not([hidden])');
      if (!page) return null;
      if (document.documentElement.scrollWidth <= window.innerWidth + 1) return null;
      const offenders = Array.from(page.querySelectorAll('*'))
        .filter((el) => {
          const own = el.getBoundingClientRect().width;
          if (own <= window.innerWidth) return false;
          const style = getComputedStyle(el);
          return style.overflowX === 'visible';
        })
        .slice(0, 3)
        .map((el) => `${el.tagName}.${String(el.className).slice(0, 50)}`);
      return `页面出现横向溢出：${offenders.join(' | ')}`;
    },
  },
  {
    id: 'table-header-wrap',
    label: '表头不折行',
    run: () => {
      const page = document.querySelector('[data-page]:not([hidden])');
      if (!page) return null;
      const wrap = page.querySelectorAll('thead th');
      const wrapped = Array.from(wrap).filter((el) => el.scrollHeight > el.clientHeight + 2);
      return wrapped.length ? `${wrapped.length} 个表头折行` : null;
    },
  },
  {
    id: 'placeholder-title',
    label: '不出现占位标题',
    run: () => {
      const page = document.querySelector('[data-page]:not([hidden])');
      if (!page) return null;
      const text = page.textContent || '';
      return /原型系统|项目名称/.test(text) ? '出现占位标题' : null;
    },
  },
  {
    id: 'device-explain',
    label: '不出现研发解释文字',
    run: () => {
      const bar = document.querySelector('.page-action-bar, [data-slot="side"]');
      if (!bar) return null;
      return /（.*接口.*）|触发时机/.test(bar.textContent || '') ? '操作区出现研发解释文字' : null;
    },
  },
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

export function installDevCheck() {
  window.__PROTO_DEVCHECK__ = { runCheck, rules: RULES };
  window.__PROTO_DEVCHECK_RUN__ = () => runCheck().map((item) => item.message);
  window.addEventListener('load', () => {
    setTimeout(() => {
      const warnings = runCheck();
      if (warnings.length) {
        console.warn('[devcheck] 原型自检告警', warnings);
      }
    }, 400);
  });
}
