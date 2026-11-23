#!/usr/bin/env python3
"""从 Design 的字段表、操作表、页面展示行为行与导出模板节机械抽取 prototype mark 的 notes.md。

只做确定性映射：设计内容 -> 五类内容 -> notes.md 条目。不做业务判断，不补写设计里没有的内容。
设计里有、原型源码里没挂 data-pm-mark 的行，写进 notes.todo.md，交给 AI 或人决定补挂还是丢弃。

用法：
  python scripts/python/prototype-mark-notes.py <项目根> [--write] [--report x.json]

  <项目根> 需包含 output/design/**/*.md 与 output/prototypemark/src
  --write  写回 output/prototypemark/notes.md 与 notes.todo.md；缺省只打印报告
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
    r"进入[^，；]{0,8}详情|回到[^，；]{0,8}列表|留在当前页面[^，；]*|清空选择|"
    r"(?:查询|读取|加载)失败[^，；]{0,12}(?:重试|提示)[^，；]*)$"
)

ANCHOR_FIELD = "field"
ANCHOR_ACTION = "action"
ANCHOR_INPUT = "input"
ANCHOR_PAGE = "page"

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
    cats: dict[str, list[str]] = field(default_factory=lambda: {c: [] for c in CATEGORIES})
    source: str = ""
    raw: list[str] = field(default_factory=list)

    def add(self, cat: str, text: str) -> None:
        text = text.strip()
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
        # 筛选区的字段表在原型里是表单控件，其余字段表是列表列或展示字段。
        return ANCHOR_INPUT if "筛选" in self.block else ANCHOR_FIELD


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
) -> tuple[dict[tuple[str, str, str], str], dict[str, str], dict[str, Path], list[tuple[str, str, str]]]:
    """扫原型源码，返回 ((页面, 控件名, 锚点) -> 编号, 页面名 -> 编号, 页面名 -> 源码文件, 全部标记)。

    锚点按元素形态判断：列头（title 里的 span）-> field，Button -> action，其余表单控件 -> input。
    页面取同文件里的 data-page，用于区分不同页面上的同名控件。
    同一 (页面, 控件名) 只有一个编号时，也登记成不区分锚点的键，容忍源码把只读回显写成 input。
    全部标记用于报「源码标了、设计没写」的编号，这类要么设计漏了，要么标记该删。
    """
    by_key: dict[tuple[str, str, str], str] = {}
    by_label: dict[tuple[str, str], set[str]] = {}
    by_page: dict[str, str] = {}
    page_files: dict[str, Path] = {}
    all_marks: list[tuple[str, str, str]] = []
    if not src_dir.exists():
        return by_key, by_page, page_files, all_marks

    mark_re = re.compile(r'data-pm-mark="(\d+)"')
    label_re = re.compile(r'data-(?:field|operation)="([^"]+)"')
    page_re = re.compile(r'data-page="([^"]+)"[^>]*?data-pm-mark-page="(\d+)"')
    page_re_rev = re.compile(r'data-pm-mark-page="(\d+)"[^>]*?data-page="([^"]+)"')

    for path in src_dir.rglob("*"):
        if path.suffix not in (".jsx", ".js", ".tsx", ".ts"):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        pages = [m.group(1) for m in page_re.finditer(text)] + [
            m.group(2) for m in page_re_rev.finditer(text)
        ]
        file_page = pages[0] if pages else ""

        for m in page_re.finditer(text):
            by_page.setdefault(m.group(1), m.group(2))
            page_files.setdefault(m.group(1), path)
        for m in page_re_rev.finditer(text):
            by_page.setdefault(m.group(2), m.group(1))
            page_files.setdefault(m.group(2), path)

        for m in mark_re.finditer(text):
            # 控件名写在编号前面（data-field="X" data-pm-mark="N"）；只往前看，
            # 往后看会把下一个元素的控件名当成自己的，标记成「操作」这类错名。
            window = text[max(0, m.start() - 260) : m.start()]
            labels = label_re.findall(window)
            if not labels:
                window = text[m.end() : m.end() + 120]
                labels = label_re.findall(window)
            if not labels:
                continue
            label = labels[-1]
            head = text[max(0, m.start() - 400) : m.start()]
            if re.search(r"title:\s*<span[^>]*$", head):
                anchor = ANCHOR_FIELD
            elif re.search(r"<Button[^>]*$", head):
                anchor = ANCHOR_ACTION
            else:
                anchor = ANCHOR_INPUT
            if file_page:
                by_key.setdefault((file_page, label, anchor), m.group(1))
                by_label.setdefault((file_page, label), set()).add(m.group(1))
                all_marks.append((file_page, label, m.group(1)))
    for (page, label), ids in by_label.items():
        if len(ids) == 1:
            only = next(iter(ids))
            for anchor in (ANCHOR_FIELD, ANCHOR_INPUT, ANCHOR_ACTION):
                by_key.setdefault((page, label, anchor), only)
    return by_key, by_page, page_files, all_marks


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
    label_to_id: dict[tuple[str, str, str], str],
    page_to_id: dict[str, str],
    all_marks: list[tuple[str, str, str]] | None = None,
) -> tuple[list[Entry], list[Entry], list[str], list[str], list[str]]:
    """返回 (能落位的条目, 设计有但源码没挂的条目, 警告, 页面名, 源码标了但设计没写的标记)。"""
    tables, rules = design.tables, design.rules
    placed: list[Entry] = []
    missing: list[Entry] = []
    warnings: list[str] = []
    merged: dict[tuple[str, str, str, str], Entry] = {}
    used: dict[int, str] = {}

    for table in tables:
        col_map = FIELD_COLUMNS if table.kind == "field" else OP_COLUMNS
        anchor = table.anchor
        for row in table.rows:
            label = (row.get("字段名称") or row.get("操作") or "").strip()
            if not label:
                continue
            key = (table.page, table.block, label, anchor)
            entry = merged.get(key)
            if entry is None:
                entry = Entry(
                    id=0,
                    label=label,
                    anchor=anchor,
                    page=table.page,
                    source=f"L{table.line} {table.block}",
                )
                merged[key] = entry
            for col, cat in col_map.items():
                if col in row:
                    entry.add(cat, row[col])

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
            entry.add("口径", body)
        for section, items in sections.items():
            if section in TEMPLATE_SKIP:
                continue
            cat = TEMPLATE_KEYS.get(section, "口径")
            for item in items:
                entry.add(cat, item)

    # 页面展示行为（默认排序、分页大小、筛选是否保留）只写在设计里，画面上看不出是固定还是可配。
    # 它属于页面级条目，等页面条目建好后再并进去。

    for entry in merged.values():
        if entry.is_empty():
            if entry.only_generic():
                # 查询/重置/查看/编辑这类每个列表都一样的操作，不必逐页标注。
                continue
            warnings.append(f"{entry.page} / {entry.label}：只有画面可见描述，抽取后无内容（{entry.source}）")
            continue
        mid = label_to_id.get((entry.page, entry.label, entry.anchor))
        if mid is None:
            missing.append(entry)
            continue
        mid_int = int(mid)
        if mid_int in used:
            warnings.append(
                f"{entry.page} / {entry.label}：编号 {mid} 已被「{used[mid_int]}」占用，本条跳过（{entry.source}）"
            )
            continue
        used[mid_int] = f"{entry.page} / {entry.label}"
        entry.id = mid_int
        placed.append(entry)

    page_names = sorted({t.page for t in tables if t.page})
    page_words: dict[str, set[str]] = {}
    for table in tables:
        bucket = page_words.setdefault(table.page, set())
        bucket.add(table.block)
        for row in table.rows:
            bucket.add((row.get("字段名称") or row.get("操作") or "").strip())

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

    page_entries: dict[str, Entry] = {}
    for name in page_names:
        pid = page_to_id.get(name)
        if pid is None:
            warnings.append(f"页面「{name}」在源码里没有 data-pm-mark-page，页面级规则无处落")
            continue
        mid_int = int(pid)
        if mid_int in used:
            warnings.append(f"页面「{name}」的编号 {pid} 已被「{used[mid_int]}」占用，页面级条目跳过")
            continue
        used[mid_int] = f"{name}（页面）"
        page_entries[name] = Entry(id=mid_int, label=name, anchor=ANCHOR_PAGE, page=name, source="页面规则")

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
                if found is not None and found.id:
                    action_entry = found
                    break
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
            targets = [e for e in placed if e.page == target and e.label in hit]
            if len(hit) == 1 and targets and text.find(hit[0]) <= 12:
                targets[0].add(cat, text)
                continue
            page_entries[target].add(cat, text)

    for name in page_names:
        e = page_entries.get(name)
        if e and not e.is_empty():
            placed.append(e)
        elif e is None:
            # 有 data-pm-mark-page 但没有规则归属它：角标不会渲染，得知道为什么。
            warnings.append(f"页面「{name}」没有归属它的规则，页面级备注为空")

    # 源码标了、设计表格里没有对应行的编号：要么设计漏写，要么这个标记该删。
    designed = {(e.page, e.label) for e in placed} | {(e.page, e.label) for e in missing}
    designed |= {(t.page, (row.get("字段名称") or row.get("操作") or "").strip()) for t in tables for row in t.rows}
    stray: list[str] = []
    for page, label, mid in all_marks or []:
        if (page, label) not in designed:
            stray.append(f"{page} / {label}：源码标了 {mid}，设计里没有这一行")
    return placed, missing, warnings, page_names, stray


def render(entries: list[Entry]) -> str:
    order = {name: i for i, name in enumerate(sorted({e.page for e in entries}))}
    entries = sorted(entries, key=lambda e: (order[e.page], e.id))

    out = [
        "<!-- 备注文字都在这个文件里改，保存后原型自动刷新。",
        "     格式：# 页面名 / ## 编号 控件名 锚点 / ### 类别 / - 一条内容",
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
        out.append(f"## {e.id} {e.label} {e.anchor}")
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
        "<!-- 设计里有内容、但原型源码里没挂 data-pm-mark 的行。",
        "     补挂：在对应元素上加 data-field/data-operation + data-pm-mark=\"编号\"，再把这段挪进 notes.md。",
        "     不补：删掉这段，并在设计里说明该行不需要在原型上体现。 -->",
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
                    where = str(src.relative_to(root))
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
    label_to_id, page_to_id, page_files, all_marks = scan_source_marks(root / "output" / "prototypemark" / "src")
    placed, missing, warnings, page_names, stray = build(design, label_to_id, page_to_id, all_marks)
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
        print(f"\n设计有、源码没挂 {len(missing)} 条（写入 notes.todo.md）：")
        for e in sorted(missing, key=lambda x: (x.page, x.label)):
            print(f"  - {e.page} / {e.label}（{e.anchor}，{e.source}）")
    if warnings:
        print(f"\n需人工确认 {len(warnings)} 处：")
        for w in warnings:
            print("  -", w)
    if stray:
        print(f"\n源码标了、设计没写 {len(stray)} 处（补设计，或删掉源码里的标记）：")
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
        out = root / "output" / "prototypemark" / "notes.md"
        out.write_text(render(placed), encoding="utf-8", newline="\n")
        todo = root / "output" / "prototypemark" / "notes.todo.md"
        body = render_todo(missing, page_files, root)
        if body:
            todo.write_text(body, encoding="utf-8", newline="\n")
        elif todo.exists():
            todo.unlink()
        print(f"\n已写入 {out}")
        if body:
            print(f"已写入 {todo}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
