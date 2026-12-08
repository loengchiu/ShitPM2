import { icon } from "../ui/icons.js";

const html = `
  <style>
    .home-hero {
      display: grid;
      grid-template-columns: minmax(0, 1.5fr) minmax(260px, .7fr);
      gap: var(--space-6);
      align-items: stretch;
      padding: var(--space-8);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-xl);
      background: linear-gradient(135deg, var(--surface-1), var(--surface-2));
    }
    .home-eyebrow {
      color: var(--brand);
      font-size: var(--text-xs);
      font-weight: 700;
      letter-spacing: .08em;
    }
    .home-title {
      margin-top: var(--space-3);
      color: var(--text-primary);
      font-size: var(--text-2xl);
      font-weight: 800;
      line-height: 1.2;
    }
    .home-copy {
      max-width: 720px;
      margin-top: var(--space-4);
      color: var(--text-secondary);
      font-size: var(--text-md);
    }
    .home-aside {
      display: flex;
      flex-direction: column;
      justify-content: center;
      gap: var(--space-3);
      padding: var(--space-5);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-lg);
      background: var(--surface-1);
    }
    .home-stat {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: var(--space-3);
      color: var(--text-tertiary);
      font-size: var(--text-sm);
    }
    .home-stat strong {
      color: var(--text-primary);
      font-family: var(--font-number);
      font-size: var(--text-xl);
      font-variant-numeric: tabular-nums;
    }
    .home-grid {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: var(--space-4);
      margin-top: var(--space-6);
    }
    .home-item {
      padding: var(--space-5);
      border-top: 2px solid var(--border-strong);
      background: var(--surface-1);
    }
    .home-item strong {
      display: block;
      margin-bottom: var(--space-2);
      color: var(--text-primary);
      font-size: var(--text-md);
    }
    .home-item span {
      color: var(--text-tertiary);
      font-size: var(--text-sm);
    }
    @media (max-width: 900px) {
      .home-hero,
      .home-grid {
        grid-template-columns: minmax(0, 1fr);
      }
    }
  </style>
  <section class="home-hero" data-mark-scope="原生原型工作台">
    <div>
      <div class="home-eyebrow">${icon("sparkles", { size: 14, className: "inline-icon" })}原生轻原型</div>
      <div class="home-title">把业务页面写进页面模块</div>
      <p class="home-copy">这个目录是项目原型的起点。页面内容、字段和操作直接写在页面模块里，模板只提供导航、页签、路由、角色和弹层能力。</p>
    </div>
    <div class="home-aside">
      <div class="home-stat"><span>${icon("file-text", { size: 14, className: "inline-icon" })}页面加载方式</span><strong>ES 模块</strong></div>
      <div class="home-stat"><span>${icon("chart-line", { size: 14, className: "inline-icon" })}图表加载方式</span><strong>按需离线</strong></div>
      <div class="home-stat"><span>${icon("sparkles", { size: 14, className: "inline-icon" })}构建步骤</span><strong>0</strong></div>
    </div>
  </section>
  <div class="home-grid">
    <div class="home-item" data-mark-scope="页面模块">
      <strong>${icon("layers", { size: 16, className: "inline-icon" })}页面模块</strong>
      <span>在 src/pages 下写页面结构，在 routes.js 登记路径。</span>
    </div>
    <div class="home-item" data-mark-scope="组件边界">
      <strong>${icon("grid", { size: 16, className: "inline-icon" })}组件边界</strong>
      <span>src/ui 只放无业务锚点的轻组件，业务锚点留在页面里。</span>
    </div>
    <div class="home-item" data-mark-scope="图表插件">
      <strong>${icon("chart-bar", { size: 16, className: "inline-icon" })}图表插件</strong>
      <span>只有 BI 与驾驶舱页面需要时，才复制 assets/echarts.min.js。</span>
    </div>
  </div>
`;

export function mount(root) {
  root.innerHTML = html;
}

export default { mount };
