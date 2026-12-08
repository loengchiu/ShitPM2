#!/usr/bin/env python3
"""从 Design 的字段表、操作表、页面展示行为行与导出模板节机械抽取 prototype mark 的 notes.md。

只做确定性映射：设计内容 -> 五类内容 -> notes.md 条目。不做业务判断，不补写设计里没有的内容。
在零构建旁挂模式下无需源码标注属性，脚本自动确定性分配并在重跑时保留既有编号；同页同控件名同锚点跨区块碰撞时自动附加第 4 段区块名。

用法：
  python scripts/python/prototype-mark-notes.py <项目根> [--write] [--report x.json]

  <项目根> 需包含 output/design/**/*.md（可选含 output/prototype/src 作参考）
  --write  写回 output/prototype/mark/notes.md（如有缺口写回 output/prototype/notes.todo.md）；缺省只打印报告
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

CATEGORIES = ["口径", "权限", "流转", "校验", "结果"]

# 设计字段表列 -> 类别。「字段来源」是表名、「交互方式」是画面可见控件形态，都没有增量，不映射。
FIELD_COLUMNS = {
    "业务含义": "口径",
    "取值与默认规则": "口径",
    "展示条件": "权限",
    "输入与编辑规则": "权限",
    "校验与反馈": "校验",
}

# 设计操作表列 -> 类别。「入口/触发方式」「输入（字段级）」都是画面上看得见的，不映射。
OP_COLUMNS = {
    "适用角色": "权限",
    "展示与可用条件": "权限",
    "是否二次确认": "校验",
    "成功结果": "流转",
    "数据与状态变化": "流转",
    "后续去向": "流转",
    "失败与恢复": "结果",
}

# 单元格取值落在这些里就没有增量信息：画面可见、全局约定、空值占位。
NOISE_CELLS = {
    "—", "-", "–", "无", "", "是", "否",
    "始终展示", "始终可用", "全部适用角色", "全部角色", "只读", "必选", "可选",
    "文本", "金额", "百分比", "日期", "日期时间", "标签", "下拉选择", "输入框",
    "留在当前页面", "不改变数据", "不改变任何数据",
    "保留 2 位小数和千分位", '保留 2 位小数并加“%”', '保留 2 位小数并加"%"',
    "四个状态之一", "无特殊规则", "不产生系统动作",
    # 默认值与标准反馈：画面上一眼可见，或就是控件自带行为。
    "默认全部", "无默认", "空值", "为空时标红并提示", "为空时提示", "为空时标红",
}

# 字段来源与默认值可能说明“页面尚未归属”或“值从哪来”，不能在抽取前整格丢掉。
TRIVIAL_CELLS = {"测试", "无", "", "始终展示", "只读", "文本", "文本展示"}

# 纯位置描述（「门店行展示」「表头展示」）只说明画在哪，没有规则增量，整句丢弃。
DISPLAY_LOCATION = re.compile(r"^[^，；]{0,10}?(?:行|页|列|区|表头|明细)(?:中|内)?(?:展示|显示)$")

# 全局显示约定复述：出现这些从句就剥掉（PRD 已全局约定金额/比例/日期格式）。
FORMAT_CLAUSE = re.compile(
    r"[；;，,]?\s*(?:展示)?保留\s*2\s*位小数(?:并带千分位|带千分位|并加[“\"]%[”\"]|带[“\"]%[”\"])?"
)

# 空值占位（设计全局约定空值显示 "-"），整句剥掉。
NULL_CLAUSE = re.compile(r"[；;，,]?\s*(?:为空|未提交|无值|未填写)?(?:时)?显示[“\"「]?[-—–][”\"」]?")
# 整句就是「X 为空时显示 "-"」时连主语一起丢掉，不留半截名词。
NULL_SENTENCE = re.compile(
    r"^.{0,24}?(?:为空|空字段|未提交|无值|未填写|未选择|缺失|不存在|暂无)"
    r"(?:（[^）]*）)?(?:时|后)?(?:显示|展示)[“\"「]?[-—–][”\"」]?$"
)
# 纯控件形态描述（只读、必填、文本/金额），整句剥掉。
CONTROL_CLAUSE = re.compile(r"^(?:只读|必填|必选|可选|可编辑|不可编辑|文本|金额|百分比|日期|日期时间|标签|下拉选择|输入框)$")
# 「不改变账单」「不做批量驳回」「不设置业务行数上限」这类只说没做什么的短句，没有可执行信息。
TRIVIAL_CLAUSE = re.compile(
    r"^(?:不(?:改变|影响|修改|参与|涉及|做|设|设置|提供|另设|支持))[^，；]{0,20}$"
)

# 表头/明细里「展示哪些字段」的清单：画面上一眼能数出来，不是规则。
FIELD_LIST = re.compile(r"^(?:表头|明细|列)(?:展示|显示|固定为)[^；]*、[^；]*$")
# 「计算示例」及其后的示例数据行，只是佐证公式，不进备注。
EXAMPLE_HEAD = re.compile(r"^(?:计算示例|示例|举例|例如)")

# 列表页通用操作行为：每个列表都一样，写进备注等于没说。
GENERIC_OP_TEXT = re.compile(
    r"^(?:按筛选条件刷新列表|恢复默认筛选条件|恢复当前年度、当前季度和全部状态|"
    r"进入(?:新增|编辑|只读)?(?:页面|详情)|回到[^，；]{0,8}列表|留在当前页面[^，；]*|清空选择|"
    r"按条件刷新(?:汇总|门店列表|列表)|清空筛选并恢复默认范围|"
    r"(?:保存|生成|提交|驳回|通过|导出)成功[^，；]{0,12}(?:提示)?|"
    r"(?:查询|读取|加载)失败[^，；]{0,12}(?:重试|提示)[^，；]*|"
    r"清运商户档案详情|季度账单列表|账单列表)$"
)

# 字段表「展示条件」里的画面可见描述，不是隐性规则。
DISPLAY_CONDITION_NOISE = re.compile(r"^(?:始终展示|编辑和只读时展示|编辑时展示|只读时展示)$")

ANCHOR_FIELD = "field"
ANCHOR_ACTION = "action"
ANCHOR_INPUT = "input"
ANCHOR_PAGE = "page"
INPUT_BLOCK_KEYWORDS = ("筛选", "查询", "表单", "要素", "录入")
TABLE_BLOCK_SUFFIXES = ("列表", "明细", "记录", "轨迹", "结果", "视图", "矩阵", "表结构")
INPUT_WIDGET_RE = re.compile(r"输入|下拉|选择|单选|多选|复选|开关|滑块|上传")
READONLY_EDIT_RE = re.compile(r"^(?:只读|—|-|–|无)?$")

# 导出模板的小节键 -> 类别。导出文件里的表头、明细列、固定值、文件名在页面上看不到，
# 只能从设计读；「空值处理」是可断言的校验。
TEMPLATE_KEYS = {
    "适用条件": "权限",
    "交互": "流转",
    "文件标题": "口径",
    "文件名": "口径",
    "表头信息": "口径",
    "表头": "口径",
    "表列": "口径",
    "明细表列": "口径",
    "明细信息": "口径",
    "固定值": "口径",
    "规格/服务标准": "口径",
    "备注": "口径",
    "合计行": "口径",
    "底部签字栏": "口径",
    "底部栏": "口径",
    "线下确认区": "口径",
    "对账周期": "口径",
    "固定留空": "口径",
    "不包含字段": "口径",
    "空值处理": "校验",
    "服务区经营单位名称": "校验",
}

# 导出模板名 -> 触发它的操作名。模板内容挂到那个按钮上，研发点开角标就知道导出文件长什么样。
TEMPLATE_OPS = {
    "清运结算表": "导出清运结算表",
    "门店季度账单": "导出门店账单",
    "退场对账确认单": "生成退场对账确认单",
    "季度账单汇总表": "导出季度账单汇总表",
}


# 导出模板里这些小节是「不包含什么」，用户明确不要这类否定句，直接跳过。
TEMPLATE_SKIP = {"不包含字段", "不包含"}

# 通用导出规则中不适合挂到单条/单项导出按钮的表述。
# 例如门店季度账单和退场确认单都是“一项导出生成一个文件”，不应再写“当前筛选范围全部行”。
EXPORT_COMMON_SKIP_RE = re.compile(
    r"导出失败|数据量超出当前导出能力|当前筛选范围|不受页面分页限制|不设置业务行数上限|筛选条件|缩小筛选范围|空筛选范围"
)

# 通用导出规则里只保留“导出文件是什么”，其余文件名、汇总表结构、空值处理都由具体模板承载。
# 按语义判断（工作簿、工作表、一次导出一份文件），不绑定某一句固定措辞。
EXPORT_COMMON_ALLOW_RE = re.compile(r"文件格式|工作簿|工作表|导出文件|(?:一项|每项|每次|一份)导出")


ECHO_FILLER = re.compile(
    r"所属|的|为|本|其|该|所在|实际|当前|页面|展示|显示|区域|字段|中|"
    r"合计|名称|编号|时间|人|账号|状态|比例|金额|费用|日期|说明|数量|类型|值|系统|自动|全部|门店|服务区"
)


def is_label_echo(label: str, text: str) -> bool:
    """「区域 → 档案所属区域」「门店总分摊金额 → 全部门店金额合计」这类换个说法复述控件名，没有规则增量。"""
    if not label or label not in text:
        return False
    rest = text.replace(label, "")
    rest = ECHO_FILLER.sub("", rest)
    return len(rest) <= 2


def _similar(a: str, b: str) -> bool:
    """两句大部分字重合（字段清单换了说法、同一句加了半句限定）就算重复。"""
    sa, sb = set(a), set(b)
    if not sa or not sb:
        return False
    return len(sa & sb) / min(len(sa), len(sb)) >= 0.85


@dataclass
class Entry:
    id: int
    label: str
    anchor: str
    page: str
    block: str = ""
    raw_block: str = ""
    cats: dict[str, list[str]] = field(default_factory=lambda: {c: [] for c in CATEGORIES})
    source: str = ""
    raw: list[str] = field(default_factory=list)

    def add(self, cat: str, text: str) -> None:
        text = text.strip()
        if text in TRIVIAL_CELLS:
            if text not in self.raw:
                self.raw.append(text)
            return
        if not text or text in NOISE_CELLS or CONTROL_CLAUSE.match(text):
            return
        # 留下设计原文，notes.todo.md 里给补写的人看，避免回头再翻设计。
        if text not in self.raw:
            self.raw.append(text)
        if is_label_echo(self.label, text):
            return
        # 一格里有多个分句时逐句判断：剥掉格式/空值/形态描述，留下业务约束。
        parts = [p for p in re.split(r"[；;]", text) if p.strip()]
        kept: list[str] = []
        for part in parts:
            # 句末的句号先去掉，否则「X 为空时显示「-」。」匹配不上整句规则，会留下「X」这种半截名词。
            part = part.strip().rstrip("。.")
            if not part:
                continue
            if NULL_SENTENCE.match(part) or DISPLAY_LOCATION.match(part):
                continue
            if FIELD_LIST.match(part):
                # 「表头展示 A、B、C」这类字段清单，画面上一眼看得见。
                continue
            piece = FORMAT_CLAUSE.sub("", part).strip("，,。 ")
            piece = NULL_CLAUSE.sub("", piece).strip("，,。 ")
            # 剥完只剩「X 为空时」这种没有结论的半截句时，也别留。
            if piece and NULL_SENTENCE.match(piece + "。"):
                continue
            if not piece or piece in NOISE_CELLS or CONTROL_CLAUSE.match(piece) or TRIVIAL_CLAUSE.match(piece):
                continue
            # 列表页的查询/重置/查看/编辑在每个列表都一个样，写进备注没有增量。
            if self.anchor == ANCHOR_ACTION and GENERIC_OP_TEXT.match(piece):
                continue
            if piece not in kept:
                kept.append(piece)
        if not kept:
            return
        text = "；".join(kept)
        # 同一句在不同类别里各出现一次（模板固定值 vs 规则正文）时只留第一次：
        # 研发看角标是按类别扫的，同一句话看两遍就是噪音。
        for other_cat, items in self.cats.items():
            for existing in list(items):
                if text == existing or (len(text) < len(existing) and text in existing):
                    return
                if len(text) > len(existing) and existing in text:
                    items.remove(existing)
                    continue
                if _similar(text, existing):
                    if len(text) <= len(existing):
                        return
                    items.remove(existing)
        bucket = self.cats[cat]
        bucket.append(text)

    def is_empty(self) -> bool:
        return not any(self.cats[c] for c in CATEGORIES)

    def only_generic(self) -> bool:
        """整条内容都是列表页通用行为（查询/重置/查看/编辑），不需要单独标注。"""
        if self.anchor != ANCHOR_ACTION:
            return False
        parts = [p.strip() for raw in self.raw for p in re.split(r"[；;]", raw) if p.strip()]
        if not parts:
            return False
        return all(
            GENERIC_OP_TEXT.match(p)
            or NULL_SENTENCE.match(p)
            or DISPLAY_LOCATION.match(p)
            or TRIVIAL_CLAUSE.match(p)
            or p in NOISE_CELLS
            or CONTROL_CLAUSE.match(p)
            for p in parts
        )


@dataclass
class Table:
    kind: str  # "field" | "op"
    header: list[str]
    rows: list[dict[str, str]]
    page: str
    block: str
    line: int

    @property
    def anchor(self) -> str:
        if self.kind == "op":
            return ANCHOR_ACTION
        # 筛选/查询/表单/要素区块的字段表在原型里是表单控件，其余区块默认按列表列或展示字段处理。
        return ANCHOR_INPUT if any(k in self.block for k in INPUT_BLOCK_KEYWORDS) else ANCHOR_FIELD

    def row_anchor(self, row: dict[str, str]) -> str:
        if self.kind == "op":
            return ANCHOR_ACTION
        if self.anchor == ANCHOR_INPUT:
            return ANCHOR_INPUT
        if self.block.endswith(TABLE_BLOCK_SUFFIXES):
            return ANCHOR_FIELD
        widget = row.get("交互方式", "").strip()
        editable = row.get("输入与编辑规则", "").strip()
        if INPUT_WIDGET_RE.search(widget) and not READONLY_EDIT_RE.match(editable) and "固化且只读" not in editable:
            return ANCHOR_INPUT
        return ANCHOR_FIELD


@dataclass
class Design:
    tables: list[Table]
    rules: list[tuple[str, str, int]]
    # 页面名 -> 该页 `- 页面展示行为：…` 行里的分句
    display: dict[str, list[str]] = field(default_factory=dict)
    # `#### 通用导出规则` 下的条目
    export_common: list[str] = field(default_factory=list)
    # 模板名 -> 小节键 -> 条目
    templates: dict[str, dict[str, list[str]]] = field(default_factory=dict)


def split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def is_separator(cells: list[str]) -> bool:
    real = [c for c in cells if c]
    return bool(real) and all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in real)


def parse_design(text: str) -> Design:
    """解析设计正文，返回表格、规则、页面展示行为与导出模板。"""
    lines = text.replace("\r\n", "\n").split("\n")
    tables: list[Table] = []
    rules: list[tuple[str, str, int]] = []
    display: dict[str, list[str]] = {}
    export_common: list[str] = []
    templates: dict[str, dict[str, list[str]]] = {}

    page = ""
    block = ""
    pending: str | None = None
    pending_line = 0
    rule_title: str | None = None
    rule_line = 0
    rule_body: list[str] = []
    # 导出模板节的当前状态："" 不在导出节、"common" 通用规则、模板名 具体模板
    export_scope = ""
    export_key = ""

    def flush_rule() -> None:
        nonlocal rule_title, rule_body
        if rule_title:
            rules.append((rule_title, "\n".join(rule_body), rule_line))
        rule_title, rule_body = None, []

    i = 0
    while i < len(lines):
        stripped = lines[i].strip()

        if stripped.startswith("### 页面："):
            flush_rule()
            page = stripped.split("：", 1)[1].strip()
            block = ""
            export_scope = ""
        elif stripped.startswith("#### 区块："):
            flush_rule()
            block = stripped.split("：", 1)[1].strip()
        elif re.match(r"^#### 规则", stripped):
            flush_rule()
            rule_title = stripped.lstrip("# ").strip()
            rule_line = i + 1
        elif stripped == "### 导出模板":
            flush_rule()
            page = ""
            block = ""
            export_scope = "common"
            export_key = ""
        elif stripped.startswith("#### 通用导出规则"):
            flush_rule()
            export_scope = "common"
            export_key = ""
        elif stripped.startswith("#### 导出模板："):
            flush_rule()
            name = stripped.split("：", 1)[1].strip()
            export_scope = name
            export_key = ""
            templates.setdefault(name, {})
        elif re.match(r"^#{1,2} ", stripped):
            flush_rule()
            page = ""
            block = ""
            export_scope = ""
            export_key = ""
        elif stripped.startswith("##### "):
            flush_rule()
            title = stripped.lstrip("# ").strip()
            pending = "field" if title == "字段表" else "op" if title == "操作表" else None
            pending_line = i + 1
        elif stripped.startswith("#### "):
            # 「#### 对象卡…」「#### 状态机…」不是规则正文，遇到就收掉上一条规则，
            # 否则对象卡里的「终态：无」会被当成规则 9 的续行灌进备注。
            # 页面里的「#### 区块」「#### 页面操作」在上面各自的分支里已处理，不会走到这里。
            flush_rule()
        elif stripped.startswith("#"):
            # 新的顶级/二级小节：规则、页面、导出模板的上下文全部作废。
            flush_rule()
            page = ""
            block = ""
            export_scope = ""
            export_key = ""
        elif stripped.startswith("|") and pending:
            cells = split_row(stripped)
            if cells and cells[0] in ("字段名称", "操作"):
                header = cells
                rows: list[dict[str, str]] = []
                j = i + 1
                while j < len(lines):
                    nxt = lines[j].strip()
                    if not nxt.startswith("|"):
                        break
                    ncells = split_row(nxt)
                    if is_separator(ncells) or len(ncells) < 2:
                        j += 1
                        continue
                    rows.append(
                        {n: (ncells[k] if k < len(ncells) else "") for k, n in enumerate(header)}
                    )
                    j += 1
                tables.append(Table(pending, header, rows, page, block, pending_line))
                i = j
                continue
        elif stripped.startswith("- 页面展示行为：") and page:
            # 页面级的默认排序、分页、筛选保留这类行为，只写在设计里，画面上看不出是固定还是可配。
            body = stripped.split("：", 1)[1]
            bucket = display.setdefault(page, [])
            for part in re.split(r"[；;]", body):
                part = part.strip()
                if part:
                    bucket.append(part)
        elif export_scope and stripped.startswith("- "):
            body = re.sub(r"^[-*]\s*", "", stripped).strip()
            m = re.match(r"^([^：]{1,12})：(.+)$", body)
            if export_scope == "common":
                export_common.append(body)
            elif m:
                export_key = m.group(1).strip()
                templates[export_scope].setdefault(export_key, []).append(m.group(2).strip())
            elif export_key:
                # 同一个小节下的续行，接到上一条后面。
                templates[export_scope][export_key].append(body)
        elif rule_title is not None and stripped and not stripped.startswith("#"):
            rule_body.append(stripped)

        i += 1

    flush_rule()
    return Design(tables, rules, display, export_common, templates)


def scan_source_marks(
    src_dir: Path,
) -> tuple[dict[str, Path], list[tuple[str, str, str]]]:
    """可选参考扫描：按 `routes.js` 的 title → route.page → `src/pages/<page>.js` 建立页面映射，
    并检出残留的旧 data-pm-mark 属性。未归属条目必须指向页面模块，不能回落到路由文件。
    """
    page_files: dict[str, Path] = {}
    legacy_marks: list[tuple[str, str, str]] = []
    if not src_dir.exists():
        return page_files, legacy_marks

    mark_re = re.compile(r'data-pm-mark(?:-page)?="(\d+)"')
    route_title_re = re.compile(r"""\btitle\s*:\s*['"]([^'"]+)['"]""")
    route_page_re = re.compile(r"""\bpage\s*:\s*['"]([^'"]+)['"]""")
    source_suffixes = (".js", ".mjs", ".html")

    route_files = sorted(
        path for path in src_dir.rglob("routes.*")
        if path.is_file() and path.suffix in source_suffixes
    )
    for route_file in route_files:
        try:
            route_text = route_file.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        route_object = re.search(r"routes\s*=\s*(\[.*?\])\s*;?\s*$", route_text, re.S)
        route_blocks = []
        if route_object:
            for line in route_object.group(1).splitlines():
                if "path:" in line:
                    route_blocks.append(line.strip())
        else:
            route_blocks = re.findall(r"\{[^{}]*?\bpath\s*:\s*['\"][^'\"]+['\"][^{}]*?\}", route_text)
        for block in route_blocks:
            title_match = route_title_re.search(block)
            page_match = route_page_re.search(block)
            if not title_match or not page_match:
                continue
            page_name = page_match.group(1).strip()
            if not page_name:
                continue
            for suffix in source_suffixes:
                candidate = src_dir / "pages" / f"{page_name}{suffix}"
                if candidate.is_file():
                    page_files.setdefault(title_match.group(1).strip(), candidate)
                    break

    for path in src_dir.rglob("*"):
        if path.suffix not in source_suffixes:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for m in mark_re.finditer(text):
            legacy_marks.append((str(path.name), m.group(0), m.group(1)))
    return page_files, legacy_marks


def parse_existing_notes(
    notes_path: Path,
) -> tuple[dict[tuple[str, str, str, str], int], dict[tuple[str, str, str], int], set[int]]:
    """解析既有 mark/notes.md，用于重跑时保留稳定编号。"""
    exact_ids: dict[tuple[str, str, str, str], int] = {}
    by_triple: dict[tuple[str, str, str], list[int]] = {}
    reserved_ids: set[int] = set()
    if not notes_path.is_file():
        return exact_ids, {}, reserved_ids

    raw = notes_path.read_text(encoding="utf-8", errors="ignore")
    cleaned = re.sub(r"<!--[\s\S]*?-->", "", raw.replace("\r\n", "\n"))
    current_page = ""
    header_re = re.compile(r"^(\d+)\s+(.+?)\s+(field|input|action|page)(?:\s+(.+))?$")
    for raw_line in cleaned.split("\n"):
        line = raw_line.strip()
        if line.startswith("# "):
            current_page = line[2:].strip()
        elif line.startswith("## ") and current_page:
            m = header_re.match(line[3:].strip())
            if not m:
                continue
            mid = int(m.group(1))
            if mid <= 0:
                continue
            label = m.group(2).strip()
            anchor = m.group(3)
            block = (m.group(4) or "").strip()
            reserved_ids.add(mid)
            exact_ids.setdefault((current_page, label, anchor, block), mid)
            by_triple.setdefault((current_page, label, anchor), []).append(mid)

    triple_ids = {k: ids[0] for k, ids in by_triple.items() if len(ids) == 1}
    return exact_ids, triple_ids, reserved_ids


def classify_rule_line(line: str) -> str:
    """规则正文逐行归类。确定性关键词判定；误判由人工在 notes.md 里改类别即可。"""
    if re.search(r"失败|不产生|不写入|阻止|回滚|不得生成|不向用户", line):
        return "结果"
    if re.search(r"必须|不得|禁止|校验|为空|不能|至少|等于|不允许|不通过", line):
        return "校验"
    if re.search(r"状态|提交|审批|驳回|流转|生成|快照|锁定|进入", line):
        return "流转"
    if re.search(r"权限|角色|管理员|可见|可用|仅限|只对", line):
        return "权限"
    return "口径"


def pick_rule_page(
    title: str,
    body: str,
    page_names: list[str],
    page_words: dict[str, set[str]],
    op_owner: dict[str, str] | None = None,
) -> tuple[str | None, int]:
    """规则归属页面：标题里出现页面名优先，其次按正文独占的操作名，最后按字段名打分。

    操作名比字段名更有指向性：「批量通过」只在季度账单列表页出现，而「账单」这类
    字段名在六个页面里都有，只按字段名打分会把列表页的规则挂到详情页。
    """
    best, best_len = None, 0
    for name in page_names:
        if name and name in title and len(name) > best_len:
            best, best_len = name, len(name)
    if best:
        return best, best_len + 10

    # 只认「只属于这一页」的操作名，跨页同名操作（查询/重置/查看/编辑）不参与打分。
    owners = op_owner or {}
    op_count: dict[str, int] = {}
    for op in owners:
        op_count[op] = op_count.get(op, 0) + 1
    op_score: dict[str, int] = {}
    for op, page in owners.items():
        if op_count[op] == 1 and len(op) >= 2 and op in body:
            op_score[page] = op_score.get(page, 0) + 6
    if op_score:
        page, score = max(op_score.items(), key=lambda kv: kv[1])
        return page, score

    best_score = 0
    for name in page_names:
        words = {w for w in page_words.get(name, set()) if len(w) >= 2}
        score = sum(1 for w in words if w in body)
        if name in body:
            score += 2
        if score > best_score:
            best, best_score = name, score
    return best, best_score


def build(
    design: Design,
    existing_exact: dict[tuple[str, str, str, str], int] | None = None,
    existing_triple: dict[tuple[str, str, str], int] | None = None,
    reserved_ids: set[int] | None = None,
    legacy_marks: list[tuple[str, str, str]] | None = None,
    pages_without_field_anchor: set[str] | None = None,
) -> tuple[list[Entry], list[Entry], list[str], list[str], list[str]]:
    """返回 (能落位的条目, 无法落位的待确认条目, 警告, 页面名, 源码残留旧标记)。"""
    tables, rules = design.tables, design.rules
    placed: list[Entry] = []
    missing: list[Entry] = []
    warnings: list[str] = []
    merged: dict[tuple[str, str, str, str], Entry] = {}
    exact_map = existing_exact or {}
    triple_map = existing_triple or {}
    used_ids: set[int] = set()

    for table in tables:
        col_map = FIELD_COLUMNS if table.kind == "field" else OP_COLUMNS
        for row in table.rows:
            label = (row.get("字段名称") or row.get("操作") or "").strip()
            if not label:
                continue
            anchor = table.row_anchor(row)
            key = (table.page, table.block, label, anchor)
            entry = merged.get(key)
            if entry is None:
                entry = Entry(
                    id=0,
                    label=label,
                    anchor=anchor,
                    page=table.page,
                    raw_block=table.block,
                    source=f"L{table.line} {table.block}",
                )
                merged[key] = entry
            for col, cat in col_map.items():
                if col in row:
                    value = row[col]
                    if col == "展示条件" and DISPLAY_CONDITION_NOISE.match(value.strip()):
                        continue
                    entry.add(cat, value)

    # 操作名 -> 出现它的页面集合；只有独占某一页的操作名才用来判断规则归属。
    op_pages: dict[str, set[str]] = {}
    for table in tables:
        if table.kind != "op":
            continue
        for row in table.rows:
            op = (row.get("操作") or "").strip()
            if op:
                op_pages.setdefault(op, set()).add(table.page)
    op_owner = {op: next(iter(pages)) for op, pages in op_pages.items() if len(pages) == 1}

    # 导出模板挂在触发它的按钮上：研发点开角标就能看到导出的文件里有什么。
    # 按钮在操作表里已经建过条目，这里按 (页面, 控件名, 锚点) 找回同一条，不另起一条同编号的。
    by_target: dict[tuple[str, str, str], Entry] = {}
    for (page, _block, label, anchor), entry in merged.items():
        by_target.setdefault((page, label, anchor), entry)

    def entry_for(page: str, label: str, anchor: str, source: str) -> Entry:
        found = by_target.get((page, label, anchor))
        if found is None:
            found = Entry(id=0, label=label, anchor=anchor, page=page, source=source)
            merged[(page, "", label, anchor)] = found
            by_target[(page, label, anchor)] = found
        return found

    export_common = design.export_common
    for name, sections in design.templates.items():
        op = TEMPLATE_OPS.get(name)
        page = op_owner.get(op or "")
        if not op or page is None:
            warnings.append(f"导出模板「{name}」找不到独占的操作名与页面，未写入")
            continue
        entry = entry_for(page, op, ANCHOR_ACTION, f"导出模板：{name}")
        for body in export_common:
            parts = [
                part.strip("，,。 ")
                for part in re.split(r"[；;]", body)
                if part.strip("，,。 ")
            ]
            kept = [
                part for part in parts
                if EXPORT_COMMON_ALLOW_RE.match(part)
                and not EXPORT_COMMON_SKIP_RE.search(part)
            ]
            if kept:
                first = re.split(r"[，,]", kept[0], maxsplit=1)[0].strip()
                if first:
                    entry.add("口径", first)
        for section, items in sections.items():
            if section in TEMPLATE_SKIP:
                continue
            cat = TEMPLATE_KEYS.get(section, "口径")
            for item in items:
                entry.add(cat, item)

    page_names = list(dict.fromkeys([t.page for t in tables if t.page] + [p for p in design.display if p]))
    page_words: dict[str, set[str]] = {}
    for table in tables:
        bucket = page_words.setdefault(table.page, set())
        bucket.add(table.block)
        for row in table.rows:
            bucket.add((row.get("字段名称") or row.get("操作") or "").strip())

    page_entries: dict[str, Entry] = {}
    for name in page_names:
        page_entries[name] = Entry(id=0, label=name, anchor=ANCHOR_PAGE, page=name, source="页面规则")

    # 页面展示行为（默认排序、每页条数、筛选是否保留）只写在设计里，画面上看不出是固定还是可配。
    for name, clauses in design.display.items():
        e = page_entries.get(name)
        if e is None:
            continue
        for clause in clauses:
            e.add(classify_rule_line(clause), clause)

    for title, body, line in rules:
        target, score = pick_rule_page(title, body, page_names, page_words, op_owner)
        if target is None or score == 0:
            warnings.append(f"{title}（L{line}）：无法判断归属页面，未写入")
            continue
        if target not in page_entries:
            warnings.append(f"{title}（L{line}）：归属页面「{target}」没有可用编号，未写入")
            continue
        # 规则名本身就是某个按钮的名字（规则 4：清运结算表 → 导出清运结算表）时，
        # 整条规则落到那个按钮上：研发点导出按钮看到的就该是这张表怎么生成。
        title_clean = re.sub(r"^规则\s*[\dA-Za-z]+\s*[：:]\s*", "", title).strip()
        action_entry = None
        for op, op_page in op_owner.items():
            if op_page != target or len(op) < 3:
                continue
            op_clean = re.sub(r"^(?:导出|生成|新增|删除|提交|导入)", "", op)
            if len(op_clean) < 2:
                continue
            if op_clean in title_clean or title_clean in op_clean:
                found = by_target.get((target, op, ANCHOR_ACTION))
                if found is not None and not found.only_generic() and not found.is_empty():
                    action_entry = found
                    break
        # 标题同时点名两个互不包含的页面时才算归属不确定；标题不含页面名时按文档
        # 约定的顺序继续用独占操作名、字段名判定，不能在这里直接丢弃。
        page_hits = [name for name in page_names if name and name in title_clean]
        page_hits = [h for h in page_hits if not any(h != o and h in o for o in page_hits)]
        if action_entry is None and len(page_hits) > 1:
            warnings.append(f"{title}（L{line}）：页面归属不确定，规则正文未写入")
            continue
        page_labels = sorted(
            {
                (row.get("字段名称") or row.get("操作") or "").strip()
                for table in tables
                if table.page == target
                for row in table.rows
            }
            - {""},
            key=len,
            reverse=True,
        )
        for raw in body.split("\n"):
            text = re.sub(r"^[-*]\s*", "", raw.strip()).strip()
            if not text:
                continue
            if EXAMPLE_HEAD.match(text):
                # 「计算示例」后面都是示例数据，公式本身已经在前面写清楚了。
                break
            cat = classify_rule_line(text)
            if action_entry is not None:
                # 这条规则讲的就是这个按钮怎么生成文件，整条挂上去比塞进页面级有用。
                action_entry.add(cat, text)
                continue
            # 规则里以某个字段名开头（如「服务区分摊金额 A_s = T - A_m」）的，分给那个字段。
            # 只是顺带提到字段名、或点了好几个字段名的，仍算页面级规则，避免一句话铺到十个字段上。
            hit = [label for label in page_labels if len(label) >= 4 and label in text]
            # 「服务区分摊金额」里也含「分摊金额」：只留最长的那个，避免一条规则同时命中父子标签。
            hit = [h for h in hit if not any(h != o and h in o for o in hit)]
            targets = [e for e in merged.values() if e.page == target and e.label in hit and not e.is_empty()]
            if len(hit) == 1 and targets and text.find(hit[0]) <= 12:
                targets[0].add(cat, text)
                continue
            page_entries[target].add(cat, text)

    surviving_controls: list[Entry] = []
    for entry in merged.values():
        if entry.is_empty():
            if entry.only_generic():
                # 查询/重置/查看/编辑这类每个列表都一样的操作，不必逐页标注。
                continue
            # 页面模块完全没有字段锚点时，极简字段进待确认清单；
            # 已有字段锚点的页面中，纯展示字段保持静默过滤，避免正常项目充满空待办。
            if (
                entry.anchor != ANCHOR_FIELD
                or entry.page not in (pages_without_field_anchor or set())
            ):
                warnings.append(
                    f"{entry.page} / {entry.label}：只有画面可见描述，抽取后无内容（{entry.source}）"
                )
                continue
            missing.append(entry)
            continue
        if not entry.page:
            missing.append(entry)
            continue
        if entry.page in (pages_without_field_anchor or set()) and not any(
            item.page == entry.page and item.anchor == ANCHOR_FIELD for item in placed
        ):
            missing.append(entry)
            continue
        surviving_controls.append(entry)

    # 同页同控件名同锚点跨多个不同区块碰撞时，自动附加第 4 段区块名。
    collision_groups: dict[tuple[str, str, str], list[Entry]] = {}
    for entry in surviving_controls:
        collision_groups.setdefault((entry.page, entry.label, entry.anchor), []).append(entry)
    for group in collision_groups.values():
        distinct_blocks = {e.raw_block for e in group if e.raw_block}
        if len(group) > 1 and len(distinct_blocks) > 1:
            for e in group:
                if e.raw_block:
                    e.block = e.raw_block

    ordered_entries: list[Entry] = []
    for name in page_names:
        pe = page_entries.get(name)
        if pe and not pe.is_empty():
            ordered_entries.append(pe)
        for entry in surviving_controls:
            if entry.page == name:
                ordered_entries.append(entry)

    # 第一遍：优先保留既有 mark/notes.md 中的稳定编号
    for entry in ordered_entries:
        cand = exact_map.get((entry.page, entry.label, entry.anchor, entry.block))
        if cand is None:
            cand = triple_map.get((entry.page, entry.label, entry.anchor))
        if cand is not None and cand not in used_ids:
            entry.id = cand
            used_ids.add(cand)

    # 第二遍：为新增条目分配递增编号（不复用既有笔记已占用的历史编号）
    all_taken = used_ids | (reserved_ids or set())
    next_id = max(all_taken, default=0) + 1
    for entry in ordered_entries:
        if entry.id == 0:
            while next_id in all_taken:
                next_id += 1
            entry.id = next_id
            used_ids.add(next_id)
            all_taken.add(next_id)
            next_id += 1
        placed.append(entry)

    stray: list[str] = []
    for where, attr, mid in legacy_marks or []:
        stray.append(f"{where}：源码仍残留旧属性 {attr}，旁挂模式下应移除")
    return placed, missing, warnings, page_names, stray


def render(entries: list[Entry]) -> str:
    order: dict[str, int] = {}
    for e in entries:
        order.setdefault(e.page, len(order))
    entries = sorted(entries, key=lambda e: (order[e.page], e.id))

    out = [
        "<!-- 备注文字都在这个文件里改，保存后刷新原型即见。",
        "     格式：# 页面名 / ## 编号 控件名 锚点 [区块或弹窗名] / ### 类别 / - 一条内容",
        "     锚点取 field（字段与列）、input（表单控件）、action（按钮操作）、page（页面规则）。",
        "     类别只能取：口径、权限、流转、校验、结果。",
        "     由 scripts/python/prototype-mark-notes.py 从 Design 字段表与操作表抽取，可重新生成。 -->",
        "",
    ]
    current = None
    for e in entries:
        if e.page != current:
            current = e.page
            out.append(f"# {current}")
            out.append("")
        heading = f"## {e.id} {e.label} {e.anchor}" + (f" {e.block}" if e.block else "")
        out.append(heading)
        out.append("")
        for cat in CATEGORIES:
            items = e.cats[cat]
            if not items:
                continue
            out.append(f"### {cat}")
            for item in items:
                out.append(f"- {item}")
            out.append("")
    return "\n".join(out).rstrip() + "\n"


def render_todo(missing: list[Entry], page_files: dict[str, Path], root: Path) -> str:
    if not missing:
        return ""
    out = [
        "<!-- 无法自动归属页面的 Design 备注条目（旁挂模式无需在原型源码添加属性）。",
        "     处理：在对应页面补齐页面标题后重跑脚本，或手动补入 output/prototype/mark/notes.md。 -->",
        "",
    ]
    current = None
    for e in sorted(missing, key=lambda x: (x.page, x.label)):
        if e.page != current:
            current = e.page
            src = page_files.get(current)
            where = ""
            if src:
                try:
                    where = src.relative_to(root).as_posix()
                except ValueError:
                    where = str(src)
            out.append(f"# {current}{('  （' + where + '）') if where else ''}")
            out.append("")
        out.append(f"## - {e.label} {e.anchor}   （{e.source}）")
        out.append("")
        has_cat = False
        for cat in CATEGORIES:
            items = e.cats[cat]
            if not items:
                continue
            has_cat = True
            out.append(f"### {cat}")
            for item in items:
                out.append(f"- {item}")
            out.append("")
        if not has_cat and e.raw:
            # 抽完是空的：把设计原文摆出来，方便判断是「画面可见、不用标」还是「设计写得太虚」。
            out.append("<!-- 设计原文（抽取后无有效内容，判断是否需要补挂）：")
            for item in e.raw:
                out.append(f"     {item}")
            out.append("-->")
            out.append("")
    return "\n".join(out).rstrip() + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--design", default=None)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--report", default=None)
    args = ap.parse_args()

    root = Path(args.project)
    if args.design:
        design_path = Path(args.design)
    else:
        cands = [p for p in sorted((root / "output" / "design").rglob("*.md")) if "模块设计" in str(p)]
        if not cands:
            print("找不到 output/design 下的模块设计", file=sys.stderr)
            return 2
        design_path = cands[0]

    text = design_path.read_text(encoding="utf-8", errors="ignore")
    design = parse_design(text)
    notes_out = root / "output" / "prototype" / "mark" / "notes.md"
    todo_out = root / "output" / "prototype" / "notes.todo.md"
    page_files, legacy_marks = scan_source_marks(root / "output" / "prototype" / "src")
    pages_without_field_anchor = {
        page
        for page, source in page_files.items()
        if "data-field" not in source.read_text(encoding="utf-8", errors="ignore")
    }
    exact_ids, triple_ids, reserved_ids = parse_existing_notes(notes_out)
    placed, missing, warnings, page_names, stray = build(
        design,
        existing_exact=exact_ids,
        existing_triple=triple_ids,
        reserved_ids=reserved_ids,
        legacy_marks=legacy_marks,
        pages_without_field_anchor=pages_without_field_anchor,
    )
    tables, rules = design.tables, design.rules

    cells = sum(len(e.cats[c]) for e in placed for c in CATEGORIES)
    print(f"设计：{design_path}")
    print(f"表格 {len(tables)} 张 / 规则 {len(rules)} 条 / 页面 {len(page_names)} 个")
    print(
        f"展示行为 {len(design.display)} 页 / 导出模板 {len(design.templates)} 个"
        f"（通用规则 {len(design.export_common)} 条）"
    )
    print(f"落位条目 {len(placed)} 条 / 内容 {cells} 行")
    for cat in CATEGORIES:
        print(f"  {cat}: {sum(len(e.cats[cat]) for e in placed)}")
    if missing:
        print(f"\n无法自动归属 {len(missing)} 条（写入 notes.todo.md）：")
        for e in sorted(missing, key=lambda x: (x.page, x.label)):
            print(f"  - {e.page} / {e.label}（{e.anchor}，{e.source}）")
    if warnings:
        print(f"\n需人工确认 {len(warnings)} 处：")
        for w in warnings:
            print("  -", w)
    if stray:
        print(f"\n检测到旧源码标记 {len(stray)} 处（建议清理）：")
        for s in sorted(stray):
            print("  -", s)

    if args.report:
        Path(args.report).write_text(
            json.dumps(
                {
                    "design": str(design_path),
                    "tables": len(tables),
                    "rules": len(rules),
                    "placed": len(placed),
                    "content_lines": cells,
                    "missing": [{"page": e.page, "label": e.label, "anchor": e.anchor, "source": e.source} for e in missing],
                    "warnings": warnings,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
    if args.write:
        notes_out.parent.mkdir(parents=True, exist_ok=True)
        notes_out.write_text(render(placed), encoding="utf-8", newline="\n")
        todo_out.parent.mkdir(parents=True, exist_ok=True)
        body = render_todo(missing, page_files, root)
        if body:
            todo_out.write_text(body, encoding="utf-8", newline="\n")
        elif todo_out.exists():
            todo_out.unlink()
        print(f"\n已写入 {notes_out}")
        if body:
            print(f"已写入 {todo_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
