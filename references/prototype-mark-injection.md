# Prototype Mark 标注注入写法（Vite 源码工程版）

> 只用于 `output/prototypemark/` 副本，不修改原始 `output/prototype/`。
> 标注是选定事实源的展示载体，不新增来源之外的产品事实。

## 目录

- [标注内容标准](#标注内容标准)
- [锚点与编号](#锚点与编号)
- [标注数据](#标注数据)
- [用脚本生成 notes.md](#用脚本生成-notesmd)
- [MarkLayer 组件](#marklayer-组件)
- [角标、浮窗与索引](#角标浮窗与索引)
- [硬规则](#硬规则)

## 标注内容标准

标注表示"这个控件有画面看不出来的内容要说"。既然标了，就把这个控件说不清的事说全；内容按性质分五类，同一控件可以同时出现多类：

| 类别 | 回答的问题 | 允许写的内容 |
| --- | --- | --- |
| 口径 | 这个数怎么来的 | 计算公式、因子；数据来源、快照时点；精度、舍入方向；尾差归属；单位、百分比基数；空值、掩码；排序、并列规则 |
| 权限 | 谁能看到、谁能操作 | 角色×状态的可见性、可用性矩阵；越权表现（隐藏、置灰、提示无权限）；字段级掩码；行级数据范围；组织隔离；导出权限、范围 |
| 流转 | 这条路怎么走 | 状态定义、取值来源；可迁移目标状态、触发动作；逆向操作（撤回、驳回、作废、反审）、触发条件；不可逆点；状态、可编辑性；超时、自动流转；上下游生成、回写；跨单唯一约束 |
| 校验 | 填的时候能不能过 | 候选范围收敛；必填、动态必填；边界值、端点是否包含；格式、正则；联动、副作用；校验由前端拦还是后端兜底；重复提交、并发冲突；导入校验 |
| 结果 | 点下去会发生什么 | 字段取值变化；副作用（生成单据、发通知、调外部接口）；事务边界；部分成败、跳过规则；失败提示、重试；幂等 |

写的时候守三条：

- 不设内容上限，也不为版面好看合并或删条目；一个控件有多少说不清的事就写多少。
- 内容超过一类时，浮窗按类别分 tab；只有一类就直接列出，不出 tab；没有内容的类别不出现。
- 每条 `items` 必须能直接转成测试断言：含明确的**数值、阈值、枚举、状态名或条件—结果对**。

出现下列任一情况即删除该条：

- 画面上一眼可见（字段名、按钮名、Tab、弹窗布局、空态文案）；
- 通用交互常识（点击查询刷新列表、点击重置清空条件、点击取消关闭弹窗）；
- 只有背景、版本沿革或流程叙述，没有可判断的条件或结果；
- 与同一类别内另一条重复（典型是"规则"写一遍、"验收判断"再正反抄一遍）。

不属于 mark 的内容：业务目标与背景、术语定义、角色职责叙述、版本沿革、完整验收场景清单——这些留在 PRD。

## 锚点与编号

优先使用原型已有的语义锚点定位，并在该元素上写内部 id：

- 字段/列：`data-field` 所在元素，或表格 `columns[].title` 对应的表头单元格；
- 录入控件：`data-field` 所在控件；antd 受控组件不转发 DOM 属性时，退到包裹它的最小 `<div>`（仍是该字段的小区域，不是整张卡片）；
- 操作：`data-operation` 所在按钮，或操作组父容器（按钮同一行时合并标注）；
- 页面级：`data-pm-mark-page="N"` 挂在页面容器上，**不出角标**；内容（流程、状态流转、整页数据范围）在右下角“本页 N 条备注”面板里直接展开。

`data-pm-mark` 的值同时是角标上显示的数字（研发说“第 7 条”能直接对上），在副本内全局唯一、不复用。一个控件只挂一条标注，把它的全部内容按类别放进同一条数据的 `categories` 里，不要写成 `"3,4"`。

禁止把 `data-pm-mark` 挂在整张 `<Card>`、整张 `<Table>`、整个 `<Form>`、`<div>` 页面容器上——那会让角标落在容器右上角、离真正要看的控件几十到几百像素，研发点开也读不到直接答案。

标注数量不设上限，也不设"每页 N 条"的软指标：页面有多少控件说不清就标多少条。禁止为了"角标少一点好看"按区块聚合、只保留重点，或反过来为凑数给画面可见内容立标注。同一控件的多条同类内容合并进该类别的 `items`；不同类别各成一个 tab，不互相挤占。

## 标注数据

备注文字只放在原型根目录的 `notes.md` 一个文件里，用户直接改这个文件，保存后原型热刷新即见。不要在 JS 里另存一份备注文字。

`notes.md` 格式（四级标题，缩进无关）：

```md
<!-- 备注文字都在这个文件里改，保存后原型自动刷新。 -->

# 租金账单

## 1 批量操作按钮（提交/通过/驳回/确认应收等） action

### 权限
- 按当前角色显示对应批量动作；勾选行状态与该动作要求不符时按钮不可用。
- 单次上限 200 条，超出时禁止提交并提示分批处理。

### 结果
- 只对所选且状态相符的账单生效；状态不符的行跳过并提示，已成功的账单不回滚。

## 2 区域 input

### 校验
- 四类角色始终可见本筛选项，候选按当前角色组织权限收敛，越权区域不出现（不是置灰）。
```

字段约束：

- `# 页面名` 等于该页 `data-page` 的值，用于索引面板按页归组；
- `## 编号 控件名 锚点` 一行一条：编号是数字且与 `data-pm-mark` 的值一致；控件名与页面文案同名、不加括注；锚点取 `field` / `input` / `action` / `page`，只决定挂在哪类控件上，不限制能写哪几类内容；
- `### 类别` 只能取五类名之一并原样照抄：`口径`、`权限`、`流转`、`校验`、`结果`；同一控件按 `口径 → 权限 → 流转 → 校验 → 结果` 顺序排列，同一类只出现一次；
- `- ` 一行一条内容，每条表达一个可执行条件、结果或可断言的口径；同一类的多条内容各占一行，不合并成一段；
- 编号在副本内全局唯一、不复用，只用于把 `data-pm-mark` 与备注对上。

解析器是 `src/shared/pm/notes.js`：用 Vite 的 `?raw` 读入 `notes.md` 并解析成 `PM_ANNOTATIONS`，不引入依赖、不需要额外插件。它同时导出 `NOTES_ISSUES`——读不懂的行（类别名写错、`##` 缺编号、`- ` 悬空）会连行号一起记下来，索引面板顶部用红字列出，不静默丢内容。**`notes.js` 是生成物，不手改；要改文字只改 `notes.md`。**

## 用脚本生成 notes.md

备注文字是 Design 的投影，不是重新写一遍 Design。**先跑脚本机械抽取，再只补脚本报出来的缺口**，不要从头逐控件手写。

```bash
python $BUNDLE/scripts/python/prototype-mark-notes.py <项目根>          # 只打印报告
python $BUNDLE/scripts/python/prototype-mark-notes.py <项目根> --write   # 写 notes.md 与 notes.todo.md
```

脚本读 `output/design/**/模块设计/*.md`，按固定的列到类别映射生成条目：

| 来源 | 列 | 类别 |
| --- | --- | --- |
| 字段表 | 业务含义、取值与默认规则 | 口径 |
| 字段表 | 展示条件、输入与编辑规则 | 权限 |
| 字段表 | 校验与反馈 | 校验 |
| 操作表 | 适用角色、展示与可用条件 | 权限 |
| 操作表 | 是否二次确认 | 校验 |
| 操作表 | 成功结果、数据与状态变化、后续去向 | 流转 |
| 操作表 | 失败与恢复 | 结果 |

「字段来源」「入口/触发方式」「输入（字段级）」「交互方式」不映射：前两个是表名和入口位置，后两个是画面可见的控件形态。

除了表格，脚本还读两处设计内容——它们都写在画面上看不出来的地方：

- `- 页面展示行为：…` 行（每个 `### 页面：X` 下一行）：默认排序、每页条数、筛选是否保留、倒序还是正序。按分号拆句、逐句归类后并进该页的页面级条目。
- `### 导出模板` 整节：`#### 通用导出规则` 挂到每个导出按钮上；`#### 导出模板：X` 按模板名找到触发它的操作（清运结算表 → 导出清运结算表），整节并进那个按钮条目。小节键到类别的映射：适用条件 → 权限；交互 → 流转；文件标题、文件名、表头信息、表列、明细表列、固定值、规格/服务标准、备注、合计行、底部签字栏、对账周期、不包含字段 → 口径；空值处理 → 校验。「不包含字段」这类否定小节跳过。

`#### 规则 N` 的正文按行归类后分发：规则名与某页独占操作名互为子串时（规则 4：清运结算表 → 导出清运结算表），整条落到那个按钮条目；否则以某个字段名开头（位置在前 12 字内）的行落到该控件；其余进页面级条目。判定顺序是标题含页面名 → 独占操作名 → 字段名命中数。`计算示例` 之后的示例数据不进备注。

脚本自己过滤的噪音（不用再手删）：纯控件形态（只读、必填、文本、金额、下拉选择）、纯位置描述（「门店行展示」）、全局格式复述（「保留 2 位小数带千分位」）、空值占位（「为空时显示 -」「空字段显示 -」）、只说没做什么的短句（「不改变账单」「不设置行数上限」）、控件名的同义复述（「区域 → 档案所属区域」）、表头字段清单（「表头展示 A、B、C」）、列表页通用操作（查询、重置、查看、编辑、返回）、句间重复（同一句在规则正文与导出模板里各出现一次，跨类别也只留第一次）。

跑完看三份输出，缺口在这里补：

1. **落位条目数**——写进 `notes.md` 的条数。为 0 说明设计表格没被识别，先查设计格式。
2. **设计有、源码没挂**（`notes.todo.md`）——设计里写了内容、源码里没有对应 `data-pm-mark`。逐条判断是补挂还是丢弃，不要一律补。
3. **源码标了、设计没写**（标准输出）——编号在源码里、设计表格里没有同名行。多半是设计把它写在了别处（操作表的表头、规则正文），需要人写一条并挂到最接近的控件上；确实是多余的标记就删掉。

`notes.todo.md` 里每条都带设计原文（`<!-- 设计原文 -->` 注释块），判断「画面可见、不用标」还是「设计写得太虚」时不用回头翻设计。

脚本不做的三件事，靠人判断：

- 设计留空、但研发会问的内容（公式只写在规则里没落到字段行、按状态分角色的权限矩阵）；
- 页面级条目（流程、状态流转、整页数据范围）的取舍——脚本会把规则正文塞进页面级，膨胀了要人工删；
- 动态挂载的标记（`data-pm-mark={infoMarks[label]}`、共用组件 `okButtonProps` 里挂的）脚本正则扫不到，会误报成「设计有、源码没挂」。

`scripts/python/test-prototype-mark-notes.py` 用最小夹具覆盖上述规则，改脚本后先跑它。


## MarkLayer 组件

`src/shared/pm/MarkLayer.jsx`（角标 `position: fixed`，`document.body` 挂载）：

```jsx
import { useCallback, useEffect, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import { PM_ANNOTATIONS, NOTES_ISSUES } from './notes.js';

const ANCHOR_LABELS = { field: '字段与列', input: '表单控件', action: '按钮操作', page: '页面规则' };
const POPUP_WIDTH = 420;
const GAP = 8;

function noteOf(id) {
  return (id && PM_ANNOTATIONS[id]) || null;
}

function isVisible(el) {
  const rect = el.getBoundingClientRect();
  return rect.width > 0 && rect.height > 0;
}

// antd 的 .ant-modal-root 常驻 DOM（宽=视口、高=0），只能查真正打开的遮罩容器。
function overlayRoots() {
  return Array.from(document.querySelectorAll('.ant-modal-wrap, .ant-drawer-content-wrapper')).filter(isVisible);
}

function collect() {
  const overs = overlayRoots();
  const items = [];
  document.querySelectorAll('[data-pm-mark], [data-pm-mark-page]').forEach((el) => {
    const id = el.getAttribute('data-pm-mark') || el.getAttribute('data-pm-mark-page');
    const note = noteOf(id);
    if (!note || !isVisible(el)) return;
    if (overs.length && !overs.some((root) => root.contains(el))) return;
    items.push({ id, el, note, pageOnly: !el.hasAttribute('data-pm-mark') });
  });
  return items;
}

function placePopup(rect) {
  const vw = window.innerWidth;
  const vh = window.innerHeight;
  let left = rect.right - POPUP_WIDTH;
  if (left < GAP) left = Math.min(rect.left, vw - POPUP_WIDTH - GAP);
  if (left < GAP) left = GAP;
  let top = rect.bottom + GAP;
  const maxH = Math.min(vh * 0.7, 560);
  if (top + maxH > vh - GAP) top = Math.max(GAP, vh - maxH - GAP);
  return { top, left };
}

function anchorRectStyle(rect) {
  if (!rect) return { display: 'none' };
  return { top: rect.top - 2, left: rect.left - 2, width: rect.width + 4, height: rect.height + 4 };
}

export default function MarkLayer() {
  const [targets, setTargets] = useState([]);
  const [openId, setOpenId] = useState(null);
  const [activeTab, setActiveTab] = useState(0);
  const [indexOpen, setIndexOpen] = useState(false);
  const [anchorRect, setAnchorRect] = useState(null);
  const frame = useRef(0);

  const refresh = useCallback(() => {
    cancelAnimationFrame(frame.current);
    frame.current = requestAnimationFrame(() => setTargets(collect()));
  }, []);

  useEffect(() => {
    refresh();
    const observer = new MutationObserver(refresh);
    observer.observe(document.body, { childList: true, subtree: true, attributes: true });
    window.addEventListener('resize', refresh);
    window.addEventListener('scroll', refresh, true);
    return () => {
      observer.disconnect();
      window.removeEventListener('resize', refresh);
      window.removeEventListener('scroll', refresh, true);
      cancelAnimationFrame(frame.current);
    };
  }, [refresh]);

  useEffect(() => {
    if (!openId) return undefined;
    const onKey = (event) => {
      if (event.key === 'Escape') setOpenId(null);
    };
    window.addEventListener('keydown', onKey);
    const timer = window.setInterval(() => {
      const hit = targets.find((t) => t.id === openId);
      if (hit) setAnchorRect(hit.el.getBoundingClientRect());
    }, 200);
    return () => {
      window.removeEventListener('keydown', onKey);
      window.clearInterval(timer);
    };
  }, [openId, targets]);

  const active = targets.find((t) => t.id === openId) || null;
  const activeNote = active ? active.note : null;
  const categories = activeNote ? activeNote.categories || [] : [];
  const current = categories[activeTab] || categories[0] || null;
  const pageName = (targets[0] && targets[0].note.page) || '';
  const pageList = targets.filter((t) => t.note.page === pageName);
  const pageNotes = pageList.filter((t) => t.pageOnly);
  const controlMarks = pageList.filter((t) => !t.pageOnly);

  const open = (target, tabIndex = 0) => {
    setOpenId(target.id);
    setActiveTab(tabIndex);
    setAnchorRect(target.el.getBoundingClientRect());
  };

  return (
    <>
      {controlMarks.map((target) => {
        const rect = target.el.getBoundingClientRect();
        return (
          <span
            key={target.id}
            className={`pm-badge${openId === target.id ? ' pm-badge-active' : ''}`}
            style={{ top: Math.max(4, rect.top - 8), left: Math.min(window.innerWidth - 26, rect.right - 8) }}
            title={`${target.id} ${target.note.label}`}
            role="button"
            tabIndex={0}
            aria-label={`第 ${target.id} 条标注：${target.note.label}`}
            onClick={() => (openId === target.id ? setOpenId(null) : open(target, 0))}
            onKeyDown={(event) => {
              if (event.key === 'Enter' || event.key === ' ') open(target, 0);
            }}
          >
            {target.id}
          </span>
        );
      })}

      {openId && activeNote
        ? createPortal(
            <div
              className="pm-popup"
              style={{ ...placePopup(anchorRect || { top: 80, bottom: 80, left: 80, right: 480 }), width: POPUP_WIDTH }}
              role="dialog"
              aria-label={`${activeNote.label} 的说明`}
            >
              <div className="pm-popup-head">
                <span className="pm-popup-id">{active.id}</span>
                <span className="pm-popup-title">{activeNote.label}</span>
                <span className="pm-popup-anchor">{ANCHOR_LABELS[activeNote.anchor] || activeNote.anchor}</span>
                <button type="button" className="pm-popup-close" onClick={() => setOpenId(null)} aria-label="关闭">×</button>
              </div>
              {categories.length > 1 ? (
                <div className="pm-tabs" role="tablist">
                  {categories.map((category, index) => (
                    <button
                      key={category.title}
                      type="button"
                      role="tab"
                      aria-selected={index === activeTab}
                      className={`pm-tab${index === activeTab ? ' pm-tab-active' : ''}`}
                      onClick={() => setActiveTab(index)}
                    >
                      {category.title}
                    </button>
                  ))}
                </div>
              ) : null}
              <div className="pm-popup-body">
                {current ? (
                  <ul className="pm-section-list">
                    {current.items.map((item) => <li key={item}>{item}</li>)}
                  </ul>
                ) : null}
              </div>
            </div>,
            document.body,
          )
        : null}

      {openId && active ? <div className="pm-outline" style={{ ...anchorRectStyle(anchorRect) }} /> : null}

      <div className="pm-index">
        {indexOpen ? (
          <div className="pm-index-panel" role="dialog" aria-label="本页备注">
            <div className="pm-index-head">本页 {pageList.length} 条备注</div>
            {NOTES_ISSUES.length > 0 ? (
              <div className="pm-issue">
                notes.md 有 {NOTES_ISSUES.length} 处没读懂：
                {NOTES_ISSUES.map((issue) => <div key={issue}>{issue}</div>)}
              </div>
            ) : null}
            {pageNotes.map((note) => (
              <div className="pm-index-section" key={note.id}>
                <div className="pm-index-group-title">{note.note.label}</div>
                {(note.note.categories || []).map((category) => (
                  <div className="pm-index-note" key={category.title}>
                    <div className="pm-index-note-title">{category.title}</div>
                    <ul className="pm-section-list">
                      {category.items.map((item) => <li key={item}>{item}</li>)}
                    </ul>
                  </div>
                ))}
              </div>
            ))}
            {controlMarks.length > 0 ? (
              <div className="pm-index-section">
                {controlMarks.map((target) => (
                  <button key={target.id} type="button" className="pm-index-item" onClick={() => open(target, 0)}>
                    <span className="pm-index-num">{target.id}</span>
                    <span className="pm-index-label">{target.note.label}</span>
                  </button>
                ))}
              </div>
            ) : null}
          </div>
        ) : null}
        <button type="button" className="pm-index-btn" onClick={() => setIndexOpen((v) => !v)}>
          本页 {pageList.length} 条备注
        </button>
      </div>
    </>
  );
}
```

```css
.pm-badge {
  position: fixed;
  z-index: 9995;
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 15px;
  height: 15px;
  padding: 0 4px;
  box-sizing: border-box;
  border-radius: 8px;
  background: #0e6e63;
  box-shadow: 0 0 0 2px #faf7f1, 0 2px 6px rgba(14, 110, 99, 0.28);
  color: #faf7f1;
  font: 700 10px/1 -apple-system, "Segoe UI", "Microsoft YaHei", sans-serif;
  font-style: normal;
  cursor: pointer;
  opacity: 0.82;
  transition: opacity 0.12s ease, transform 0.12s ease;
  user-select: none;
}
.pm-badge:hover,
.pm-badge-active {
  opacity: 1;
  transform: scale(1.14);
}
.pm-badge:focus-visible {
  outline: 2px solid #0e6e63;
  outline-offset: 1px;
}

.pm-popup {
  position: fixed;
  z-index: 9999;
  display: flex;
  flex-direction: column;
  max-height: min(70vh, 560px);
  border: 1px solid #e2dcd0;
  border-radius: 10px;
  background: #fdfbf7;
  box-shadow: 0 12px 32px rgba(61, 55, 48, 0.18);
  color: #3d3730;
  font: 13px/1.62 -apple-system, "Segoe UI", "Microsoft YaHei", sans-serif;
  overflow: hidden;
}
.pm-popup-head {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 11px 13px 9px;
}
.pm-popup-id {
  flex: none;
  min-width: 16px;
  padding: 1px 5px;
  border-radius: 4px;
  background: #0e6e63;
  color: #faf7f1;
  font-size: 11px;
  font-weight: 600;
  text-align: center;
}
.pm-popup-title {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: #2f2b29;
  font-size: 13px;
  font-weight: 600;
}
.pm-popup-anchor {
  flex: none;
  padding: 1px 7px;
  border-radius: 4px;
  background: #ede8de;
  color: #857d70;
  font-size: 11px;
  font-weight: 500;
}
.pm-popup-close {
  flex: none;
  width: 20px;
  height: 20px;
  padding: 0;
  border: 0;
  border-radius: 5px;
  background: transparent;
  color: #a89b8d;
  font-size: 15px;
  line-height: 1;
  cursor: pointer;
}
.pm-popup-close:hover {
  background: #f3efe7;
  color: #3d3730;
}

.pm-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  padding: 0 13px 9px;
  border-bottom: 1px solid #ede8de;
}
.pm-tab {
  padding: 3px 9px;
  border: 1px solid #e2dcd0;
  border-radius: 12px;
  background: transparent;
  color: #857d70;
  font: inherit;
  font-size: 12px;
  line-height: 1.4;
  cursor: pointer;
}
.pm-tab:hover {
  border-color: #9dbfb8;
  color: #0e6e63;
}
.pm-tab-active {
  border-color: #0e6e63;
  background: #0e6e63;
  color: #faf7f1;
}
.pm-tab-active:hover {
  color: #faf7f1;
}

.pm-popup-body {
  flex: 1;
  min-height: 0;
  padding: 11px 15px 13px;
  overflow: auto;
}
.pm-section-list {
  margin: 0;
  padding: 0;
  list-style: none;
  color: #3d3730;
}
.pm-section-list li {
  position: relative;
  padding-left: 12px;
}
.pm-section-list li + li {
  margin-top: 7px;
}
.pm-section-list li::before {
  position: absolute;
  top: 9px;
  left: 2px;
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: #c0b8ab;
  content: '';
}

.pm-outline {
  position: fixed;
  z-index: 9994;
  border: 1.5px dashed #0e6e63;
  border-radius: 4px;
  background: rgba(14, 110, 99, 0.05);
  pointer-events: none;
}

.pm-index {
  position: fixed;
  right: 16px;
  bottom: 16px;
  z-index: 9996;
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 8px;
}
.pm-index-btn {
  height: 28px;
  padding: 0 12px;
  border: 1px solid #e2dcd0;
  border-radius: 14px;
  background: #fdfbf7;
  box-shadow: 0 2px 10px rgba(61, 55, 48, 0.12);
  color: #0e6e63;
  font: 600 12px/1 -apple-system, "Segoe UI", "Microsoft YaHei", sans-serif;
  cursor: pointer;
}
.pm-index-btn:hover {
  border-color: #9dbfb8;
}
.pm-index-panel {
  width: 300px;
  max-height: min(60vh, 460px);
  padding: 10px 12px 12px;
  border: 1px solid #e2dcd0;
  border-radius: 10px;
  background: #fdfbf7;
  box-shadow: 0 12px 32px rgba(61, 55, 48, 0.18);
  overflow: auto;
  font: 12px/1.5 -apple-system, "Segoe UI", "Microsoft YaHei", sans-serif;
}
.pm-index-head {
  margin-bottom: 8px;
  color: #2f2b29;
  font-size: 12px;
  font-weight: 600;
}
.pm-issue {
  margin-bottom: 8px;
  padding: 6px 8px;
  border-radius: 6px;
  background: #fdf3e7;
  color: #a5523f;
  font-size: 11px;
  line-height: 1.5;
}
.pm-index-group-title {
  margin: 4px 0 3px;
  color: #0e6e63;
  font-size: 11px;
  font-weight: 600;
}
.pm-index-label {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.pm-index-num {
  flex: none;
  min-width: 16px;
  padding: 0 4px;
  border-radius: 8px;
  background: #e6f0ee;
  color: #0e6e63;
  font-size: 10px;
  font-weight: 700;
  text-align: center;
}
.pm-index-section + .pm-index-section {
  margin-top: 11px;
  padding-top: 10px;
  border-top: 1px solid #ede8de;
}
.pm-index-note + .pm-index-note {
  margin-top: 6px;
}
.pm-index-note-title {
  margin: 4px 0 2px;
  color: #857d70;
  font-size: 11px;
  font-weight: 600;
}
.pm-index-item {
  display: flex;
  align-items: center;
  gap: 6px;
  width: 100%;
  padding: 3px 4px;
  border: 0;
  border-radius: 5px;
  background: transparent;
  color: #3d3730;
  font: inherit;
  text-align: left;
  cursor: pointer;
}
.pm-index-item:hover {
  background: #f3efe7;
  color: #0e6e63;
}
```

## 角标、浮窗与索引

1. 角标 `position: fixed`、`createPortal` 挂 `document.body`；不插进目标元素内部，不改目标元素的 class、结构或内容。
2. 角标贴在**所标控件**右上角外侧（`top = rect.top - 7`，`left = rect.right - 7`），并在视口内收敛；页面级规则不出角标，只在右下角备注面板展开。
3. 浮窗由角标点击打开，再点同一角标关闭；Esc、点击空白、X 均可关闭；同一时刻只开一个浮窗。
4. 浮窗默认在控件下方 8px、左对齐；右侧越界左移、下方越界上翻、仍不够则贴边，绝不出屏。
5. 浮窗打开时给目标控件画 1.5px 主色虚线框（`pointer-events: none`），叠在元素上不拦截点击。
6. 弹窗/抽屉打开时，只显示位于其中的角标，遮罩下的页面角标隐藏。
7. 角标内显示内部 id 数字：`min-width: 15px; height: 15px; padding: 0 4px; border-radius: 8px` 主色底、纸色字，两位数自动加宽；hover 时 `title` 显示“id + 控件名”。id 就是研发口头沟通时说的编号。
8. 一条标注的内容只有一类时直接列出，不加 tab；有两类及以上才出 tab，默认选中第一类。tab 标题用完整类别名（如 `权限`）。
9. 右下角常驻“本页 N 条备注”（N = 该页标注条数）：面板内先按页面标注的 `label` 起段、内联展开页面级标注（`data-pm-mark-page`）的全部内容，不跳转；随后逐条列出控件标注的数字 id 与控件名，点击直达对应浮窗的对应 tab；控件当前未渲染时仍可从面板读内容。不额外加“控件标注”这类分组标题。

## 硬规则

- 不反写 prd.md / Design 文件；`data-pm-mark` 的内部 id 只存在于 prototypemark 副本
- 不修改 `output/prototype/`；只操作 `output/prototypemark/`
- 不引入外部 CDN；标注组件全部本地实现
- 备注文字只写在 `notes.md`；`notes.js` 是解析器，不手改、不在别处另存一份
- `notes.md` 的编号必须与源码里的 `data-pm-mark` 一一对应，新增标注时两处同时写
- 挂载只加两处：`App.jsx` 引入并渲染 `<MarkLayer />`，`main.jsx` 引入 `./styles/pm.css`；不改动其他结构
- 类别名固定取 `口径`、`权限`、`流转`、`校验`、`结果`，不自创标题、不拼成“XX与XX”；没有内容的类别不出 tab
- 不写画面可见内容、通用交互常识、背景叙述和重复的"验收判断"段
- 不进入 review 链路；不生成 metadata
- 高影响意见（缺失模块、错误状态、权限漏洞等）不直接修改 Prototype 或 Design，按"高影响反馈结构化输出约定"输出意见清单，建议用户通过 spm-fix 回写 Design
