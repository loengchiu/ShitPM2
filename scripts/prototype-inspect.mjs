#!/usr/bin/env node
/**
 * ShitPM Prototype 确定性浏览器巡检采样器：
 * 自动托管本地只读静态服务，遍历全部路由、全部角色与安全弹窗，
 * 汇总 console/网络报错、devcheck.js 告警、布局几何瑕疵与关键页面截图。
 * 不替代 Design 语义审查与主观视觉判断。
 */

import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { execSync } from 'node:child_process';
import { pathToFileURL } from 'node:url';

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.jsx': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.gif': 'image/gif',
  '.webp': 'image/webp',
  '.woff': 'font/woff',
  '.woff2': 'font/woff2',
  '.ttf': 'font/ttf',
  '.md': 'text/markdown; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
};

const SKIP_MODAL_OP_RE = /(删除|作废|移除|清空|停用|禁用|提交|通过|审核|审批|驳回|退回|撤回|保存|确认(?!单)|重置|查询|返回|关闭|取消|重新加载)/;
const LEGACY_MARKER_MESSAGE =
  '检测到 src/routes.jsx 与 vendor/runtime.js：属 2.1.x 旧模板项目，需人工决定迁移或沿用旧版本分支；本脚本不自动迁移旧项目。';

function printHelp() {
  console.log(`用法: node scripts/prototype-inspect.mjs [选项]

选项:
  --project-root <dir>     项目根目录（默认当前目录，自动定位 <root>/output/prototype）
  --prototype-dir <dir>    显式指定原型目录（优先级高于 --project-root）
  --extra-routes <csv>     额外巡检的路由及参数（如 /waste-bills/detail?id=b_1）
  --out-dir <dir>          截图与完整报告输出目录（默认系统临时目录）
  --screenshots <mode>     截图策略: key（默认，每页主视图+问题页）| issues | all | none
  --viewport <WxH>         视口尺寸（默认 1440x900）
  --headed                 使用有界面浏览器
  --no-probe-modals        跳过安全弹窗探测
  --no-discover-details    跳过列表页自动探测详情 URL
  --help                   显示帮助`);
}

function parseArgs(argv) {
  const args = {
    projectRoot: '.',
    prototypeDir: '',
    extraRoutes: [],
    outDir: '',
    screenshots: 'key',
    viewportWidth: 1440,
    viewportHeight: 900,
    headed: false,
    probeModals: true,
    discoverDetails: true,
    help: false,
  };
  for (let index = 0; index < argv.length; index += 1) {
    const token = argv[index];
    if (token === '--help' || token === '-h') {
      args.help = true;
    } else if (token === '--project-root' && index + 1 < argv.length) {
      args.projectRoot = argv[++index];
    } else if (token === '--prototype-dir' && index + 1 < argv.length) {
      args.prototypeDir = argv[++index];
    } else if (token === '--extra-routes' && index + 1 < argv.length) {
      args.extraRoutes = argv[++index]
        .split(',')
        .map((item) => item.trim())
        .filter(Boolean);
    } else if (token === '--out-dir' && index + 1 < argv.length) {
      args.outDir = argv[++index];
    } else if (token === '--screenshots' && index + 1 < argv.length) {
      args.screenshots = argv[++index];
    } else if (token === '--viewport' && index + 1 < argv.length) {
      const parts = argv[++index].toLowerCase().split('x');
      const width = Number(parts[0]);
      const height = Number(parts[1]);
      if (Number.isFinite(width) && Number.isFinite(height) && width > 300 && height > 300) {
        args.viewportWidth = width;
        args.viewportHeight = height;
      }
    } else if (token === '--headed') {
      args.headed = true;
    } else if (token === '--no-probe-modals') {
      args.probeModals = false;
    } else if (token === '--no-discover-details') {
      args.discoverDetails = false;
    } else {
      throw new Error(`未知参数: ${token}`);
    }
  }
  return args;
}

async function loadPlaywright() {
  try {
    return await import('playwright');
  } catch {
    // fall through to global resolution
  }
  const candidates = [];
  if (process.env.PLAYWRIGHT_PATH) {
    candidates.push(process.env.PLAYWRIGHT_PATH);
  }
  if (process.env.APPDATA) {
    candidates.push(path.join(process.env.APPDATA, 'npm', 'node_modules', 'playwright', 'index.mjs'));
  }
  try {
    const globalRoot = execSync('npm root -g', { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
    if (globalRoot) {
      candidates.push(path.join(globalRoot, 'playwright', 'index.mjs'));
      candidates.push(path.join(globalRoot, 'playwright-core', 'index.mjs'));
    }
  } catch {
    // ignore npm lookup failure
  }
  for (const candidate of candidates) {
    if (candidate && fs.existsSync(candidate)) {
      return import(pathToFileURL(candidate).href);
    }
  }
  throw new Error('未找到 Node playwright 模块，请安装全局 playwright 或设置 PLAYWRIGHT_PATH');
}

function startStaticServer(rootDir) {
  const resolvedRoot = path.resolve(rootDir);
  return new Promise((resolve, reject) => {
    const server = http.createServer((req, res) => {
      const rawUrl = (req.url || '/').split('?')[0];
      let reqPath = '/';
      try {
        reqPath = decodeURIComponent(rawUrl);
      } catch {
        res.writeHead(400);
        res.end('Bad Request');
        return;
      }
      if (reqPath === '/') reqPath = '/index.html';
      const targetPath = path.resolve(resolvedRoot, '.' + reqPath);
      if (targetPath !== resolvedRoot && !targetPath.startsWith(resolvedRoot + path.sep)) {
        res.writeHead(403);
        res.end('Forbidden');
        return;
      }
      fs.stat(targetPath, (statErr, statInfo) => {
        if (statErr || !statInfo.isFile()) {
          res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
          res.end('Not Found');
          return;
        }
        const ext = path.extname(targetPath).toLowerCase();
        res.writeHead(200, {
          'Content-Type': MIME_TYPES[ext] || 'application/octet-stream',
          'Cache-Control': 'no-store',
        });
        fs.createReadStream(targetPath).pipe(res);
      });
    });
    server.on('error', reject);
    server.listen(0, '127.0.0.1', () => {
      const addr = server.address();
      resolve({
        server,
        baseUrl: `http://127.0.0.1:${addr.port}/`,
      });
    });
  });
}

function normalizeRoutePath(rawPath) {
  const clean = (rawPath || '').replace(/^#/, '').trim();
  if (!clean) return { fullPath: '/', pathOnly: '/' };
  const withSlash = clean.startsWith('/') ? clean : '/' + clean;
  const qIndex = withSlash.indexOf('?');
  return {
    fullPath: withSlash,
    pathOnly: qIndex === -1 ? withSlash : withSlash.slice(0, qIndex) || '/',
  };
}

function sanitizeFileSlug(text) {
  return String(text || 'root')
    .replace(/^#?\/?/, '')
    .replace(/[^A-Za-z0-9\u4e00-\u9fff_-]+/g, '_')
    .replace(/^_+|_+$/g, '') || 'home';
}

async function extractAppMetadata(page) {
  return page.evaluate(async () => {
    const errors = [];
    const normalizeRoutes = (input) => {
      const list = Array.isArray(input) ? input : [];
      return list.map((route) => ({
        path: typeof route?.path === 'string' ? route.path : '',
        title: typeof route?.title === 'string' ? route.title : '',
        page: typeof route?.page === 'string' ? route.page : '',
        menu: route?.menu === true,
        module: typeof route?.module === 'string' ? route.module : null,
        roles: Array.isArray(route?.roles) ? route.roles.filter((item) => typeof item === 'string') : null,
        pinned: route?.pinned === true,
        mode: typeof route?.mode === 'string' ? route.mode : '',
        shell: typeof route?.shell === 'string' ? route.shell : '',
      }));
    };
    const normalizeRoles = (input) => {
      const list = Array.isArray(input) ? input : [];
      return list.map((role) => ({
        key: typeof role?.key === 'string' ? role.key : '',
        name: typeof role?.name === 'string' ? role.name : '',
      })).filter((role) => role.key || role.name);
    };

    let routes = [];
    try {
      const routeModule = await import(new URL('./src/routes.js', document.baseURI).href);
      routes = normalizeRoutes(routeModule.routes || routeModule.default);
    } catch (error) {
      errors.push(`src/routes.js 无法作为 ES 模块读取: ${error instanceof Error ? error.message : String(error)}`);
    }

    let roles = [];
    try {
      const roleModule = await import(new URL('./src/role.js', document.baseURI).href);
      roles = normalizeRoles(roleModule.ROLES || roleModule.DEFAULT_ROLES);
    } catch (error) {
      errors.push(`src/role.js 无法作为 ES 模块读取: ${error instanceof Error ? error.message : String(error)}`);
    }
    return { routes, roles, errors };
  });
}

async function waitForRouteSettle(page, timeoutMs = 15000) {
  await page.waitForFunction(
    () => Boolean(document.querySelector('#app [data-page], #app [data-result]')),
    null,
    { timeout: timeoutMs },
  );
  await page.waitForTimeout(220);
}

async function navigateHash(page, fullPath) {
  const targetHash = '#' + (fullPath.startsWith('/') ? fullPath : '/' + fullPath);
  await page.evaluate((nextHash) => {
    if (window.location.hash !== nextHash) {
      window.location.hash = nextHash;
    }
  }, targetHash);
  await waitForRouteSettle(page);
}

async function ensureNoOpenDialog(page) {
  const overlay = page.locator('dialog[open], [role=dialog]:visible, [role=alertdialog]:visible');
  for (let attempt = 0; attempt < 3; attempt += 1) {
    if ((await overlay.count()) === 0) return;
    const closeSelectors = [
      '[data-dialog-close]',
      'button:has-text("取消")',
      'button:has-text("关闭")',
      'button:first-child',
    ];
    let clicked = false;
    for (const scope of ['dialog[open]', '[role=dialog]:visible', '[role=alertdialog]:visible']) {
      for (const selector of closeSelectors) {
        const btn = page.locator(`${scope} ${selector}`).first();
        if ((await btn.count()) > 0 && (await btn.isVisible())) {
          await btn.click().catch(() => {});
          clicked = true;
          break;
        }
      }
      if (clicked) break;
    }
    await page.keyboard.press('Escape').catch(() => {});
    await page.evaluate(() => {
      for (const dialog of document.querySelectorAll('dialog[open]')) {
        try {
          dialog.close();
        } catch {
          dialog.removeAttribute('open');
        }
      }
    }).catch(() => {});
    await overlay.first().waitFor({ state: 'hidden', timeout: 2000 }).catch(() => {});
    await page.waitForTimeout(160);
  }
}

async function switchRoleUi(page, roleName) {
  await ensureNoOpenDialog(page);
  const trigger = page.locator('[data-role-switch]').first();
  if ((await trigger.count()) === 0) {
    throw new Error('缺少 [data-role-switch]：角色切换必须由壳层输出可点击的 [data-role-switch] 与 [data-role-option]');
  }
  const current = (await trigger.textContent()) || '';
  if (current.trim().endsWith(roleName) || current.trim() === roleName) {
    return true;
  }
  await trigger.click();
  const menuItem = page.locator('[data-role-option]').filter({ hasText: roleName }).first();
  if ((await menuItem.count()) === 0) {
    throw new Error(`缺少 [data-role-option]“${roleName}”：角色切换选项必须覆盖全部可选角色`);
  }
  await menuItem.waitFor({ state: 'visible', timeout: 5000 });
  await menuItem.click();
  await page.waitForFunction(
    (expected) => {
      const el = document.querySelector('[data-role-switch]');
      return Boolean(el && el.textContent && el.textContent.includes(expected));
    },
    roleName,
    { timeout: 5000 },
  );
  await page.waitForTimeout(220);
  return true;
}

async function auditCurrentPage(page) {
  return page.evaluate(() => {
    const devcheckWarnings =
      typeof window.__PROTO_DEVCHECK_RUN__ === 'function'
        ? window.__PROTO_DEVCHECK_RUN__()
        : typeof window.__PROTO_DEVCHECK__?.runCheck === 'function'
          ? window.__PROTO_DEVCHECK__.runCheck().map((item) => item.message || String(item))
          : [];
    const pageRoot = document.querySelector('[data-page]:not([hidden])');
    const resultEl = document.querySelector('[data-result]');
    const is403 = Boolean(
      document.querySelector('[data-result="403"]') ||
        (resultEl && /403|无权访问/.test(resultEl.textContent || '')),
    );
    const is404 = Boolean(
      document.querySelector('[data-result="404"]') ||
        (resultEl && /404|页面不存在|未找到/.test(resultEl.textContent || '')),
    );
    const pageName = pageRoot ? pageRoot.getAttribute('data-page') || '' : '';
    const isPrimary = pageRoot ? pageRoot.getAttribute('data-primary') === 'true' : false;
    const titleText = (document.title || '').trim();
    const brandText = (
      document.querySelector('[data-brand]')
        ?.textContent || ''
    ).trim();

    const anchors = pageRoot
      ? {
          fields: new Set(
            [...pageRoot.querySelectorAll('[data-field]')]
              .map((node) => (node.getAttribute('data-field') || '').trim())
              .filter(Boolean),
          ).size,
          operations: new Set(
            [...pageRoot.querySelectorAll('[data-operation]')]
              .map((node) => (node.getAttribute('data-operation') || '').trim())
              .filter(Boolean),
          ).size,
          states: new Set(
            [...pageRoot.querySelectorAll('[data-state]')]
              .map((node) => (node.getAttribute('data-state') || '').trim())
              .filter(Boolean),
          ).size,
        }
      : { fields: 0, operations: 0, states: 0 };

    const layoutIssues = [];
    const addLayoutIssue = (kind, detail) => {
      layoutIssues.push({ kind, detail });
    };

    const isVisible = (el) => {
      if (!el || el.nodeType !== 1) return false;
      if (el.closest('[data-devcheck-ignore="true"], [data-page-inactive], [hidden]')) return false;
      const style = window.getComputedStyle(el);
      if (style.display === 'none' || style.visibility === 'hidden' || style.opacity === '0') return false;
      const rect = el.getBoundingClientRect();
      return rect.width > 0 && rect.height > 0;
    };

    // 1. 破损图片
    for (const imgEl of document.querySelectorAll('img')) {
      if (isVisible(imgEl) && imgEl.complete && imgEl.naturalWidth === 0) {
        addLayoutIssue('broken_image', `图片加载失败: ${imgEl.getAttribute('src') || ''}`);
      }
    }

    // 2. 非 403/404 页面却缺失 [data-page]
    if (!is403 && !is404 && !pageRoot) {
      addLayoutIssue('missing_page_anchor', '当前页面缺少 [data-page] 根节点');
    }

    if (pageRoot) {
      // 3. 页脚与内容/底部操作栏重叠检测
      const pageFooter = pageRoot.querySelector('[data-page-footer]');
      const footer = pageFooter || document.querySelector('[data-page-footer]');
      if (footer && isVisible(footer)) {
        const footerRect = footer.getBoundingClientRect();
        if (pageFooter) {
          const contentSiblings = [...(footer.parentElement?.children || [])].filter(
            (child) =>
              child !== footer &&
              !child.matches('[data-page-action-bar], [data-action-bar], [data-page-footer]') &&
              isVisible(child),
          );
          for (const sibling of contentSiblings) {
            const sibRect = sibling.getBoundingClientRect();
            if (footerRect.top < sibRect.bottom - 1 && footerRect.bottom > sibRect.top + 1) {
              addLayoutIssue(
                'footer_overlap',
                `页脚（top=${Math.round(footerRect.top)}）与上方内容（bottom=${Math.round(sibRect.bottom)}）发生重叠`,
              );
              break;
            }
          }
        } else {
          const pageRect = pageRoot.getBoundingClientRect();
          if (footerRect.top < pageRect.bottom - 1 && footerRect.bottom > pageRect.top + 1) {
            addLayoutIssue(
              'footer_overlap',
              `页脚（top=${Math.round(footerRect.top)}）与页面内容（bottom=${Math.round(pageRect.bottom)}）发生重叠`,
            );
          }
        }
        const actionBar =
          pageRoot.querySelector('[data-page-action-bar]') ||
          document.querySelector('[data-page-action-bar]');
        if (actionBar && isVisible(actionBar)) {
          const barRect = actionBar.getBoundingClientRect();
          if (footerRect.top < barRect.bottom - 1 && footerRect.bottom > barRect.top + 1) {
            if (!layoutIssues.some((item) => item.kind === 'footer_overlap')) {
              addLayoutIssue(
                'footer_overlap',
                `页脚（top=${Math.round(footerRect.top)}）与底部操作栏（bottom=${Math.round(barRect.bottom)}）发生重叠`,
              );
            }
          }
        }
      }

      // 4. 同组操作栏按钮错行或不齐
      const barSelector = '[data-page-action-bar], [data-action-bar], [data-row-actions]';
      for (const bar of pageRoot.querySelectorAll(barSelector)) {
        if (!isVisible(bar)) continue;
        const buttons = [...bar.querySelectorAll('button')].filter((btn) => isVisible(btn));
        if (buttons.length < 2) continue;
        const rects = buttons.map((btn) => ({ text: btn.textContent.trim(), rect: btn.getBoundingClientRect() }));
        const baseRect = rects[0].rect;
        const baseCenterY = baseRect.top + baseRect.height / 2;
        const misaligned = rects.find(
          (item) =>
            Math.abs(item.rect.top + item.rect.height / 2 - baseCenterY) > 6 ||
            item.rect.bottom <= baseRect.top + 2 ||
            item.rect.top >= baseRect.bottom - 2,
        );
        if (misaligned) {
          addLayoutIssue(
            'action_bar_misaligned',
            `操作栏按钮未对齐或折行（${rects.map((item) => item.text).join(' / ')}）`,
          );
        }
      }

      // 5. 按钮文字意外换行（默认尺寸按钮高度超过 40px）
      for (const btn of pageRoot.querySelectorAll('button')) {
        if (
          !isVisible(btn) ||
          btn.getAttribute('role') === 'tab' ||
          btn.getAttribute('role') === 'combobox' ||
          btn.getAttribute('role') === 'switch' ||
          btn.getAttribute('role') === 'radio' ||
          btn.getAttribute('role') === 'checkbox' ||
          btn.closest('thead, [data-no-wrap-check]')
        ) {
          continue;
        }
        const btnRect = btn.getBoundingClientRect();
        if (btnRect.height > 40) {
          addLayoutIssue(
            'button_text_wrapped',
            `按钮「${btn.textContent.trim()}」高度异常（${Math.round(btnRect.height)}px），疑似文字折行`,
          );
        }
      }

      // 6. 页面区块间垂直间距异常（仅检测水平重叠且垂直上下相邻的正常流区块）
      const mountHost = pageRoot.querySelector('.proto-page-body') || pageRoot;
      const flowBlocks = [...mountHost.children].filter((child) => {
        if (!isVisible(child)) return false;
        if (child.matches('[data-page-footer], [data-page-action-bar], [data-overlay]')) return false;
        const style = window.getComputedStyle(child);
        if (['fixed', 'sticky', 'absolute'].includes(style.position)) return false;
        return true;
      });
      for (let idx = 1; idx < flowBlocks.length; idx += 1) {
        const prevRect = flowBlocks[idx - 1].getBoundingClientRect();
        const nextRect = flowBlocks[idx].getBoundingClientRect();
        const horizontallyOverlaps = prevRect.right > nextRect.left + 2 && nextRect.right > prevRect.left + 2;
        const verticallyAdjacent = nextRect.top >= prevRect.bottom - 2;
        if (!horizontallyOverlaps || !verticallyAdjacent) continue;
        const gap = nextRect.top - prevRect.bottom;
        if (gap < 3) {
          addLayoutIssue('abnormal_block_gap', `相邻页面区块垂直间距过小（${Math.round(gap)}px）`);
        } else if (gap > 64) {
          addLayoutIssue('abnormal_block_gap', `相邻页面区块垂直间距过大（${Math.round(gap)}px）`);
        }
      }
    }

    const visibleMenuTitles = [...document.querySelectorAll('[data-nav-item]')]
      .filter((item) => isVisible(item))
      .map((item) => (item.textContent || '').trim())
      .filter(Boolean);

    const visibleGroupTitles = [...document.querySelectorAll('[data-nav-group]')]
      .filter((item) => isVisible(item))
      .map((item) => (item.textContent || '').trim())
      .filter(Boolean);

    const alphaOf = (color) => {
      if (!color) return null;
      const rgba = color.match(/rgba?\(([^)]+)\)/);
      if (rgba) {
        const parts = rgba[1].split(',').map((item) => item.trim());
        return parts.length === 4 ? Number(parts[3]) : 1;
      }
      // oklch/oklab 等现代颜色语法：alpha 写在 ` / <数值>` 位置
      const modernAlpha = color.match(/\/\s*([\d.]+)(%?)\s*\)\s*$/);
      if (modernAlpha) {
        const value = Number(modernAlpha[1]);
        return modernAlpha[2] === '%' ? value / 100 : value;
      }
      return color.includes('(') ? 1 : null;
    };
    const header = document.querySelector('[data-shell-header]');
    const tabbar = document.querySelector('[data-tabs]');
    const activeTab = tabbar?.querySelector('[data-tab-active]') || null;
    const table = pageRoot?.querySelector('[data-table-scroll] table') || null;
    const firstBodyCell = table?.querySelector('tbody tr td') || null;
    const headCell = table?.querySelector('thead th') || null;
    const cardTitle = pageRoot?.querySelector('[data-mark-scope]') || null;
    const round2 = (value) => (value === null || value === undefined ? null : Math.round(value * 100) / 100);
    const leftOf = (node) => (node ? Math.round(node.getBoundingClientRect().left * 10) / 10 : null);
    const visual = {
      page_mode: pageRoot?.getAttribute('data-mode') || null,
      font_size_ratio: (() => {
        const nodes = pageRoot ? [...pageRoot.querySelectorAll('*')] : [];
        const sizes = nodes
          .filter((node) => isVisible(node) && !node.closest('#proto-mark-root, svg, canvas, [data-chart]'))
          .map((node) => parseFloat(getComputedStyle(node).fontSize) || 0)
          .filter(Boolean);
        if (sizes.length < 2) return null;
        const largest = Math.max(...sizes);
        const rest = sizes.filter((value) => value !== largest);
        const second = rest.length ? Math.max(...rest) : null;
        return second ? round2(largest / second) : null;
      })(),
      font_weight_count: (() => {
        const nodes = pageRoot ? [...pageRoot.querySelectorAll('*')] : [];
        const weights = new Set(
          nodes
            .filter((node) => isVisible(node) && !node.closest('#proto-mark-root, svg, canvas, [data-chart]'))
            .map((node) => getComputedStyle(node).fontWeight)
            .filter(Boolean),
        );
        return weights.size || null;
      })(),
      block_gap: (() => {
        const median = (values) => {
          if (!values.length) return null;
          const sorted = [...values].sort((a, b) => a - b);
          const mid = Math.floor(sorted.length / 2);
          return sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
        };
        const mountHost = pageRoot?.querySelector('.proto-page-body') || pageRoot;
        const isFlowNode = (node) => {
          if (!isVisible(node)) return false;
          if (node.matches('[data-page-footer], [data-page-action-bar], [data-overlay], [data-page-inactive]')) {
            return false;
          }
          const style = getComputedStyle(node);
          return !['fixed', 'sticky', 'absolute'].includes(style.position);
        };
        const blocks = mountHost ? [...mountHost.children].filter(isFlowNode) : [];
        const external = [];
        for (let idx = 1; idx < blocks.length; idx += 1) {
          const prevRect = blocks[idx - 1].getBoundingClientRect();
          const nextRect = blocks[idx].getBoundingClientRect();
          const overlaps = prevRect.right > nextRect.left + 2 && nextRect.right > prevRect.left + 2;
          const adjacent = nextRect.top >= prevRect.bottom - 2;
          if (overlaps && adjacent) external.push(Math.round(nextRect.top - prevRect.bottom));
        }
        const internal = [];
        for (const block of blocks) {
          const children = [...block.children].filter(isFlowNode);
          for (let idx = 1; idx < children.length; idx += 1) {
            const prevRect = children[idx - 1].getBoundingClientRect();
            const nextRect = children[idx].getBoundingClientRect();
            const overlaps = prevRect.right > nextRect.left + 2 && nextRect.right > prevRect.left + 2;
            const adjacent = nextRect.top >= prevRect.bottom - 2;
            if (overlaps && adjacent) internal.push(Math.round(nextRect.top - prevRect.bottom));
          }
        }
        const groupInternal = median(internal);
        const groupExternal = median(external);
        const spacingSet = new Set(
          Array.from({ length: 12 }, (_, index) =>
            parseFloat(getComputedStyle(document.documentElement).getPropertyValue(`--space-${index + 1}`)),
          ).filter((value) => Number.isFinite(value)),
        );
        return {
          group_internal: groupInternal,
          group_external: groupExternal,
          ratio: groupInternal ? round2(groupExternal / groupInternal) : null,
          off_grid: [...new Set(external.filter((gap) => !spacingSet.has(gap)))],
        };
      })(),
      bordered_area_ratio: (() => {
        const nodes = pageRoot ? [...pageRoot.querySelectorAll('*')] : [];
        const bordered = [];
        for (const node of nodes) {
          if (!isVisible(node) || node.closest('#proto-mark-root, svg, canvas, [data-chart]')) continue;
          const style = getComputedStyle(node);
          const borderVisible = ['top', 'right', 'bottom', 'left'].some((side) => {
            const width = parseFloat(style.getPropertyValue(`border-${side}-width`)) || 0;
            const styleName = style.getPropertyValue(`border-${side}-style`);
            const color = style.getPropertyValue(`border-${side}-color`);
            return width > 0 && styleName !== 'none' && alphaOf(color) !== 0;
          });
          if (!borderVisible) continue;
          if (bordered.some((parent) => parent.contains(node))) continue;
          bordered.push(node);
        }
        const rects = bordered
          .map((node) => {
            const rect = node.getBoundingClientRect();
            return { left: rect.left, top: rect.top, right: rect.right, bottom: rect.bottom };
          })
          .filter((rect) => rect.right > rect.left && rect.bottom > rect.top);
        if (!rects.length) return null;
        const xs = [...new Set(rects.flatMap((rect) => [rect.left, rect.right]))].sort((a, b) => a - b);
        const ys = [...new Set(rects.flatMap((rect) => [rect.top, rect.bottom]))].sort((a, b) => a - b);
        let borderedArea = 0;
        for (let xi = 0; xi < xs.length - 1; xi += 1) {
          for (let yi = 0; yi < ys.length - 1; yi += 1) {
            const midX = (xs[xi] + xs[xi + 1]) / 2;
            const midY = (ys[yi] + ys[yi + 1]) / 2;
            if (
              rects.some(
                (rect) =>
                  rect.left <= midX &&
                  midX <= rect.right &&
                  rect.top <= midY &&
                  midY <= rect.bottom,
              )
            ) {
              borderedArea += (xs[xi + 1] - xs[xi]) * (ys[yi + 1] - ys[yi]);
            }
          }
        }
        const rootRect = pageRoot.getBoundingClientRect();
        const canvasArea = rootRect.width * rootRect.height;
        return canvasArea ? Math.min(1, round2(borderedArea / canvasArea)) : null;
      })(),
      background_brightness_delta: (() => {
        const canvas = document.createElement('canvas');
        canvas.width = 1;
        canvas.height = 1;
        const ctx = canvas.getContext('2d', { willReadFrequently: true });
        const colorToHsbV = (color) => {
          if (!color || !ctx) return null;
          ctx.clearRect(0, 0, 1, 1);
          ctx.fillStyle = '#000000';
          ctx.fillStyle = color;
          ctx.fillRect(0, 0, 1, 1);
          const data = ctx.getImageData(0, 0, 1, 1).data;
          if (data[3] === 0) return null;
          return Math.max(data[0], data[1], data[2]) / 255;
        };
        const solidBackground = (node) => {
          let current = node;
          while (current && current !== document.documentElement) {
            const color = getComputedStyle(current).backgroundColor;
            if (alphaOf(color) === 1) {
              const value = colorToHsbV(color);
              if (value !== null) return value;
            }
            current = current.parentElement;
          }
          const rootColor = getComputedStyle(document.documentElement).backgroundColor;
          if (alphaOf(rootColor) === 1) {
            const value = colorToHsbV(rootColor);
            if (value !== null) return value;
          }
          return colorToHsbV(getComputedStyle(document.body).backgroundColor) ?? 1;
        };
        if (!pageRoot) return null;
        const containerV = solidBackground(pageRoot);
        const canvasV = solidBackground(document.body);
        if (containerV === null || canvasV === null) return null;
        return round2(Math.abs(containerV - canvasV) * 100);
      })(),
      surface_brightness_exempt:
        pageRoot?.getAttribute('data-mode') === 'cockpit' ||
        Boolean(pageRoot?.querySelector('[data-hero]')),
      tableFirstCellLeft: leftOf(firstBodyCell),
      cardTitleLeft: leftOf(cardTitle),
      tableHeadFirstCellLeft: leftOf(headCell),
    };

    return {
      pageName,
      isPrimary,
      is403,
      is404,
      titleText,
      brandText,
      anchors,
      devcheckWarnings,
      layoutIssues,
      visibleMenuTitles,
      visibleGroupTitles,
      visual,
    };
  });
}

async function auditOpenModal(page) {
  return page.evaluate(() => {
    const modal = [...document.querySelectorAll('dialog[open], [role=dialog], [role=alertdialog]')].find(
      (node) => {
        const style = window.getComputedStyle(node);
        const rect = node.getBoundingClientRect();
        return (
          style.display !== 'none' &&
          style.visibility !== 'hidden' &&
          style.opacity !== '0' &&
          rect.width > 0 &&
          rect.height > 0
        );
      },
    );
    if (!modal) return null;
    const getRangeLineCount = (el) => {
      const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
      const tops = new Set();
      let node;
      while ((node = walker.nextNode())) {
        if (!node.nodeValue || !node.nodeValue.trim()) continue;
        const range = document.createRange();
        range.selectNodeContents(node);
        for (const r of range.getClientRects()) {
          if (r.width > 0 && r.height > 0) tops.add(Math.round(r.top / 6));
        }
      }
      return tops.size;
    };
    const devcheckWarnings =
      typeof window.__PROTO_DEVCHECK_RUN__ === 'function' ? window.__PROTO_DEVCHECK_RUN__() : [];
    const layoutIssues = [];
    const body = modal.matches('dialog[open]') ? modal : modal.querySelector('[data-dialog-body]') || modal;
    if (body) {
      const bodyOverflowX = window.getComputedStyle(body).overflowX;
      const hasRealBodyScroll =
        (bodyOverflowX === 'auto' || bodyOverflowX === 'scroll') && body.scrollWidth > body.clientWidth + 2;
      if (
        hasRealBodyScroll ||
        modal.scrollWidth > modal.clientWidth + 2 ||
        document.documentElement.scrollWidth > document.documentElement.clientWidth + 2
      ) {
        layoutIssues.push({
          kind: 'modal_horizontal_overflow',
          detail: `弹层内容横向溢出（modalScroll=${modal.scrollWidth}/${modal.clientWidth}, bodyScroll=${body.scrollWidth}/${body.clientWidth}）`,
        });
      }
      for (const card of body.querySelectorAll('[data-mark-scope]')) {
        const style = window.getComputedStyle(card);
        const hasBorder = style.borderTopStyle !== 'none' && parseFloat(style.borderTopWidth || '0') > 0;
        if (hasBorder) {
          layoutIssues.push({
            kind: 'modal_nested_card_border',
            detail: '弹层内部出现带边框的嵌套卡片，请检查是否缺少 card={false} 或 bordered={false}',
          });
          break;
        }
      }
      for (const th of body.querySelectorAll('thead th')) {
        if (th.colSpan > 1) continue;
        const rect = th.getBoundingClientRect();
        if (rect.width <= 0 || rect.height <= 0) continue;
        if (getRangeLineCount(th) > 1) {
          layoutIssues.push({
            kind: 'modal_table_header_wrapped',
            detail: `弹层表格表头「${th.textContent.trim()}」发生换行，请精简列标题或调整列宽/弹层宽度`,
          });
        }
      }
    }
    const footer = modal.querySelector('[data-dialog-footer]');
    if (footer) {
      const buttons = [...footer.querySelectorAll('button')].filter((btn) => {
        const rect = btn.getBoundingClientRect();
        return rect.width > 0 && rect.height > 0;
      });
      if (buttons.length >= 2) {
        const baseTop = buttons[0].getBoundingClientRect().top;
        if (buttons.some((btn) => Math.abs(btn.getBoundingClientRect().top - baseTop) > 4)) {
          layoutIssues.push({
            kind: 'modal_footer_misaligned',
            detail: '弹层底部操作按钮未对齐或发生折行',
          });
        }
      }
    }
    const title = (modal.querySelector('[data-dialog-title]')?.textContent || '').trim();
    return { title, devcheckWarnings, layoutIssues };
  });
}

async function closeOpenModal(page) {
  await ensureNoOpenDialog(page);
}

async function inspectPrototype(args) {
  const prototypeDir = args.prototypeDir
    ? path.resolve(args.prototypeDir)
    : path.resolve(args.projectRoot, 'output', 'prototype');

  const indexHtml = path.join(prototypeDir, 'index.html');
  const srcDir = path.join(prototypeDir, 'src');
  const legacyRoutePath = path.join(srcDir, 'routes.jsx');
  const legacyRuntimePath = path.join(prototypeDir, 'vendor', 'runtime.js');
  if (!fs.existsSync(indexHtml) || !fs.existsSync(srcDir)) {
    return {
      exitCode: 2,
      payload: {
        ok: false,
        exit_reason: 'fatal_input_error',
        error: `原型入口或源码目录缺失: ${prototypeDir}`,
      },
    };
  }
  if (fs.existsSync(legacyRoutePath) && fs.existsSync(legacyRuntimePath)) {
    return {
      exitCode: 2,
      payload: {
        ok: false,
        exit_reason: 'legacy_project_blocked',
        error: LEGACY_MARKER_MESSAGE,
        legacy_markers: [legacyRoutePath, legacyRuntimePath],
      },
    };
  }

  const slugSource =
    args.prototypeDir && args.projectRoot === '.' ? path.resolve(args.prototypeDir) : path.resolve(args.projectRoot);
  const outDir = args.outDir
    ? path.resolve(args.outDir)
    : path.join(os.tmpdir(), `shitpm-prototype-inspect-${sanitizeFileSlug(path.basename(slugSource))}`);
  if (args.screenshots !== 'none') {
    fs.mkdirSync(outDir, { recursive: true });
  }

  let playwrightMod;
  try {
    playwrightMod = await loadPlaywright();
  } catch (err) {
    return {
      exitCode: 2,
      payload: {
        ok: false,
        exit_reason: 'missing_playwright',
        error: err instanceof Error ? err.message : String(err),
      },
    };
  }

  const { server, baseUrl } = await startStaticServer(prototypeDir);
  let browser = null;

  const issues = [];
  const issueDedupe = new Set();
  const addIssue = (kind, contextLabel, detail, screenshotPath = null) => {
    const sig = `${kind}|${contextLabel}|${detail}`;
    if (issueDedupe.has(sig)) return;
    issueDedupe.add(sig);
    issues.push({
      kind,
      context: contextLabel,
      detail,
      ...(screenshotPath ? { screenshot: screenshotPath } : {}),
    });
  };

  const screenshots = [];
  const saveShot = async (page, filename, fullPage = true) => {
    if (args.screenshots === 'none') return null;
    const filePath = path.join(outDir, filename);
    await page.screenshot({ path: filePath, fullPage });
    if (!screenshots.includes(filePath)) screenshots.push(filePath);
    return filePath;
  };

  let currentContext = 'initial_load';
  const runtimeConsoleErrors = [];
  const runtimePageErrors = [];
  const runtimeFailedRequests = [];

  try {
    browser = await playwrightMod.chromium.launch({ headless: !args.headed });
    const context = await browser.newContext({
      viewport: { width: args.viewportWidth, height: args.viewportHeight },
    });
    const page = await context.newPage();

    page.on('console', (msg) => {
      const type = msg.type();
      const text = msg.text();
      const locUrl = msg.location()?.url || '';
      const isOptionalNotes404 = /\/mark\/notes\.md(?:\?|$)/.test(locUrl) && text.includes('404');
      if (type === 'error') {
        if (!isOptionalNotes404) {
          runtimeConsoleErrors.push({ context: currentContext, text });
        }
      } else if (type === 'warning' && (/^\[(?:规则|锚点)/.test(text) || text.includes('Warning:'))) {
        addIssue('console_warning', currentContext, text);
      }
    });
    page.on('pageerror', (err) => {
      runtimePageErrors.push({ context: currentContext, text: err.message || String(err) });
    });
    page.on('response', (resp) => {
      const isOptionalNotes404 = resp.status() === 404 && /\/mark\/notes\.md(?:\?|$)/.test(resp.url());
      if (resp.status() >= 400 && !isOptionalNotes404) {
        runtimeFailedRequests.push({ context: currentContext, status: resp.status(), url: resp.url() });
      }
    });

    await page.goto(baseUrl, { waitUntil: 'load', timeout: 20000 });
    await waitForRouteSettle(page, 20000);

    const initialHash = await page.evaluate(() => window.location.hash || '#/');
    const initialAudit = await auditCurrentPage(page);
    const metadata = await extractAppMetadata(page);
    for (const metaError of metadata.errors) {
      addIssue('app_metadata_error', 'initial_load', metaError);
    }
    const roles = metadata.roles.length > 0 ? metadata.roles : [{ key: 'default', name: initialAudit.brandText || '默认角色' }];
    const registeredRoutes = metadata.routes
      .filter((item) => item.path && item.path !== '*')
      .map((item) => ({
        ...item,
        ...normalizeRoutePath(item.path),
      }));

    const extraRouteEntries = args.extraRoutes.map((raw) => {
      const norm = normalizeRoutePath(raw);
      const def = registeredRoutes.find((item) => item.pathOnly === norm.pathOnly);
      return {
        path: norm.pathOnly,
        fullPath: norm.fullPath,
        pathOnly: norm.pathOnly,
        title: def?.title || norm.fullPath,
        menu: Boolean(def?.menu),
        module: def?.module ?? null,
        roles: def?.roles,
      };
    });

    const routeResults = new Map();
    const discoveredDetails = new Map();
    const probedModalOps = new Set();
    const keyShotRoutes = new Set();

    for (const roleItem of roles) {
      currentContext = `role:${roleItem.name}`;
      if (metadata.roles.length > 0) {
        try {
          await switchRoleUi(page, roleItem.name);
        } catch (err) {
          addIssue(
            'role_switch_missing',
            'role_switch',
            err instanceof Error ? err.message : String(err),
          );
        }
      }

      // 校验菜单/模块权限显隐（无权限菜单不得展示在侧栏）
      const allowedMenus = registeredRoutes.filter(
        (item) => item.menu && (!item.roles || item.roles.includes(roleItem.key)),
      );
      const forbiddenMenuTitles = registeredRoutes
        .filter((item) => item.menu && item.roles && !item.roles.includes(roleItem.key))
        .map((item) => item.title)
        .filter(Boolean);

      // 逐一展开所有收起的二级菜单再检查可见菜单项（或只检查当前激活模块内不该出现的菜单）
      const currentAuditForRole = await auditCurrentPage(page);
      for (const badTitle of forbiddenMenuTitles) {
        if (currentAuditForRole.visibleMenuTitles.includes(badTitle)) {
          addIssue('auth_menu_leak', currentContext, `无权限菜单「${badTitle}」在侧栏可见`);
        }
      }

      const candidateRoutes = [];
      for (const item of [...registeredRoutes, ...extraRouteEntries, ...discoveredDetails.values()]) {
        if (!candidateRoutes.some((existing) => existing.fullPath === item.fullPath)) {
          candidateRoutes.push(item);
        }
      }

      for (let routeIdx = 0; routeIdx < candidateRoutes.length; routeIdx += 1) {
        const routeItem = candidateRoutes[routeIdx];
        const routeContext = `${roleItem.name} -> ${routeItem.fullPath}`;
        currentContext = routeContext;
        await navigateHash(page, routeItem.fullPath);
        const audit = await auditCurrentPage(page);
        const expectedAllowed = !routeItem.roles || routeItem.roles.includes(roleItem.key);

        if (!expectedAllowed) {
          if (!audit.is403) {
            const shot = await saveShot(page, `issue-auth-${sanitizeFileSlug(roleItem.key)}-${sanitizeFileSlug(routeItem.fullPath)}.png`);
            addIssue('auth_not_blocked', routeContext, '无权限角色访问受限路由未触发 403 拦截', shot);
          }
          continue;
        }

        if (audit.is403) {
          const shot = await saveShot(page, `issue-403-${sanitizeFileSlug(roleItem.key)}-${sanitizeFileSlug(routeItem.fullPath)}.png`);
          addIssue('unexpected_403', routeContext, '有权限角色访问路由意外出现 403 拦截', shot);
          continue;
        }

        for (const badTitle of forbiddenMenuTitles) {
          if (audit.visibleMenuTitles.includes(badTitle)) {
            addIssue('auth_menu_leak', routeContext, `无权限菜单「${badTitle}」在侧栏可见`);
          }
        }

        let routeIssueHit = false;
        for (const warnText of audit.devcheckWarnings) {
          routeIssueHit = true;
          addIssue('devcheck', routeContext, warnText);
        }
        for (const layoutItem of audit.layoutIssues) {
          routeIssueHit = true;
          addIssue(layoutItem.kind, routeContext, layoutItem.detail);
        }

        let keyShotPath = null;
        if (args.screenshots === 'all' || (args.screenshots === 'key' && !keyShotRoutes.has(routeItem.fullPath))) {
          keyShotPath = await saveShot(page, `page-${sanitizeFileSlug(routeItem.fullPath)}.png`);
          keyShotRoutes.add(routeItem.fullPath);
        } else if (routeIssueHit && args.screenshots !== 'none') {
          keyShotPath = await saveShot(
            page,
            `issue-${sanitizeFileSlug(roleItem.key)}-${sanitizeFileSlug(routeItem.fullPath)}.png`,
          );
        }

        if (routeIssueHit && keyShotPath) {
          for (const entry of issues) {
            if (entry.context === routeContext && !entry.screenshot) {
              entry.screenshot = keyShotPath;
            }
          }
        }

        // 记录页面摘要
        if (!routeResults.has(routeItem.fullPath)) {
          routeResults.set(routeItem.fullPath, {
            path: routeItem.fullPath,
            title: routeItem.title || '',
            page_name: audit.pageName,
            is_primary: audit.isPrimary,
            is_404: audit.is404,
            anchors: audit.anchors,
            visual: audit.visual,
            modals_probed: [],
            ...(keyShotPath ? { screenshot: keyShotPath } : {}),
          });
        }
        const routeSummary = routeResults.get(routeItem.fullPath);

        // 自动从列表页首行“查看/详情”发现真实带参数详情页 URL
        if (args.discoverDetails && routeItem.menu) {
          const beforeDetailHash = await page.evaluate(() => window.location.hash);
          const firstRowViewBtn = page
            .locator('[data-table-scroll] tbody tr [data-row-actions] button:not([disabled])')
            .filter({ hasText: /^(?:查看|详情)$/ })
            .first();
          if ((await firstRowViewBtn.count()) > 0 && (await firstRowViewBtn.isVisible())) {
            await firstRowViewBtn.click();
            await page.waitForTimeout(240);
            const afterDetailHash = await page.evaluate(() => window.location.hash);
            if (afterDetailHash && afterDetailHash !== beforeDetailHash) {
              const normDetail = normalizeRoutePath(afterDetailHash);
              const defDetail = registeredRoutes.find((item) => item.pathOnly === normDetail.pathOnly);
              if (defDetail && !discoveredDetails.has(normDetail.fullPath)) {
                const discoveredEntry = {
                  path: normDetail.pathOnly,
                  fullPath: normDetail.fullPath,
                  pathOnly: normDetail.pathOnly,
                  title: defDetail.title,
                  menu: false,
                  module: defDetail.module ?? null,
                  roles: defDetail.roles,
                };
                discoveredDetails.set(normDetail.fullPath, discoveredEntry);
                if (!candidateRoutes.some((item) => item.fullPath === discoveredEntry.fullPath)) {
                  candidateRoutes.push(discoveredEntry);
                }
              }
              await navigateHash(page, routeItem.fullPath);
            }
          }
        }

        // 安全弹窗/抽屉探测（每个可访问路由执行一次）
        if (args.probeModals && !audit.is404) {
          const candidateOps = await page.evaluate(() => {
            const pageRoot = document.querySelector('[data-page]:not([hidden])');
            if (!pageRoot) return [];
            const ops = [];
            const seen = new Set();
            for (const btn of pageRoot.querySelectorAll('button[data-operation]')) {
              if (btn.disabled || btn.getAttribute('data-tone') === 'danger') continue;
              if (btn.closest('[data-page-inactive], [hidden]')) continue;
              const rect = btn.getBoundingClientRect();
              const style = window.getComputedStyle(btn);
              if (rect.width <= 0 || rect.height <= 0 || style.display === 'none' || style.visibility === 'hidden') {
                continue;
              }
              const opName = (btn.getAttribute('data-operation') || btn.textContent || '').trim();
              if (!opName || seen.has(opName)) continue;
              seen.add(opName);
              ops.push(opName);
            }
            return ops;
          });

          for (const opName of candidateOps) {
            if (SKIP_MODAL_OP_RE.test(opName)) continue;
            const modalOpKey = `${routeItem.fullPath}::${opName}`;
            if (probedModalOps.has(modalOpKey)) continue;
            probedModalOps.add(modalOpKey);
            const beforeHash = await page.evaluate(() => window.location.hash);
            const targetBtn = page
              .locator(`[data-page] button[data-operation="${opName.replace(/"/g, '\\"')}"]:not([disabled])`)
              .first();
            if ((await targetBtn.count()) === 0 || !(await targetBtn.isVisible())) continue;
            currentContext = `${routeContext} [动作:${opName}]`;
            try {
              await targetBtn.click({ timeout: 2000 });
            } catch {
              currentContext = routeContext;
              continue;
            }
            await page.waitForTimeout(340);
            const modalAudit = await auditOpenModal(page);
            if (modalAudit) {
              if (!routeSummary.modals_probed.includes(opName)) {
                routeSummary.modals_probed.push(opName);
              }
              let modalHasIssue = false;
              const baseWarnings = new Set(audit.devcheckWarnings);
              for (const warnText of modalAudit.devcheckWarnings) {
                if (baseWarnings.has(warnText)) continue;
                modalHasIssue = true;
                addIssue('modal_devcheck', currentContext, warnText);
              }
              for (const layoutItem of modalAudit.layoutIssues) {
                modalHasIssue = true;
                addIssue(layoutItem.kind, currentContext, layoutItem.detail);
              }
              if (args.screenshots === 'all' || args.screenshots === 'key' || (modalHasIssue && args.screenshots !== 'none')) {
                const modalShot = await saveShot(
                  page,
                  `modal-${sanitizeFileSlug(routeItem.fullPath)}-${sanitizeFileSlug(opName)}.png`,
                  false,
                );
                if (modalHasIssue && modalShot) {
                  for (const entry of issues) {
                    if (entry.context === currentContext && !entry.screenshot) {
                      entry.screenshot = modalShot;
                    }
                  }
                }
              }
              await closeOpenModal(page);
            } else {
              const afterHash = await page.evaluate(() => window.location.hash);
              if (afterHash !== beforeHash) {
                await navigateHash(page, routeItem.fullPath);
              }
            }
          }
          currentContext = routeContext;
        }
      }
    }

    // 兜底 404 路由检查
    currentContext = 'not_found_fallback';
    await navigateHash(page, '/__shitpm_nonexistent_route__');
    const notFoundAudit = await auditCurrentPage(page);
    if (!notFoundAudit.is404) {
      const shot = await saveShot(page, 'issue-not-found-fallback.png');
      addIssue('not_found_missing', currentContext, '访问未注册路由未命中 404 兜底页面', shot);
    }

    for (const errItem of runtimeConsoleErrors) {
      addIssue('console_error', errItem.context, errItem.text);
    }
    for (const errItem of runtimePageErrors) {
      addIssue('page_error', errItem.context, errItem.text);
    }
    for (const reqItem of runtimeFailedRequests) {
      addIssue('network_error', reqItem.context, `HTTP ${reqItem.status}: ${reqItem.url}`);
    }

    const payload = {
      ok: issues.length === 0,
      prototype_dir: prototypeDir,
      out_dir: args.screenshots === 'none' ? null : outDir,
      initial_landing: {
        hash: initialHash,
        document_title: initialAudit.titleText,
        brand_text: initialAudit.brandText,
      },
      summary: {
        roles_tested: roles.length,
        routes_registered: registeredRoutes.length,
        routes_audited: routeResults.size,
        console_errors: runtimeConsoleErrors.length,
        page_errors: runtimePageErrors.length,
        failed_requests: runtimeFailedRequests.length,
        issues_count: issues.length,
        screenshots_count: screenshots.length,
      },
      routes: [...routeResults.values()],
      issues,
      screenshots,
    };

    return {
      exitCode: issues.length === 0 ? 0 : 1,
      payload,
    };
  } finally {
    if (browser) {
      await browser.close().catch(() => {});
    }
    await new Promise((resolve) => server.close(() => resolve()));
  }
}

async function main() {
  let args;
  try {
    args = parseArgs(process.argv.slice(2));
  } catch (err) {
    console.log(
      JSON.stringify(
        {
          ok: false,
          exit_reason: 'fatal_input_error',
          error: err instanceof Error ? err.message : String(err),
        },
        null,
        2,
      ),
    );
    process.exit(2);
  }

  if (args.help) {
    printHelp();
    process.exit(0);
  }

  const { exitCode, payload } = await inspectPrototype(args);
  if (payload.out_dir && fs.existsSync(payload.out_dir)) {
    fs.writeFileSync(path.join(payload.out_dir, 'report.json'), JSON.stringify(payload, null, 2), 'utf8');
  }
  console.log(JSON.stringify(payload, null, 2));
  process.exit(exitCode);
}

main().catch((err) => {
  console.log(
    JSON.stringify(
      {
        ok: false,
        exit_reason: 'fatal_runtime_error',
        error: err instanceof Error ? err.message : String(err),
      },
      null,
      2,
    ),
  );
  process.exit(2);
});
