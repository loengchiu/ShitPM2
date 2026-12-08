// 壳层尺寸、图表色板与坐标轴：数值唯一来源，页面不得临时造值。
export const shell = { sidebar: 256, header: 56, tabs: 40 };

// 图表色板与坐标轴从 CSS 变量解析实际色值（ECharts 不认 var() 字符串），源码不写十六进制
function readCssVar(name, fallback) {
  if (typeof document === 'undefined') return fallback;
  const value = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  return value || fallback;
}

export const chartPalette = [
  readCssVar('--chart-1', 'hsl(24 95% 53%)'),
  readCssVar('--chart-2', 'hsl(174 72% 40%)'),
  readCssVar('--chart-3', 'hsl(215 45% 30%)'),
  readCssVar('--chart-4', 'hsl(43 96% 56%)'),
  readCssVar('--chart-5', 'hsl(30 90% 60%)'),
  readCssVar('--muted-foreground', 'hsl(215 16% 47%)'),
];

export const chartAxis = {
  axisLine: { lineStyle: { color: readCssVar('--border', 'hsl(214 20% 90%)') } },
  axisTick: { show: false },
  axisLabel: { color: readCssVar('--muted-foreground', 'hsl(215 16% 47%)'), fontSize: 12 },
  splitLine: { lineStyle: { color: readCssVar('--border', 'hsl(214 20% 90%)') } },
};

export default { shell, chartPalette, chartAxis };
