const ICONS = {
  home: `
    <path d="M3.2 9.4 10 3.4l6.8 6" />
    <path d="M5.2 8.3v8.2h9.6V8.3" />
    <path d="M8.2 16.5v-4.2h3.6v4.2" />
  `,
  workbench: `
    <rect x="2.8" y="3.4" width="14.4" height="13.2" rx="2" />
    <path d="M2.8 7.6h14.4" />
    <path d="M6.4 11.2h3.2M6.4 13.8h2.2M12.2 11.2h1.6M12.2 13.8h1.6" />
  `,
  orders: `
    <rect x="3.6" y="2.6" width="12.8" height="14.8" rx="2" />
    <path d="M7.2 2.9h5.6" />
    <path d="M7 7.2h6M7 10.2h6M7 13.2h4" />
  `,
  list: `
    <path d="M3.4 5h1.2M3.4 10h1.2M3.4 15h1.2" />
    <path d="M7 5h9.6M7 10h9.6M7 15h9.6" />
  `,
  table: `
    <rect x="2.8" y="3.4" width="14.4" height="13.2" rx="2" />
    <path d="M2.8 8h14.4M7.8 8v8.6M12.4 8v8.6" />
  `,
  "file-text": `
    <path d="M5 2.7h6.8l3.2 3.2v11.4H5z" />
    <path d="M11.8 2.7v3.4h3.2" />
    <path d="M7.4 9.2h5.2M7.4 12.1h5.2M7.4 15h3.2" />
  `,
  folder: `
    <path d="M2.7 6.4a1.8 1.8 0 0 1 1.8-1.8h3.1l1.5 2h6.4a1.8 1.8 0 0 1 1.8 1.8v7a1.8 1.8 0 0 1-1.8 1.8H4.5a1.8 1.8 0 0 1-1.8-1.8z" />
  `,
  "chart-bar": `
    <path d="M3.2 16.8h13.6" />
    <path d="M5.4 16.8v-5.6M10 16.8V6.4M14.6 16.8V9.2" />
  `,
  "chart-line": `
    <path d="M3.2 16.8h13.6" />
    <path d="m4.6 13.2 3.3-3.7 2.8 2.1 4.5-5.1" />
  `,
  "chart-pie": `
    <path d="M10 3.2a6.8 6.8 0 1 0 6.8 6.8H10z" />
    <path d="M10 10V3.2A6.8 6.8 0 0 1 16.8 10z" />
  `,
  cockpit: `
    <path d="M3.6 13.8a6.4 6.4 0 0 1 12.8 0" />
    <path d="M10 13.8 13.2 9" />
    <path d="M3.2 16.4h13.6" />
  `,
  radar: `
    <circle cx="10" cy="10" r="6.8" />
    <circle cx="10" cy="10" r="3.1" />
    <path d="M10 3.2v3.7M10 13.1v3.7M3.2 10h3.7M13.1 10h3.7" />
    <path d="m5.2 5.2 2.6 2.6M12.2 12.2l2.6 2.6M14.8 5.2l-2.6 2.6M7.8 12.2l-2.6 2.6" />
  `,
  activity: `
    <path d="M2.8 10h3.2l2-4.8 4 9.6 2-4.8h3.2" />
  `,
  settings: `
    <circle cx="10" cy="10" r="2.7" />
    <path d="M10 3.1v2M10 14.9v2M3.1 10h2M14.9 10h2M5.1 5.1l1.4 1.4M13.5 13.5l1.4 1.4M14.9 5.1l-1.4 1.4M6.5 13.5 5.1 14.9" />
  `,
  shield: `
    <path d="M10 2.8 16 5v5c0 3.2-2.3 5.8-6 6.9-3.7-1.1-6-3.7-6-6.9V5z" />
    <path d="m7.2 9.9 1.8 1.8 3.8-3.8" />
  `,
  users: `
    <circle cx="7.4" cy="7.4" r="2.5" />
    <path d="M3 16.4c0-2.4 2-4.4 4.4-4.4s4.4 2 4.4 4.4" />
    <circle cx="14" cy="8" r="1.9" />
    <path d="M13.2 12.2c2 .3 3.5 2 3.5 4.1" />
  `,
  user: `
    <circle cx="10" cy="7" r="2.9" />
    <path d="M4.2 16.8c0-3 2.6-5 5.8-5s5.8 2 5.8 5" />
  `,
  layers: `
    <path d="m10 3 7 3.8-7 3.8-7-3.8z" />
    <path d="m3 10.2 7 3.8 7-3.8" />
    <path d="m3 13.8 7 3.8 7-3.8" />
  `,
  grid: `
    <rect x="3.2" y="3.2" width="5.2" height="5.2" rx="1" />
    <rect x="11.6" y="3.2" width="5.2" height="5.2" rx="1" />
    <rect x="3.2" y="11.6" width="5.2" height="5.2" rx="1" />
    <rect x="11.6" y="11.6" width="5.2" height="5.2" rx="1" />
  `,
  search: `
    <circle cx="8.8" cy="8.8" r="5.2" />
    <path d="m12.7 12.7 4 4" />
  `,
  filter: `
    <path d="M3 4.2h14l-5.4 5.9v4.7l-3.2 2v-6.7z" />
  `,
  plus: `
    <path d="M10 4v12M4 10h12" />
  `,
  edit: `
    <path d="M4 16.2h3.8L16.1 7.9a1.9 1.9 0 0 0-2.7-2.7L5.1 13.5z" />
    <path d="m11.8 6.8 2.7 2.7" />
  `,
  trash: `
    <path d="M4 6.2h12M7.2 3.4h5.6" />
    <path d="m6.2 6.2.8 10.4h6l.8-10.4" />
    <path d="M8.6 9.2v4.8M11.4 9.2v4.8" />
  `,
  check: `
    <path d="m4.2 10.4 3.9 3.9 7.7-8.3" />
  `,
  "check-circle": `
    <circle cx="10" cy="10" r="6.8" />
    <path d="m6.6 10.2 2.3 2.3 4.6-4.8" />
  `,
  x: `
    <path d="m5 5 10 10M15 5 5 15" />
  `,
  "x-circle": `
    <circle cx="10" cy="10" r="6.8" />
    <path d="m7.2 7.2 5.6 5.6M12.8 7.2l-5.6 5.6" />
  `,
  "alert-triangle": `
    <path d="M10 3 17.4 16.2H2.6z" />
    <path d="M10 7.6v4M10 14.2h.01" />
  `,
  info: `
    <circle cx="10" cy="10" r="6.8" />
    <path d="M10 9.2v4.2M10 6.4h.01" />
  `,
  download: `
    <path d="M10 3.2v8.6" />
    <path d="m6.6 8.6 3.4 3.4 3.4-3.4" />
    <path d="M4 16.2h12" />
  `,
  upload: `
    <path d="M10 15.2V6.6" />
    <path d="M6.6 9.8 10 6.4l3.4 3.4" />
    <path d="M4 16.2h12" />
  `,
  refresh: `
    <path d="M16.2 9.8a6.2 6.2 0 1 1-1.8-4.4" />
    <path d="M16.4 3.4v4h-4" />
  `,
  calendar: `
    <rect x="3.2" y="4.4" width="13.6" height="12.2" rx="2" />
    <path d="M3.2 8.2h13.6M6.8 2.8v3.2M13.2 2.8v3.2" />
    <path d="M6.8 11.5h.01M10 11.5h.01M13.2 11.5h.01M6.8 14h.01M10 14h.01" />
  `,
  clock: `
    <circle cx="10" cy="10" r="6.8" />
    <path d="M10 6v4.3l2.9 1.8" />
  `,
  bell: `
    <path d="M10 3.2a4.4 4.4 0 0 1 4.4 4.4v3.1l1.4 2.5H4.2l1.4-2.5V7.6A4.4 4.4 0 0 1 10 3.2z" />
    <path d="M8.2 16.2a1.9 1.9 0 0 0 3.6 0" />
  `,
  "chevron-down": `
    <path d="m5.6 8 4.4 4.4L14.4 8" />
  `,
  "chevron-right": `
    <path d="m8 5.6 4.4 4.4L8 14.4" />
  `,
  "arrow-left": `
    <path d="M16.2 10H3.8" />
    <path d="m8.8 5-5 5 5 5" />
  `,
  tag: `
    <path d="M3.4 3.4h6.5l6.7 6.7-6.5 6.5L3.4 9.9z" />
    <circle cx="7" cy="7" r="1" />
  `,
  sparkles: `
    <path d="m10 2.8 1.5 4.3 4.3 1.5-4.3 1.5L10 14.4l-1.5-4.3-4.3-1.5 4.3-1.5z" />
    <path d="m15.4 13.4.7 2 2 .7-2 .7-.7 2-.7-2-2-.7 2-.7z" />
  `
};

export const ICON_NAMES = Object.freeze(Object.keys(ICONS));

export function icon(name, options = {}) {
  const key = Object.prototype.hasOwnProperty.call(ICONS, name) ? name : "grid";
  const numericSize = Number(options.size);
  const size = Number.isFinite(numericSize) && numericSize > 0 ? numericSize : 16;
  const extraClass = String(options.className || "").replace(/["'<>]/g, "").trim();
  const className = ["ui-icon", extraClass].filter(Boolean).join(" ");
  return `<svg class="${className}" width="${size}" height="${size}" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${ICONS[key]}</svg>`;
}

export default icon;
