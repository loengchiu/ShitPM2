let echartsPromise = null;

const FALLBACK_CHART_COLORS = [
  "#2f6fed", "#0f9f8f", "#e8a23b", "#8368d8",
  "#d95c5c", "#2a9fc1", "#718294", "#c46b2f"
];

function token(style, name, fallback = "") {
  return style.getPropertyValue(name).trim() || fallback;
}

export function loadECharts() {
  if (globalThis.echarts) return Promise.resolve(globalThis.echarts);
  if (echartsPromise) return echartsPromise;
  echartsPromise = new Promise((resolve, reject) => {
    const url = new URL("../assets/echarts.min.js", import.meta.url);
    const script = document.createElement("script");
    script.src = url.href;
    script.async = true;
    script.dataset.chartRuntime = "offline-echarts";
    script.onload = () => {
      if (globalThis.echarts) resolve(globalThis.echarts);
      else reject(new Error("离线 ECharts 已加载，但没有找到 globalThis.echarts"));
    };
    script.onerror = () => reject(new Error("离线 ECharts 加载失败，请确认 assets/echarts.min.js 已复制"));
    document.head.appendChild(script);
  });
  return echartsPromise;
}

export function readChartTheme(container = document.documentElement) {
  const style = getComputedStyle(container);
  const colors = [];
  for (let index = 1; index <= 8; index += 1) {
    colors.push(token(style, `--chart-${index}`, FALLBACK_CHART_COLORS[index - 1]));
  }
  return {
    colors,
    fontFamily: token(style, "--font-sans", "LXGW Neo XiHei Screen Full, LXGW Neo XiHei Screen, LXGW Neo XiHei, Source Han Sans SC, Noto Sans SC, Microsoft YaHei, sans-serif"),
    fontSize: Number.parseInt(token(style, "--text-xs", "12px"), 10) || 12,
    textPrimary: token(style, "--text-primary", "#18222f"),
    textSecondary: token(style, "--text-secondary", "#435061"),
    textTertiary: token(style, "--text-tertiary", "#687789"),
    border: token(style, "--border-subtle", "#e2e8ef"),
    borderStrong: token(style, "--border-strong", "#c9d4df"),
    surfaceCanvas: token(style, "--surface-canvas", "#f3f6f9"),
    surface1: token(style, "--surface-1", "#ffffff"),
    surface2: token(style, "--surface-2", "#f8fafc"),
    surface3: token(style, "--surface-3", "#eef3f7"),
    surfaceRaised: token(style, "--surface-raised", "#ffffff")
  };
}

function isPlainObject(value) {
  return Boolean(value) && Object.prototype.toString.call(value) === "[object Object]";
}

function mergeOption(base, next) {
  if (!isPlainObject(next)) return next;
  const target = { ...base };
  Object.entries(next).forEach(([key, value]) => {
    if (isPlainObject(value) && isPlainObject(target[key])) {
      target[key] = mergeOption(target[key], value);
    } else {
      target[key] = value;
    }
  });
  return target;
}

function baseOption(theme) {
  return {
    backgroundColor: "transparent",
    color: theme.colors,
    textStyle: {
      color: theme.textSecondary,
      fontFamily: theme.fontFamily,
      fontSize: theme.fontSize
    },
    legend: {
      textStyle: { color: theme.textSecondary, fontSize: theme.fontSize },
      inactiveColor: theme.textTertiary
    },
    tooltip: {
      backgroundColor: theme.surfaceRaised,
      borderColor: theme.border,
      textStyle: { color: theme.textPrimary, fontSize: theme.fontSize }
    },
    xAxis: {
      axisLine: { lineStyle: { color: theme.border } },
      axisTick: { show: false },
      axisLabel: { color: theme.textTertiary, fontSize: theme.fontSize },
      splitLine: { show: false }
    },
    yAxis: {
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: { color: theme.textTertiary, fontSize: theme.fontSize },
      splitLine: { lineStyle: { color: theme.border } }
    }
  };
}

export async function initChart(container, optionFactory) {
  if (!container) return null;
  const echarts = await loadECharts();
  if (container.__protoChart) {
    container.__protoChart.dispose();
    container.__protoChart = null;
  }
  const theme = readChartTheme(container);
  const chart = echarts.init(container, null, { renderer: "canvas" });
  const next = typeof optionFactory === "function" ? optionFactory(theme) : optionFactory;
  chart.setOption(mergeOption(baseOption(theme), next || {}), true);
  container.__protoChart = chart;
  if (typeof ResizeObserver === "function") {
    if (container.__protoChartObserver) container.__protoChartObserver.disconnect();
    container.__protoChartObserver = new ResizeObserver(() => chart.resize());
    container.__protoChartObserver.observe(container);
  }
  return chart;
}

export function resizeChart(container) {
  if (container?.__protoChart) container.__protoChart.resize();
}

export function disposeChart(container) {
  if (!container) return;
  if (container.__protoChartObserver) {
    container.__protoChartObserver.disconnect();
    container.__protoChartObserver = null;
  }
  if (container.__protoChart) {
    container.__protoChart.dispose();
    container.__protoChart = null;
  }
}

export function sparkline(values, options = {}) {
  const data = Array.isArray(values) && values.length > 1 ? values.map(Number) : [0, 0];
  const width = options.width || 120;
  const height = options.height || 32;
  const pad = 2;
  const min = Math.min(...data);
  const max = Math.max(...data);
  const span = max - min || 1;
  const points = data.map((value, index) => {
    const x = pad + (index / (data.length - 1)) * (width - pad * 2);
    const y = height - pad - ((value - min) / span) * (height - pad * 2);
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(" ");
  return `<svg class="sparkline" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img" aria-label="趋势迷你图" style="color:${options.color || "var(--chart-1)"}"><polyline points="${points}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"></polyline></svg>`;
}

export function progressBar(percent, options = {}) {
  const value = Math.max(0, Math.min(100, Number(percent) || 0));
  return `<div class="progress-track" style="--progress-value:${value}%;--progress-color:${options.color || "var(--chart-2)"}" role="img" aria-label="进度 ${value}%"><span></span></div>`;
}

export function progressRing(percent, options = {}) {
  const value = Math.max(0, Math.min(100, Number(percent) || 0));
  const size = options.size || 64;
  const stroke = options.stroke || 6;
  const radius = (size - stroke) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference * (1 - value / 100);
  return `<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}" role="img" aria-label="进度 ${value}%" style="color:${options.color || "var(--chart-2)"}"><circle cx="${size / 2}" cy="${size / 2}" r="${radius}" fill="none" stroke="var(--surface-3)" stroke-width="${stroke}"></circle><circle cx="${size / 2}" cy="${size / 2}" r="${radius}" fill="none" stroke="currentColor" stroke-width="${stroke}" stroke-linecap="round" stroke-dasharray="${circumference}" stroke-dashoffset="${offset}" transform="rotate(-90 ${size / 2} ${size / 2})"></circle><text x="50%" y="54%" text-anchor="middle" fill="var(--text-primary)" font-size="${Math.max(11, size * .2)}" font-weight="700">${value}%</text></svg>`;
}
