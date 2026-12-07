"""shared_md.py — Markdown 解析、模糊匹配、常量 共用模块

设计原则：只放被多个脚本重复实现的函数和常量。
"""

import json
import re
import importlib.util
import hashlib
from pathlib import Path


# ── 同目录脚本加载 ────────────────────────────────────────────

def load_sibling(filename: str, alias: str):
    """加载同目录下的脚本模块（文件名含连字符时无法用普通 import）。"""
    path = Path(__file__).with_name(filename)
    spec = importlib.util.spec_from_file_location(alias, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_design_manifest(project_root):
    """加载设计集清单 → (manifest_dict, files_list, error_message_or_None)。"""
    path = Path(project_root) / "output" / "design" / "设计集清单.json"
    if not path.is_file():
        return None, None, f"设计集清单不存在: {path}"
    try:
        manifest = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return None, None, f"设计集清单无法解析: {path}: {exc}"
    if not isinstance(manifest, dict) or not isinstance(manifest.get("files"), list) or not manifest["files"]:
        return None, None, f"设计集清单缺少有效的 files 数组: {path}"
    return manifest, manifest["files"], None


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path):
    return sha256_text(Path(path).read_text(encoding="utf-8-sig"))


def heading_scope_end(headings, index, total_lines):
    """当前标题的作用域到下一个同级或更高级标题为止。"""
    current = headings[index]
    for next_heading in headings[index + 1:]:
        if next_heading["level"] <= current["level"]:
            return next_heading["line"] - 1
    return total_lines


# ── 常量 ──────────────────────────────────────────────────────

STABLE_ID_PATTERN = re.compile(r'(MODULE|PAGE|FIELD|RULE|FLOW|REL|PERM|STATE)-(design|prd|prototype)-\d{3}')

ARTIFACT_PATHS = {
    "align": "output/align/align.md",
    "design": "output/design/设计地图.md",
    "design_manifest": "output/design/设计集清单.json",
    "prd": "output/prd/prd.md",
    "prototype": "output/prototype/index.html",
}

METADATA_FILE_MAP = {
    "design": ["index.json", "relations.json", "modules.json", "pages.json",
               "fields.json", "rules.json", "states.json", "permissions.json",
               "page-fields.json", "non-page-fields.json"],
}

ID_PREFIXES = {
    "module": "MODULE", "page": "PAGE", "field": "FIELD",
    "rule": "RULE", "flow": "FLOW", "permission": "PERM",
    "state": "STATE", "relation": "REL",
}


# ── 章节标题辅助 ──────────────────────────────────────────────


def strip_heading_number(title: str) -> str:
    """去除 Markdown 标题的编号前缀（阿拉伯/中文序号），返回纯文本标题"""
    text_str = title.strip()
    # 1) 阿拉伯数字编号
    text_str = re.sub(r'^\d+(?:\.\d+)*[.\s]*', '', text_str)
    text_str = re.sub(r'^[（(]\d+[）)]\s*', '', text_str)
    # 2) 中文序号
    text_str = re.sub(r'^[（(]([一二三四五六七八九十]+)[）)]\s*', lambda m: '', text_str)
    text_str = re.sub(r'^([一二三四五六七八九十]+)[、，。,\.]\s*', lambda m: '', text_str)
    return text_str



# ── JSON 工具 ─────────────────────────────────────────────────

def load_json(path, default=None):
    """加载 JSON 文件，失败返回 default"""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return default


def find_stable_id_leaks(text: str) -> list:
    """扫描文本中的稳定 ID 泄漏，返回 [(line_no, matched_str), ...]"""
    leaks = []
    for i, line in enumerate(text.split('\n')):
        for m in STABLE_ID_PATTERN.finditer(line):
            leaks.append((i + 1, m.group(0)))
    return leaks


# ── Markdown 解析 ─────────────────────────────────────────────

def _fence_flags(lines: list) -> list:
    """标记每一行是否位于 fenced code block（```...```）内部或围栏行本身。

    代码块内的 `# 标题`、`| a | b |` 不是 Markdown 结构，Mermaid 图语法尤其容易被
    误解析成标题或幽灵表格，因此解析前先按行标记，由调用方跳过。
    """
    flags = []
    in_fence = False
    for line in lines:
        if line.strip().startswith("```"):
            flags.append(True)
            in_fence = not in_fence
            continue
        flags.append(in_fence)
    return flags


def parse_headings(content: str) -> list:
    """解析 Markdown 标题结构 → [{level, title, line}, ...]，跳过 fenced code block。"""
    headings = []
    content_lines = content.split('\n')
    for i, (line, fenced) in enumerate(zip(content_lines, _fence_flags(content_lines))):
        if fenced:
            continue
        match = re.match(r'^(#{1,6})\s+(.+)$', line)
        if match:
            headings.append({
                "level": len(match.group(1)),
                "title": match.group(2).strip(),
                "line": i + 1,
            })
    return headings


def parse_tables_with_context(content: str, headings: list) -> list:
    """解析 Markdown 表格并关联到所在章节 → [{section_title, section_line, headers, rows, line_offset}]，跳过 fenced code block。"""
    lines = content.split('\n')
    fences = _fence_flags(lines)
    tables = []
    current_section = ""
    current_section_line = 1
    heading_map = {h["line"]: h["title"] for h in headings}

    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if i + 1 in heading_map:
            current_section = heading_map[i + 1]
            current_section_line = i + 1
        if not fences[i] and line.startswith("|") and "|" in line[1:] and i + 1 < len(lines):
            sep_line = lines[i + 1].strip()
            if not fences[i + 1] and re.match(r'^\|[\s\-:|]+\|$', sep_line):
                headers = [h.strip() for h in line.split("|")[1:-1]]
                rows = []
                j = i + 2
                while j < len(lines):
                    if fences[j]:
                        break
                    if lines[j].strip() == "":
                        j += 1
                        continue
                    if not lines[j].strip().startswith("|"):
                        break
                    rows.append([c.strip() for c in lines[j].strip().split("|")[1:-1]])
                    j += 1
                tables.append({
                    "section_title": current_section,
                    "section_line": current_section_line,
                    "headers": headers,
                    "rows": rows,
                    "line_offset": i + 1,
                })
                i = j
                continue
        i += 1
    return tables


# ── 模糊匹配 ─────────────────────────────────────────────────

def fuzzy_field_match(token: str, field_title_to_id: dict) -> str | None:
    """模糊匹配字段名 → 稳定 ID"""
    if not token:
        return None
    if token in field_title_to_id:
        return field_title_to_id[token]
    # 去括号
    stripped = re.sub(r'[（(][^）)]*[）)]', '', token).strip()
    if stripped and stripped in field_title_to_id:
        return field_title_to_id[stripped]
    # 去尾部标注
    for suffix in ('（必填）', '（选填）', '（多选）', '（单选）', '(必填)', '(选填)', '(多选)', '(单选)'):
        if token.endswith(suffix):
            clean = token[:-len(suffix)].strip()
            if clean in field_title_to_id:
                return field_title_to_id[clean]
    return None


def fuzzy_page_match(page_title: str, page_title_to_id: dict) -> str | None:
    """模糊匹配页面名 → 稳定 ID"""
    if not page_title:
        return None
    if page_title in page_title_to_id:
        return page_title_to_id[page_title]
    # 去尾缀"页"
    if page_title.endswith('页'):
        no_suffix = page_title[:-1].strip()
        if no_suffix in page_title_to_id:
            return page_title_to_id[no_suffix]
    # 加尾缀"页"
    with_suffix = page_title + '页'
    if with_suffix in page_title_to_id:
        return page_title_to_id[with_suffix]
    return None


def fuzzy_state_match(state_name: str, state_title_to_id: dict) -> str | None:
    """模糊匹配状态名 → 稳定 ID"""
    if not state_name:
        return None
    if state_name in state_title_to_id:
        return state_title_to_id[state_name]
    # 去"状态"后缀
    if state_name.endswith('状态'):
        no_suffix = state_name[:-2].strip()
        if no_suffix in state_title_to_id:
            return state_title_to_id[no_suffix]
    # 加"状态"后缀
    with_suffix = state_name + '状态'
    if with_suffix in state_title_to_id:
        return state_title_to_id[with_suffix]
    # 去括号内容
    stripped = re.sub(r'[（(][^）)]*[）)]', '', state_name).strip()
    if stripped and stripped in state_title_to_id:
        return state_title_to_id[stripped]
    return None


# ── 章节与页面辅助 ───────────────────────────────────────────

def is_under_heading(table_line: int, headings: list, keyword: str) -> bool:
    """检查 table_line 之前最近的 h2 标题是否含 keyword"""
    for h in sorted(headings, key=lambda x: x["line"], reverse=True):
        if h["line"] < table_line and h["level"] <= 2:
            return keyword in h["title"]
    return False


def clean_page_title(title: str) -> str:
    """去编号前缀：'5.1.1.1 我的周报列表页' / '（一）我的周报列表页' → '我的周报列表页'"""
    # 数字编号前缀（如 5.1.1.1）
    cleaned = re.sub(r'^\d+(?:\.\d+)*\s+', '', title)
    # 中文序号前缀（如 （一））
    cleaned = re.sub(r'^[（(][一二三四五六七八九十\d]+[）)]\s*', '', cleaned)
    # 单数字前缀（如 1. / 1．）
    cleaned = re.sub(r'^\d+[．.]\s*', '', cleaned)
    cleaned = re.sub(r'^page[-_\s]?\d+\s*', '', cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'^(?:页面|区块|字段|操作)[：:]\s*', '', cleaned)
    return cleaned.strip()


# ── ID 分配 ─────────────────────────────────────────────────
# 注：ID 分配逻辑由 stage-prep.py 各提取函数内联实现（标题匹配优先，否则 counter+1），
# 无需独立函数。

# ── 公共 Markdown 解析原语（F-6）───────────────────────────────

def strip_code_blocks(content: str) -> str:
    """排除 fenced code block（```...```），避免代码或图表语法被误识别。"""
    lines = content.split("\n")
    in_block = False
    result = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("```"):
            in_block = not in_block
            result.append("")
            continue
        result.append("" if in_block else line)
    return "\n".join(result)


def lines_in_ranges(content: str, ranges: list) -> str:
    """按行区间截取多段 Markdown 文本，区间外用空行填充保持行号不变。"""
    lines = content.split("\n")
    result = []
    for idx, line in enumerate(lines, 1):
        in_any = any(start <= idx and (end is None or idx < end) for start, end, _level in ranges)
        result.append(line if in_any else "")
    return "\n".join(result)


def find_named_heading_ranges(headings: list, target_names: tuple) -> list:
    """在标题列表中查找名称匹配的章节行区间。"""
    ranges = []
    for i, h in enumerate(headings):
        title = strip_heading_number(h["title"]).strip()
        if any(name in title for name in target_names):
            start = h["line"]
            end = None
            for nxt in headings[i + 1:]:
                if nxt["level"] <= h["level"]:
                    end = nxt["line"]
                    break
            ranges.append((start, end, h["level"]))
    return ranges


# ── 术语表解析（F-4）────────────────────────────────────────

GLOSSARY_HEADERS = ("规范词", "一句话定义", "禁用别名")


def _clean_glossary_cell(value: str) -> str:
    return re.sub(r"[`*_]", "", value or "").strip()


def is_glossary_table(headers: list) -> bool:
    """判断表头是否为「规范词 | 一句话定义 | 禁用别名」术语表。"""
    cleaned = [_clean_glossary_cell(header) for header in headers]
    return all(name in cleaned for name in GLOSSARY_HEADERS)


def parse_glossary_terms(content: str) -> list:
    """解析 Markdown 文本中的术语表 → [{canonical, definition, avoid, line}, ...]。

    只认三列表头；`禁用别名` 多个别名用 `、`/`,`/`，`/`;` 分隔。
    旧英文列头不再识别。
    """
    lines = content.split("\n")
    fences = _fence_flags(lines)
    terms = []
    i = 0
    while i < len(lines):
        if fences[i] or not lines[i].strip().startswith("|"):
            i += 1
            continue
        block = []
        start = i
        while i < len(lines) and not fences[i] and lines[i].strip().startswith("|"):
            block.append(lines[i].strip())
            i += 1
        if len(block) < 3:
            continue
        headers = [cell.strip() for cell in block[0].strip("|").split("|")]
        separator = [cell.strip() for cell in block[1].strip("|").split("|")]
        if not is_glossary_table(headers):
            continue
        if not all(re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in separator):
            continue
        canonical_idx = next(idx for idx, name in enumerate(headers) if _clean_glossary_cell(name) == "规范词")
        definition_idx = next(idx for idx, name in enumerate(headers) if _clean_glossary_cell(name) == "一句话定义")
        avoid_idx = next(idx for idx, name in enumerate(headers) if _clean_glossary_cell(name) == "禁用别名")
        for row_index, row_line in enumerate(block[2:], start + 3):
            cells = [cell.strip() for cell in row_line.strip("|").split("|")]
            if canonical_idx >= len(cells):
                continue
            canonical = _clean_glossary_cell(cells[canonical_idx])
            if not canonical:
                continue
            definition = _clean_glossary_cell(cells[definition_idx]) if definition_idx < len(cells) else ""
            raw_avoid = cells[avoid_idx] if avoid_idx < len(cells) else ""
            avoid = [
                _clean_glossary_cell(token)
                for token in re.split(r"[、,，;；]", raw_avoid)
                if _clean_glossary_cell(token)
            ]
            terms.append({
                "canonical": canonical,
                "definition": definition,
                "avoid": avoid,
                "line": row_index,
            })
    return terms


def build_alias_map(terms: list) -> tuple[dict, list]:
    """把术语表合并成别名映射，返回 (alias_map, conflicts)。

    alias_map: {别名: 规范词}
    conflicts: [{alias, canonicals}]，同一别名指向多个规范词或别名等于另一规范词。
    """
    alias_to_canonicals: dict[str, set[str]] = {}
    canonicals = {term["canonical"] for term in terms if term.get("canonical")}
    for term in terms:
        canonical = term.get("canonical")
        if not canonical:
            continue
        for alias in term.get("avoid", []):
            alias_to_canonicals.setdefault(alias, set()).add(canonical)
    conflicts = []
    for alias, targets in alias_to_canonicals.items():
        if alias in canonicals:
            conflicts.append({"alias": alias, "canonicals": sorted(targets | {alias})})
            continue
        if len(targets) > 1:
            conflicts.append({"alias": alias, "canonicals": sorted(targets)})
    alias_map = {
        alias: next(iter(targets))
        for alias, targets in alias_to_canonicals.items()
        if len(targets) == 1 and alias not in canonicals
    }
    return alias_map, conflicts

