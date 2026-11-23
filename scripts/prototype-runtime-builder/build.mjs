import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as esbuild from 'esbuild';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(__dirname, '..', '..');
const vendorDir = path.join(repoRoot, 'templates', 'prototype', 'vendor');
const nodeModulesDir = path.join(__dirname, 'node_modules');

fs.mkdirSync(vendorDir, { recursive: true });

await esbuild.build({
  entryPoints: [path.join(__dirname, 'src', 'runtime-entry.jsx')],
  outfile: path.join(vendorDir, 'runtime.js'),
  bundle: true,
  minify: true,
  format: 'iife',
  platform: 'browser',
  target: ['chrome100', 'edge100'],
  jsx: 'automatic',
  nodePaths: [nodeModulesDir],
  define: {
    'process.env.NODE_ENV': '"production"',
  },
});

const babelSrc = path.join(nodeModulesDir, '@babel', 'standalone', 'babel.min.js');
const babelDst = path.join(vendorDir, 'babel.min.js');
fs.copyFileSync(babelSrc, babelDst);

const runtimeStat = fs.statSync(path.join(vendorDir, 'runtime.js'));
const babelStat = fs.statSync(babelDst);
console.log(
  `Built vendor assets:\n- ${path.relative(repoRoot, path.join(vendorDir, 'runtime.js'))}: ${(runtimeStat.size / 1024 / 1024).toFixed(2)} MB\n- ${path.relative(repoRoot, babelDst)}: ${(babelStat.size / 1024 / 1024).toFixed(2)} MB`,
);
