// 一次性打包脚本：维护模板时执行 npm install && npm run build。
// 生成物写入 templates/prototype/vendor/，业务项目不参与构建。
import { build } from 'esbuild';
import { cp, mkdir, readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(here, '../..');
const vendorDir = path.join(repoRoot, 'templates/prototype/vendor');
const require = createRequire(import.meta.url);

async function buildRuntime() {
  await build({
    entryPoints: [path.join(here, 'src/runtime-entry.jsx')],
    bundle: true,
    format: 'iife',
    platform: 'browser',
    target: ['es2020'],
    minify: true,
    legalComments: 'none',
    outfile: path.join(vendorDir, 'runtime.js'),
    define: { 'process.env.NODE_ENV': '"production"' },
    loader: { '.js': 'jsx' },
  });
}

async function copyTailwindBrowser() {
  const pkgPath = require.resolve('@tailwindcss/browser/package.json');
  const pkg = JSON.parse(await readFile(pkgPath, 'utf8'));
  const mainField = typeof pkg.browser === 'string' ? pkg.browser : pkg.main || pkg.module;
  await cp(path.resolve(path.dirname(pkgPath), mainField), path.join(vendorDir, 'tailwind-browser.js'));
}

async function main() {
  await mkdir(vendorDir, { recursive: true });
  await buildRuntime();
  await copyTailwindBrowser();
  const stat = async (file) => {
    const buf = await readFile(path.join(vendorDir, file));
    return `${(buf.length / 1024).toFixed(0)} KB`;
  };
  console.log('runtime.js      ', await stat('runtime.js'));
  console.log('tailwind-browser', await stat('tailwind-browser.js'));
  console.log('babel.min.js    ', await stat('babel.min.js'));
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
