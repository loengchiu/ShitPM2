#!/usr/bin/env python3
"""prd-consistency-check.py — PRD 与 design 确定性结构对比（ShitPM: 直接读人读稿，多模板兼容）

ShitPM 变更：
- 不再依赖 .workflow/metadata/design/ 下的 metadata 文件。
- 直接读取设计集清单列出的正式 Design 文件和 output/prd/prd.md，从人读稿中提取实体做集合对比。
- 复用 stage-prep.py 的 generate_design_metadata 函数从正式 Design 文件提取实体（不写入 metadata 文件）。
- 多模板兼容：支持业务模块内分散字段、系统全景页面映射和旧模板章节。
- 只做确定性提取和集合对比，不做语义判断。
- 可靠结构事实（字段属性、内部字段交付、明确权限允许/禁止反转）由脚本检查；复杂业务语义仍由 Review 判断。

退出码：
- 0: 无明确冲突；可能遗漏和需要语义判断的分类仍会输出，或 skipped（Prototype-only + --allow-no-prd）
- 1: 发现 deterministic_conflict，调用方必须修正后重新检查
- 2: 致命错误（设计集清单、Design 文件或 prd.md 不存在等）

用法：
  python prd-consistency-check.py --project-root .

处理约定：
- 输出分类区分确定性冲突、可能遗漏和需要语义判断，供调用方逐项阅读。
- 支持 --allow-no-prd 参数：Prototype-only 项目无 PRD 时返回 skipped，退出码 0，不阻塞 Fix。
- 字段类型差异保留给语义判断；必填、长度、默认值、枚举、格式、业务来源及内部字段交付的明确差异视为确定性问题。
"""

import argparse
import json
import re
import sys
from pathlib import Path

from shared_md import (
    parse_headings,
    parse_tables_with_context,
    fuzzy_field_match,
    fuzzy_page_match,
    fuzzy_state_match,
    clean_page_title,
    load_json,
    strip_heading_number,
)
from shared_md import load_sibling, load_design_manifest

# PRD 章节别名（用于章节定位，但 ShitPM 主要采用全文扫描策略，章节定位仅作辅助）
COMMON_FIELD_SUFFIXES = (
    "时间", "名称", "状态", "金额", "编号", "类型", "结果", "说明",
    "日期", "数量", "原因", "备注", "描述", "信息", "标识", "代码", "日",
)


def _strip_field_suffix(name: str) -> str:
    norm_val = _normalize_indexed_value(name)
    changed = True
    while changed:
        changed = False
        for suffix in COMMON_FIELD_SUFFIXES:
            if norm_val.endswith(suffix) and len(norm_val) > len(suffix):
                norm_val = norm_val[:-len(suffix)]
                changed = True
    return norm_val

NON_CONCRETE_STATE_NAMES = frozenset({"—", "-", "N/A", "任意状态", "状态", "无", "无状态机"})
# 页面展示/请求过程状态：不属于业务状态机，不得判为业务状态幻觉。
# 只有在 Design 明确把同类词定义为业务状态时，才需要人工核对表达口径。
PROCESS_OR_DISPLAY_STATE_MARKERS = frozenset({
    "保存失败", "已保存", "已加载", "未保存", "部分数据缺失",
    "加载中", "加载失败", "实时更新中", "网络较慢", "离线缓存", "拉流失败",
})

_FIELD_SPLIT_RE = re.compile(r"[、，,；;/｜|]+")
_ACTION_FRAGMENT_RE = re.compile(
    r"回退|退回|回到|重新|撤回|修改后|保存后|发送后|删除后|新增后|可修改|重新提交|继续处理|再提交"
)

# PRD 写作规则禁止把状态表写进正文，要求状态用自然语言表达；
# 因此除「状态机表」和「箭头文本」外，还需识别规范允许的枚举句式：
#   「X状态分为A、B与C三种枚举值」「X运行状态枚举严格为A、B、C」「X状态包括A、B」。
_NL_STATE_ENUM_RE = re.compile(
    r"状态[^。；\n]{0,30}?"
    r"(?:分为|枚举(?:值)?(?:严格)?为|包括|包含|取值为|可取值为)"
    r"\s*[：:]?\s*([^。；\n]+)"
)
# 括号枚举（如「通信状态（在线、离线）」）也是规范内的自然语言写法。
_NL_STATE_PAREN_RE = re.compile(r"状态[^。；\n]{0,20}?[（(]([^）)]+)[）)]")
# 下拉框/筛选项/按钮等界面构件里的括号枚举不是业务状态，不得当作状态来源。
_NL_STATE_PAREN_EXCLUDE = ("下拉框", "筛选", "选项", "按钮", "标签", "单选框", "复选框")
# 枚举句式的收尾（「三种枚举值」「枚举值」）不是状态名的一部分。
_NL_STATE_ENUM_TAIL_RE = re.compile(r"[一二三四五六七八九十两0-9]+种(?:枚举值)?|枚举值")
# 自然语言枚举可能把整句话带进来，超过该长度或含句子标点的片段不当作状态名。
_NL_STATE_TOKEN_MAX_LEN = 12


def _clean_object_name(name: str) -> str:
    """从章节标题提取对象名：去编号前缀、去括号补充说明、去尾缀'对象/表'。"""
    if not name:
        return ""
    text = strip_heading_number(name)
    text = re.sub(r"[（(][^）)]*[）)]", "", text)
    text = text.replace(" ", "").strip()
    for suffix in ("对象", "表"):
        if text.endswith(suffix) and len(text) > len(suffix):
            text = text[:-len(suffix)]
    return text


def _normalize_field_title(title: str) -> str:
    """归一化字段名：去空格、去括号内容，用于匹配拼写差异（如'报告 ID'/'报告ID'）。"""
    text = re.sub(r"[（(][^）)]*[）)]", "", str(title or ""))
    return re.sub(r"\s+", "", text).strip()


def _split_field_tokens(raw: str) -> list:
    """拆分合并字段名（如'反馈人/回复人'→['反馈人','回复人']）。"""
    if not raw:
        return []
    parts = _FIELD_SPLIT_RE.split(str(raw).replace("\n", "、"))
    tokens = []
    for part in parts:
        token = part.strip().strip("`")
        if token and token not in ("—", "-"):
            tokens.append(token)
    return tokens


def _split_state_tokens(raw: str) -> list:
    """拆分状态单元格或箭头片段中的组合值，并清理标注和动作残留。"""
    if not raw:
        return []
    text = str(raw).strip().strip("`")
    # 去掉括号注释（如'已上报告（设定上报告标记）'→'已上报告'）
    text = re.sub(r"[（(][^）)]*[）)]", "", text)
    tokens = []
    for part in re.split(r"[、，,；;/｜|\s]+|或", text):
        token = part.strip().strip("`").strip("。；;，,、")
        if not token:
            continue
        if token in NON_CONCRETE_STATE_NAMES:
            continue
        if re.match(r'^[A-Z]\[', token) or token.startswith("|") or token.endswith("]"):
            continue
        if any(ch in token for ch in ("-->", "---", "==>", "~~", ">>", "<<")):
            continue
        if _ACTION_FRAGMENT_RE.search(token):
            continue
        # 过滤版本号等带数字小数的片段（如 V1.0→V2.0 递增说明），避免误当状态
        if re.search(r"\d+\.\d+", token):
            continue
        if len(token) > 12:
            continue
        tokens.append(token)
    return tokens


SECTION_ALIASES = {
    "详细需求说明": ["详细需求说明", "详细需求", "需求说明", "详细需求规格", "需求详细说明"],
    "数据字典": ["数据字典", "字段定义", "字段清单", "字段列表", "数据项定义", "数据与字段定义"],
    "页面说明": ["页面说明", "页面列表", "页面规划", "页面目录"],
    "状态机": ["状态机", "状态定义", "状态流转", "规则与状态定义"],
    "权限汇总": ["权限汇总", "权限定义", "权限规则", "权限矩阵", "权限"],
}


# ── 章节定位（辅助） ────────────────────────────────────────────

def _find_section_range(headings: list, canonical: str) -> tuple:
    """定位章节范围，返回 (start_line, end_line, section_level)

    支持别名匹配。多个匹配时取 level 最低（最高级标题）的那个。
    未找到返回 (None, None, None)。
    """
    aliases = SECTION_ALIASES.get(canonical, [canonical])
    best = None  # (line, level)

    for h in headings:
        for alias in aliases:
            # 用 shared_md.strip_heading_number 去除阿拉伯和中文数字前缀
            title_no_prefix = strip_heading_number(h["title"])
            if title_no_prefix.startswith(alias):
                if best is None or h["level"] < best[1]:
                    best = (h["line"], h["level"])
                break

    if best is None:
        return None, None, None

    start_line, section_level = best
    end_line = None
    for h in headings:
        if h["line"] > start_line and h["level"] <= section_level:
            end_line = h["line"]
            break

    return start_line, end_line, section_level


def _find_multiple_section_ranges(headings: list, canonical_list: list) -> list:
    """定位多个候选章节范围，返回 [(start, end, level), ...]"""
    ranges = []
    for canonical in canonical_list:
        start, end, level = _find_section_range(headings, canonical)
        if start is not None:
            ranges.append((start, end, level))
    return ranges


def _tables_in_ranges(tables: list, ranges: list) -> list:
    """返回指定行范围集合内的表格"""
    result = []
    for t in tables:
        line = t["line_offset"]
        for start, end, _ in ranges:
            if start <= line < (end or float("inf")):
                result.append(t)
                break
    return result


def _lines_in_ranges(content: str, ranges: list) -> str:
    """返回指定行范围集合内的文本"""
    lines = content.split("\n")
    result = []
    for start, end, _ in ranges:
        end_idx = end if end else len(lines)
        result.extend(lines[start - 1:end_idx - 1])
    return "\n".join(result)


# ── PRD 页面结构定位 ───────────────────────────────────────────

PRD_MODULE_SECTION_HEADINGS = (
    "功能需求", "详细需求说明", "详细需求", "需求说明", "详细需求规格", "需求详细说明",
)
MODULE_PUBLIC_RULES_HEADING = "模块公共规则"
ROLE_PERMISSION_HEADING = "角色权限"
PAGE_BASE_RULES_HEADING = "页面基础规则"
ACCEPTANCE_HEADING = "验收场景"
FIELD_SPEC_HEADING = "字段规格"
PAGE_REQUIRED_KEYS = ("菜单路径", "适用角色", "可见数据范围")
PAGE_HEADING_PATTERN = re.compile(r"^\d+\.\d+\.\d+\s+\S+")
STRUCTURE_CONTAINER_HEADINGS = (
    MODULE_PUBLIC_RULES_HEADING, PAGE_BASE_RULES_HEADING, FIELD_SPEC_HEADING,
    "页面操作", "导入导出规格", ACCEPTANCE_HEADING, ROLE_PERMISSION_HEADING,
    "业务主流程", "核心状态流转", "跨页共用规则", "跨页异常处理",
    "业务流转", "字段口径", "导入导出",
)


def _title_matches(title: str, expected: str) -> bool:
    """按标题名匹配，忽略编号和标题后的括号补充。"""
    normalized = strip_heading_number(str(title or "")).strip()
    if normalized == expected:
        return True
    return bool(re.match(rf"^{re.escape(expected)}(?:[（(]|\s|$)", normalized))


def _find_named_heading_ranges(headings: list, names: tuple[str, ...] | list[str]) -> list:
    """按标题名定位章节范围，不读取标题末位编号。"""
    ranges = []
    for index, heading in enumerate(headings):
        if not any(_title_matches(heading.get("title", ""), name) for name in names):
            continue
        end = None
        for next_heading in headings[index + 1:]:
            if next_heading["level"] <= heading["level"]:
                end = next_heading["line"]
                break
        ranges.append((heading["line"], end, heading["level"]))
    return ranges


def _is_structure_heading(title: str) -> bool:
    normalized = strip_heading_number(str(title or "")).strip()
    return any(_title_matches(normalized, name) for name in STRUCTURE_CONTAINER_HEADINGS)


def _range_end(headings: list, index: int) -> int | None:
    heading = headings[index]
    for next_heading in headings[index + 1:]:
        if next_heading["level"] <= heading["level"]:
            return next_heading["line"]
    return None


def _direct_child_headings(headings: list, index: int) -> list:
    heading = headings[index]
    end = _range_end(headings, index)
    return [
        item for item in headings[index + 1:]
        if item["level"] == heading["level"] + 1
        and (end is None or item["line"] < end)
    ]


def _child_named(headings: list, parent_index: int, name: str):
    for child in _direct_child_headings(headings, parent_index):
        if _title_matches(child.get("title", ""), name):
            return child
    return None


def _tables_under(headings: list, tables: list, heading: dict) -> list:
    end = None
    for item in headings:
        if item["line"] > heading["line"] and item["level"] <= heading["level"]:
            end = item["line"]
            break
    return [
        table for table in tables
        if heading["line"] <= table.get("line_offset", 0) < (end or float("inf"))
    ]


def _heading_index(headings: list, line: int) -> int | None:
    for index, heading in enumerate(headings):
        if heading["line"] == line:
            return index
    return None


def _is_role_table(headers: list) -> bool:
    """角色权限表：首列含“角色”且列数 ≥ 2 即可，不再要求逐列等于固定 4 列。"""
    cleaned = [str(header).strip() for header in headers]
    return len(cleaned) >= 2 and "角色" in cleaned[0]


def _role_capability_index(headers: list) -> int | None:
    """按表头名定位「核心能力」列；找不到就返回 None，由调用方跳过该表。

    表头放宽后不能再按固定索引取第 2 列：`角色|可见数据范围` 这类两列表会把
    数据范围当成核心能力送进权限能力比对。
    """
    for index, header in enumerate(headers):
        if "核心能力" in str(header).strip():
            return index
    return None


def _page_leading_keys(headings: list, page_index: int, content_lines: list) -> tuple[dict, int | None]:
    """取页面节的进入条件键值与定位行。

    优先读 `页面基础规则` 子标题；没有该子标题时（导语式页面），只取页面节 H4 标题
    到第一个子标题之间的导语段落——进入条件必须在页面开头交代，写在
    `页面操作` 等子节里的同名加粗键不算页面进入条件。
    返回 (values, line)。
    """
    base_heading = _child_named(headings, page_index, PAGE_BASE_RULES_HEADING)
    if base_heading is not None:
        start_line = base_heading["line"]
        base_end = None
        for item in headings:
            if item["line"] > start_line and item["level"] <= base_heading["level"]:
                base_end = item["line"]
                break
        region = content_lines[start_line: (base_end or len(content_lines)) - 1]
    else:
        page_heading = headings[page_index]
        start_line = page_heading["line"]
        region_end = None
        for item in headings:
            if item["line"] > start_line:
                region_end = item["line"]
                break
        region = content_lines[start_line: (region_end or len(content_lines)) - 1]

    values = {}
    key_pattern = re.compile(r"^\s*(?:[-*]\s*|>\s*)?\*\*(.+?)\*\*\s*[：:]\s*(.*)$")
    inline_key_pattern = re.compile(r"\*\*(菜单路径|适用角色|可见数据范围)\*\*\s*[：:]\s*([^*]*)")
    for line in region:
        match = key_pattern.match(line.strip())
        if match:
            values.setdefault(match.group(1).strip(), match.group(2).strip())
            continue
        # 导语式页面允许把三键写成段落句：`菜单路径：xxx`，不带加粗标记
        plain = re.match(r"^\s*(菜单路径|适用角色|可见数据范围)\s*[：:]\s*(.+)$", line.strip())
        if plain:
            values.setdefault(plain.group(1), plain.group(2).strip())
            continue
        # 句中出现加粗三键（如 `导出按钮的 **适用角色**：区域管理员`）也要能取到
        for inline in inline_key_pattern.finditer(line):
            values.setdefault(inline.group(1), inline.group(2).strip())
    return values, start_line


def _check_acceptance_headers(tables: list, page_name: str, block) -> None:
    """验收场景表必须是四列语义：场景、输入、预期输出、精度或判定。

    只校验列语义存在，不要求逐字相等（`精度与判定`、`判定标准` 等写法都放行）。
    """
    required = (("场景",), ("输入",), ("预期输出", "预期结果"), ("精度", "判定"))
    for table in tables:
        if not table.get("rows"):
            continue
        headers = [str(h).strip() for h in table.get("headers", [])]
        missing_cols = [
            names[0] for names in required
            if not any(any(name in header for name in names) for header in headers)
        ]
        if missing_cols:
            block(
                f"{page_name}：{ACCEPTANCE_HEADING}列名",
                table.get("line_offset", 1),
                f"页面 {page_name} 的验收场景表缺少列：{'、'.join(missing_cols)}"
                "（需为 场景/输入/预期输出/精度或判定 四列语义）",
            )


def evaluate_prd_page_structure(headings: list, tables: list, content: str) -> dict:
    """评估页面结构：模块公共规则、角色权限表、页面节进入条件、验收场景。

    结构不成立时返回 blocked，由调用方输出确定性冲突并退出 1；不再以
    not_evaluated 放行旧结构（D-9 选 B）。字段表头与固定三键子标题不再是硬门禁：
    字段可以用正文段落承载，进入条件可以写在页面导语里。
    """
    issues = []

    def block(anchor: str, line: int | None, detail: str) -> None:
        issues.append({"anchor": anchor, "line": line, "detail": detail})

    module_ranges = _find_prd_module_ranges(headings)
    if not module_ranges:
        block("功能需求模块", None, "未找到功能需求模块标题")
        return {
            "status": "blocked",
            "message": "结构未通过：未找到功能需求模块标题。",
            "issues": issues,
            "missing": [item["anchor"] for item in issues],
            "modules": [],
            "pages": [],
        }

    content_lines = content.split("\n")
    module_summaries = []
    page_summaries = []

    for module in module_ranges:
        module_index = _heading_index(headings, module["start"])
        if module_index is None:
            continue
        module_heading = headings[module_index]
        children = _direct_child_headings(headings, module_index)
        public_heading = next(
            (child for child in children if _title_matches(child.get("title", ""), MODULE_PUBLIC_RULES_HEADING)),
            None,
        )
        if public_heading is None:
            block(
                f"{module['title']}：{MODULE_PUBLIC_RULES_HEADING}",
                module_heading["line"],
                f"模块 {module['title']} 缺少 {MODULE_PUBLIC_RULES_HEADING}",
            )
        else:
            public_index = _heading_index(headings, public_heading["line"])
            role_heading = _child_named(headings, public_index, ROLE_PERMISSION_HEADING) if public_index is not None else None
            if role_heading is None:
                block(
                    f"{module['title']}：{ROLE_PERMISSION_HEADING}",
                    public_heading["line"],
                    f"{MODULE_PUBLIC_RULES_HEADING} 缺少 {ROLE_PERMISSION_HEADING}",
                )
            else:
                role_tables = _tables_under(headings, tables, role_heading)
                valid_role_table = next(
                    (table for table in role_tables if _is_role_table(table.get("headers", []))),
                    None,
                )
                if valid_role_table is None:
                    block(
                        f"{module['title']}：{ROLE_PERMISSION_HEADING}表",
                        role_heading["line"],
                        "角色权限表首列必须是角色，且至少含一列能力或数据范围",
                    )

        module_page_names = []
        page_headings = [
            child for child in children
            if not _title_matches(child.get("title", ""), MODULE_PUBLIC_RULES_HEADING)
        ]
        if not page_headings:
            block(
                f"{module['title']}：页面节",
                module_heading["line"],
                "模块下没有页面节",
            )

        for page_heading in page_headings:
            raw_title = str(page_heading.get("title", "")).strip()
            if not PAGE_HEADING_PATTERN.match(raw_title):
                block(
                    "页面节编号",
                    page_heading["line"],
                    f"模块下 H4 必须匹配三段式编号（如 3.1.2 页面名），实际为 {raw_title}",
                )
                continue
            page_name = strip_heading_number(raw_title).strip()
            page_summaries.append({"name": page_name, "line": page_heading["line"]})
            module_page_names.append(page_name)
            page_index = _heading_index(headings, page_heading["line"])
            if page_index is None:
                continue

            base_values, base_line = _page_leading_keys(headings, page_index, content_lines)
            for key in PAGE_REQUIRED_KEYS:
                if key in base_values:
                    continue
                block(
                    f"{page_name}：{key}",
                    base_line or page_heading["line"],
                    f"页面 {page_name} 的进入条件缺少 {key}",
                )

            acceptance_heading = _child_named(headings, page_index, ACCEPTANCE_HEADING)
            if acceptance_heading is None:
                block(
                    f"{page_name}：{ACCEPTANCE_HEADING}",
                    page_heading["line"],
                    f"页面 {page_name} 缺少 {ACCEPTANCE_HEADING}",
                )
            else:
                acceptance_tables = _tables_under(headings, tables, acceptance_heading)
                if not acceptance_tables or not any(table.get("rows") for table in acceptance_tables):
                    block(
                        f"{page_name}：{ACCEPTANCE_HEADING}数据行",
                        acceptance_heading["line"],
                        f"页面 {page_name} 的验收场景表没有数据行",
                    )
                else:
                    _check_acceptance_headers(acceptance_tables, page_name, block)

        module_summaries.append({
            "title": module["title"],
            "line": module_heading["line"],
            "pages": module_page_names,
        })

    if issues:
        return {
            "status": "blocked",
            "message": "结构未通过：缺少必留锚点或旧结构，未执行确定性比对。",
            "issues": issues,
            "missing": [item["anchor"] for item in issues],
            "modules": module_summaries,
            "pages": page_summaries,
        }

    return {
        "status": "evaluated",
        "message": "已按模块公共规则与页面节识别完整结构，可执行确定性核对。",
        "issues": [],
        "missing": [],
        "modules": module_summaries,
        "pages": page_summaries,
    }


def build_structure_not_evaluated_report(
    structure: dict,
    source: dict | None = None,
    design_index_result: dict | None = None,
) -> dict:
    """结构未通过时输出阻塞报告，不产生冲突、遗漏或通过结论。"""
    empty = {"missing": [], "hallucinated": [], "matched_count": 0, "not_evaluated": True}
    source_copy = dict(source or {})
    source_copy.setdefault("prd", "output/prd/prd.md (human-readable)")
    source_copy.setdefault("structure_source", "title-name")
    source_copy.setdefault("design_index_used", False)
    source_copy.setdefault("design_state_source", "not_loaded")
    source_copy.setdefault("design_permission_source", "not_loaded")
    index_result = dict(design_index_result or {})
    index_view = {
        "enabled": bool(index_result.get("enabled")),
        "expected_count": index_result.get("expected_count", 0),
        "matched_count": 0,
        "missing": [],
        "hallucinated": [],
        "attribute_mismatch": [],
        "not_evaluated": True,
        "note": "PRD 结构未通过，Design 索引实体未执行承接比对。",
    }
    return {
        "evaluation_status": "not_evaluated",
        "structure_evaluation": structure,
        "source": source_copy,
        "extracted": {
            "prd_fields_count": 0,
            "prd_pages_count": 0,
            "prd_states_count": 0,
            "prd_prose_states_count": 0,
            "prd_permission_pages_count": 0,
            "prd_permission_role_pairs_count": 0,
            "prd_roles_count": 0,
            "prd_modules_count": 0,
        },
        "fields": dict(empty),
        "pages": dict(empty),
        "states": dict(empty),
        "state_evaluation": {
            "status": "not_evaluated",
            "message": structure["message"],
            "note": "未检查不等于通过。",
        },
        "permissions": dict(empty),
        "permission_role_pairs": dict(empty),
        "permission_inversions": [],
        "permission_evaluation": {
            "status": "not_evaluated",
            "message": structure["message"],
            "note": "未检查不等于通过。",
        },
        "roles": dict(empty),
        "modules": dict(empty),
        "design_index": {
            "used": bool(source_copy.get("design_index_used")),
            "structure": index_view,
        },
        "classification": {
            "deterministic_conflicts": {"fields": [], "pages": [], "states": [], "count": 0},
            "possible_omissions": {"fields": [], "pages": [], "states": [], "count": 0},
            "needs_semantic_judgment": {"attribute_mismatches": [], "page_merges": [], "count": 0},
        },
        "summary": {
            "check_status": "not_evaluated",
            "total_missing": 0,
            "total_hallucinated": 0,
            "total_attribute_mismatch": 0,
            "total_deterministic_attribute_mismatch": 0,
            "total_internal_field_issues": 0,
            "total_permission_inversions": 0,
            "has_hallucination": False,
            "has_missing": False,
            "has_attribute_mismatch": False,
            "note": "未检查不等于通过；需按模块公共规则与页面节重写后再执行确定性核对。",
        },
        "exit_reason": "not_evaluated",
    }


# ── PRD 实体提取（多模板兼容） ─────────────────────────────────

def _object_context_for_line(headings: list, line: int, fallback: str = "") -> str:
    """从字段表上方的标题中识别对象名，跳过槽位和容器标题。"""
    containers = set(STRUCTURE_CONTAINER_HEADINGS) | {
        "功能概述", "对象关系",
        "字段定义", "字段清单", "字段列表", "数据字典", "数据项定义",
        "业务规则", "状态与规则", "状态与业务规则", "状态机", "状态定义", "状态流转",
    }
    candidates = [
        heading for heading in headings
        if heading["line"] <= line and strip_heading_number(heading.get("title", "")).strip()
    ]
    for heading in reversed(candidates):
        title = strip_heading_number(heading["title"]).strip()
        if any(_title_matches(title, name) for name in containers):
            continue
        return _clean_object_name(title)
    return _clean_object_name(fallback)


def extract_prd_fields(headings: list, tables: list, content: str, known_fields: set | None = None) -> list:
    """从 PRD 提取字段及可确定比较的属性。

    支持 7 列交付格式、Design 9 列镜像格式和历史 4/5 列格式。历史格式中的
    属性只从独立列或带标签的“取值约束/规则/说明”中兼容提取，避免用整段包含关系掩盖缺失。
    """
    candidate_ranges = _find_multiple_section_ranges(
        headings, ["详细需求说明", "数据字典", "字段定义", "字段清单", "数据与字段定义"]
    )
    fields = []

    def _idx(headers, tokens, exclude=()):
        for i, header in enumerate(headers):
            if any(token in header for token in tokens) and not any(token in header for token in exclude):
                return i
        return None

    def _cell(row, idx):
        return row[idx].strip() if idx is not None and idx < len(row) else ""

    def _labeled_value(raw, labels):
        if not raw:
            return ""
        label_pattern = "|".join(re.escape(label) for label in labels)
        match = re.search(
            rf"(?:{label_pattern})\s*(?:[：:]|≤|≥|<=|>=|<|>)\s*([^；;\n]+)",
            raw,
        )
        return match.group(1).strip() if match else ""

    def _extract_from_tables(table_list):
        for table in table_list:
            headers = table.get("headers", [])
            if not headers:
                continue
            header_text = "|".join(headers)
            if "字段" not in header_text:
                continue
            name_idx = _idx(headers, ("字段",), ("字段权限",))
            type_idx = _idx(headers, ("类型",))
            description_idx = _idx(headers, ("说明", "含义", "用途", "展示规则", "口径", "校验"))
            # 新结构允许字段按对象或页面分散定义；旧 PRD 的局部字段表可能没有单独的“类型”列，
            # 只要仍有字段名和含义/说明列，就按字段集合读取，类型等价性留给人工判断。
            if name_idx is None or (type_idx is None and description_idx is None):
                continue
            required_idx = _idx(headers, ("必填",))
            constraint_idx = _idx(headers, ("取值约束", "约束", "规则", "枚举", "计算口径"))
            length_idx = _idx(headers, ("长度",))
            default_idx = _idx(headers, ("默认值", "默认"))
            format_idx = _idx(headers, ("格式",))
            source_idx = _idx(headers, ("业务来源", "来源"))

            object_name = _object_context_for_line(
                headings, table.get("line_offset", 0), table.get("section_title", "")
            )
            for row in table["rows"]:
                if not row:
                    continue
                raw_name = _cell(row, name_idx)
                if not raw_name or raw_name in ("---", "字段"):
                    continue
                # 若原始字段名本身存在于 Design 登记全集（如“上/下行”），禁止按 / 切碎
                norm_raw = _normalize_indexed_value(raw_name)
                is_known_whole = False
                if known_fields:
                    if raw_name in known_fields or raw_name.replace("/", "") in known_fields:
                        is_known_whole = True
                    elif norm_raw in known_fields or norm_raw.replace("/", "") in known_fields:
                        is_known_whole = True
                if is_known_whole:
                    name_tokens = [raw_name]
                else:
                    name_tokens = _split_field_tokens(raw_name)
                if not name_tokens:
                    continue
                merged = len(name_tokens) > 1
                required = None
                required_cell = _cell(row, required_idx)
                if required_cell in ("是", "否"):
                    required = required_cell == "是"
                field_type = _cell(row, type_idx)
                constraint_text = _cell(row, constraint_idx)
                description = _cell(row, description_idx)
                length = _cell(row, length_idx)
                if not length:
                    length = _labeled_value(constraint_text, ("最大长度", "长度", "字符数"))
                field_format = _cell(row, format_idx)
                if not field_format:
                    field_format = _labeled_value(constraint_text, ("格式",))
                default = _cell(row, default_idx)
                if default_idx is None:
                    default = _labeled_value(constraint_text, ("默认值", "默认")) or _labeled_value(description, ("默认值", "默认"))
                source = _cell(row, source_idx)
                if source_idx is None:
                    source = _labeled_value(constraint_text, ("业务来源", "来源")) or _labeled_value(description, ("业务来源", "来源"))
                combined_text = "；".join(v for v in (
                    constraint_text, length, field_format, default, source, description,
                ) if v)
                enum_values = []
                if "enum" in field_type.lower() or "枚举" in field_type:
                    # 兼容新模板把枚举值内联在"类型/取值"列：枚举：a、b 或 枚举(a、b)
                    # 只有明确的枚举声明才从类型列解析，避免合并类型单元格误判。
                    if _looks_like_enum_declaration(field_type):
                        enum_values = _parse_enum_values(field_type)
                    if not enum_values:
                        enum_values = _parse_enum_values(constraint_text)
                    if not enum_values:
                        enum_values = _parse_enum_values(description)
                for name in name_tokens:
                    record = {
                        "name": name,
                        "object": object_name,
                        "line": table.get("line_offset"),
                        "type": field_type,
                        "required": required,
                        "has_required_column": required_idx is not None,
                        "constraints": constraint_text,
                        "length": length,
                        "default": default,
                        "format": field_format,
                        "source": source,
                        "description": description,
                        "combined_text": combined_text,
                        "enum_values": enum_values,
                    }
                    if merged:
                        record["merged_split"] = True
                        record["raw_name"] = raw_name
                    fields.append(record)

    # 新结构允许字段表分散在多个业务模块、对象和阶段；只要表头明确为字段/类型，就合并读取。
    # 页面映射、权限和验收等天然表格不会同时具备这两个表头，因此不会被误当字段。
    _extract_from_tables(tables)
    if known_fields:
        fields.extend(_body_whitelist_fields(content, fields, known_fields))
    return fields


# 定义性谓语：字段名之后出现这些词，说明作者在讲"这个字段怎么来的、怎么算的、
# 怎么显示"，也就是口径本身。
_PROSE_DEFINITION_VERBS = (
    "取", "按", "由", "以", "为", "是", "指", "显示", "展示", "保留", "统计", "计算",
    "默认", "固定", "不得", "只允许", "须", "应", "等于", "四舍五入", "生成",
    "写入", "读取", "置为", "沿用", "继承", "合计", "汇总", "扣减", "记录",
    "包含", "包括", "表示", "维护", "填写", "录入",
)
# 占位说法：字段名后紧跟这些词时，作者只是把口径甩给别人，不算交代。
_PROSE_PLACEHOLDERS = (
    "按需", "按实际", "按业务", "视情况", "暂无", "待定", "待补充", "待确认口径",
    "见原型", "详见原型", "详见", "见上文", "同上", "见附件",
)
# 字段名与谓语之间允许出现的并列连接词。
_PROSE_LINKERS = ("以及", "等", "和", "与", "及", "的", "均", "都")
# 短语边界前面的连接成分：说明这个字段名是分句主语，不是长词的一部分。
# 并列连接词（与/和/及）也算边界——「租期起始日与预计合同终止日取…」里两个
# 字段名都是主语；「空状态」「完成状态推进」前面是实词，不在这个集合里。
_PROSE_CLAUSE_PREFIXES = (
    "其中", "本页", "该页", "上述", "以上", "全部", "所有", "各", "每", "该", "此", "本",
    "以及", "与", "和", "及", "均", "都",
)
_PROSE_WINDOW = 24
_PROSE_SENTENCE_END = "。！？；"


def _prose_clause_start(body_text: str, pos: int) -> bool:
    """字段名是否处在分句开头（不是「空状态」「完成状态推进」这类长词的一截）。"""
    if pos == 0:
        return True
    prev = body_text[pos - 1]
    if prev in "。！？；，、：:（(）)\n":
        return True
    for prefix in _PROSE_CLAUSE_PREFIXES:
        if body_text[:pos].endswith(prefix):
            return True
    return False


def _prose_predicate(window: str) -> bool:
    """窗口里是否存在"连接词之后紧跟定义性谓语"的结构。"""
    window = window.lstrip("：:，,、；;（( ）)")
    guard = 0
    while window and guard < 6:
        guard += 1
        stripped = False
        for linker in _PROSE_LINKERS:
            if window.startswith(linker):
                window = window[len(linker):].lstrip("：:，,、；;（( ）)")
                stripped = True
                break
        if not stripped:
            break
    if not window:
        return False
    if any(window.startswith(marker) for marker in _PROSE_PLACEHOLDERS):
        return False
    if any(window.startswith(verb) for verb in _PROSE_DEFINITION_VERBS):
        return True
    # 「A 和 B 均由…」「A、B 按…」这类并列主语：谓语挂在最后一个并列项后面。
    for index in range(min(len(window), 12)):
        rest = window[index:]
        for linker in _PROSE_LINKERS:
            if not rest.startswith(linker):
                continue
            tail = rest[len(linker):].lstrip("：:，,、；;（( ）")
            if not tail:
                break
            if any(tail.startswith(marker) for marker in _PROSE_PLACEHOLDERS):
                break
            if any(tail.startswith(verb) for verb in _PROSE_DEFINITION_VERBS):
                return True
            break
    return False


def _prose_mentions(body_text: str, norm_name: str) -> bool:
    """正文里是否真的在交代这个字段的口径。

    中文没有词边界，单纯子串命中会把「状态」判进「空状态」「完成状态推进」。
    这里要求三件事同时成立才承认：
    1. 字段名处在分句开头（或紧跟「其中」「本页」这类主语引导词）；
    2. 字段名之后到句末的短窗口里，剥掉并列连接词后紧接定义性谓语
       （取/按/显示/不得……）；
    3. 窗口不是「按需」「详见原型」这类占位说法。

    标点本身不算证据——「区域，路段，开户银行等按需填写」只是罗列，窗口里
    没有谓语，判为未交代；因此匹配在保留标点的正文上进行，不做标点抹平。
    """
    start = 0
    while True:
        pos = body_text.find(norm_name, start)
        if pos < 0:
            return False
        end = pos + len(norm_name)
        start = pos + 1
        if not _prose_clause_start(body_text, pos):
            continue
        window = body_text[end: end + _PROSE_WINDOW]
        cut = min(
            (index for index in (window.find(mark) for mark in _PROSE_SENTENCE_END) if index >= 0),
            default=-1,
        )
        if cut == 0:
            continue
        if cut > 0:
            window = window[:cut]
        if _prose_predicate(window):
            return True


def _body_whitelist_fields(content: str, table_fields: list, known_fields: set) -> list:
    """正文白名单匹配：以 Design 索引字段名为词表，在正文段落中找字段名出现。
    只统计正文段落——表头、表格行、标题与 fenced 代码块都不算：验收场景表里顺带
    提到的字段名不构成"已交代口径"，标题里的“状态”也不是字段。名称必须先在
    Design 词表里存在，因此这条路径不可能产出幻觉字段。

    不参与 `field_hallucinated`：编造字段只由精简表（`_extract_from_tables`）驱动，
    避免自由抽取的误报被当成确定性冲突。
    """
    matched_names = {
        _normalize_indexed_value(field["name"])
        for field in table_fields
        if field.get("name")
    }
    prose_lines = []
    for line in _strip_code_blocks(content).split("\n"):
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("#") or stripped.startswith("|") or stripped.startswith("```"):
            continue
        # 进入条件键行（`- **空状态**：暂无订单`）是结构元数据，不是字段口径叙述；
        # 把它们混进正文池会让「状态」这类短字段名在「空状态」里被误判为已交代。
        if re.match(r"^\s*(?:[-*]\s*|>\s*)?\*\*[^*]+\*\*\s*[：:]", stripped):
            continue
        prose_lines.append(stripped)
    # 保留标点：标点本身不构成"已交代口径"的证据，抹平标点会让罗列句蒙混过关。
    body_text = re.sub(r"\s+", "", "\n".join(prose_lines))
    if not body_text:
        return []
    hits = []
    for raw_name in sorted(known_fields):
        norm_name = _normalize_indexed_value(raw_name)
        if not norm_name or len(norm_name) < 2:
            continue
        if norm_name in matched_names:
            continue
        if not _prose_mentions(body_text, norm_name):
            continue
        matched_names.add(norm_name)
        hits.append({
            "name": raw_name,
            "object": "",
            "line": None,
            "type": "",
            "required": None,
            "has_required_column": False,
            "constraints": "",
            "length": "",
            "default": "",
            "format": "",
            "source": "body_whitelist",
            "description": "",
            "combined_text": "",
            "enum_values": [],
            "body_whitelist": True,
        })
    return hits


def _page_section_headings(headings: list) -> list:
    """返回模块下的页面节标题（模块公共规则除外）。"""
    pages = []
    for module in _find_prd_module_ranges(headings):
        module_index = _heading_index(headings, module["start"])
        if module_index is None:
            continue
        for child in _direct_child_headings(headings, module_index):
            if _title_matches(child.get("title", ""), MODULE_PUBLIC_RULES_HEADING):
                continue
            if not PAGE_HEADING_PATTERN.match(str(child.get("title", "")).strip()):
                continue
            pages.append(child)
    return pages


def extract_prd_pages(content: str, headings: list) -> list:
    """从模块下的 H4 页面节提取页面名。

    页面身份唯一来源是模块公共规则之外的三段式编号 H4；不再读取
    旧页面映射表、权限表列头或粗体动作块。
    """
    pages = []
    seen = set()
    for heading in _page_section_headings(headings):
        name = strip_heading_number(str(heading.get("title", ""))).strip()
        name = clean_page_title(name)
        if not name or name in seen:
            continue
        seen.add(name)
        pages.append(name)
    return pages


def _strip_code_blocks(text: str) -> str:
    """排除 fenced code block（```...```），避免 Mermaid 图语法被当成状态文本

    保留代码块占位行（空行），保持行号一致。
    """
    lines = text.split("\n")
    result = []
    in_fence = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            result.append("")
            continue
        if in_fence:
            result.append("")
            continue
        result.append(line)
    return "\n".join(result)


def extract_prd_states(content: str, headings: list, tables: list) -> list:
    """从 PRD 提取状态名

    ShitPM 多模板兼容策略：
    - 候选章节：详细需求说明、状态机、状态定义、状态流转
    - 在候选章节范围内查找箭头文本和状态机表格
    - 如候选章节都未找到，降级为全文扫描
    - ShitPM 修复：先排除 fenced code block，避免 Mermaid 图语法（A[草稿] -->、|审批通过| C[已通过]）被误识别为状态

    支持格式：
    1. 箭头文本：state1 → state2 或 state1 -> state2
    2. 状态机/状态清单表格：表头含"状态"，并含"触发动作/进入条件/下一状态/含义/规则"之一

    仅覆盖可确定性判定的写法；PRD 用自然语言枚举状态时由 extract_prd_prose_states
    提供低置信补充，不在此处混入，避免散文状态被当成确定性冲突。
    """
    # 新结构按“核心状态流转”定位；旧标题只在旧 Design 状态机复用同一函数时兼容。
    candidate_ranges = _find_named_heading_ranges(headings, ("核心状态流转", "状态迁移"))
    if not candidate_ranges:
        candidate_ranges = _find_named_heading_ranges(
            headings, ("状态与规则", "状态与业务规则", "状态机", "状态定义", "状态流转")
        )

    states = []
    seen = set()

    def _add_state(name):
        name = name.strip().strip("`")
        if not name or name in NON_CONCRETE_STATE_NAMES:
            return
        # 过滤 Mermaid 残留片段（如 A[草稿]、|审批通过|）
        if re.match(r'^[A-Z]\[', name) or name.startswith("|") or name.endswith("]"):
            return
        # 过滤含特殊语法的片段
        if any(ch in name for ch in ("-->", "---", "==>", "~~", ">>", "<<")):
            return
        if name not in seen:
            seen.add(name)
            states.append(name)

    # ShitPM 修复：先排除代码块再扫描
    content_clean = _strip_code_blocks(content)

    # 策略 1: 在候选章节范围内查找
    if candidate_ranges:
        ranges_content = _lines_in_ranges(content_clean, candidate_ranges)
        ranges_lines = ranges_content.split("\n")

        # 格式 1: 状态机/状态清单表格。读取“状态”和“下一状态”列，
        # 组合值（如“启用/停用”）按枚举集合拆分，避免整体当作单一状态。
        for table in _tables_in_ranges(tables, candidate_ranges):
            headers = table.get("headers", [])
            if not headers:
                continue
            header_text = "|".join(headers)
            if "状态" not in header_text or not any(
                marker in header_text for marker in ("动作", "条件", "触发动作", "进入条件", "下一状态", "含义", "规则")
            ):
                continue
            state_cols = [i for i, h in enumerate(headers) if h.strip() in ("状态", "展示状态", "下一状态")]
            for row in table["rows"]:
                for col_idx in state_cols:
                    if col_idx < len(row) and row[col_idx]:
                        for token in _split_state_tokens(row[col_idx]):
                            _add_state(token)

        # 格式 2: 同章节内的箭头/列表状态表达（如“审计问题：待定性 → 已上报告”）。
        # 无论是否存在状态表都扫描，避免遗漏仅以箭头表达的状态；动作残留片段会被过滤。
        # 现行规范状态由状态迁移表结构化表达，不再做散文箭头猜测
        pass

    # 策略 2: 候选章节未找到，降级为全文扫描
    if not states:
        for table in tables:
            headers = table.get("headers", [])
            if not headers:
                continue
            header_text = "|".join(headers)
            if "状态" not in header_text or not any(
                marker in header_text for marker in ("动作", "条件", "触发动作", "进入条件", "下一状态", "含义", "规则")
            ):
                continue
            state_cols = [i for i, h in enumerate(headers) if h.strip() in ("状态", "展示状态", "下一状态")]
            for row in table["rows"]:
                for col_idx in state_cols:
                    if col_idx < len(row) and row[col_idx]:
                        for token in _split_state_tokens(row[col_idx]):
                            _add_state(token)

    return states


def extract_prd_prose_states(content: str, headings: list) -> list:
    """现行规范统一使用状态迁移表表达状态，散文状态语义由 Review 试读负责，此处返回空列表。"""
    return []

def _split_nl_state_enum(raw: str) -> list:
    """拆分自然语言状态枚举片段（与 Design 侧共用同一套状态名拆分口径）。"""
    if not raw:
        return []
    text = _NL_STATE_ENUM_TAIL_RE.sub("", str(raw))
    # 「A、B与C」中的连接词按顿号处理，保证与表格写法得到同一组状态名。
    text = text.replace("与", "、").replace("和", "、")
    tokens = []
    for part in _split_state_tokens(text):
        token = part.strip()
        if not token or len(token) > _NL_STATE_TOKEN_MAX_LEN:
            continue
        if any(ch in token for ch in "为即：:。；！？!?"):
            continue
        if token.endswith(("状态", "规则", "条件", "说明", "枚举值")):
            continue
        tokens.append(token)
    return tokens


def extract_prd_state_enum_values(tables: list) -> list:
    """从字段定义表提取状态类字段的枚举值（如“签署状态｜待签署/已签署/已过期”）。

    只读取字段名含“状态”的字段行，用于识别以字段枚举形式交付的状态，
    不把页面展示标签误当成状态机转换。Design 与 PRD 字段表共用此解析。
    """
    values = []
    seen = set()
    for table in tables:
        headers = table.get("headers", [])
        if not headers:
            continue
        header_text = "|".join(headers)
        if "字段" not in header_text:
            continue
        name_idx = next((i for i, h in enumerate(headers) if "字段" in h and "字段权限" not in h), None)
        if name_idx is None:
            continue
        type_idx = next((i for i, h in enumerate(headers) if "类型" in h or "取值" in h), None)
        constraint_idx = next((i for i, h in enumerate(headers) if "约束" in h or "规则" in h or "枚举" in h), None)
        for row in table["rows"]:
            if name_idx >= len(row):
                continue
            name = row[name_idx].strip()
            if "状态" not in name:
                continue
            raw = ""
            if type_idx is not None and type_idx < len(row):
                raw = row[type_idx]
            if not _parse_enum_values(raw) and constraint_idx is not None and constraint_idx < len(row):
                raw = row[constraint_idx]
            for value in _parse_enum_values(raw):
                if value not in seen:
                    seen.add(value)
                    values.append(value)
    return values


def _page_base_rule_values(headings: list, content: str) -> list:
    """返回每个页面节的 (页面名, {键: 值})。

    键取自 `页面基础规则` 子标题下的加粗单键；页面节没有该子标题时（导语式页面）
    退回页面自身导语段落，避免权限提取整体空集。
    """
    lines = content.split("\n")
    result = []
    for page_heading in _page_section_headings(headings):
        page_name = strip_heading_number(str(page_heading.get("title", ""))).strip()
        page_name = clean_page_title(page_name)
        page_index = _heading_index(headings, page_heading["line"])
        if page_index is None:
            continue
        values, _line = _page_leading_keys(headings, page_index, lines)
        if not values:
            continue
        result.append((page_name, values))
    return result


def extract_prd_permission_pages(headings: list, tables: list, content: str) -> list:
    """从各页面节 `适用角色` 收集页面集合。"""
    pages = []
    seen = set()
    for page_name, values in _page_base_rule_values(headings, content):
        if not values.get("适用角色"):
            continue
        if page_name and page_name not in seen:
            seen.add(page_name)
            pages.append(page_name)
    return pages


def extract_prd_permission_capabilities(headings: list, tables: list) -> list:
    """从 `角色权限` 表的「核心能力」列逐行取值；按表头名定位，找不到该列就跳过。"""
    caps = []
    seen = set()
    for start, end, _level in _find_prd_permission_ranges(headings):
        for table in _tables_in_ranges(tables, [(start, end, _level)]):
            headers = [header.strip() for header in table.get("headers", [])]
            if not _is_role_table(headers):
                continue
            capability_idx = _role_capability_index(headers)
            if capability_idx is None:
                continue
            for row in table.get("rows", []):
                if capability_idx >= len(row):
                    continue
                value = row[capability_idx].strip()
                if value and value not in seen:
                    seen.add(value)
                    caps.append(value)
    return caps


def _find_prd_permission_ranges(headings: list) -> list:
    """只按 `角色权限` 标题定位权限属性表。"""
    return _find_named_heading_ranges(headings, (ROLE_PERMISSION_HEADING,))


def extract_prd_permission_role_pairs(headings: list, tables: list, content: str) -> list:
    """从页面节 `适用角色` 提取 (page, role) 二元组。"""
    pairs = []
    seen = set()
    for page_name, values in _page_base_rule_values(headings, content):
        raw_roles = values.get("适用角色", "")
        for role in _split_design_roles(raw_roles):
            key = (page_name, role)
            if page_name and role and key not in seen:
                seen.add(key)
                pairs.append({
                    "page": page_name,
                    "role": role,
                    "action": values.get("可见数据范围", ""),
                    "source": "page",
                })
    return pairs


def extract_prd_roles(headings: list, tables: list, content: str) -> list:
    """从 `角色权限` 表首列提取角色名；首列含“角色”且列数 ≥ 2 即视为角色表。"""
    roles = set()
    for start, end, level in _find_prd_permission_ranges(headings):
        for table in _tables_in_ranges(tables, [(start, end, level)]):
            headers = [header.strip() for header in table.get("headers", [])]
            if not _is_role_table(headers):
                continue
            for row in table.get("rows", []):
                if not row:
                    continue
                role = re.sub(r"^\d+\.\d+(?:\.\d+)*\s*", "", row[0].strip()).strip("`").strip()
                if role:
                    roles.add(role)
    return sorted(roles)


def compare_permission_role_pairs(
    design_perms: list,
    prd_perm_pairs: list,
) -> dict:
    """对比 (page, role) 二元组集合

    PRD 中出现 design 没有的 (page, role) 视为 hallucinated
    Design 中出现 PRD 没有的 (page, role) 视为 missing

    page 用 fuzzy_page_match 做模糊匹配，role 要求精确匹配。
    """
    design_pairs = set()
    for p in design_perms:
        if isinstance(p, dict) and p.get("page") and p.get("role"):
            design_pairs.add((p["page"], p["role"]))

    prd_pairs = set()
    for p in prd_perm_pairs:
        if not isinstance(p, dict) or not p.get("page") or not p.get("role"):
            continue
        prd_pairs.add((p["page"], p["role"]))

    design_pages = {p[0] for p in design_pairs}

    matched_design = set()
    matched_prd = set()

    for prd_page, prd_role in prd_pairs:
        # 精确匹配
        if (prd_page, prd_role) in design_pairs:
            matched_design.add((prd_page, prd_role))
            matched_prd.add((prd_page, prd_role))
            continue
        # 通配角色：Design 写「全部适用角色」等集合时，同页任意 PRD 角色视为已覆盖；
        # PRD 写通配角色时，同页任一 Design 角色视为已覆盖。
        if prd_role in WILDCARD_ROLES:
            same_page = [pair for pair in design_pairs if pair[0] == prd_page]
            if same_page:
                matched_design.update(same_page)
                matched_prd.add((prd_page, prd_role))
                continue
        wildcard_design = [
            pair for pair in design_pairs
            if pair[0] == prd_page and pair[1] in WILDCARD_ROLES
        ]
        if wildcard_design:
            matched_design.update(wildcard_design)
            matched_prd.add((prd_page, prd_role))
            continue
        # 模糊匹配 page（role 必须精确一致）
        for dp in design_pages:
            if dp == prd_page:
                continue
            if fuzzy_page_match(prd_page, {dp: dp}):
                if (dp, prd_role) in design_pairs:
                    matched_design.add((dp, prd_role))
                    matched_prd.add((prd_page, prd_role))
                    break
                if any((dp, wildcard) in design_pairs for wildcard in WILDCARD_ROLES):
                    matched_design.update(
                        pair for pair in design_pairs if pair[0] == dp and pair[1] in WILDCARD_ROLES
                    )
                    matched_prd.add((prd_page, prd_role))
                    break

    # 通配角色在同一页面已有任何具体角色匹配时视为已覆盖：Design 的操作角色常写
    # `全部适用角色`，而页面级角色是具体角色，不能因为先命中具体角色就留下假遗漏。
    matched_pages = {pair[0] for pair in matched_design}
    matched_design.update(
        pair for pair in design_pairs
        if pair[1] in WILDCARD_ROLES and pair[0] in matched_pages
    )
    matched_prd.update(
        pair for pair in prd_pairs
        if pair[1] in WILDCARD_ROLES and pair[0] in {p[0] for p in matched_prd}
    )

    missing = sorted(design_pairs - matched_design)
    hallucinated = sorted(prd_pairs - matched_prd)

    missing_list = [{"page": p, "role": r} for p, r in missing]
    hallucinated_list = [{"page": p, "role": r} for p, r in hallucinated]

    return {
        "missing": missing_list,
        "hallucinated": hallucinated_list,
        "matched_count": len(matched_design),
    }


# ── 模块提取与对比（ShitPM 增强：覆盖模块职责一致性） ──────────

def _find_prd_module_ranges(headings: list) -> list:
    """按功能需求/旧详细需求章节定位模块标题，不依赖章节编号。"""
    module_ranges = []
    seen_starts = set()
    for start, end, section_level in _find_named_heading_ranges(
        headings, PRD_MODULE_SECTION_HEADINGS
    ):
        for heading in headings:
            if heading["line"] <= start:
                continue
            if end is not None and heading["line"] >= end:
                continue
            if heading["level"] != section_level + 1:
                continue
            title = strip_heading_number(heading.get("title", "")).strip()
            if not title or _is_structure_heading(title) or heading["line"] in seen_starts:
                continue
            module_end = None
            for next_heading in headings:
                if next_heading["line"] > heading["line"] and next_heading["level"] <= heading["level"]:
                    module_end = next_heading["line"]
                    break
            module_ranges.append({
                "title": title,
                "start": heading["line"],
                "end": module_end,
                "level": heading["level"],
            })
            seen_starts.add(heading["line"])

    # --module 切片后只保留一个 H3 模块标题，上方不再有 H1/H2 容器。
    if not module_ranges and not any(heading["level"] <= 2 for heading in headings):
        for heading in headings:
            if heading["level"] != 3:
                continue
            title = strip_heading_number(heading.get("title", "")).strip()
            if not title or _is_structure_heading(title):
                continue
            module_end = None
            for next_heading in headings:
                if next_heading["line"] > heading["line"] and next_heading["level"] <= heading["level"]:
                    module_end = next_heading["line"]
                    break
            module_ranges.append({
                "title": title,
                "start": heading["line"],
                "end": module_end,
                "level": heading["level"],
            })
    return module_ranges


def _module_match_key(name: str) -> str:
    """模块定位匹配键：兼容 Design 的“模块”后缀和 PRD 的“管理”后缀。"""
    key = _normalize_module_name(name)
    key = re.sub(r"(?:管理)$", "", key).strip()
    return key


def _scope_prd_to_module(content: str, headings: list, module_name: str) -> tuple[str, str | None, str | None]:
    """按目标模块切出 PRD 范围。

    返回 (content, matched_title, error)。无法唯一定位时保留原文并返回错误，
    由主流程输出 not_evaluated，而不是用全文误判目标模块。
    """
    module_ranges = _find_prd_module_ranges(headings)
    if not module_ranges:
        return content, None, f"PRD 中未找到功能需求模块标题：{module_name}"

    target_key = _module_match_key(module_name)
    matches = [
        item for item in module_ranges
        if _module_match_key(item["title"]) == target_key
    ]
    if not matches:
        return content, None, f"PRD 中未找到目标模块：{module_name}"
    if len(matches) > 1:
        return content, None, f"PRD 中目标模块标题不唯一：{module_name}"

    selected = matches[0]
    lines = content.split("\n")
    start = selected["start"] - 1
    end = selected["end"] - 1 if selected["end"] else len(lines)
    return "\n".join(lines[start:end]), selected["title"], None


def extract_prd_modules(headings: list, content: str) -> list:
    """提取 PRD 模块名，兼容新版功能需求和旧版详细需求结构。"""
    modules = [item["title"] for item in _find_prd_module_ranges(headings)]
    if modules:
        return modules

    # 已切到目标模块的单模块内容没有上级“功能需求”标题，退化为读取 H3。
    modules = []
    seen = set()
    for heading in headings:
        if heading["level"] != 3:
            continue
        title = strip_heading_number(heading.get("title", "")).strip()
        if not title or _is_structure_heading(title):
            continue
        if title not in seen:
            seen.add(title)
            modules.append(title)
    return modules


def _normalize_module_name(name: str) -> str:
    """归一化模块名：去尾部"模块"二字，便于 design 和 PRD 对比"""
    if not name:
        return ""
    name = name.strip()
    if name.endswith("模块"):
        name = name[:-2].strip()
    return name


def compare_modules(design_modules: list, prd_modules: list) -> dict:
    """对比模块名集合（归一化后对比）

    design modules title 通常带"模块"后缀（如"审计计划模块"），
    PRD 模块标题可能带也可能不带"模块"后缀。
    归一化后做集合对比。
    """
    design_set = {_normalize_module_name(m) for m in design_modules if m}
    prd_set = {_normalize_module_name(m) for m in prd_modules if m}

    matched = design_set & prd_set
    missing = sorted(design_set - matched)
    hallucinated = sorted(prd_set - matched)

    return {
        "missing": missing,
        "hallucinated": hallucinated,
        "matched_count": len(matched),
    }


# ── 字段属性对比 ──────────────────────────────────────────────

def _normalize_type(type_str: str) -> str:
    """归一化类型字符串以便比较：去空格、转小写。

    兼容"类型/取值"合并列（枚举：a、b 或 枚举(a、b)）：比较时只保留类型名，
    避免把内联枚举值误判为类型差异。
    """
    if not type_str:
        return ""
    text = str(type_str)
    if re.match(r"枚举\s*[：:（(]", text):
        text = "枚举"
    return re.sub(r"\s+", "", text).lower()


def _normalize_scalar(value) -> str:
    """归一化可直接比较的字段属性；占位符视为空。"""
    if value is None:
        return ""
    text = str(value).strip().strip("`")
    if text in ("", "—", "-", "无", "不适用", "N/A", "NA", "null", "None"):
        return ""
    return re.sub(r"[\s，,；;。]+", "", text).lower()


def _parse_enum_values(raw: str) -> list[str]:
    """解析明确枚举值；兼容“状态（draft/submitted）”这类旧说明写法。"""
    if not raw:
        return []
    text = raw.strip().strip("`")
    if text in ("—", "-", "无", "无枚举", "N/A", "NA"):
        return []
    labeled = re.search(r"(?:枚举(?:值)?|取值)\s*[：:]\s*([^；;\n]+)", text)
    if labeled:
        text = labeled.group(1)
    else:
        parenthesized = re.findall(r"[（(]([^（）()]+)[）)]", text)
        if parenthesized:
            delimited = [part for part in parenthesized if re.search(r"[,，/、;；|\n]", part)]
            if len(delimited) == 1:
                text = delimited[0]
    if not re.search(r"[,，/、;；|\n]", text):
        return []
    values = re.split(r"[,，/、;；|\n]+", text)
    return sorted({
        re.sub(r"^[-*●]\s*", "", value).strip(" `（）()")
        for value in values if value.strip(" `（）()")
    })


def _normalize_enum_value(value: str) -> str:
    """压缩枚举值内部空白并转小写，避免「10年」与「10 年」被判为不一致。"""
    return re.sub(r"\s+", "", str(value).strip()).lower()


def _attribute_present_in_prd(design_value, prd_value) -> bool:
    """只比较独立列或已解析的标签值，避免被其他属性中的同词误判为已交付。"""
    design_norm = _normalize_scalar(design_value)
    if not design_norm:
        return True
    return _normalize_scalar(prd_value) == design_norm


def _looks_like_enum_declaration(raw: str) -> bool:
    """判断单元格是否为明确的枚举声明（如“枚举：a、b”“枚举(a、b)”）。

    避免把“文件/字符串/枚举/字符串”这类合并类型单元格误解析成枚举值列表。
    """
    text = str(raw or "").strip()
    return bool(re.search(r"(?:枚举(?:值)?|取值)\s*[：:]", text)) or text.startswith("枚举")


def compare_field_attributes(
    design_fields: list,
    prd_fields: list,
    design_title_to_id: dict,
    fuzzy_fn=None,
    design_field_objects: list = None,
) -> list:
    """对比 matched 字段的可确定属性。

    type 仍可能存在等价别名，单独标记为需语义判断；其余明确属性缺失或差异
    均可由结构化字段表可靠证明。同名字段（如多个对象的“状态”）优先按对象
    上下文区分，无法区分时归入语义判断，不直接判定冲突。
    """
    design_items = []
    for field in (design_field_objects if design_field_objects is not None else design_fields):
        if not isinstance(field, dict) or "title" not in field:
            continue
        attrs = field.get("attributes", {})
        design_items.append({
            "title": field["title"],
            "title_norm": _normalize_field_title(field["title"]),
            "object": field.get("object", ""),
            "type": attrs.get("数据类型", ""),
            "required": attrs.get("必填"),
            "length": attrs.get("长度", ""),
            "default": attrs.get("默认值", ""),
            "enum_values": _parse_enum_values(attrs.get("枚举值", "")),
            "format": attrs.get("格式", ""),
            "source": attrs.get("业务来源", ""),
        })

    def _find_design(prd_name: str, prd_object: str):
        norm = _normalize_field_title(prd_name)
        exact = [d for d in design_items if d["title"] == prd_name or d["title_norm"] == norm]
        fuzzy = []
        if not exact and fuzzy_fn:
            for d in design_items:
                if fuzzy_fn(prd_name, {d["title"]: d["title"]}) == d["title"]:
                    fuzzy.append(d)
        candidates = exact or fuzzy
        if not candidates:
            return None, "no_match"
        if len(candidates) == 1:
            return candidates[0], "unique"
        # 同名字段：优先按对象上下文区分（如“年度计划”的“状态”与“审批流程实例”的“状态”）
        obj_key = _clean_object_name(prd_object)
        by_object = [
            d for d in candidates
            if d["object"] and obj_key and (obj_key == d["object"] or obj_key in d["object"] or d["object"] in obj_key)
        ]
        if len(by_object) == 1:
            return by_object[0], "by_object"
        return None, "ambiguous"

    mismatches = []
    merged_attr_skipped = 0
    matched_pairs = set()
    for prd_field in prd_fields:
        if not isinstance(prd_field, dict) or "name" not in prd_field:
            continue
        if prd_field.get("merged_split"):
            # 合并字段行（如“相关附件/附件名称/附件类型/上传附件”）的类型和约束单元格
            # 混合了多个字段的属性，无法可靠做确定性属性对比，交给语义判断。
            merged_attr_skipped += 1
            continue
        prd_name = prd_field["name"]
        design, match_kind = _find_design(prd_name, prd_field.get("object", ""))
        if design is None:
            if match_kind == "ambiguous":
                mismatches.append({
                    "name": prd_name,
                    "object": prd_field.get("object", ""),
                    "mismatch_kinds": ["same_name_ambiguous"],
                    "deterministic": False,
                    "reason": "同名字段存在多个 Design 候选且无法按对象区分，需人工判断",
                })
            continue
        pair_key = (prd_name, design["title"])
        if pair_key in matched_pairs:
            continue
        matched_pairs.add(pair_key)

        mismatch_kinds = []
        d_type = _normalize_type(design["type"])
        p_type = _normalize_type(prd_field.get("type", ""))
        if d_type and p_type and d_type != p_type:
            mismatch_kinds.append("type")

        d_required = design["required"]
        p_required = prd_field.get("required")
        if d_required is not None and p_required is not None and d_required != p_required:
            mismatch_kinds.append("required")
        elif (
            d_required is not None
            and p_required is None
            and prd_field.get("has_required_column")
        ):
            # 字段表没有"必填"列时（新模板为"类型/取值|来源或约束|使用说明"四列），
            # 必填由写作规则要求用正文表达，结构上无法确定性证明缺失；
            # 不判 deterministic required_missing，避免"照模板写→误报"。
            mismatch_kinds.append("required_missing")

        for key in ("length", "default", "format", "source"):
            if not _attribute_present_in_prd(design[key], prd_field.get(key, "")):
                mismatch_kinds.append(key)

        d_enum = design["enum_values"]
        p_enum = prd_field.get("enum_values", [])
        d_enum_norm = [_normalize_enum_value(v) for v in d_enum]
        p_enum_norm = [_normalize_enum_value(v) for v in p_enum]
        if d_enum_norm != p_enum_norm and (d_enum_norm or p_enum_norm):
            mismatch_kinds.append("enum")

        if mismatch_kinds:
            # 枚举差异只有在两侧都解析出明确枚举集合时才是确定性问题；
            # 仅一侧有枚举（另一侧可能以正文或约束表达）时归入语义判断。
            both_enum_present = bool(d_enum and p_enum)
            deterministic_kinds = [
                kind for kind in mismatch_kinds
                if kind != "type" and not (kind == "enum" and not both_enum_present)
            ]
            mismatches.append({
                "name": prd_name,
                "object": prd_field.get("object", ""),
                "mismatch_kinds": mismatch_kinds,
                "deterministic": bool(deterministic_kinds),
                "design_type": design["type"],
                "prd_type": prd_field.get("type", ""),
                "design_required": d_required,
                "prd_required": p_required,
                "design_length": design["length"],
                "prd_length": prd_field.get("length", ""),
                "design_default": design["default"],
                "prd_default": prd_field.get("default", ""),
                "design_enum_values": d_enum,
                "prd_enum_values": p_enum,
                "design_format": design["format"],
                "prd_format": prd_field.get("format", ""),
                "design_source": design["source"],
                "prd_source": prd_field.get("source", ""),
                "enum_missing": sorted(set(d_enum_norm) - set(p_enum_norm)),
                "enum_hallucinated": sorted(set(p_enum_norm) - set(d_enum_norm)),
            })
    return {"mismatches": mismatches, "merged_attr_skipped": merged_attr_skipped}


def compare_internal_field_delivery(
    design_non_page_fields: list,
    prd_fields: list,
    design_title_to_id: dict,
    fuzzy_fn=None,
) -> list:
    """检查 Design 非页面字段是否在 PRD 中保留并说明内部用途。"""
    issues = []
    for entry in design_non_page_fields:
        if not isinstance(entry, dict) or not entry.get("field_title"):
            continue
        title = entry["field_title"]
        matched = None
        for prd_field in prd_fields:
            name = prd_field.get("name", "") if isinstance(prd_field, dict) else ""
            if name == title or _try_match(name, {title: design_title_to_id.get(title, title)}, fuzzy_fn) == title:
                matched = prd_field
                break
        if matched is None:
            issues.append({"name": title, "issue": "missing"})
            continue
        description = matched.get("description", "")
        if not re.search(r"内部|审计|关联|计算|历史|留痕|不在页面|不展示", description):
            issues.append({
                "name": title,
                "issue": "internal_usage_missing",
                "prd_description": description,
                "design_reason": entry.get("reason", ""),
            })
    return issues


def _permission_polarity(action: str) -> str | None:
    """只识别明确、单一的允许或禁止口径，混合权限返回 None。"""
    text = re.sub(r"\s+", "", action or "")
    if not text:
        return None
    action_words = r"查看|编辑|新建|创建|提交|撤回|删除|导出|导入|使用|操作|填写|审批|分配"
    deny_pattern = rf"无权限|无权(?:{action_words})?|不可(?:{action_words})?|不能(?:{action_words})?|禁止(?:{action_words})?|不允许(?:{action_words})?|默认不(?:{action_words})?|不参与(?:{action_words})?"
    has_deny = bool(re.search(deny_pattern, text))
    remaining = re.sub(deny_pattern, "", text)
    has_allow = bool(re.search(rf"允许|有权限|(?:可|可以|能够|有权)?(?:{action_words})", remaining))
    if has_deny and not has_allow:
        return "deny"
    if has_allow and not has_deny:
        return "allow"
    return None


def compare_permission_polarity(design_perms: list, prd_perm_pairs: list) -> list:
    """检查相同页面和角色下可可靠证明的明确允许/禁止反转。"""
    inversions = []
    for design in design_perms:
        if not isinstance(design, dict):
            continue
        d_page, d_role = design.get("page"), design.get("role")
        d_polarity = _permission_polarity(design.get("action", ""))
        if not d_page or not d_role or d_polarity is None:
            continue
        for prd in prd_perm_pairs:
            if not isinstance(prd, dict) or prd.get("role") != d_role:
                continue
            # 与 compare_permission_role_pairs 同口径：能力列的 page 字段不是页面名，不参与比对。
            if prd.get("source", "page") != "page":
                continue
            p_page = prd.get("page", "")
            page_matches = p_page == d_page or bool(fuzzy_page_match(p_page, {d_page: d_page}))
            if not page_matches:
                continue
            p_polarity = _permission_polarity(prd.get("action", ""))
            if p_polarity and p_polarity != d_polarity:
                inversions.append({
                    "page": d_page,
                    "role": d_role,
                    "design_action": design.get("action", ""),
                    "prd_action": prd.get("action", ""),
                    "design_polarity": d_polarity,
                    "prd_polarity": p_polarity,
                })
            break
    return inversions


# ── 集合对比 ──────────────────────────────────────────────────

def _try_match(name: str, name_to_id: dict, fuzzy_fn) -> str | None:
    """尝试精确匹配 → 模糊匹配，返回匹配到的 design 名称；未匹配返回 None"""
    if name in name_to_id:
        return name
    if fuzzy_fn:
        matched_id = fuzzy_fn(name, name_to_id)
        if matched_id:
            for t, eid in name_to_id.items():
                if eid == matched_id:
                    return t
    return None


def compare_entities(
    design_items: list,
    prd_items: list,
    design_title_to_id: dict,
    fuzzy_fn=None,
) -> dict:
    """对比 design 与 PRD 实体集合

    返回 {missing, hallucinated, matched_count}
    - missing: design 有但 PRD 没有
    - hallucinated: PRD 有但 design 没有
    """
    design_set = set(design_items)
    prd_set = set(prd_items)

    matched_design = set()
    matched_prd = set()

    for prd_item in prd_set:
        matched = _try_match(prd_item, design_title_to_id, fuzzy_fn)
        if matched:
            matched_design.add(matched)
            matched_prd.add(prd_item)

    missing = sorted(design_set - matched_design)
    hallucinated = sorted(prd_set - matched_prd)

    return {
        "missing": missing,
        "hallucinated": hallucinated,
        "matched_count": len(matched_design),
    }


def _compare_field_sets(
    design_fields: list,
    prd_fields: list,
    design_title_to_id: dict,
    fuzzy_fn=None,
    design_context_titles: set = None,
) -> dict:
    """对比 Design 与 PRD 字段集合。

    与 compare_entities 的区别：
    - 字段名归一化（去空格/去括号），兼容“报告 ID”/“报告ID”等拼写差异；
    - 合并字段拆分后的碎片（如“报告 ID/编号”拆出的“编号”）若无 Design 匹配，
      归入 needs_semantic_judgment，而不是直接判定为确定性幻觉。
    """
    design_items = [
        {"title": f["title"], "norm": _normalize_field_title(f["title"])}
        for f in design_fields if isinstance(f, dict) and "title" in f
    ]
    prd_items = [
        {
            "name": f["name"],
            "norm": _normalize_field_title(f["name"]),
            "merged_split": bool(f.get("merged_split")),
        }
        for f in prd_fields if isinstance(f, dict) and "name" in f
    ]

    matched_design = set()
    matched_prd = set()
    for p in prd_items:
        matched = None
        if p["name"] in design_title_to_id:
            matched = p["name"]
        else:
            for d in design_items:
                if d["title"] == p["name"] or d["norm"] == p["norm"]:
                    matched = d["title"]
                    break
        if matched is None and fuzzy_fn:
            matched_id = fuzzy_fn(p["name"], design_title_to_id)
            if matched_id:
                for t, eid in design_title_to_id.items():
                    if eid == matched_id:
                        matched = t
                        break
        if matched:
            matched_design.add(matched)
            matched_prd.add(p["name"])

    missing = sorted({d["title"] for d in design_items} - matched_design)
    hallucinated = []
    merged_split_unmatched = []
    for p in prd_items:
        if p["name"] in matched_prd:
            continue
        if p["merged_split"]:
            merged_split_unmatched.append({"name": p["name"], "issue": "merged_split_unmatched"})
        else:
            hallucinated.append(p["name"])
    # 命名/引用变体（如“实例状态”对应 Design“状态”、“审批记录”对应 Design 对象）：
    # 归入语义判断，不直接判定为确定性幻觉。
    hallucinated_kept = []
    for name in hallucinated:
        norm = _normalize_field_title(name)
        if design_context_titles and (
            name in design_context_titles or norm in design_context_titles
        ):
            merged_split_unmatched.append({"name": name, "issue": "object_or_page_reference"})
        elif name.endswith("状态") and "状态" in design_title_to_id:
            merged_split_unmatched.append({"name": name, "issue": "state_name_variant"})
        else:
            hallucinated_kept.append(name)
    return {
        "missing": missing,
        "hallucinated": sorted(set(hallucinated_kept)),
        "matched_count": len(matched_design),
        "merged_split_unmatched": merged_split_unmatched,
    }


def _design_field_objects(project_root: Path, design_fields: list) -> list:
    """为 design_fields 补充所属对象（来自正式 Design 文件字段表所在章节标题）。"""
    try:
        content = _read_design_set_text(project_root)
    except Exception:
        return []
    headings = parse_headings(content)
    tables = parse_tables_with_context(content, headings)
    line_to_object = {
        t["line_offset"]: _clean_object_name(t.get("section_title", ""))
        for t in tables
    }
    result = []
    for field in design_fields:
        if not isinstance(field, dict):
            continue
        item = dict(field)
        item["object"] = line_to_object.get(field.get("line"), "")
        result.append(item)
    return result


def _design_enum_state_values_from_index(index: dict) -> set:
    """从已按模块过滤的 Design 索引字段属性提取状态类字段的枚举值。"""
    values = set()
    for f in index.get("fields", []):
        if not isinstance(f, dict):
            continue
        name = f.get("name", "")
        if "状态" not in name:
            continue
        attrs = f.get("attributes", {}) or {}
        raw_candidates = [
            attrs.get("value_default", ""),
            attrs.get("value_constraint", ""),
            attrs.get("type", "")
        ]
        for raw in raw_candidates:
            if not raw:
                continue
            for val in _parse_enum_values(str(raw)):
                if val and val not in NON_CONCRETE_STATE_NAMES:
                    values.add(val)
    return values


def _extract_design_facts_from_index(index: dict, global_state_names: set | None = None) -> dict:
    """从已按模块过滤的 verified Design Index 提取完整 DesignFacts 事实契约。

    global_state_names 为过滤前索引里的全部状态机状态名，用于识别对跨模块基线状态的合法引用。
    """
    if global_state_names is None:
        global_state_names = {
            item.get("name")
            for item in (index.get("states") or [])
            if isinstance(item, dict) and item.get("name") and item.get("source") == "state_machine"
        }
    sm_states = [s for s in index.get("states", []) if s.get("source") == "state_machine"]
    if not sm_states and index.get("state_machines"):
        sm_states = [
            {"name": s["name"], "id": s.get("name")}
            for sm in index["state_machines"]
            for s in sm.get("states", [])
        ]
    if not sm_states:
        sm_states = [s for s in index.get("states", []) if isinstance(s, dict) and s.get("name")]
    design_states = [{"title": s["name"], "id": s.get("id", s["name"])} for s in sm_states if isinstance(s, dict) and s.get("name")]

    design_deliverable_states = []
    seen_states = set()
    for state in design_states:
        if not isinstance(state, dict) or not state.get("title"):
            continue
        if state["title"] in NON_CONCRETE_STATE_NAMES:
            continue
        for token in _split_state_tokens(state["title"]):
            if token and token not in seen_states:
                seen_states.add(token)
                design_deliverable_states.append(token)

    return {
        "is_indexed": True,
        "source": "design-index",
        "pages": index.get("pages", []),
        "blocks": index.get("blocks", []),
        "fields": index.get("fields", []),
        "operations": index.get("operations", []),
        "states": design_states,
        "deliverable_states": design_deliverable_states,
        "global_state_names": global_state_names,
        "state_enum_values": _design_enum_state_values_from_index(index),
        "permissions": _design_permissions_from_index(index),
        "expected_page_names": [
            item["name"] for item in _indexed_expected_entities(index)
            if item.get("type") == "page"
        ],
        "raw_index": index,
    }


def load_indexed_design_facts(project_root: Path, module_name: str | None) -> tuple[dict | None, str | None, object, str | None, bool]:
    """从 verified Design Index 加载当前模块的 Design 确定性事实集合。
    
    返回 (design_facts, module_scope_error, design_index_module, index_error)
    """
    design_index_module = load_sibling("design-index.py", "design_index")
    index, index_error, from_file = design_index_module.load_verified_index(project_root)
    if index_error:
        return None, None, design_index_module, index_error, False
    
    full_index = index
    module_scope_error = None
    if module_name:
        index, module_scope_error = _filter_design_index_for_module(project_root, index, module_name)
        if module_scope_error:
            return None, module_scope_error, design_index_module, None, from_file

    # 模块过滤只保留本模块文件定义的状态；系统级基线与跨模块契约里的状态
    # 仍是 PRD 可以合法引用的词表，判定幻觉时不应视为不存在。
    global_state_names = {
        item.get("name")
        for item in (full_index.get("states") or [])
        if isinstance(item, dict) and item.get("name") and item.get("source") == "state_machine"
    }
    design_facts = _extract_design_facts_from_index(index, global_state_names)
    return design_facts, module_scope_error, design_index_module, None, from_file


def _design_enum_state_values(project_root: Path) -> set:
    """从正式 Design 文件字段表提取状态类字段的枚举值（Design 数据字典口径）。"""
    try:
        content = _read_design_set_text(project_root)
    except Exception:
        return set()
    headings = parse_headings(content)
    tables = parse_tables_with_context(content, headings)
    return set(extract_prd_state_enum_values(tables))


def _design_context_titles(project_root: Path) -> set:
    """收集 Design 的对象/章节标题，用于识别 PRD 字段名中的对象引用变体。"""
    try:
        content = _read_design_set_text(project_root)
    except Exception:
        return set()
    titles = set()
    for heading in parse_headings(content):
        clean = _clean_object_name(heading["title"])
        if clean:
            titles.add(clean)
    return titles


def compare_permission_pages(
    design_perms: list,
    prd_perm_pages: list,
) -> dict:
    """对比权限页面覆盖（不检查角色级，角色名映射交给 LLM）

    直接用 permissions.json 的 page 集合对比，不通过 pages.json 中转
    ——因为权限矩阵中的页面名可能是模块级名称，和 pages.json 的具体页面名不同。
    """
    design_pages_with_perms = set()
    for p in design_perms:
        if isinstance(p, dict) and p.get("page"):
            design_pages_with_perms.add(p["page"])

    prd_set = set(prd_perm_pages)

    matched_design = set()
    matched_prd = set()

    for prd_page in prd_set:
        if prd_page in design_pages_with_perms:
            matched_design.add(prd_page)
            matched_prd.add(prd_page)
        else:
            for dp in design_pages_with_perms:
                if fuzzy_page_match(prd_page, {dp: dp}):
                    matched_design.add(dp)
                    matched_prd.add(prd_page)
                    break

    missing = sorted(design_pages_with_perms - matched_design)
    hallucinated = sorted(prd_set - matched_prd)

    return {
        "missing": missing,
        "hallucinated": hallucinated,
        "matched_count": len(matched_design),
    }



# ── Design 侧权限事实：唯一权威来源是 design-index 的 page/operation 必填属性 roles ──
#
# 背景（2026-09-13 R23 根因 RC-1/RC-2）：一致性检查此前用 stage-prep 的章节扫描提取
# Design 权限，而 stage-prep 在 contracts/metadata-anchor-rules.md 中已被标注为
# 「旧版兼容：新主流程不默认调用」；实测 7 个真实项目的 stage-prep 权限提取结果全部为 0。
# design-index 已把「适用角色」作为 page/operation 的必填属性结构化提取，故改为直接消费。

_ROLE_PAREN_PATTERN = re.compile(r'[（(][^）)]*[）)]')
_ROLE_SPLIT_PATTERN = re.compile(r'[、,，；;]')
# 指代/动态角色：不删除、只标记，避免隐藏事实（是否可疑交 AI 判断）。
_ROLE_SUSPICIOUS_PATTERN = re.compile(
    r'全部|所有|当前|发起人|申请人|经办人|具备|原[^人]|本页|上述|相应|相关|按动态|动态权限'
)
WILDCARD_ROLES = {"全部适用角色", "所有管理员", "全部角色", "所有角色"}


def _split_design_roles(raw) -> list:
    """把「适用角色」原文切分为角色名列表。

    确定性切分，不做语义清洗。顺序不可反：先剥括号再切分——括号内的限定说明
    （如「（一级审批）」）可能含「、」，先切会误拆。
    """
    if not isinstance(raw, str):
        return []
    text = _ROLE_PAREN_PATTERN.sub('', raw)
    roles = []
    for item in _ROLE_SPLIT_PATTERN.split(text):
        name = item.strip().strip("。").strip()
        if name and name not in roles:
            roles.append(name)
    return roles


def _design_permissions_from_index(index: dict) -> list:
    """从 design-index 的 page/operation 属性 roles 聚合出 (page, role) 权限事实。

    operation 的适用角色归属其所在页面（页面名取自 page_id 对应页面）。
    这是 Design 侧权限的唯一权威读取路径；stage-prep 仅在索引不可用时回退。
    """
    pages_by_id = {p.get("id"): p for p in (index.get("pages") or []) if isinstance(p, dict)}
    facts = []
    seen = set()

    def _add(page_name, raw):
        if not page_name:
            return
        for role in _split_design_roles(raw):
            key = (page_name, role)
            if key in seen:
                continue
            seen.add(key)
            facts.append({"page": page_name, "role": role})

    for page in (index.get("pages") or []):
        if isinstance(page, dict):
            _add(page.get("name"), (page.get("attributes") or {}).get("roles"))
    for op in (index.get("operations") or []):
        if isinstance(op, dict):
            owner = pages_by_id.get(op.get("page_id")) or {}
            _add(owner.get("name"), (op.get("attributes") or {}).get("roles"))
    return facts


def _design_permission_source_stats(index: dict) -> dict:
    """统计 Design 索引中的权限事实来源规模，用于输出与诊断（不参与判定）。"""
    pages = [p for p in (index.get("pages") or []) if isinstance(p, dict)]
    ops = [o for o in (index.get("operations") or []) if isinstance(o, dict)]
    return {
        "pages_total": len(pages),
        "pages_with_roles": sum(1 for p in pages if (p.get("attributes") or {}).get("roles")),
        "operations_total": len(ops),
        "operations_with_roles": sum(1 for o in ops if (o.get("attributes") or {}).get("roles")),
    }


def _load_verified_design_index(project_root: Path):
    """优先读取并校验 Design 索引；索引缺失时仅在内存中从 Design 集合编译。"""
    module = load_sibling("design-index.py", "design_index")
    index, error, from_file = module.load_verified_index(project_root)
    return module, index, error, from_file


def _filter_design_index_for_module(project_root: Path, index: dict, module_name: str) -> tuple[dict, str | None]:
    """把 Design 索引限定到目标模块，避免其他模块页面和字段污染模块检查。"""
    _manifest, files, manifest_error = load_design_manifest(project_root)
    if manifest_error:
        return index, manifest_error
    target_key = _module_match_key(module_name)
    module_ids = set()
    for entry in files or []:
        if not isinstance(entry, dict) or entry.get("type") != "module":
            continue
        entry_name = entry.get("module") or Path(str(entry.get("path", ""))).stem
        if _module_match_key(str(entry_name)) == target_key:
            entry_id = entry.get("id")
            if isinstance(entry_id, str):
                module_ids.add(entry_id)
    if not module_ids:
        return index, f"设计集清单中没有模块: {module_name}"

    filtered = dict(index)
    for key in ("pages", "blocks", "fields", "operations", "states", "state_machines"):
        filtered[key] = [
            item for item in index.get(key, [])
            if isinstance(item, dict) and item.get("source_file_id") in module_ids
        ]
    filtered["file_sha256"] = {
        key: value for key, value in index.get("file_sha256", {}).items()
        if key in module_ids
    }
    summary = dict(index.get("summary", {}))
    for key in ("pages", "blocks", "fields", "operations"):
        summary[key] = len(filtered[key])
    summary["files"] = len(module_ids)
    filtered["summary"] = summary
    return filtered, None


def _indexed_expected_entities(index: dict) -> list[dict]:
    pages_by_id = {item.get("id"): item for item in index.get("pages", []) if isinstance(item, dict)}
    blocks_by_id = {item.get("id"): item for item in index.get("blocks", []) if isinstance(item, dict)}
    expected = []
    for page in index.get("pages", []):
        expected.append({"type": "page", "name": page.get("name"), "page_name": None, "block_name": None, "attributes": page.get("attributes", {})})
        for block in page.get("blocks", []):
            expected.append({"type": "block", "name": block.get("name"), "page_name": page.get("name"), "block_name": None, "attributes": block.get("attributes", {})})
    for entity_type, key in (("field", "fields"), ("operation", "operations")):
        for item in index.get(key, []):
            page = pages_by_id.get(item.get("page_id"), {})
            block = blocks_by_id.get(item.get("block_id"), {})
            expected.append({
                "type": entity_type,
                "name": item.get("name"),
                "page_name": page.get("name"),
                "block_name": block.get("name"),
                "attributes": item.get("attributes", {}),
            })
    return [item for item in expected if item.get("name")]


def _indexed_entity_key(item: dict) -> tuple:
    return (item.get("type"), item.get("page_name"), item.get("block_name"), item.get("name"))


def _normalize_indexed_value(value) -> str:
    if value is None:
        return ""
    value = str(value).strip().strip("`")
    if value in {"", "—", "-", "无", "不适用", "N/A", "NA", "null", "None"}:
        return ""
    # 去掉括号注释（如“车牌号（列表列）”“车辆类型（筛选条件）”）和全部空白/标点，
    # 使同一字段在不同页面或列表/筛选语境下的名称可归一化比较。
    value = re.sub(r"[（(][^）)]*[）)]", "", value)
    return re.sub(r"[\s，,；;。、：:]+", "", value).lower()


def _compare_indexed_structure(index: dict, content: str, index_module) -> dict:
    expected = _indexed_expected_entities(index)
    if index_module and getattr(index_module, "_is_unsupported_format", None) and index_module._is_unsupported_format(index):
        return {
            "enabled": False,
            "expected_count": 0,
            "matched_count": 0,
            "missing": [],
            "absent": [],
            "hallucinated": [],
            "attribute_mismatch": [],
        }
    if not expected:
        # 没有可比对实体时不得报告“已启用、零预期”——那会让“对账通过”与“无法对账”不可区分。
        # 可达性边界：_indexed_expected_entities 把 blocks/fields/operations 都计入 expected，
        # 因此本分支只在“实体存在但名称全空”这类极窄场景到达；pages=0 而 fields/operations
        # 非空时 expected 非空、走下面的完整比对，那种页面层空转由 design_index.load_verified_index
        # 的 page_extraction_empty 拦截，不经过本分支。
        return {
            "enabled": False,
            "expected_count": 0,
            "matched_count": 0,
            "missing": [],
            "absent": [],
            "hallucinated": [],
            "attribute_mismatch": [],
            "diagnostics": index.get("diagnostics", []),
        }
    # 页面/字段只按“名称”做确定比较，不再要求字段具备页面和区块位置：
    # - absent：Design 字段名在 PRD 全文一次都没出现（确定性冲突，无需语义判断）；
    # - missing：名称出现过但没有形成取值口径（存在性候选，possible_omission）；
    # - hallucinated：PRD 页面标题/字段表名称不在 Design 索引名称集合中（确定性幻觉）。
    # Design 操作与 PRD 动作不做一对一名称匹配（动作组织由 LLM 按业务结果重组，属语义判断）。
    pages_expected = [item for item in expected if item["type"] == "page"]
    fields_expected = [item for item in expected if item["type"] == "field"]
    operations_expected = [item for item in expected if item["type"] == "operation"]
    expected_page_names = {_normalize_indexed_value(item["name"]) for item in pages_expected}
    expected_field_names = {_normalize_indexed_value(item["name"]) for item in fields_expected}
    known_field_names = {item["name"] for item in fields_expected if item.get("name")} | expected_field_names
    headings = parse_headings(content)
    tables = parse_tables_with_context(content, headings)
    prd_pages = extract_prd_pages(content, headings)
    prd_fields = extract_prd_fields(headings, tables, content, known_fields=known_field_names)
    prd_page_names = {_normalize_indexed_value(name) for name in prd_pages}
    prd_field_names = {_normalize_indexed_value(field["name"]) for field in prd_fields if field.get("name")}
    page_missing = [
        item for item in pages_expected
        if _normalize_indexed_value(item["name"]) not in prd_page_names
    ]
    # 字段缺失分两级：
    # - 字段名在整篇 PRD 里一次都没出现 = 确定性冲突（Design 已定义该字段，PRD 完全没提，无需语义判断）；
    # - 名字出现过但没有形成取值口径 = 可能遗漏（是否算交代需语义判断，交 spm-prd 自检与 Review 归因）。
    # 这样「字段口径整节删光」不会静默通过，同时不会因中文口径判据的启发式误差直接阻断合格稿。
    # 整页缺失时字段归属页本身已按页面级 missing 上报，字段不再重复计为 absent，避免同一缺陷两级计数。
    doc_text_normalized = _normalize_indexed_value(content)
    field_missing = []
    field_absent = []
    for item in fields_expected:
        norm_name = _normalize_indexed_value(item["name"])
        if norm_name in prd_field_names:
            continue
        page_name = item.get("page_name")
        if page_name and _normalize_indexed_value(page_name) not in prd_page_names:
            continue
        if norm_name and norm_name in doc_text_normalized:
            field_missing.append(item)
        else:
            field_absent.append(item)
    page_hallucinated = [
        {"type": "page", "name": name}
        for name in sorted(set(prd_pages))
        if _normalize_indexed_value(name) not in expected_page_names
    ]
    # 字段幻觉只判定“完全无法对应”的名称；命名变体（进场时间/入场时间、占用车辆车牌号/车牌号、
    # 服务区 ID/服务区ID 等）与索引名称共享 ≥2 字公共子串，归入语义判断，不直接判确定性幻觉。
    # 对象级字段表（无页面/区块位置）不再因缺少页面位置被判幻觉。
    field_hallucinated = []
    field_name_variants = []
    # D-2=A: 剥离通用后缀后再判定词干，其余未知字段归 deterministic_conflict 退出码 1
    expected_stems = {
        _strip_field_suffix(en): en for en in expected_field_names
        if len(_strip_field_suffix(en)) >= 2
    }
    for field in prd_fields:
        if not field.get("name"):
            continue
        norm_val = _normalize_indexed_value(field["name"])
        if norm_val in expected_field_names or norm_val.replace("/", "") in expected_field_names:
            continue
        prd_stem = _strip_field_suffix(norm_val)
        is_variant = False
        # 1. 词干精确匹配（如“分段起日”剥离后为“分段起”，与 Design“分段起”完全一致）
        if prd_stem and prd_stem in expected_stems:
            is_variant = True
        # 2. PRD 字段为 Design 复合字段的子串/简写（如“逐笔复核结果” in “逐笔复核结果与驳回理由”）
        elif any(norm_val in en or (len(prd_stem) >= 2 and prd_stem in en_stem) for en_stem, en in expected_stems.items()):
            is_variant = True

        if is_variant:
            field_name_variants.append({
                "type": "field", "name": field["name"], "issue": "name_variant",
                "note": "与 Design 索引字段名存在变体或包含关系，需语义判断是否为同一字段",
            })
        else:
            field_hallucinated.append({"type": "field", "name": field["name"]})

    # 新格式的明确属性（来源/必填/展示条件）分散在页面上下文中，对象级字段表无法可靠逐字比较，
    # 一律归语义判断；旧格式项目的属性冲突由 legacy compare_field_attributes 负责。
    attribute_mismatch = []
    return {
        "enabled": bool(expected),
        "expected_count": len(pages_expected) + len(fields_expected) + len(operations_expected),
        "matched_count": len(expected) - len(page_missing) - len(field_missing) - len(field_absent),
        "missing": page_missing + field_missing,
        "absent": field_absent,
        "hallucinated": page_hallucinated + field_hallucinated,
        "attribute_mismatch": attribute_mismatch,
        "field_name_variants": field_name_variants,
        "operations": {
            "expected_count": len(operations_expected),
            "matched_count": 0,
            "note": "Design 操作与 PRD 动作不做一对一名称匹配：动作是否完整承接需语义判断，由生成回读与 Review 负责。",
        },
    }


def find_page_body_landing_issues(content: str, headings: list, expected_page_names: list) -> dict:
    """检查 Design 页面是否在模块下形成页面节标题落点。

    页面正文中出现页面名不能替代页面标题；正文只在“合并/并入”说明中
    提及目标页面时，交给 Review 判断是否属于有意的页面合并。
    """
    page_headings = _page_section_headings(headings)
    if not page_headings:
        return {
            "body_omissions": [],
            "page_merges": [],
            "not_evaluated": True,
            "reason": "未找到模块下的页面节标题，页面正文落点未检查。",
        }
    body_lines = content.split("\n")
    normalize = _normalize_indexed_value
    heading_page_names = {
        normalize(strip_heading_number(heading["title"])) for heading in page_headings
    }

    body_omissions = []
    page_merges = []
    seen = set()
    merge_words = ("合并", "并入")
    for name in expected_page_names:
        norm = normalize(name)
        if not norm or norm in seen:
            continue
        seen.add(norm)
        if norm in heading_page_names:
            continue
        merged_lines = [
            line for line in body_lines
            if norm in normalize(line) and any(word in line for word in merge_words)
        ]
        if merged_lines:
            page_merges.append({
                "type": "page",
                "name": name,
                "issue": "page_merged",
                "note": "页面在模块下与另一页面合并或并入，交 Review 判断合并是否丢失业务结果",
            })
            continue
        body_omissions.append({
            "type": "page",
            "name": name,
            "issue": "page_body_omission",
            "note": "页面未在模块下形成页面节标题，交 Review 判断是否漏页或需补正文",
        })
    return {"body_omissions": body_omissions, "page_merges": page_merges, "not_evaluated": False}


# ── 主入口 ────────────────────────────────────────────────────

def _load_design_entities_from_md(project_root: Path, module_name: str | None = None):
    """ShitPM: 从设计集清单列出的正式 Design 文件提取实体（不依赖 metadata）。

    --module 指定时只读取该模块及其依赖闭包对应的 Design 文件；
    未指定时读取全部正式 Design 文件。复用 stage-prep.py 的
    generate_design_metadata 函数。返回 (design_data, error_message)。
    """
    manifest, files, error = load_design_manifest(project_root)
    if error:
        return None, error
    selected = list(files)
    if module_name and selected:
        # 按 --module 过滤：模块文件自身 + 其 depends_on 闭包
        module_ids = {e["id"] for e in selected if e.get("module") == module_name}
        if not module_ids:
            return None, f"设计集清单中没有模块: {module_name}"
        ordered, missing = load_sibling("design-set.py", "design_set").closure_ids(manifest, sorted(module_ids))
        selected = [e for e in selected if e.get("id") in set(ordered)]
    parts = []
    for entry in selected:
        rel = entry.get("path")
        if not isinstance(rel, str):
            continue
        path = (project_root / "output" / "design" / rel).resolve()
        if not path.is_file():
            continue
        parts.append(f"\n<!-- 来源文件: {entry.get('id')} {rel} -->\n")
        parts.append(path.read_text(encoding="utf-8-sig"))
    if not parts:
        return None, "设计集清单列出的正式 Design 文件均不存在"
    try:
        content = "\n".join(parts)
        data = load_sibling("stage-prep.py", "stage_prep").generate_design_metadata(content, "design", project_root)
        return data, None
    except Exception as e:
        return None, f"从 Design 文件解析实体失败: {e}"


def _read_design_set_text(project_root: Path) -> str:
    """读取设计集清单列出的全部正式 Design 文件并拼接（带来源注释）。"""
    manifest, _, _ = load_design_manifest(project_root)
    if manifest is None:
        raise FileNotFoundError("设计集清单不存在或无法解析")
    parts = []
    for entry in manifest.get("files", []):
        rel = entry.get("path")
        if not isinstance(rel, str):
            continue
        path = (project_root / "output" / "design" / rel).resolve()
        if not path.is_file():
            continue
        parts.append(f"\n<!-- 来源文件: {entry.get('id')} {rel} -->\n")
        parts.append(path.read_text(encoding="utf-8-sig"))
    return "\n".join(parts)


def _extract_legacy_design_states(project_root: Path, module_name: str | None = None) -> tuple[list[dict], str]:
    """旧版状态提取辅助：供 --legacy 显式回退或历史单体 design 路径调用。"""
    data, _ = _load_design_entities_from_md(project_root, module_name)
    states = (data.get("states", []) or []) if data else []
    state_source = "legacy"
    if not states:
        try:
            design_content = _read_design_set_text(project_root)
            design_headings = parse_headings(design_content)
            design_tables = parse_tables_with_context(design_content, design_headings)
            design_state_names = extract_prd_states(design_content, design_headings, design_tables)
            states = [{"title": name, "id": name} for name in design_state_names]
            state_source = "legacy-prd-extractor" if states else "empty"
        except Exception:
            states = []
            state_source = "empty"
    return states, state_source


def _resolve_prd_input(project_root: Path, args) -> tuple[str, list, list, str | None, bool]:
    """管线阶段 1：解析 PRD 输入文本与模块范围。"""
    manifest_path = project_root / "output" / "design" / "设计集清单.json"
    is_explicit_legacy = args.legacy or not manifest_path.exists()

    if not sys.stdin.isatty():
        content = sys.stdin.read()
    else:
        prd_path = project_root / "output" / "prd" / "prd.md"
        if not prd_path.exists():
            if args.allow_no_prd:
                print(json.dumps({
                    "skipped": True,
                    "reason": "PRD 不存在（Prototype-only 项目），跳过 PRD 一致性检查",
                    "project_type": "prototype-only",
                    "exit_reason": "skipped",
                }, ensure_ascii=False, indent=2))
                sys.exit(0)
            print(json.dumps({"error": f"prd.md not found: {prd_path}"}, ensure_ascii=False))
            sys.exit(2)
        with open(prd_path, encoding="utf-8") as f:
            content = f.read()

    initial_headings = parse_headings(content)
    module_ranges = _find_prd_module_ranges(initial_headings)
    module_scope_error = None
    if args.module:
        scoped_content, _matched_module, module_scope_error = _scope_prd_to_module(
            content, initial_headings, args.module
        )
        if module_scope_error is None:
            content = scoped_content
    elif not is_explicit_legacy and len(module_ranges) > 1:
        module_scope_error = "PRD 含多个模块，请使用 --module 指定目标模块"

    headings = parse_headings(content)
    return content, headings, module_ranges, module_scope_error, is_explicit_legacy


def _resolve_design_input(project_root: Path, args, is_explicit_legacy: bool, module_scope_error: str | None, content: str) -> dict:
    """管线阶段 2：解析 Design 事实源与页面结构评估。"""
    manifest_error = None
    if not is_explicit_legacy:
        manifest, files, manifest_error = load_design_manifest(project_root)

    design_index = None
    design_index_from_file = False
    design_facts = None
    design_data = None
    structure_source = "none"

    if not is_explicit_legacy and not manifest_error:
        df, scope_err, design_index_module, index_err, design_index_from_file = load_indexed_design_facts(project_root, args.module)
        if index_err and not is_explicit_legacy:
            print(json.dumps({
                "evaluation_status": "blocked",
                "exit_reason": "deterministic_conflict",
                "error": f"Design 索引失效或缺失: {index_err}",
                "classification": {
                    "deterministic_conflicts": [f"Design 索引失效或缺失: {index_err}"],
                    "needs_semantic_judgment": [],
                    "possible_omissions": [],
                },
                "summary": {
                    "total_missing": 0,
                    "total_hallucinated": 0,
                    "total_attribute_mismatch": 0,
                    "total_deterministic_attribute_mismatch": 0,
                    "total_internal_field_issues": 0,
                    "total_permission_inversions": 0,
                    "has_hallucination": False,
                    "has_missing": False,
                    "has_attribute_mismatch": False,
                },
            }, ensure_ascii=False, indent=2))
            sys.exit(1)

        design_index = df["raw_index"] if df else None
        if design_index and getattr(design_index_module, "_is_unsupported_format", None) and design_index_module._is_unsupported_format(design_index):
            struct_eval = {
                "status": "not_evaluated",
                "message": "Design 为旧版未结构化格式，主路径只消费标准四级页面/五级区块/六级字段与操作。若需对旧版执行兼容诊断，请显式传入 --legacy 参数。",
                "found": [],
                "object_unit_slots": [],
                "object_units": [],
                "missing": [],
            }
            print(json.dumps({
                "evaluation_status": "not_evaluated",
                "exit_reason": "not_evaluated",
                "structure_evaluation": struct_eval,
                "message": struct_eval["message"],
                "source": {
                    "design": "output/design/设计集清单.json (design set manifest)",
                    "prd": "output/prd/prd.md",
                    "structure_source": "unsupported-format",
                    "design_index_used": False,
                    "design_state_source": "none",
                    "design_permission_source": "none",
                },
                "classification": {
                    "deterministic_conflicts": {"fields": [], "pages": [], "states": [], "count": 0},
                    "possible_omissions": {"fields": [], "pages": [], "states": [], "count": 0},
                    "needs_semantic_judgment": {"attribute_mismatches": [], "page_merges": [], "count": 0},
                },
                "summary": {
                    "check_status": "not_evaluated",
                    "total_missing": 0,
                    "total_hallucinated": 0,
                    "total_attribute_mismatch": 0,
                    "total_deterministic_attribute_mismatch": 0,
                    "total_internal_field_issues": 0,
                    "total_permission_inversions": 0,
                    "has_hallucination": False,
                    "has_missing": False,
                    "has_attribute_mismatch": False,
                },
            }, ensure_ascii=False, indent=2))
            sys.exit(0)
        else:
            if module_scope_error:
                indexed_result = {
                    "enabled": False, "expected_count": 0, "matched_count": 0,
                    "missing": [], "hallucinated": [], "attribute_mismatch": [],
                }
                indexed_active = False
                structure_source = "module-scope"
            else:
                indexed_result = _compare_indexed_structure(design_index, content, design_index_module)
                indexed_active = indexed_result["enabled"]
                structure_source = "design-index"
                design_facts = df
    else:
        indexed_result = {"enabled": False, "expected_count": 0, "matched_count": 0,
                          "missing": [], "hallucinated": [], "attribute_mismatch": []}
        indexed_active = False
        design_data, err = _load_design_entities_from_md(project_root, args.module)
        if design_data is None:
            print(json.dumps({"error": err or "无法加载 design 实体"}, ensure_ascii=False))
            sys.exit(2)
        structure_source = "legacy-stage-prep"

    headings = parse_headings(content)
    tables_for_structure = parse_tables_with_context(content, headings)
    if module_scope_error:
        structure_evaluation = {
            "status": "not_evaluated",
            "message": "未检查：无法唯一定位目标 PRD 模块，未执行确定性比对，不得视为通过。",
            "reason": module_scope_error,
            "found": [],
            "missing": [],
        }
    else:
        structure_evaluation = evaluate_prd_page_structure(headings, tables_for_structure, content)

    if structure_evaluation["status"] != "evaluated":
        source = {
            "design": "output/design/设计集清单.json (design set manifest)" if not is_explicit_legacy else "legacy design files",
            "prd": "output/prd/prd.md (human-readable)",
            "structure_source": structure_source,
            "design_index_used": indexed_active,
            "design_state_source": "not_loaded",
            "design_permission_source": "not_loaded",
        }
        if structure_evaluation["status"] == "blocked":
            report = build_structure_not_evaluated_report(structure_evaluation, source, indexed_result)
            report["evaluation_status"] = "blocked"
            report["summary"]["check_status"] = "blocked"
            report["summary"]["note"] = "结构未通过：缺少必留锚点或旧结构；修复标题与表格后重新运行。"
            report["exit_reason"] = "deterministic_conflict"
            print(json.dumps(report, ensure_ascii=False, indent=2))
            sys.exit(1)
        print(json.dumps(
            build_structure_not_evaluated_report(structure_evaluation, source, indexed_result),
            ensure_ascii=False,
            indent=2,
        ))
        sys.exit(0)

    return {
        "indexed_active": indexed_active,
        "structure_source": structure_source,
        "design_facts": design_facts,
        "design_data": design_data,
        "indexed_result": indexed_result,
        "structure_evaluation": structure_evaluation,
        "design_index": design_index,
        "design_index_from_file": design_index_from_file,
        "headings": headings,
    }


def _perform_consistency_comparison(
    project_root: Path,
    content: str,
    headings: list,
    args,
    design_ctx: dict,
) -> dict:
    """管线阶段 3：执行字段、页面、状态、权限四类确定性事实比对。"""
    indexed_active = design_ctx["indexed_active"]
    design_facts = design_ctx["design_facts"]
    design_data = design_ctx["design_data"]
    design_index = design_ctx["design_index"]
    indexed_result = design_ctx["indexed_result"]

    if indexed_active and design_facts:
        design_states = design_facts["states"]
        design_state_source = "design-index" if design_states else "design-index-empty"
        design_permissions = design_facts["permissions"]
        design_permission_source = "design-index"
        design_fields = []
        design_pages = []
        design_modules_raw = []
        design_non_page_fields = []
        field_title_to_id = {}
        page_title_to_id = {}
        design_field_objects = []
        expected_page_names = design_facts["expected_page_names"]
        design_deliverable_states = design_facts["deliverable_states"]
    else:
        design_states, design_state_source = _extract_legacy_design_states(project_root, args.module)
        design_permissions = (design_data.get("permissions", []) if design_data else []) or []
        design_permission_source = "legacy" if design_permissions else "legacy-empty"
        design_fields = (design_data.get("fields", []) if design_data else []) or []
        design_pages = (design_data.get("pages", []) if design_data else []) or []
        design_modules_raw = (design_data.get("modules", []) if design_data else []) or []
        design_non_page_fields = (design_data.get("non_page_fields", []) if design_data else []) or []
        field_title_to_id = {f["title"]: f.get("id", f["title"]) for f in design_fields if isinstance(f, dict) and "title" in f}
        page_title_to_id = {p["title"]: p.get("id", p["title"]) for p in design_pages if isinstance(p, dict) and "title" in p}
        design_field_objects = _design_field_objects(project_root, design_fields)
        expected_page_names = [p["title"] for p in design_pages if isinstance(p, dict) and p.get("title")]
        design_deliverable_states = []
        seen_states = set()
        for state in design_states:
            if not isinstance(state, dict) or not state.get("title"):
                continue
            if state["title"] in NON_CONCRETE_STATE_NAMES:
                continue
            for token in _split_state_tokens(state["title"]):
                if token and token not in seen_states:
                    seen_states.add(token)
                    design_deliverable_states.append(token)

    page_landing = find_page_body_landing_issues(content, headings, expected_page_names)
    state_title_to_id = {t: t for t in design_deliverable_states}

    tables = parse_tables_with_context(content, headings)
    prd_fields = extract_prd_fields(headings, tables, content)
    prd_pages = extract_prd_pages(content, headings)
    prd_states = extract_prd_states(content, headings, tables)
    prd_prose_states = extract_prd_prose_states(content, headings)
    prd_perm_pages = extract_prd_permission_pages(headings, tables, content)
    prd_perm_caps = extract_prd_permission_capabilities(headings, tables)

    if indexed_active:
        field_result = {
            "missing": [], "hallucinated": [], "attribute_mismatch": [],
            "enum_mismatch": [], "deterministic_attribute_mismatch": [],
            "internal_field_issues": [], "merged_split_unmatched": [], "merged_attr_skipped": 0,
        }
        page_result = {"missing": [], "hallucinated": [], "matched_count": len(prd_pages)}
    else:
        field_result = _compare_field_sets(
            design_fields, prd_fields, field_title_to_id, fuzzy_field_match,
            design_context_titles=_design_context_titles(project_root),
        )
        attr_result = compare_field_attributes(
            design_fields, prd_fields, field_title_to_id, fuzzy_field_match,
            design_field_objects=design_field_objects,
        )
        field_result["attribute_mismatch"] = attr_result["mismatches"]
        field_result["merged_attr_skipped"] = attr_result["merged_attr_skipped"]
        field_result["enum_mismatch"] = [
            item for item in field_result["attribute_mismatch"]
            if item.get("deterministic") and (item.get("enum_missing") or item.get("enum_hallucinated"))
        ]
        field_result["deterministic_attribute_mismatch"] = [
            item for item in field_result["attribute_mismatch"] if item.get("deterministic")
        ]
        field_result["internal_field_issues"] = compare_internal_field_delivery(
            design_non_page_fields, prd_fields, field_title_to_id, fuzzy_field_match,
        )
        page_result = compare_entities(
            [p["title"] for p in design_pages if isinstance(p, dict)],
            prd_pages, page_title_to_id, fuzzy_page_match,
        )

    if not design_deliverable_states:
        state_result = {"missing": [], "hallucinated": [], "matched_count": 0, "not_evaluated": True}
        state_via_enum = []
        state_via_process = []
        state_via_prose = []
        prose_unmatched = []
    else:
        state_result = compare_entities(
            design_deliverable_states,
            prd_states, state_title_to_id, fuzzy_state_match,
        )
        known_global_states = design_facts.get("global_state_names") if (indexed_active and design_facts) else set()
        if known_global_states and state_result.get("hallucinated"):
            state_result["hallucinated"] = [
                name for name in state_result["hallucinated"] if name not in known_global_states
            ]
    if design_deliverable_states:
        prd_enum_states = extract_prd_state_enum_values(tables)
        if indexed_active and design_facts:
            design_enum_state_values = design_facts["state_enum_values"]
        else:
            design_enum_state_values = _design_enum_state_values(project_root)

        state_result["missing"] = [s for s in state_result["missing"] if s not in prd_enum_states]
        state_via_enum = []
        state_via_process = []
        kept_hallucinated = []
        for s in state_result["hallucinated"]:
            if s in design_enum_state_values:
                state_via_enum.append({
                    "state": s,
                    "issue": "design_enum_state",
                    "note": "PRD 以状态机/状态表表达 Design 数据字典枚举，需人工确认表达口径",
                })
            elif s in PROCESS_OR_DISPLAY_STATE_MARKERS:
                state_via_process.append({
                    "state": s,
                    "issue": "process_or_display_state",
                    "note": "页面展示/请求过程状态，不判为业务状态幻觉；只在 Design 定义为业务状态时再人工核对",
                })
            else:
                kept_hallucinated.append(s)
        state_result["hallucinated"] = kept_hallucinated
        state_result["state_via_enum"] = state_via_enum
        state_result["state_via_process"] = state_via_process
        state_result["state_via_prose"] = []
        state_result["prd_prose_state_unmatched"] = []
    else:
        pass

    perm_result = compare_permission_pages(design_permissions, prd_perm_pages)
    prd_perm_pairs = extract_prd_permission_role_pairs(headings, tables, content)
    perm_pair_result = compare_permission_role_pairs(design_permissions, prd_perm_pairs)
    permission_inversions = compare_permission_polarity(design_permissions, prd_perm_pairs)

    design_roles = sorted({p["role"] for p in design_permissions if isinstance(p, dict) and p.get("role")})
    prd_roles = extract_prd_roles(headings, tables, content)
    role_title_to_id = {r: r for r in design_roles}
    role_result = compare_entities(design_roles, prd_roles, role_title_to_id, None)
    # 通配角色：`全部适用角色` 等固定集合在比对期覆盖同侧全部具体角色，不产生假 missing/hallucinated。
    if any(role in WILDCARD_ROLES for role in design_roles) or any(role in WILDCARD_ROLES for role in prd_roles):
        role_result["missing"] = []
        role_result["hallucinated"] = []
        role_result["matched_count"] = max(role_result["matched_count"], min(len(design_roles), len(prd_roles)))
    # Design 侧角色清单为空时（旧结构或其他提取失败）无从比对，只能标未评估：
    # PRD 里的每个角色都会被当成幻觉，那不是发现，是缺少对照。
    if not design_roles:
        role_result = {
            "missing": [],
            "hallucinated": [],
            "matched_count": 0,
            "not_evaluated": True,
            "note": "Design 未提取到角色清单，角色级比对未评估。",
        }

    prd_modules = extract_prd_modules(headings, content)
    module_result = {"missing": [], "hallucinated": [], "matched_count": len(prd_modules), "semantic_only": True}
    has_design_states = bool(design_deliverable_states)
    has_prd_states = bool(prd_states)

    if not has_design_states:
        state_evaluation = {
            "status": "not_evaluated",
            "message": f"Design 侧未声明明确状态机（来源：{design_state_source}），无需状态机比对，状态一致性由 Review 语义核对。",
            "note": "未评估不等于通过；若业务包含状态流转，请在 Design 中声明状态机或由 Review 确认。",
        }
    elif not has_prd_states:
        state_evaluation = {
            "status": "cannot_extract",
            "message": "状态无法从当前正文提取，需人工验收",
            "note": "解析结果为空不代表状态一致；不得将状态缺失视为通过。",
        }
    else:
        state_evaluation = {"status": "extracted", "message": "状态已从 PRD 正文提取，仍需人工核对状态集合与流转是否与 Design 一致。"}

    if not has_prd_states and has_design_states:
        state_result["not_evaluated"] = True
        state_result["matched_count"] = 0
        state_result["missing"] = []
        state_result["hallucinated"] = []
        # Design 声明了状态机，PRD 却提取不到任何状态：状态迁移表是必写结构（首列须为「状态」），
        # 不能降级为「未评估」静默通过，否则再出现一轮「状态只画在流程图里」也不会被发现。
        states_absent = [{
            "type": "states",
            "expected_count": len(design_states),
            "note": "Design 声明状态机，但 PRD 未提取到任何状态；核心状态流转表首列必须是「状态」，且不能只画进流程图。",
        }]
    else:
        states_absent = []

    return {
        "field_result": field_result,
        "page_result": page_result,
        "state_result": state_result,
        "states_absent": states_absent,
        "perm_result": perm_result,
        "perm_page_result": perm_result,
        "prd_perm_pairs": prd_perm_pairs,
        "prd_roles": prd_roles,
        "perm_pair_result": perm_pair_result,
        "permission_inversions": permission_inversions,
        "role_result": role_result,
        "module_result": module_result,
        "page_landing": page_landing,
        "state_evaluation": state_evaluation,
        "design_states": design_states,
        "design_state_source": design_state_source,
        "design_permissions": design_permissions,
        "design_permission_source": design_permission_source,
        "prd_fields": prd_fields,
        "prd_pages": prd_pages,
        "prd_states": prd_states,
        "prd_prose_states": prd_prose_states,
        "prd_perm_pages": prd_perm_pages,
        "prd_perm_caps": prd_perm_caps,
        "tables": tables,
    }


def _assemble_and_output_report(
    project_root: Path,
    args,
    design_ctx: dict,
    comp: dict,
    is_explicit_legacy: bool,
) -> int:
    """管线阶段 4：组装分类结果、summary 并输出报告返回退出码。"""
    indexed_active = design_ctx["indexed_active"]
    structure_source = design_ctx["structure_source"]
    design_index = design_ctx["design_index"]
    indexed_result = design_ctx["indexed_result"]
    structure_evaluation = design_ctx["structure_evaluation"]

    field_result = comp["field_result"]
    page_result = comp["page_result"]
    state_result = comp["state_result"]
    perm_page_result = comp["perm_page_result"]
    perm_pair_result = comp["perm_pair_result"]
    permission_inversions = comp["permission_inversions"]
    role_result = comp["role_result"]
    module_result = comp["module_result"]
    page_landing = comp["page_landing"]
    state_evaluation = comp["state_evaluation"]
    design_state_source = comp["design_state_source"]
    design_permission_source = comp["design_permission_source"]
    design_permissions = comp["design_permissions"]
    prd_fields = comp["prd_fields"]
    prd_pages = comp["prd_pages"]
    prd_states = comp["prd_states"]
    prd_prose_states = comp["prd_prose_states"]
    prd_perm_pages = comp["prd_perm_pages"]
    prd_perm_pairs = comp["prd_perm_pairs"]
    prd_perm_caps = comp["prd_perm_caps"]
    prd_roles = comp["prd_roles"]
    tables = comp["tables"]

    headings = design_ctx["headings"]
    design_roles = sorted({p["role"] for p in design_permissions if isinstance(p, dict) and p.get("role")})

    design_has_perms = bool(design_permissions and any(isinstance(p, dict) and (p.get("page") or p.get("role")) for p in design_permissions))
    prd_has_page_semantic = bool(
        prd_perm_pages
        or any(isinstance(p, dict) and p.get("source", "page") == "page" for p in prd_perm_pairs)
    )
    prd_has_perms = bool(prd_perm_pages or prd_perm_pairs or prd_roles)
    both_sides_extracted = design_has_perms and prd_has_page_semantic

    if both_sides_extracted:
        permission_evaluation = {
            "status": "extracted",
            "message": "PRD 采用页面/操作级权限表，与 Design 权限同构，已完成确定性比对。",
        }
        perm_result = perm_page_result
    else:
        perm_result = {"missing": [], "hallucinated": [], "matched_count": 0, "not_evaluated": True}
        perm_pair_result = {"missing": [], "hallucinated": [], "matched_count": 0, "not_evaluated": True}
        # role_result 不随页面级权限一起置空：它只取决于 `角色权限` 表提取结果与 Design
        # 角色清单。页面导语提不到角色时仍必须能抓到表里编造的角色，否则反幻觉随可读性
        # 改造一起静默失效（`:test` 构造用例要求此路径仍 exit 1）。
        permission_inversions = []
        if design_has_perms and not prd_has_perms:
            permission_evaluation = {
                "status": "cannot_extract",
                "message": "权限事实无法提取或任意一侧未声明，需人工验收",
                "note": "解析结果为空不代表权限一致；不得将权限缺失视为通过。",
            }
        else:
            permission_evaluation = {
                "status": "not_evaluated",
                "message": "PRD 以「角色 × 业务能力」矩阵或自然语言表达权限，与 Design 的「页面/操作 × 角色」不是同一 ID 空间，不做页面级确定性比对；两侧事实见 permission_facts，由 AI 逐模块核对。",
                "note": "未评估不等于通过：须用 permission_facts 的 Design 角色清单与 PRD 角色权限表逐模块比对。",
            }

    permission_facts = {
        "design_source": design_permission_source,
        "state_source": design_state_source,
        "comparable": both_sides_extracted,
        "design_page_role_pairs": len(design_permissions),
        "design_roles": sorted(design_roles),
        "design_suspicious_roles": [r for r in design_roles if _ROLE_SUSPICIOUS_PATTERN.search(r)],
        "design_index_stats": _design_permission_source_stats(design_index) if indexed_active else None,
        "prd_permission_pages": sorted(prd_perm_pages),
        "prd_permission_capabilities": prd_perm_caps,
        "prd_roles": sorted(prd_roles),
        "note": "Permission facts from both sides, for AI/manual module-by-module verification; deterministic page-level comparison only runs when both sides are page-semantic.",
    }

    needs_semantic_judgment_items = [
        item for item in field_result["attribute_mismatch"] if not item.get("deterministic")
    ]
    needs_semantic_judgment_items.extend(field_result.get("merged_split_unmatched", []))
    needs_semantic_judgment_items.extend(state_result.get("state_via_enum", []))
    needs_semantic_judgment_items.extend(state_result.get("state_via_process", []))
    needs_semantic_judgment_items.extend(state_result.get("state_via_prose", []))
    needs_semantic_judgment_items.extend(state_result.get("prd_prose_state_unmatched", []))
    needs_semantic_judgment_items.extend(indexed_result.get("field_name_variants", []))
    if indexed_result.get("operations") and indexed_result["operations"].get("expected_count", 0) > 0:
        needs_semantic_judgment_items.append({
            "issue": "operations_semantic",
            "note": indexed_result["operations"]["note"],
            "expected_count": indexed_result["operations"].get("expected_count"),
        })
    needs_semantic_judgment_count = len(needs_semantic_judgment_items) + len(page_landing["page_merges"])
    total_deterministic_attribute_mismatch = len(field_result["deterministic_attribute_mismatch"]) + len(indexed_result["attribute_mismatch"])
    total_attribute_mismatch = total_deterministic_attribute_mismatch + needs_semantic_judgment_count
    total_internal_field_issues = len(field_result["internal_field_issues"])
    total_permission_inversions = len(permission_inversions)

    deterministic_conflicts_count = (
        len(field_result["hallucinated"])
        + len(page_result["hallucinated"])
        + len(indexed_result["hallucinated"])
        + len(state_result["hallucinated"])
        + len(perm_result["hallucinated"])
        + len(perm_pair_result["hallucinated"])
        + len(role_result["hallucinated"])
        + len(module_result["hallucinated"])
        + total_deterministic_attribute_mismatch
        + total_internal_field_issues
        + total_permission_inversions
    )

    possible_omissions_count = (
        len(field_result["missing"])
        + len(page_result["missing"])
        + len(indexed_result["missing"])
        + len(state_result["missing"])
        + len(perm_result["missing"])
        + len(perm_pair_result["missing"])
        + len(role_result["missing"])
        + len(module_result["missing"])
        + len(page_landing["body_omissions"])
    )

    indexed_field_hallucinated = [item for item in indexed_result["hallucinated"] if isinstance(item, dict) and item.get("type") == "field"]
    indexed_page_hallucinated = [item for item in indexed_result["hallucinated"] if isinstance(item, dict) and item.get("type") == "page"]
    indexed_field_missing = [item for item in indexed_result["missing"] if isinstance(item, dict) and item.get("type") == "field"]
    indexed_page_missing = [item for item in indexed_result["missing"] if isinstance(item, dict) and item.get("type") == "page"]
    indexed_field_absent = indexed_result.get("absent", [])
    states_absent = comp.get("states_absent", [])

    # Design 已定义字段在 PRD 全文一次都没出现，属于确定性缺失，计入 deterministic_conflicts。
    deterministic_conflicts_count += len(indexed_field_absent) + len(states_absent)

    classification = {
        "deterministic_conflicts": {
            "fields": field_result["hallucinated"] + indexed_field_hallucinated,
            "field_absent": indexed_field_absent,
            "states_absent": states_absent,
            "field_enums": field_result["enum_mismatch"],
            "field_attributes": field_result["deterministic_attribute_mismatch"],
            "internal_fields": field_result["internal_field_issues"],
            "permission_inversions": permission_inversions,
            "pages": page_result["hallucinated"] + indexed_page_hallucinated,
            "states": state_result["hallucinated"],
            "permission_pages": perm_result["hallucinated"],
            "permission_role_pairs": perm_pair_result["hallucinated"],
            "roles": role_result["hallucinated"],
            "modules": module_result["hallucinated"],
            "design_index": indexed_result["hallucinated"] + indexed_result["attribute_mismatch"],
            "count": deterministic_conflicts_count,
        },
        "possible_omissions": {
            "fields": field_result["missing"] + indexed_field_missing,
            "pages": page_result["missing"] + indexed_page_missing,
            "states": state_result["missing"],
            "permission_pages": perm_result["missing"],
            "permission_role_pairs": perm_pair_result["missing"],
            "roles": role_result["missing"],
            "modules": module_result["missing"],
            "design_index": indexed_result["missing"],
            "page_body": page_landing["body_omissions"],
            "count": possible_omissions_count,
        },
        "needs_semantic_judgment": {
            "attribute_mismatches": needs_semantic_judgment_items,
            "page_merges": page_landing["page_merges"],
            "count": needs_semantic_judgment_count,
            "hint": "字段类型等价性、同名字段对象归属、合并字段拆分碎片和状态枚举表达口径仍需语义判断；明确属性缺失和差异已归入确定性冲突。",
        },
    }

    total_missing = possible_omissions_count
    total_hallucinated = deterministic_conflicts_count
    has_hallucination = deterministic_conflicts_count > 0
    has_missing = possible_omissions_count > 0
    has_attribute_mismatch = total_attribute_mismatch > 0

    if has_hallucination:
        exit_reason = "deterministic_conflict"
    elif has_missing:
        exit_reason = "possible_omission"
    elif has_attribute_mismatch:
        exit_reason = "needs_semantic_judgment"
    else:
        exit_reason = "ok"

    summary = {
        "check_status": "evaluated",
        "total_missing": total_missing,
        "total_hallucinated": total_hallucinated,
        "total_field_absent": len(indexed_field_absent),
        "total_attribute_mismatch": total_attribute_mismatch,
        "total_deterministic_attribute_mismatch": total_deterministic_attribute_mismatch,
        "total_internal_field_issues": total_internal_field_issues,
        "total_permission_inversions": total_permission_inversions,
        "has_hallucination": has_hallucination,
        "has_missing": has_missing,
        "has_attribute_mismatch": has_attribute_mismatch,
    }

    report = {
        "evaluation_status": "evaluated",
        "structure_evaluation": structure_evaluation,
        "source": {
            "design": "output/design/设计集清单.json (design set manifest)" if not is_explicit_legacy else "legacy design files",
            "prd": "output/prd/prd.md (human-readable)",
            "structure_source": structure_source,
            "design_index_used": indexed_active,
            "design_state_source": design_state_source,
            "design_permission_source": design_permission_source,
        },
        "extracted": {
            "prd_fields_count": len(prd_fields),
            "prd_pages_count": len(prd_pages),
            "prd_states_count": len(prd_states),
            "prd_prose_states_count": len(prd_prose_states),
            "prd_permission_pages_count": len(prd_perm_pages),
            "prd_permission_role_pairs_count": len(prd_perm_pairs),
            "prd_roles_count": len(permission_facts["prd_roles"]),
            "prd_modules_count": module_result["matched_count"],
        },
        "fields": field_result,
        "pages": page_result,
        "states": state_result,
        "state_evaluation": state_evaluation,
        "permissions": perm_result,
        "permission_role_pairs": perm_pair_result,
        "permission_inversions": permission_inversions,
        "permission_evaluation": permission_evaluation,
        "permission_facts": permission_facts,
        "roles": role_result,
        "modules": module_result,
        "design_index": {
            "used": indexed_active,
            "from_file": design_ctx.get("design_index_from_file", False),
            "path": ".workflow/runtime/context/design/index/design-index.json" if indexed_active else None,
            "structure": indexed_result,
            "error": None,
        },
        "classification": classification,
        "summary": summary,
        "exit_reason": exit_reason,
    }

    print(json.dumps(report, ensure_ascii=False, indent=2))
    if exit_reason == "deterministic_conflict":
        return 1
    return 0

def main() -> int:
    parser = argparse.ArgumentParser(description="PRD 与 design 确定性结构对比（ShitPM: 直接读人读稿，多模板兼容）")
    parser.add_argument("--project-root", default=".", help="项目根目录")
    parser.add_argument("--module", default=None, help="只按该业务模块的 Design 依据运行")
    parser.add_argument("--allow-no-prd", action="store_true", help="Prototype-only 项目无 PRD 时返回 skipped，退出码 0，不阻塞 Fix")
    parser.add_argument("--legacy", action="store_true", help="显式使用旧版提取路径（用于历史项目兼容与诊断）")
    args = parser.parse_args()

    project_root = Path(args.project_root).resolve()
    content, headings, module_ranges, module_scope_error, is_explicit_legacy = _resolve_prd_input(project_root, args)
    design_ctx = _resolve_design_input(project_root, args, is_explicit_legacy, module_scope_error, content)
    comparison = _perform_consistency_comparison(project_root, content, headings, args, design_ctx)
    return _assemble_and_output_report(project_root, args, design_ctx, comparison, is_explicit_legacy)

if __name__ == '__main__':
    sys.exit(main())
