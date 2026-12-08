# 离线图表插件

本目录提供按需复制的 Apache ECharts 6.1.0 单文件构建，供分析型 BI 报表和态势型驾驶舱原型离线使用。普通操作型中后台项目不需要复制本目录中的任何文件。

## 文件

| 文件 | 用途 |
|---|---|
| `echarts.min.js` | UMD 单文件构建，复制到项目的 `output/prototype/assets/echarts.min.js` |
| `LICENSE` | Apache License 2.0 全文 |
| `NOTICE` | Apache ECharts 归属声明 |

## 来源与校验

- 版本：`echarts@6.1.0`
- 上游地址：<https://github.com/apache/echarts>
- 原始文件：`node_modules/echarts/dist/echarts.min.js`
- 字节数：`1,121,883`
- SHA-256：`B66B25AEB4DF84E33199DC21694014D336D222CBD9DEB0E5A7C14BD6AA0D0FD0`

从旧构建链提取时使用的命令如下。旧构建链的 `node_modules/` 已在归档前清理，因此这些命令只作为提取记录，不能从当前仓库重新执行：

```powershell
Copy-Item scripts/prototype-runtime-builder/node_modules/echarts/dist/echarts.min.js templates/prototype-addons/charts/echarts.min.js
Copy-Item scripts/prototype-runtime-builder/node_modules/echarts/LICENSE templates/prototype-addons/charts/LICENSE
Copy-Item scripts/prototype-runtime-builder/node_modules/echarts/NOTICE templates/prototype-addons/charts/NOTICE
Get-FileHash templates/prototype-addons/charts/echarts.min.js -Algorithm SHA256
```

## 使用方式

只有页面使用离线 ECharts 时才把 `echarts.min.js` 复制到项目的 `output/prototype/assets/echarts.min.js`，并同时把本目录的 `LICENSE` 与 `NOTICE` 复制到同一 `assets/` 目录随原型交付。

`src/charts.js` 通过以下相对路径加载文件：

```js
new URL('../assets/echarts.min.js', import.meta.url)
```

首次调用时动态注入 `<script>`，脚本加载完成后读取 `globalThis.echarts`。同一个页面会话只加载一次，不重复注入，也不使用外部 CDN 或 ES 模块命名导入。
