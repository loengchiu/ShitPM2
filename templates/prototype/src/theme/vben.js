// 唯一视觉 token 源：Vben Admin 5 壳层口径（颜色 / 字号 / 圆角 / 间距 / 壳层尺寸）
// 约束：src/ 下除本文件外不得出现写死颜色；字号只能取 fontSizes 中的档位；间距只能取 space 中的值。
// 派生关系：Ant Design 主题（vbenTheme）与 CSS 变量（cssVars）都从本文件的 token 生成，不得另写一份数值。

export const color = {
  primary: '#006be6', // hsl(212 100% 45%)
  primaryHover: '#005fcc', // hsl(212 100% 40%)
  primaryActive: '#0054b3',
  primarySoft: 'rgba(0, 107, 230, 0.09)', // hsl(212 100% 45% / 9%)
  primarySoftSolid: '#ebf4ff',
  success: '#278650', // hsl(146 55% 34%)
  warning: '#cb650b', // hsl(28 90% 42%)
  danger: '#ff3860', // hsl(348 100% 61%)
  info: '#0891b2',
  purple: '#792fda', // hsl(266 70% 52%)
  text: '#323639', // hsl(210 6% 21%)
  textSecondary: '#71717a', // hsl(240 3.8% 46.1%)
  textTertiary: '#95959d', // hsl(240 3.8% 60%)
  border: '#e4e4e7', // hsl(240 5.9% 90%)
  borderSecondary: '#f2f2f3', // hsl(240 4.8% 95%)
  bgContainer: '#ffffff',
  bgLayout: '#f6f6f7', // hsl(240 5% 96.5%)
  sidebar: '#fafafa',
};

// 六档字号：11 辅助 / 13 正文 / 16 小标题 / 19 标题 / 22 大标题 / 27 指标数字
export const fontSizes = {
  caption: 11,
  body: 13,
  subheading: 16,
  heading: 19,
  title: 22,
  display: 27,
};

export const radius = { sm: 4, base: 6, lg: 8 };

export const space = { xs: 4, sm: 8, md: 12, lg: 16, xl: 24, xxl: 32 };

// 壳层骨架尺寸：侧栏 224 / 顶栏 50 / 页签栏 38
export const shell = { sidebar: 224, header: 50, tabs: 38 };

// 图表色板与坐标轴：只从上面的语义色派生，避免图表另建一套颜色
export const chartPalette = [
  color.primary,
  color.success,
  color.warning,
  color.danger,
  color.info,
  color.purple,
];

export const chartAxis = {
  axisLine: { lineStyle: { color: color.border } },
  axisTick: { lineStyle: { color: color.border } },
  axisLabel: { color: color.textTertiary, fontSize: fontSizes.caption },
  splitLine: { lineStyle: { color: color.borderSecondary } },
};

export const vbenTheme = {
  token: {
    colorPrimary: color.primary,
    colorPrimaryHover: color.primaryHover,
    colorPrimaryActive: color.primaryActive,
    colorLink: color.primary,
    colorInfo: color.primary,
    colorSuccess: color.success,
    colorWarning: color.warning,
    colorError: color.danger,
    colorText: color.text,
    colorTextSecondary: color.textSecondary,
    colorTextTertiary: color.textTertiary,
    colorBorder: color.border,
    colorBorderSecondary: color.borderSecondary,
    colorBgContainer: color.bgContainer,
    colorBgLayout: color.bgLayout,
    colorFillAlter: color.sidebar,
    borderRadius: radius.base,
    borderRadiusLG: radius.lg,
    borderRadiusSM: radius.sm,
    fontSize: fontSizes.body,
    fontSizeSM: fontSizes.caption,
    fontSizeLG: fontSizes.subheading,
    fontSizeXL: fontSizes.heading,
    fontSizeHeading1: fontSizes.display,
    fontSizeHeading2: fontSizes.title,
    fontSizeHeading3: fontSizes.heading,
    fontSizeHeading4: fontSizes.subheading,
    fontSizeHeading5: fontSizes.body,
    controlHeight: 32,
  },
  components: {
    Layout: {
      headerHeight: shell.header,
      headerPadding: '0 16px',
      headerBg: color.bgContainer,
      siderBg: color.bgContainer,
      bodyBg: color.bgLayout,
    },
    Menu: {
      itemHeight: 34,
      itemMarginInline: space.sm,
      itemMarginBlock: space.xs,
      itemBorderRadius: radius.base,
      itemSelectedBg: color.primarySoft,
      itemSelectedColor: color.primary,
      subMenuItemBg: 'transparent',
      groupTitleFontSize: fontSizes.caption,
    },
    Table: {
      headerBg: color.sidebar,
      headerSplitColor: 'transparent',
      cellPaddingBlock: space.sm,
      cellPaddingInline: space.md,
      borderColor: color.borderSecondary,
    },
    Card: {
      paddingLG: space.lg,
      headerHeight: 44,
      headerFontSize: fontSizes.subheading,
    },
    Tabs: {
      horizontalItemPadding: '6px 0',
      horizontalItemGutter: space.xl,
      titleFontSize: fontSizes.body,
    },
    Descriptions: {
      itemPaddingBottom: space.sm,
    },
    Button: {
      fontWeight: 400,
    },
  },
};

// CSS 变量：由 main.jsx 在首屏渲染前写入 :root，global.css 只引用变量、不重复写数值
export const cssVars = {
  '--vben-sidebar-width': `${shell.sidebar}px`,
  '--vben-header-height': `${shell.header}px`,
  '--vben-tabs-height': `${shell.tabs}px`,
  '--vben-space-xs': `${space.xs}px`,
  '--vben-space-sm': `${space.sm}px`,
  '--vben-space-md': `${space.md}px`,
  '--vben-space-lg': `${space.lg}px`,
  '--vben-space-xl': `${space.xl}px`,
  '--vben-radius-sm': `${radius.sm}px`,
  '--vben-radius': `${radius.base}px`,
  '--vben-radius-lg': `${radius.lg}px`,
  '--vben-font-caption': `${fontSizes.caption}px`,
  '--vben-font-body': `${fontSizes.body}px`,
  '--vben-font-subheading': `${fontSizes.subheading}px`,
  '--vben-font-heading': `${fontSizes.heading}px`,
  '--vben-font-title': `${fontSizes.title}px`,
  '--vben-font-display': `${fontSizes.display}px`,
  '--vben-color-primary': color.primary,
  '--vben-color-primary-soft': color.primarySoft,
  '--vben-color-text': color.text,
  '--vben-color-text-secondary': color.textSecondary,
  '--vben-color-text-tertiary': color.textTertiary,
  '--vben-color-border': color.border,
  '--vben-color-border-secondary': color.borderSecondary,
  '--vben-color-bg-container': color.bgContainer,
  '--vben-color-bg-layout': color.bgLayout,
  '--vben-color-sidebar': color.sidebar,
};

export function applyCssVars(target) {
  const root = target || (typeof document !== 'undefined' ? document.documentElement : null);
  if (!root) return;
  Object.entries(cssVars).forEach(([name, value]) => root.style.setProperty(name, value));
}

export const vbenTokens = { color, fontSizes, radius, space, shell };
export default vbenTokens;
