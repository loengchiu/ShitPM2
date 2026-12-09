#!/usr/bin/env python3
"""从设计集清单列出的正式 Design 文件确定性编译和检查 Design 结构索引。

索引是 Design 的只读派生物，不是产品事实源。编译不读取旧 metadata、运行状态或模型输出，
也不写入时间字段；相同输入文件必须得到相同的 JSON 内容。

多文件规则：
- 模块 Design（type=module）解析页面、区块、字段、操作和状态；
- 系统级基线和跨模块契约（type=system/contract）只解析其实际存在的结构，不要求伪造页面；
- 设计地图（type=map）不进入页面实体索引；
- 每个实体记录来源文件 ID、路径和章节；
- 不再使用整篇 design_sha256，改用文件级指纹 file_sha256。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any
from shared_md import heading_scope_end


INDEX_RELATIVE_PATH = Path(".workflow/runtime/context/design/index/design-index.json")
SCHEMA_VERSION = "design-index/v1"
MANIFEST_RELATIVE_PATH = Path("output/design/设计集清单.json")
DESIGN_ROOT = Path("output/design")

# 清单条目 type 的合法取值。与 design-set.py 的 VALID_TYPES 保持一致；
# 此处本地定义而不跨文件 import，避免 load_sibling 动态加载造成的循环依赖。
VALID_TYPES = ("map", "system", "contract", "module", "guide")

# 固定结构的必填属性。值为“无”或“不适用”时视为明确声明，不视为缺失。
REQUIRED_ATTRIBUTES = {
    "page": ("purpose", "roles", "entry_condition", "data_scope", "states"),
    "block": ("purpose",),
    "field": (
        "meaning",
        "source",
        "display_condition",
        "input_edit",
        "value_default",
        "interaction",
        "validation_feedback",
    ),
    "operation": (
        "roles",
        "availability",
        "confirmation",
        "success_result",
        "state_change",
        "failure_recovery",
        "destination",
    ),
}

ATTRIBUTE_ALIASES = {
    "purpose": ("目的", "用途", "主要任务", "页面目的", "区块目的"),
    "roles": ("角色", "适用角色", "操作人", "责任角色"),
    "entry_condition": ("进入条件", "前置条件", "入口条件", "准入条件"),
    "data_scope": ("数据范围", "可见范围", "可见数据范围"),
    "states": ("主要状态", "状态", "状态集合", "页面状态"),
    "meaning": ("业务含义", "含义", "字段含义"),
    "required": ("必填", "是否必填"),
    "type": ("类型", "数据类型"),
    "length": ("长度",),
    "source": ("来源", "业务来源", "数据来源", "字段来源"),
    "display_condition": ("展示条件", "显示条件", "可见条件"),
    "input_edit": ("输入编辑", "输入/编辑", "输入与编辑", "编辑方式", "是否可编辑"),
    "value_default": ("取值默认", "取值/默认", "取值与默认", "默认值"),
    "interaction": ("交互", "交互方式"),
    "validation_feedback": ("校验反馈", "校验与反馈", "校验", "反馈"),
    "availability": ("可用条件", "展示与可用条件", "使用条件", "执行条件"),
    "entry_source": ("入口/触发方式", "入口", "触发方式", "操作入口"),
    "input_fields": ("输入（字段级）", "输入", "输入字段", "输入构成"),
    "confirmation": ("确认", "确认方式", "二次确认"),
    "success_result": ("成功结果", "成功后的结果", "预期结果"),
    "state_change": ("状态变化", "数据与状态变化", "状态变更", "状态流转"),
    "failure_recovery": ("失败恢复", "失败与恢复", "失败处理", "异常恢复"),
    "destination": ("去向", "后续去向", "页面去向", "下一步去向"),
}

ENTITY_ALIASES = {
    "page": ("页面", "page"),
    "block": ("区块", "区域", "block", "section"),
    "field": ("字段", "field"),
    "operation": ("操作", "动作", "operation", "action"),
}

OPERATION_ONLY_ATTRIBUTES = {"entry_source", "input_fields", "availability", "confirmation", "success_result", "state_change", "failure_recovery", "destination"}

FIELD_TABLE_HEADERS = (
    "字段名称",
    "业务含义",
    "字段来源",
    "展示条件",
    "输入与编辑规则",
    "取值与默认规则",
    "交互方式",
    "校验与反馈",
)
FIELD_TABLE_ATTRIBUTE_KEYS = (
    "meaning",
    "source",
    "display_condition",
    "input_edit",
    "value_default",
    "interaction",
    "validation_feedback",
)
OPERATION_TABLE_HEADERS = (
    "操作",
    "适用角色",
    "入口/触发方式",
    "输入（字段级）",
    "展示与可用条件",
    "是否二次确认",
    "成功结果",
    "数据与状态变化",
    "失败与恢复",
    "后续去向",
)
OPERATION_TABLE_ATTRIBUTE_KEYS = (
    "roles",
    "entry_source",
    "input_fields",
    "availability",
    "confirmation",
    "success_result",
    "state_change",
    "failure_recovery",
    "destination",
)
COMBINED_FIELD_PATTERN = re.compile(r"[/／、]")


def index_path(project_root: Path) -> Path:
    return project_root / INDEX_RELATIVE_PATH


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _clean_text(value: str) -> str:
    value = re.sub(r"<!--.*?-->", "", value, flags=re.DOTALL)
    value = re.sub(r"[`*_]", "", value)
    return value.strip()


def _is_explicit_empty(value: Any) -> bool:
    if value is None:
        return True
    return str(value).strip() == ""


def _normalize_label(value: str) -> str:
    value = _clean_text(value).strip().strip("| ")
    # 兼容“4.2 页面：…”这类多级编号，以及“1.”“一、”等单级编号。
    # 两个分支的分隔符要求不同：多级编号（至少一个“.”）后允许直接跟空格，单级编号仍要求
    # 显式分隔符（、.．)），否则“3D 模型”“5G 台账”“2024 年度汇总”会被剥成“D 模型”“G 台账”
    # “年度汇总”。剥错是静默的：清单侧与标题侧用同一函数，配对检查不报错，但 page["name"]
    # 已被改坏，下游对账会同时产生 missing 与 hallucinated。
    value = re.sub(r"^(?:[0-9]+(?:[.．][0-9]+)+\s*|[一二三四五六七八九十0-9]+[、.．)]\s*)", "", value)
    return value.strip()


def _page_compare_key(value: str) -> str:
    """页面清单与详情标题的比对键：只剥尾部括注，保留页面编号前缀。

    page["name"] 会被下游页面级事实消费，因此不能在 _normalize_label 里全局剥括注，
    只在本函数用于配对比较。编号前缀（P-SET-02）必须保留，避免同名不同括注的两个
    真实页面被静默合并。
    """
    return re.sub(r"[（(][^（()）]*[)）]\s*$", "", value).strip()


def _entity_heading(title: str) -> tuple[str | None, str | None]:
    """识别“页面：名称”这类固定实体标题，不把章节容器当成实体。"""
    title = _normalize_label(title)
    if title == "页面操作":
        # 新格式将页面级操作集中在独立区块中；索引内部仍复用 page → block → operation 树。
        return "block", "页面操作"
    for entity_type, aliases in ENTITY_ALIASES.items():
        for alias in aliases:
            match = re.match(rf"^{re.escape(alias)}\s*(?:[:：\-—]\s*|\s+)(.+)$", title, re.IGNORECASE)
            if match:
                name = _normalize_label(match.group(1))
                if name and name not in {"定义", "清单", "列表", "说明", "与字段落点"}:
                    return entity_type, name
    return None, None


def _canonical_attribute(label: str) -> str | None:
    label = _normalize_label(label)
    label = re.sub(r"[：:]$", "", label).strip()
    for canonical, aliases in ATTRIBUTE_ALIASES.items():
        if label in aliases:
            return canonical
    return None


def _split_heading_lines(content: str) -> list[dict[str, Any]]:
    headings = []
    for line_no, line in enumerate(content.splitlines(), 1):
        match = re.match(r"^\s*(#{1,6})\s+(.+?)\s*$", line)
        if not match:
            continue
        entity_type, name = _entity_heading(match.group(2))
        headings.append({
            "line": line_no,
            "level": len(match.group(1)),
            "title": _clean_text(match.group(2)),
            "entity_type": entity_type,
            "name": name,
        })
    return headings


_heading_scope_end = heading_scope_end


def _split_table_row(raw_line: str) -> list[str]:
    line = raw_line.strip()
    if not line.startswith("|") or not line.endswith("|"):
        return []
    cells = re.split(r"(?<!\\)\|", line[1:-1])
    return [_clean_text(cell.replace(r"\|", "|")).strip() for cell in cells]


def _is_table_separator(cells: list[str]) -> bool:
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in cells)


def _table_after_heading(
    lines: list[str],
    headings: list[dict[str, Any]],
    heading_index: int,
) -> tuple[int | None, list[str], list[tuple[int, list[str]]]]:
    """读取标题直属范围内的第一张有效 Markdown 表。

    表前允许出现说明文字、空行和 HTML 注释；只有找到“表头行 + 分隔行”
    这一对有效行后才认定表格开始。这样不会因为模型在表格前增加一句
    引导语而把整张表静默丢弃。
    """
    start = headings[heading_index]["line"]
    end = _heading_scope_end(headings, heading_index, len(lines))
    table_start: int | None = None
    invalid_start: int | None = None
    invalid_headers: list[str] = []
    for line_no in range(start + 1, end + 1):
        raw = lines[line_no - 1].strip()
        if not raw or raw.startswith("<!--"):
            continue
        if not raw.startswith("|") or not raw.endswith("|"):
            continue
        headers = _split_table_row(raw)
        if invalid_start is None:
            invalid_start = line_no
            invalid_headers = headers
        separator_line = line_no + 1
        if separator_line > end:
            continue
        separator_raw = lines[separator_line - 1].strip()
        separator = _split_table_row(separator_raw)
        if headers and _is_table_separator(separator) and len(separator) == len(headers):
            table_start = line_no
            break
    if table_start is None:
        if invalid_start is None:
            return None, [], []
        return invalid_start, invalid_headers, []
    headers = _split_table_row(lines[table_start - 1])
    rows: list[tuple[int, list[str]]] = []
    for line_no in range(table_start + 2, end + 1):
        raw = lines[line_no - 1].strip()
        if not raw.startswith("|") or not raw.endswith("|"):
            break
        rows.append((line_no, _split_table_row(raw)))
    return table_start, headers, rows


def _scoped_parent(
    nodes: list[dict[str, Any]],
    entity_type: str,
    line_no: int,
) -> dict[str, Any] | None:
    candidates = [
        node
        for node in nodes
        if node["type"] == entity_type
        and node["line"] < line_no
        and node.get("scope_end", line_no) >= line_no
    ]
    return max(candidates, key=lambda item: (item["level"], item["line"]), default=None)


def _new_table_node(
    entity_type: str,
    name: str,
    line_no: int,
    parent: dict[str, Any],
    attributes: dict[str, str],
) -> dict[str, Any]:
    path = parent["path"] + [name]
    return {
        "type": entity_type,
        "name": name,
        "line": line_no,
        "level": parent["level"] + 1,
        "scope_end": line_no,
        "parent": parent,
        "path": path,
        "id": _make_id(entity_type, path),
        "attributes": attributes,
        "source_format": "table",
    }


def _attribute_from_table_row(cells: list[str]) -> tuple[str | None, str | None]:
    if len(cells) < 2:
        return None, None
    key = _canonical_attribute(cells[0])
    if key is None:
        return None, None
    return key, " | ".join(_clean_text(cell) for cell in cells[1:]).strip()


def _extract_attributes(lines: list[str]) -> dict[str, str]:
    attributes: dict[str, str] = {}
    in_table = False
    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("|") and line.count("|") >= 2:
            cells = [cell.strip() for cell in line.split("|")[1:-1]]
            if all(re.fullmatch(r"[-: ]+", cell or " ") for cell in cells):
                in_table = True
                continue
            key, value = _attribute_from_table_row(cells)
            if key:
                attributes.setdefault(key, value or "")
                in_table = True
                continue
        # 允许“属性：值”、项目符号和加粗属性名三种写法。
        match = re.match(r"^(?:[-*+]\s+)?(?:\*\*)?([^:：|]+?)(?:\*\*)?\s*[:：]\s*(.*)$", line)
        if match:
            key = _canonical_attribute(match.group(1))
            if key:
                attributes.setdefault(key, _clean_text(match.group(2)))
                continue
        # 对“属性 | 内容”表头后的行，继续按两列解析。
        if in_table and line.startswith("|"):
            cells = [cell.strip() for cell in line.split("|")[1:-1]]
            key, value = _attribute_from_table_row(cells)
            if key:
                attributes.setdefault(key, value or "")
    return attributes


def _segment_for_heading(lines: list[str], headings: list[dict[str, Any]], index: int) -> list[str]:
    current = headings[index]
    start = current["line"]
    end = len(lines) + 1
    for next_heading in headings[index + 1:]:
        if next_heading["level"] <= current["level"]:
            end = next_heading["line"]
            break
    # 只拿当前标题下、首个子标题之前的直接正文，避免把子实体属性串进来。
    for next_heading in headings[index + 1:]:
        if next_heading["level"] > current["level"]:
            end = min(end, next_heading["line"])
            break
    return lines[start:end - 1]


def _nearest_parent(entity_nodes: list[dict[str, Any]], index: int, level: int) -> dict[str, Any] | None:
    for node in reversed(entity_nodes[:index]):
        if node["level"] < level:
            return node
    return None


def _make_id(entity_type: str, path: list[str]) -> str:
    return f"{entity_type}:{'/'.join(path)}"


def _add_error(errors: list[dict[str, Any]], code: str, message: str, node: dict[str, Any] | None = None) -> None:
    item: dict[str, Any] = {"code": code, "message": message}
    if node:
        item["line"] = node.get("line")
        item["path"] = node.get("path")
    errors.append(item)


def _node_public(node: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": node["id"],
        "name": node["name"],
        "line": node["line"],
        "attributes": dict(sorted(node.get("attributes", {}).items())),
    }


def _parse_design(content: str, design_sha256: str, require_current_format: bool = False) -> dict[str, Any]:
    lines = content.splitlines()
    headings = _split_heading_lines(content)
    entity_nodes: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []

    for index, heading in enumerate(headings):
        entity_type = heading.get("entity_type")
        if not entity_type:
            continue
        parent = _nearest_parent(entity_nodes, len(entity_nodes), heading["level"])
        node = {
            "type": entity_type,
            "name": heading["name"],
            "line": heading["line"],
            "level": heading["level"],
            "scope_end": _heading_scope_end(headings, index, len(lines)),
            "parent": parent,
            "attributes": _extract_attributes(_segment_for_heading(lines, headings, index)),
            "source_format": "heading",
        }
        if parent:
            path = parent["path"] + [node["name"]]
        else:
            path = [node["name"]]
        node["path"] = path
        node["id"] = _make_id(entity_type, path)
        entity_nodes.append(node)

    table_nodes: list[dict[str, Any]] = []
    for heading_index, heading in enumerate(headings):
        title = _normalize_label(heading["title"])
        if title not in {"字段表", "操作表"}:
            continue
        entity_type = "field" if title == "字段表" else "operation"
        expected_headers = FIELD_TABLE_HEADERS if entity_type == "field" else OPERATION_TABLE_HEADERS
        attribute_keys = FIELD_TABLE_ATTRIBUTE_KEYS if entity_type == "field" else OPERATION_TABLE_ATTRIBUTE_KEYS
        invalid_code = "invalid_field_table_headers" if entity_type == "field" else "invalid_operation_table_headers"
        table_line, headers, rows = _table_after_heading(lines, headings, heading_index)
        marker = {"line": table_line or heading["line"], "path": [heading["title"]]}
        if tuple(headers) != expected_headers:
            actual = " | ".join(headers) if headers else "未找到有效表格"
            _add_error(errors, invalid_code, f"{title}表头必须严格为：{' | '.join(expected_headers)}；实际为：{actual}", marker)
            continue
        parent = _scoped_parent(entity_nodes, "block", heading["line"])
        if parent is None:
            _add_error(errors, "item_without_block", f"{title}必须位于页面区块下", marker)
            continue
        for line_no, cells in rows:
            row_marker = {"line": line_no, "path": parent["path"]}
            if not any(cells):
                continue
            if len(cells) != len(expected_headers):
                _add_error(
                    errors,
                    "invalid_table_row",
                    f"{title}第 {line_no} 行列数应为 {len(expected_headers)}，实际为 {len(cells)}",
                    row_marker,
                )
                continue
            name = _normalize_label(cells[0])
            if not name:
                _add_error(errors, "missing_entity_name", f"{entity_type} 名称不能为空", row_marker)
                continue
            attributes = {key: cells[position + 1] for position, key in enumerate(attribute_keys)}
            table_nodes.append(_new_table_node(entity_type, name, line_no, parent, attributes))

    # ShitPM: 兼容无"字段表"/"操作表"显式标题但表格直接跟在区块后的格式
    # 当显式标题方式未解析到任何字段或操作时，遍历区块标题查找直属表格
    if not table_nodes:
        for heading_index, heading in enumerate(headings):
            entity_type_h = heading.get("entity_type")
            if entity_type_h != "block":
                continue
            table_line, headers, rows = _table_after_heading(lines, headings, heading_index)
            if not headers:
                continue
            if tuple(headers) == FIELD_TABLE_HEADERS:
                table_entity_type = "field"
                attr_keys = FIELD_TABLE_ATTRIBUTE_KEYS
            elif tuple(headers) == OPERATION_TABLE_HEADERS:
                table_entity_type = "operation"
                attr_keys = OPERATION_TABLE_ATTRIBUTE_KEYS
            else:
                continue
            parent = _scoped_parent(entity_nodes, "block", heading["line"])
            if parent is None:
                # 直接从 entity_nodes 中找该区块
                parent = next(
                    (n for n in entity_nodes
                     if n["type"] == "block" and n["line"] == heading["line"]),
                    None,
                )
            if parent is None:
                continue
            for line_no, cells in rows:
                if not any(cells):
                    continue
                if len(cells) != len(headers):
                    _add_error(
                        errors,
                        "invalid_table_row",
                        f"区块“{heading['name']}”第 {line_no} 行列数应为 {len(headers)}，实际为 {len(cells)}",
                        {"line": line_no, "path": parent["path"]},
                    )
                    continue
                name = _normalize_label(cells[0])
                if not name:
                    _add_error(
                        errors,
                        "missing_entity_name",
                        f"{table_entity_type} 名称不能为空",
                        {"line": line_no, "path": parent["path"]},
                    )
                    continue
                attributes = {key: cells[pos + 1] for pos, key in enumerate(attr_keys)}
                table_nodes.append(
                    _new_table_node(table_entity_type, name, line_no, parent, attributes)
                )

    entity_nodes.extend(table_nodes)

    if not entity_nodes:
        _add_error(
            errors,
            "unsupported_format",
            "Design 文件未发现固定的页面/区块/字段/操作标题结构；不能编译为 Design v1 索引",
        )

    if require_current_format:
        for node in entity_nodes:
            if node["type"] == "field" and node.get("source_format") != "table":
                _add_error(errors, "outdated_field_format", "当前格式要求字段写入区块字段表，不再使用逐字段标题", node)
            if node["type"] == "operation" and node.get("source_format") != "table":
                _add_error(errors, "outdated_operation_format", "当前格式要求操作写入页面操作表，不再使用逐操作标题", node)

    # 校验层级，并将节点挂到固定的页面 → 区块 → 字段/操作树。
    pages: list[dict[str, Any]] = []
    blocks: list[dict[str, Any]] = []
    fields: list[dict[str, Any]] = []
    operations: list[dict[str, Any]] = []
    seen_by_scope: dict[tuple[str, str, str], dict[str, Any]] = {}

    for node in entity_nodes:
        parent = node.get("parent")
        if node["type"] == "page":
            if parent:
                _add_error(errors, "page_nested", "页面不能嵌套在其他实体下", node)
            item = {"id": node["id"], "name": node["name"], "line": node["line"], "attributes": node["attributes"], "blocks": []}
            pages.append(item)
        elif node["type"] == "block":
            if not parent or parent["type"] != "page":
                _add_error(errors, "block_without_page", "区块必须直接位于页面下", node)
            item = {"id": node["id"], "name": node["name"], "line": node["line"], "attributes": node["attributes"], "page_id": parent["id"] if parent and parent["type"] == "page" else None, "fields": [], "operations": []}
            blocks.append(item)
            if parent and parent["type"] == "page":
                page = next((candidate for candidate in pages if candidate["id"] == parent["id"]), None)
                if page:
                    page["blocks"].append(item)
        elif node["type"] in {"field", "operation"}:
            if not parent or parent["type"] != "block":
                _add_error(errors, "item_without_block", f"{node['type']} 必须位于区块下", node)
            item = {
                "id": node["id"],
                "name": node["name"],
                "line": node["line"],
                "attributes": node["attributes"],
                "page_id": _ancestor_id(parent, "page"),
                "block_id": parent["id"] if parent and parent["type"] == "block" else None,
            }
            if node["type"] == "field":
                fields.append(item)
                if COMBINED_FIELD_PATTERN.search(node["name"]):
                    _add_error(errors, "combined_field_name", f"字段“{node['name']}”疑似合并了多个字段，必须拆成一行一个字段", node)
                if any(key in node["attributes"] for key in OPERATION_ONLY_ATTRIBUTES):
                    _add_error(errors, "operation_as_field", "字段包含操作专属属性，疑似将操作错误写成字段", node)
            else:
                operations.append(item)
            if parent and parent["type"] == "block":
                block = next((candidate for candidate in blocks if candidate["id"] == parent["id"]), None)
                if block:
                    block["fields" if node["type"] == "field" else "operations"].append(item)
        else:
            continue
        scope_id = parent["id"] if parent else "root"
        duplicate_key = (node["type"], scope_id, node["name"])
        if duplicate_key in seen_by_scope:
            previous = seen_by_scope[duplicate_key]
            _add_error(errors, "duplicate_entity", f"同一范围重复定义{node['type']}“{node['name']}”", node)
            if previous.get("attributes") != node.get("attributes"):
                _add_error(errors, "semantic_conflict", f"同名{node['type']}在同一范围的属性不一致", node)
        else:
            seen_by_scope[duplicate_key] = node

        required = REQUIRED_ATTRIBUTES[node["type"]]
        missing = [key for key in required if _is_explicit_empty(node["attributes"].get(key))]
        if missing:
            _add_error(errors, "missing_attribute", f"{node['type']} 缺少必填属性: {', '.join(missing)}", node)

    # 关键空集：已提取区块/字段/操作却一个页面都没有，说明页面标题写法不被识别。
    # 用结构判据而非“标题含页面”这类文本信号，才能与 unsupported_format（实体全空）互斥。
    if not pages and (blocks or fields or operations):
        _add_error(
            errors,
            "page_extraction_empty",
            f"已提取 {len(blocks)} 个区块、{len(fields)} 个字段、{len(operations)} 个操作，但没有提取到任何页面；"
            f"页面实体缺失会让页面层对账静默空转，索引不可用",
        )

    for page in pages:
        if not page["blocks"]:
            _add_error(errors, "page_without_block", f"页面“{page['name']}”没有正式区块", {"line": page["line"], "path": [page["name"]]})
    for block in blocks:
        if not block["fields"] and not block["operations"]:
            page_name = next((page["name"] for page in pages if page["id"] == block.get("page_id")), "")
            _add_error(errors, "block_without_items", f"区块“{block['name']}”没有字段或操作", {"line": block["line"], "path": [page_name, block["name"]]})

    summary_present = False
    summary_names: list[str] = []
    for heading_index, heading in enumerate(headings):
        if not _normalize_label(heading["title"]).startswith("页面清单"):
            continue
        summary_present = True
        table_line, headers, rows = _table_after_heading(lines, headings, heading_index)
        if "页面" not in headers:
            marker = {"line": table_line or heading["line"], "path": [heading["title"]]}
            _add_error(errors, "invalid_page_summary_table", "页面清单必须包含“页面”列", marker)
            continue
        page_column = headers.index("页面")
        for _, cells in rows:
            if len(cells) > page_column:
                name = _page_compare_key(_normalize_label(cells[page_column]))
                if name:
                    summary_names.append(name)

    if summary_present:
        detail_names = [_page_compare_key(page["name"]) for page in pages]
        for name in dict.fromkeys(summary_names):
            if name not in detail_names:
                _add_error(errors, "page_summary_missing_detail", f"页面清单中的“{name}”没有正式页面定义")
        for page in pages:
            if _page_compare_key(page["name"]) not in summary_names:
                _add_error(errors, "page_detail_missing_summary", f"正式页面“{page['name']}”未出现在页面清单中", {"line": page["line"], "path": [page["name"]]})

    pages_public = []
    for page in pages:
        page_public = _node_public(page)
        page_public["blocks"] = []
        for block in page["blocks"]:
            block_public = _node_public(block)
            block_public["page_id"] = block["page_id"]
            block_public["fields"] = [_node_public(field) | {"page_id": field["page_id"], "block_id": field["block_id"]} for field in block["fields"]]
            block_public["operations"] = [_node_public(operation) | {"page_id": operation["page_id"], "block_id": operation["block_id"]} for operation in block["operations"]]
            page_public["blocks"].append(block_public)
        pages_public.append(page_public)

    state_machines, state_machine_errors = _extract_state_machines(content)
    errors.extend(state_machine_errors)

    return {
        "schema_version": SCHEMA_VERSION,
        "artifact_path": "output/design/设计集清单.json",
        "design_sha256": design_sha256,
        "pages": pages_public,
        "blocks": [_node_public(block) | {"page_id": block["page_id"]} for block in blocks],
        "fields": [_node_public(field) | {"page_id": field["page_id"], "block_id": field["block_id"]} for field in fields],
        "operations": [_node_public(operation) | {"page_id": operation["page_id"], "block_id": operation["block_id"]} for operation in operations],
        "states": _extract_states(pages),
        "state_machines": state_machines,
        "errors": errors,
        "summary": {
            "pages": len(pages),
            "blocks": len(blocks),
            "fields": len(fields),
            "operations": len(operations),
            "errors": len(errors),
        },
    }


def _ancestor_id(node: dict[str, Any] | None, entity_type: str) -> str | None:
    current = node
    while current:
        if current.get("type") == entity_type:
            return current.get("id")
        current = current.get("parent")
    return None



_SM_KEYWORD_RE = re.compile(r"(?:状态机|生命周期|状态流转)")
_STATE_TARGET_PLACEHOLDER_RE = re.compile(r"^(?:—|-|无|N/A|无(?:恢复|下一|后续)?状态机?)$")
_STATE_KEY_RE = re.compile(r"^[a-z0-9_]+$")
_ROLE_SPLIT_RE = re.compile(r"[、,，/／]+")
_MISSING_ROLE_VALUES = {"", "—", "-", "无"}
_QUOTED_STATE_RE = re.compile(r"「([^」]+)」")

STATE_LIST_HEADERS = (
    "状态名",
    "英文键",
    "所属对象",
    "生命周期类型",
    "初始状态",
    "业务含义",
    "可编辑性",
    "是否终态",
)
TRANSITION_TABLE_HEADERS = (
    "动作名",
    "所属对象",
    "前置状态",
    "目标状态",
    "执行角色",
    "前置条件与副作用",
    "失败与逆向",
)
VALID_LIFECYCLES = ("单向", "循环", "仅枚举")
VALID_EDITABILITY = ("可编辑", "只读", "部分可编辑")
VALID_INITIAL_FLAGS = ("是", "否")


def _split_target_states(raw: str) -> list[str]:
    """从状态机六列表格的「下一状态」列提取原子状态集合，自动剥离注解与组合分隔符。"""
    if not raw:
        return []
    text = raw.strip()
    text = re.sub(r"[（(][^）)]*[）)]", "", text)
    parts = re.split(r"[、，,;；/|｜\s]+|或", text)
    targets = []
    for p in parts:
        token = p.strip().strip("").strip("。；;，,、")
        if token and not _STATE_TARGET_PLACEHOLDER_RE.match(token):
            targets.append(token)
    return targets



def _header_has(headers: list[str], name: str) -> bool:
    return any(name in header for header in headers)


def _table_cell(headers: list[str], row: list[str], name: str) -> str:
    for idx, header in enumerate(headers):
        if header == name or name in header:
            return row[idx].strip() if idx < len(row) else ""
    return ""


def _nearest_state_heading(headings: list[dict[str, Any]], table_line: int) -> dict[str, Any] | None:
    nearest_heading = None
    for head in sorted(headings, key=lambda x: x["line"], reverse=True):
        if head["line"] >= table_line:
            continue
        if head["level"] <= 2:
            break
        if head["level"] in (3, 4) and _SM_KEYWORD_RE.search(head["title"]):
            return head
        if head["level"] in (3, 4) and nearest_heading is None:
            nearest_heading = head
    return nearest_heading


def _machine_name(heading: dict[str, Any] | None) -> str:
    entity_name = heading["title"] if heading else "未命名状态机"
    clean_name = re.sub(r"^.*(?:状态机|生命周期|状态流转)[：:]\s*", "", entity_name).strip()
    return clean_name or entity_name


def _quoted_states(raw: str) -> list[str]:
    return [item.strip() for item in _QUOTED_STATE_RE.findall(raw or "") if item.strip()]


def _extract_legacy_state_machines(
    tables: list[dict[str, Any]],
    headings: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """旧六列兼容解析，行为保持不变，只额外标记 legacy_state_table。"""
    machines: list[dict[str, Any]] = []
    for t in tables:
        h = t["headers"]

        def find_col(candidates):
            for idx, col in enumerate(h):
                for cand in candidates:
                    if cand == col or cand in col:
                        return idx
            return None

        state_col = find_col(["状态"])
        action_col = find_col(["触发动作", "动作"])
        next_col = find_col(["下一状态"])
        op_col = find_col(["操作人", "角色", "操作角色"])
        cond_col = find_col(["限制条件", "前置条件", "约束"])
        meaning_col = find_col(["含义", "说明"])

        if state_col is None or next_col is None or (action_col is None and op_col is None):
            continue

        nearest_heading = _nearest_state_heading(headings, t["line"])
        entity_name = nearest_heading["title"] if nearest_heading else "未命名状态机"
        clean_name = _machine_name(nearest_heading)

        states_dict: dict[str, dict[str, Any]] = {}
        transitions: list[dict[str, Any]] = []
        last_from = None

        for row_idx, r in enumerate(t["rows"]):
            row_line = t["line"] + 2 + row_idx
            from_s = r[state_col].strip() if state_col < len(r) else ""
            if not from_s:
                from_s = last_from or ""
            if from_s:
                last_from = from_s
            act = r[action_col].strip() if action_col is not None and action_col < len(r) else ""
            to_s = r[next_col].strip() if next_col < len(r) else ""
            op = r[op_col].strip() if op_col is not None and op_col < len(r) else ""
            cond = r[cond_col].strip() if cond_col is not None and cond_col < len(r) else ""
            meaning = r[meaning_col].strip() if meaning_col is not None and meaning_col < len(r) else ""

            if not from_s:
                continue

            is_terminal = (act in ("—", "-", "", "无") and to_s in ("—", "-", "", "无"))
            if from_s not in states_dict:
                states_dict[from_s] = {
                    "name": from_s,
                    "meaning": meaning,
                    "is_terminal": is_terminal,
                    "line": row_line,
                    "transitions": [],
                }
            else:
                if not states_dict[from_s]["meaning"] and meaning:
                    states_dict[from_s]["meaning"] = meaning
                    states_dict[from_s]["line"] = row_line
                if is_terminal:
                    states_dict[from_s]["is_terminal"] = True

            if not is_terminal and to_s and to_s not in ("—", "-", "无"):
                trans = {
                    "from": from_s,
                    "trigger": act,
                    "operator": op,
                    "to": to_s,
                    "condition": cond,
                    "line": row_line,
                }
                states_dict[from_s]["transitions"].append(trans)
                transitions.append(trans)

                for target_token in _split_target_states(to_s):
                    if target_token not in states_dict:
                        states_dict[target_token] = {
                            "name": target_token,
                            "meaning": "",
                            "is_terminal": False,
                            "line": row_line,
                            "transitions": [],
                        }

        if states_dict:
            machines.append({
                "entity": clean_name,
                "title": entity_name,
                "line": t["line"],
                "states": list(states_dict.values()),
                "transitions": transitions,
                "legacy_state_table": True,
            })
    return machines


def _extract_state_machines(content: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """从 Design Markdown 文本中提取状态机实体及其状态清单与流转表。

    8+7 新格式按对象分组并执行模型前置校验和结构闭环校验；旧六列仍可解析，
    标记 legacy_state_table=True，只输出升级提示，不产生新增 error。
    """
    lines = content.splitlines()
    headings: list[dict[str, Any]] = []
    for i, line in enumerate(lines, 1):
        m = re.match(r"^(#{1,6})\s+(.+)$", line.strip())
        if m:
            headings.append({"level": len(m.group(1)), "title": m.group(2).strip(), "line": i})

    tables: list[dict[str, Any]] = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("|") and line.endswith("|"):
            start_line = i + 1
            table_lines = [line]
            i += 1
            while i < len(lines) and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            if len(table_lines) >= 3:
                headers = [c.strip() for c in table_lines[0].strip("|").split("|")]
                sep = [c.strip() for c in table_lines[1].strip("|").split("|")]
                if all(re.match(r"^:?-+:?$", s) for s in sep):
                    rows = []
                    for row_line in table_lines[2:]:
                        rows.append([c.strip() for c in row_line.strip("|").split("|")])
                    tables.append({"line": start_line, "headers": headers, "rows": rows})
            continue
        i += 1

    state_tables: list[dict[str, Any]] = []
    transition_tables: list[dict[str, Any]] = []
    legacy_tables: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    for t in tables:
        h = t["headers"]
        has_state_list = _header_has(h, "英文键") and _header_has(h, "生命周期类型") and _header_has(h, "是否终态")
        has_transition = (
            _header_has(h, "动作名")
            and _header_has(h, "前置状态")
            and _header_has(h, "目标状态")
            and _header_has(h, "失败与逆向")
        )
        if has_state_list:
            if not _header_has(h, "所属对象"):
                errors.append({
                    "code": "missing_state_object_column",
                    "message": "8 列状态清单缺少「所属对象」列，无法按对象校验状态机",
                    "line": t["line"],
                    "object": None,
                })
                continue
            state_tables.append(t)
            continue
        if has_transition:
            transition_tables.append(t)
            continue
        legacy_tables.append(t)

    if not state_tables and not transition_tables:
        return _extract_legacy_state_machines(legacy_tables, headings), errors

    objects: dict[str, dict[str, Any]] = {}
    for t in state_tables:
        h = t["headers"]
        heading = _nearest_state_heading(headings, t["line"])
        for row_idx, row in enumerate(t["rows"]):
            row_line = t["line"] + 2 + row_idx
            name = _table_cell(h, row, "状态名")
            if not name:
                continue
            obj = _table_cell(h, row, "所属对象")
            key = _table_cell(h, row, "英文键")
            lifecycle = _table_cell(h, row, "生命周期类型")
            initial_raw = _table_cell(h, row, "初始状态")
            editable = _table_cell(h, row, "可编辑性")
            terminal_raw = _table_cell(h, row, "是否终态")
            meaning = _table_cell(h, row, "业务含义")

            if not obj:
                errors.append({
                    "code": "missing_state_object_column",
                    "message": f"状态“{name}”缺少所属对象",
                    "line": row_line,
                    "object": None,
                })
                continue
            if lifecycle not in VALID_LIFECYCLES:
                errors.append({
                    "code": "invalid_lifecycle_type",
                    "message": f"对象“{obj}”的生命周期类型“{lifecycle}”非法，只允许 {'/'.join(VALID_LIFECYCLES)}",
                    "line": row_line,
                    "object": obj,
                    "value": lifecycle,
                })
            if initial_raw not in VALID_INITIAL_FLAGS:
                errors.append({
                    "code": "invalid_initial_flag",
                    "message": f"状态“{name}”的初始状态“{initial_raw}”非法，只允许 是/否",
                    "line": row_line,
                    "object": obj,
                    "state": name,
                    "value": initial_raw,
                })
            if editable not in VALID_EDITABILITY:
                errors.append({
                    "code": "invalid_editable_value",
                    "message": f"状态“{name}”的可编辑性“{editable}”非法，只允许 {'/'.join(VALID_EDITABILITY)}",
                    "line": row_line,
                    "object": obj,
                    "state": name,
                    "value": editable,
                })
            if not _STATE_KEY_RE.fullmatch(key or ""):
                errors.append({
                    "code": "invalid_state_key",
                    "message": f"状态“{name}”的英文键“{key}”非法，只允许小写字母、数字和下划线",
                    "line": row_line,
                    "object": obj,
                    "state": name,
                    "key": key,
                })

            bucket = objects.setdefault(obj, {
                "title": heading["title"] if heading else obj,
                "line": t["line"],
                "states": [],
                "lifecycles": set(),
                "keys": {},
            })
            if key in bucket["keys"] and bucket["keys"][key] != name:
                errors.append({
                    "code": "invalid_state_key",
                    "message": f"对象“{obj}”的英文键“{key}”重复，同一对象内必须唯一",
                    "line": row_line,
                    "object": obj,
                    "state": name,
                    "key": key,
                })
            bucket["keys"][key] = name
            bucket["lifecycles"].add(lifecycle)
            bucket["states"].append({
                "name": name,
                "key": key,
                "object": obj,
                "lifecycle": lifecycle,
                "initial": initial_raw == "是",
                "terminal": terminal_raw == "是",
                "editable": editable,
                "meaning": meaning,
                "is_terminal": terminal_raw == "是",
                "line": row_line,
                "transitions": [],
            })

    transitions_by_object: dict[str, list[dict[str, Any]]] = {}
    for t in transition_tables:
        h = t["headers"]
        for row_idx, row in enumerate(t["rows"]):
            row_line = t["line"] + 2 + row_idx
            action = _table_cell(h, row, "动作名")
            obj = _table_cell(h, row, "所属对象")
            if not action or not obj:
                continue
            from_states = _quoted_states(_table_cell(h, row, "前置状态"))
            to_states = _quoted_states(_table_cell(h, row, "目标状态"))
            failure_states = _quoted_states(_table_cell(h, row, "失败与逆向"))
            transition = {
                "trigger": action,
                "action": action,
                "object": obj,
                "from": "、".join(from_states),
                "to": "、".join(to_states),
                "from_states": from_states,
                "to_states": to_states,
                "operator": _table_cell(h, row, "执行角色"),
                "condition": _table_cell(h, row, "前置条件与副作用"),
                "failure": _table_cell(h, row, "失败与逆向"),
                "failure_states": failure_states,
                "line": row_line,
            }
            if transition["operator"] in _MISSING_ROLE_VALUES:
                errors.append({
                    "code": "missing_transition_role",
                    "message": f"迁移“{action}”缺少执行角色，必须写清执行角色；系统动作写“系统”",
                    "line": row_line,
                    "object": obj,
                    "action": action,
                    "value": transition["operator"],
                })
            transitions_by_object.setdefault(obj, []).append(transition)

    machines: list[dict[str, Any]] = []
    enum_states: dict[str, dict[str, str]] = {}
    for obj, bucket in objects.items():
        transitions = transitions_by_object.get(obj, [])
        state_names = {state["name"] for state in bucket["states"]}
        lifecycles = {value for value in bucket["lifecycles"] if value in VALID_LIFECYCLES}
        if len(lifecycles) > 1:
            errors.append({
                "code": "inconsistent_object_lifecycle",
                "message": f"对象“{obj}”的状态写了多个生命周期类型：{'、'.join(sorted(lifecycles))}",
                "line": bucket["line"],
                "object": obj,
                "values": sorted(lifecycles),
            })
        lifecycle = next(iter(lifecycles), "")
        if lifecycle == "仅枚举":
            for state in bucket["states"]:
                enum_states.setdefault(state["name"], {})[obj] = state["name"]

        for state in bucket["states"]:
            outgoing = [
                trans for trans in transitions
                if state["name"] in trans.get("from_states", [])
            ]
            state["transitions"] = outgoing
            if lifecycle == "仅枚举":
                continue
            if state["terminal"] and outgoing:
                errors.append({
                    "code": "terminal_with_outgoing",
                    "message": f"终态“{state['name']}”仍有出边，终态不能再流转",
                    "line": state["line"],
                    "object": obj,
                    "state": state["name"],
                })
            if not state["terminal"] and not outgoing:
                errors.append({
                    "code": "non_terminal_without_outgoing",
                    "message": f"非终态“{state['name']}”没有出边，状态机悬空",
                    "line": state["line"],
                    "object": obj,
                    "state": state["name"],
                })

        for state in bucket["states"]:
            if state["initial"] or lifecycle == "仅枚举":
                continue
            incoming = [
                trans for trans in transitions
                if state["name"] in trans.get("to_states", [])
            ]
            if not incoming:
                errors.append({
                    "code": "non_initial_state_unreachable",
                    "message": f"非初始状态“{state['name']}”没有任何入边，无法到达",
                    "line": state["line"],
                    "object": obj,
                    "state": state["name"],
                })

        if lifecycle == "单向" and not any(state["terminal"] for state in bucket["states"]):
            errors.append({
                "code": "missing_terminal_for_oneway",
                "message": f"单向对象“{obj}”没有任何终态",
                "line": bucket["line"],
                "object": obj,
            })

        for trans in transitions:
            for ref in trans.get("failure_states", []):
                if ref not in state_names:
                    errors.append({
                        "code": "invalid_failure_reference",
                        "message": f"失败与逆向引用了对象“{obj}”不存在状态“{ref}”",
                        "line": trans["line"],
                        "object": obj,
                        "state": ref,
                    })

        machines.append({
            "entity": obj,
            "title": bucket["title"],
            "line": bucket["line"],
            "states": bucket["states"],
            "transitions": transitions,
            "legacy_state_table": False,
        })

    for trans in (item for bucket in transitions_by_object.values() for item in bucket):
        for ref in trans.get("from_states", []) + trans.get("to_states", []):
            owners = enum_states.get(ref, {})
            for owner in owners:
                if owner != trans.get("object"):
                    continue
                errors.append({
                    "code": "enum_object_in_transition",
                    "message": f"仅枚举对象“{owner}”的状态“{ref}”出现在流转表中",
                    "line": trans["line"],
                    "object": owner,
                    "state": ref,
                })

    machines.extend(_extract_legacy_state_machines(legacy_tables, headings))
    return machines, errors


def _extract_states(pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    states = []
    seen = set()
    for page in pages:
        raw = page.get("attributes", {}).get("states", "")
        # 整行声明「无状态机」（含「无独立状态机」）时该页没有状态机；
        # 括号里的说明文字不能按标点切成状态名。
        if re.search(r"无.{0,6}状态机", raw):
            continue
        for name in re.split(r"[,，、/；;|]+", raw):
            name = name.strip()
            # 排除“无状态机（xx页）”等散文片段：表示该页无状态机，并非状态名；
            # 同时排除括号不配对（被逗号切碎的句子残片）与纯描述文本。
            if not name or name in {"无", "无状态机", "不适用"} or name in seen:
                continue
            if "状态机" in name:
                # 状态机名称（如「查看授权状态机」）不是状态名
                continue
            if len(name) > 12:
                # 说明性长句不是状态名
                continue
            if name.startswith("无状态机"):
                continue
            if name.count("（") != name.count("）") or name.count("(") != name.count(")"):
                continue
            if any(kw in name for kw in ("状态操作按", "状态系统自动判定", "状态按", "保存触发", "展示态由", "借阅记录按", "资料状态按", "签署记录按", "检查项状态为", "条目状态为", "用户状态为", "角色状态为", "流程状态为", "公告状态为", "机构状态为", "仅展示已发布公告")):
                continue
            seen.add(name)
            states.append({"name": name, "line": page.get("line"), "page_id": page.get("id")})
    return states


def extract_document_entities(content: str) -> list[dict[str, Any]]:
    """提取下游文档中使用同一固定标题结构的实体，不执行 Design 必填校验。"""
    lines = content.splitlines()
    headings = _split_heading_lines(content)
    nodes: list[dict[str, Any]] = []
    for index, heading in enumerate(headings):
        if not heading.get("entity_type"):
            continue
        parent = _nearest_parent(nodes, len(nodes), heading["level"])
        node = {
            "type": heading["entity_type"],
            "name": heading["name"],
            "line": heading["line"],
            "level": heading["level"],
            "attributes": _extract_attributes(_segment_for_heading(lines, headings, index)),
            "parent": parent,
        }
        node["page_name"] = _ancestor_name(parent, "page")
        node["block_name"] = _ancestor_name(parent, "block")
        nodes.append(node)
    return nodes


def _ancestor_name(node: dict[str, Any] | None, entity_type: str) -> str | None:
    current = node
    while current:
        if current.get("type") == entity_type:
            return current.get("name")
        current = current.get("parent")
    return None


def _compile_experience(project_root: Path, guide_entries: list[dict[str, Any]],
                        pages: list[dict[str, Any]]) -> dict[str, Any]:
    """汇总体验指南：只做非阻断信息，不写入 errors，也不改变 summary 键。"""
    has_design_md = False
    layout_pages: list[str] = []
    for entry in guide_entries:
        rel = entry.get("path")
        if not isinstance(rel, str):
            continue
        path = (project_root / DESIGN_ROOT / rel).resolve()
        if path.name == "DESIGN.md" and path.is_file():
            has_design_md = True
        if not path.is_file():
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for match in re.finditer(r"(?m)^###\s*页面布局[：:]\s*(.+?)\s*$", content):
            name = match.group(1).strip()
            if name and name not in layout_pages:
                layout_pages.append(name)
    design_pages = [
        page.get("name").strip()
        for page in pages
        if isinstance(page, dict) and isinstance(page.get("name"), str) and page.get("name").strip()
    ]
    missing_pages = [name for name in design_pages if name not in layout_pages]
    orphan_pages = [name for name in layout_pages if name not in design_pages]
    return {
        "has_design_md": has_design_md,
        "layout_pages": layout_pages,
        "missing_pages": missing_pages,
        "orphan_pages": orphan_pages,
    }


def compile_index(project_root: Path, require_current_format: bool = False) -> dict[str, Any]:
    """从设计集清单列出的正式 Design 文件编译结构索引。

    模块文件解析页面/区块/字段/操作/状态；系统基线、跨模块契约只解析实际存在的结构；
    设计地图只登记指纹，不进入页面实体。每个实体记录来源文件 ID、路径和章节。
    """
    manifest_path = project_root / MANIFEST_RELATIVE_PATH
    if not manifest_path.is_file():
        raise FileNotFoundError(f"设计集清单不存在: {manifest_path}")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"设计集清单无法解析: {manifest_path}: {exc}") from exc
    if not isinstance(manifest, dict):
        raise ValueError("设计集清单顶层必须是对象")
    files = manifest.get("files")
    if not isinstance(files, list):
        raise ValueError("设计集清单缺少 files 数组")

    merged: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "manifest_path": MANIFEST_RELATIVE_PATH.as_posix(),
        "file_sha256": {},
        "pages": [],
        "blocks": [],
        "fields": [],
        "operations": [],
        "states": [],
        "state_machines": [],
        "errors": [],
        "summary": {"files": 0, "pages": 0, "blocks": 0, "fields": 0, "operations": 0, "errors": 0},
    }
    id_seen: dict[str, str] = {}
    for entry in files:
        if not isinstance(entry, dict):
            continue
        fid = entry.get("id")
        ftype = entry.get("type")
        rel = entry.get("path")
        if not isinstance(fid, str) or not isinstance(rel, str):
            merged["errors"].append({"code": "invalid_manifest_entry", "message": f"清单条目缺少 id/path: {entry}", "file_id": None})
            continue
        if fid in id_seen:
            merged["errors"].append({"code": "duplicate_file_id", "message": f"重复文件 ID: {fid}", "file_id": fid})
        id_seen[fid] = rel
        # 非法 type 必须报错：此前会静默落入 _parse_nonmodule 返回 0 实体，
        # 表现为「编译成功但索引为空」，调用方会把「读不到」误当成「Design 没有问题」。
        if ftype not in VALID_TYPES:
            merged["errors"].append({
                "code": "invalid_type",
                "message": f"{rel}: type 只允许 {VALID_TYPES}: {ftype!r}",
                "file_id": fid,
            })
            continue
        path = (project_root / DESIGN_ROOT / rel).resolve()
        if not path.is_file():
            merged["errors"].append({"code": "design_file_missing", "message": f"Design 文件不存在: {rel}", "file_id": fid})
            continue
        raw = path.read_bytes()
        digest = _sha256(raw)
        merged["file_sha256"][fid] = digest
        content = raw.decode("utf-8")
        try:
            if ftype == "module":
                parsed = _parse_design(content, digest, require_current_format=require_current_format)
            else:
                parsed = _parse_nonmodule(content, digest, ftype)
        except ValueError as exc:
            merged["errors"].append({"code": "parse_error", "message": f"{rel}: {exc}", "file_id": fid})
            continue
        _merge_parsed(merged, parsed, fid, rel)
    guide_entries = [
        entry for entry in files
        if isinstance(entry, dict) and entry.get("type") == "guide" and isinstance(entry.get("path"), str)
    ]
    if guide_entries:
        merged["experience"] = _compile_experience(project_root, guide_entries, merged["pages"])
    _validate_contract_fields(project_root, merged, files)
    merged["summary"]["files"] = len(id_seen)
    merged["summary"]["errors"] = len(merged["errors"])
    return merged


def _iter_markdown_tables(content: str) -> list[dict[str, Any]]:
    lines = content.splitlines()
    tables: list[dict[str, Any]] = []
    idx = 0
    while idx < len(lines):
        raw = lines[idx].strip()
        if not (raw.startswith("|") and raw.endswith("|")):
            idx += 1
            continue
        start = idx + 1
        block = [raw]
        idx += 1
        while idx < len(lines) and lines[idx].strip().startswith("|") and lines[idx].strip().endswith("|"):
            block.append(lines[idx].strip())
            idx += 1
        if len(block) < 3:
            continue
        headers = _split_table_row(block[0])
        separator = _split_table_row(block[1])
        if not headers or not _is_table_separator(separator) or len(separator) != len(headers):
            continue
        rows = [_split_table_row(line) for line in block[2:]]
        tables.append({"line": start, "headers": headers, "rows": rows})
    return tables


def _module_key(entry: dict[str, Any]) -> str | None:
    module = entry.get("module")
    if isinstance(module, str) and module.strip():
        return module.strip()
    path = entry.get("path")
    if isinstance(path, str) and path.strip():
        return Path(path).name.removesuffix(".md")
    return None


def _resolve_contract_module(name: str, module_entries: list[dict[str, Any]]) -> str | None:
    for entry in module_entries:
        module = entry.get("module")
        if isinstance(module, str) and module.strip() == name:
            return _module_key(entry)
    for entry in module_entries:
        path = entry.get("path")
        if isinstance(path, str) and Path(path).name.removesuffix(".md") == name:
            return _module_key(entry)
    return None


_FIELD_SECTION_TITLES = {
    "字段", "字段表", "字段清单", "字段规格", "字段说明", "字段定义", "字段与列", "字段和列",
}
_FIELD_NAME_HEADERS = ("字段名", "字段名称", "字段", "名称")
_GENERIC_FIELD_CANDIDATES = {"字段", "字段名", "字段名称", "名称", "说明", "字段清单"}


def _is_field_section_title(title: str) -> bool:
    normalized = _normalize_label(title)
    if normalized in _FIELD_SECTION_TITLES:
        return True
    return normalized.endswith("字段表") or normalized.endswith("字段清单")


def _field_section_ranges(
    lines: list[str], headings: list[dict[str, Any]],
) -> list[tuple[int, int]]:
    ranges: list[tuple[int, int]] = []
    for index, heading in enumerate(headings):
        if not _is_field_section_title(heading["title"]):
            continue
        start = heading["line"] + 1
        end = _heading_scope_end(headings, index, len(lines))
        ranges.append((start, end))
    return ranges


def _table_blocks_in_range(
    lines: list[str], start: int, end: int,
) -> list[dict[str, Any]]:
    tables: list[dict[str, Any]] = []
    index = start
    while index <= end:
        raw = lines[index - 1].strip()
        if not (raw.startswith("|") and raw.endswith("|")):
            index += 1
            continue
        block_start = index
        block: list[str] = [raw]
        index += 1
        while index <= end:
            candidate = lines[index - 1].strip()
            if not (candidate.startswith("|") and candidate.endswith("|")):
                break
            block.append(candidate)
            index += 1
        if len(block) < 2:
            continue
        headers = _split_table_row(block[0])
        separator = _split_table_row(block[1])
        if not headers or not _is_table_separator(separator) or len(separator) != len(headers):
            continue
        rows = [_split_table_row(item) for item in block[2:]]
        tables.append({"line": block_start, "headers": headers, "rows": rows})
    return tables


def _looks_like_field_name(value: str) -> bool:
    name = _normalize_label(value).strip()
    if not name or name in _GENERIC_FIELD_CANDIDATES:
        return False
    if len(name) > 40:
        return False
    return not re.fullmatch(r"[-—:：|]+", name)


def _module_field_evidence(
    content: str, structured_fields: set[str],
) -> tuple[str, set[str]]:
    """返回模块字段证据状态：structured / compact_parsed / compact_unparsed / missing。

    紧凑字段只用于跨模块契约比对，不进入公开索引的 pages/blocks/fields 结构；因此不会
    改变设计文件指纹或页面实体。只有无法确定字段名时才降级为 compact_unparsed。
    """
    lines = content.splitlines()
    headings = _split_heading_lines(content)
    fields: set[str] = set(structured_fields)
    parsed_compact = False
    unparsed_evidence = False
    saw_field_section = False

    for start, end in _field_section_ranges(lines, headings):
        saw_field_section = True
        for table in _table_blocks_in_range(lines, start, end):
            headers = table["headers"]
            rows = table["rows"]
            nonempty_rows = [cells for cells in rows if any(cell.strip() for cell in cells)]
            if not nonempty_rows:
                continue
            column = next(
                (i for i, header in enumerate(headers) if any(key in header for key in _FIELD_NAME_HEADERS)),
                0 if headers else None,
            )
            if column is None or column >= len(headers):
                unparsed_evidence = True
                continue
            for cells in nonempty_rows:
                if column >= len(cells):
                    unparsed_evidence = True
                    continue
                name = _normalize_label(cells[column])
                if _looks_like_field_name(name):
                    fields.add(name)
                    parsed_compact = True
                elif any(cell.strip() for cell in cells):
                    unparsed_evidence = True

        for raw_line in lines[start - 1:end]:
            line = raw_line.strip()
            if not line or line.startswith("|") or line.startswith("<!--"):
                continue
            bullet = re.match(r"^[-*+]\s+(.+)$", line)
            if bullet:
                item = bullet.group(1).strip()
                match = re.match(
                    r"^(?:\*\*)?([^：:|]{1,40}?)(?:\*\*)?\s*[:：]\s*(.+)$",
                    item,
                )
                if match:
                    name = _normalize_label(match.group(1))
                    value = match.group(2).strip()
                    if _looks_like_field_name(name) and value:
                        fields.add(name)
                        parsed_compact = True
                    elif name in _GENERIC_FIELD_CANDIDATES:
                        candidates = [
                            token.strip()
                            for token in re.split(r"[、,，/／]", value)
                            if _looks_like_field_name(token)
                        ]
                        if candidates:
                            unparsed_evidence = True
                    continue
                candidates = [
                    token.strip()
                    for token in re.split(r"[、,，/／]", item)
                    if _looks_like_field_name(token)
                ]
                if candidates:
                    unparsed_evidence = True
                continue
            if line.startswith("#"):
                continue
            candidates = [
                token.strip()
                for token in re.split(r"[、,，/／]", line)
                if _looks_like_field_name(token)
            ]
            if candidates:
                unparsed_evidence = True

    if structured_fields:
        return "structured", fields
    if parsed_compact:
        return "compact_parsed", fields
    if saw_field_section and unparsed_evidence:
        return "compact_unparsed", set()
    return "missing", set()


def _validate_contract_fields(project_root: Path, merged: dict[str, Any], files: list[Any]) -> None:
    """校验跨模块契约的「传递字段清单」在上下游模块字段中双侧同名。

    单模块项目没有契约文件时直接跳过；旧契约没有「传递字段清单」列时只在诊断中提示，
    不报新增 error。
    """
    module_entries = [
        entry for entry in files
        if isinstance(entry, dict) and entry.get("type") == "module" and isinstance(entry.get("path"), str)
    ]
    if not module_entries:
        return
    module_fields: dict[str, set[str]] = {}
    module_evidence: dict[str, tuple[str, set[str]]] = {}
    module_paths: dict[str, str] = {}
    path_to_key: dict[str, str] = {}
    for entry in module_entries:
        key = _module_key(entry)
        path = entry.get("path")
        if key:
            module_fields.setdefault(key, set())
            path_to_key[str(path)] = key
    for field in merged.get("fields", []):
        if not isinstance(field, dict):
            continue
        key = path_to_key.get(str(field.get("source_path", "")))
        name = field.get("name")
        if key and isinstance(name, str) and name.strip():
            module_fields[key].add(name.strip())

    for entry in module_entries:
        key = _module_key(entry)
        rel = entry.get("path")
        if not key or not isinstance(rel, str):
            continue
        module_paths[key] = rel
        try:
            content = (project_root / DESIGN_ROOT / rel).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            content = ""
        status, fields = _module_field_evidence(content, module_fields.get(key, set()))
        module_evidence[key] = (status, fields)
    missing_reported: set[str] = set()

    def require_module_fields(module_key: str) -> bool:
        status, _ = module_evidence.get(module_key, ("missing", set()))
        if status != "missing":
            return True
        if module_key not in missing_reported:
            missing_reported.add(module_key)
            merged["errors"].append({
                "code": "module_fields_unparsed",
                "message": (
                    f"模块“{module_paths.get(module_key, module_key)}”没有任何可解析的字段表、"
                    f"字段清单或字段段落；跨模块契约无法核对传递字段"
                ),
                "module": module_key,
                "file": module_paths.get(module_key),
            })
        return False

    for entry in files:
        if not isinstance(entry, dict) or entry.get("type") != "contract":
            continue
        rel = entry.get("path")
        if not isinstance(rel, str):
            continue
        contract_path = project_root / DESIGN_ROOT / rel
        if not contract_path.is_file():
            continue
        try:
            content = contract_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for table in _iter_markdown_tables(content):
            headers = table["headers"]
            if not (_header_has(headers, "上游模块") and _header_has(headers, "下游模块")):
                continue
            if not _header_has(headers, "传递字段清单"):
                continue
            for row in table["rows"]:
                upstream = _table_cell(headers, row, "上游模块")
                downstream = _table_cell(headers, row, "下游模块")
                raw_fields = _table_cell(headers, row, "传递字段清单")
                field_names = [
                    token.strip()
                    for token in re.split(r"[、,，]", raw_fields)
                    if token.strip() and token.strip() not in {"—", "-", "无"}
                ]
                if not field_names:
                    continue
                resolved_up = _resolve_contract_module(upstream, module_entries) if upstream else None
                resolved_down = _resolve_contract_module(downstream, module_entries) if downstream else None
                if resolved_up is None:
                    merged["errors"].append({
                        "code": "contract_module_unknown",
                        "message": f"契约“{rel}”的上游模块“{upstream}”不在设计集清单的模块中",
                        "contract_file": rel,
                        "module": upstream,
                        "side": "上游",
                    })
                if resolved_down is None:
                    merged["errors"].append({
                        "code": "contract_module_unknown",
                        "message": f"契约“{rel}”的下游模块“{downstream}”不在设计集清单的模块中",
                        "contract_file": rel,
                        "module": downstream,
                        "side": "下游",
                    })
                if resolved_up is None or resolved_down is None:
                    continue
                if not (require_module_fields(resolved_up) and require_module_fields(resolved_down)):
                    continue
                up_status, up_fields = module_evidence.get(resolved_up, ("missing", set()))
                down_status, down_fields = module_evidence.get(resolved_down, ("missing", set()))
                for field_name in field_names:
                    missing_up = (
                        up_status in {"structured", "compact_parsed"}
                        and field_name not in up_fields
                    )
                    missing_down = (
                        down_status in {"structured", "compact_parsed"}
                        and field_name not in down_fields
                    )
                    if not (missing_up or missing_down):
                        continue
                    missing_side = "两侧" if missing_up and missing_down else ("上游" if missing_up else "下游")
                    merged["errors"].append({
                        "code": "contract_field_missing",
                        "message": f"契约“{rel}”的传递字段“{field_name}”在{missing_side}模块字段中不存在",
                        "contract_file": rel,
                        "field": field_name,
                        "missing_side": missing_side,
                    })


def _merge_parsed(merged: dict[str, Any], parsed: dict[str, Any], fid: str, rel: str) -> None:
    """把单个文件的解析结果合并进总索引，并给实体附加来源文件信息。"""
    for key in ("pages", "blocks", "fields", "operations"):
        for item in parsed.get(key, []):
            if isinstance(item, dict):
                item["source_file_id"] = fid
                item["source_path"] = rel
            merged[key].append(item)
    # 合并状态机及状态
    for sm in parsed.get("state_machines", []):
        sm["id"] = f"SM-{len(merged.get('state_machines', [])) + 1:03d}"
        sm["source_file_id"] = fid
        sm["source_path"] = rel
        merged.setdefault("state_machines", []).append(sm)
        for s in sm.get("states", []):
            s_name = s.get("name")
            if s_name and not any(existing.get("name") == s_name and existing.get("entity") == sm.get("entity") for existing in merged["states"]):
                merged["states"].append({
                    "name": s_name,
                    "entity": sm.get("entity"),
                    "meaning": s.get("meaning", ""),
                    "is_terminal": s.get("is_terminal", False),
                    "line": s.get("line"),
                    "machine_id": sm["id"],
                    "source_file_id": fid,
                    "source_path": rel,
                    "source": "state_machine",
                })
    # 兼容页面「主要状态」属性来源的非状态机状态
    for item in parsed.get("states", []):
        if isinstance(item, dict):
            s_name = item.get("name")
            if s_name and not any(existing.get("name") == s_name for existing in merged["states"]):
                item["source_file_id"] = fid
                item["source_path"] = rel
                item["source"] = "page_attribute"
                merged["states"].append(item)
    for err in parsed.get("errors", []):
        if isinstance(err, dict) and "file_id" not in err:
            err["file_id"] = fid
        merged["errors"].append(err)
    merged["summary"]["pages"] += len(parsed.get("pages", []))
    merged["summary"]["blocks"] += len(parsed.get("blocks", []))
    merged["summary"]["fields"] += len(parsed.get("fields", []))
    merged["summary"]["operations"] += len(parsed.get("operations", []))


def _parse_nonmodule(content: str, digest: str, ftype: str) -> dict[str, Any]:
    """解析系统基线、跨模块契约或设计地图的结构。

    只登记文件级指纹和章节标题；不要求页面/区块/字段/操作结构，不伪造页面。
    标题结构可被地图引用检查和章节导航使用。
    """
    headings = _split_heading_lines(content)
    state_machines: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    if ftype in ("system", "contract"):
        state_machines, errors = _extract_state_machines(content)
    return {
        "schema_version": SCHEMA_VERSION,
        "file_sha256": digest,
        "pages": [],
        "blocks": [],
        "fields": [],
        "operations": [],
        "states": [],
        "state_machines": state_machines,
        "errors": errors,
        "headings": [
            {"level": h["level"], "title": h["title"], "line": h["line"]}
            for h in headings
        ],
    }


def _canonical_index(value: dict[str, Any]) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def write_index(project_root: Path, data: dict[str, Any]) -> Path:
    target = index_path(project_root)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(_canonical_index(data), encoding="utf-8")
    return target


def load_index(project_root: Path) -> dict[str, Any]:
    target = index_path(project_root)
    if not target.is_file():
        raise FileNotFoundError(f"Design 索引不存在: {target}")
    try:
        value = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Design 索引无法读取: {target}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError("Design 索引顶层必须是对象")
    return value


def validate_index(project_root: Path, stored: dict[str, Any] | None = None, require_current_format: bool = False) -> tuple[bool, dict[str, Any], str | None]:
    try:
        expected = compile_index(project_root, require_current_format=require_current_format)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        return False, {}, str(exc)
    if stored is None:
        try:
            stored = load_index(project_root)
        except (OSError, ValueError) as exc:
            return False, expected, str(exc)
    if stored != expected:
        if stored.get("file_sha256") != expected.get("file_sha256"):
            reason = "Design 文件指纹不一致"
            return False, expected, reason
        # 兼容旧版本未编译 state_machines 的存储索引
        stored_cmp = {k: v for k, v in stored.items() if k not in ("state_machines",)}
        expected_cmp = {k: v for k, v in expected.items() if k not in ("state_machines",)}
        if stored_cmp != expected_cmp:
            # 若仅因 states 丰富了状态机实体，而核心结构完全一致，视为兼容
            stored_core = {k: v for k, v in stored_cmp.items() if k != "states"}
            expected_core = {k: v for k, v in expected_cmp.items() if k != "states"}
            if stored_core != expected_core:
                reason = "索引内容与 Design 文件的确定性编译结果不一致"
                return False, expected, reason
    if expected.get("errors"):
        if _is_unsupported_format(expected):
            return False, expected, "Design 索引无法编译（不支持的格式）"
        if any(isinstance(item, dict) and item.get("code") == "invalid_type" for item in expected["errors"]):
            return False, expected, "设计集清单存在非法 type，索引不可用（此前会静默编译为空索引）"
        # 非致命错误（missing_attribute / block_without_items 等）不阻碍索引使用
        # 下游 _compare_indexed_structure 仍可从已解析实体中做有效对比
    return True, expected, None


def _is_unsupported_format(data: dict[str, Any] | None) -> bool:
    return bool(data and any(item.get("code") == "unsupported_format" for item in data.get("errors", []) if isinstance(item, dict)))


_PAGE_EXTRACTION_EMPTY_MESSAGE = (
    "Design 索引页面实体为空（page_extraction_empty）：已提取区块/字段/操作但没有页面，"
    "页面层对账会静默空转，调用方须先修正页面标题写法"
)


# 与 unsupported_format 的区别：unsupported_format 是旧格式项目（实体全空），属既定迁移范围，
# 调用方继续降级为 legacy；page_extraction_empty 是实体齐了、只有页面层没提出来，属设计文件缺陷，
# 必须让调用方看见并修正，不得静默当作“Design 为空”或降级。
def _has_page_extraction_empty(data: dict[str, Any] | None) -> bool:
    if not data:
        return False
    return any(
        isinstance(item, dict) and item.get("code") == "page_extraction_empty"
        for item in data.get("errors", [])
    )


def load_verified_index(project_root: Path) -> tuple[dict[str, Any] | None, str | None, bool]:
    """下游读取入口：有索引时先校验；无索引时从 Design 集合内存编译。

    返回 (index, error, from_file)。索引永远不能绕过 Design 文件指纹和结构校验。
    """
    try:
        stored = load_index(project_root)
    except FileNotFoundError:
        try:
            compiled = compile_index(project_root)
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            return None, str(exc), False
        if compiled.get("errors"):
            if _is_unsupported_format(compiled):
                return compiled, None, False
            if any(isinstance(i, dict) and i.get("code") == "invalid_type" for i in compiled["errors"]):
                return None, "设计集清单存在非法 type，索引不可用：调用方须先修正清单", False
            if _has_page_extraction_empty(compiled):
                return None, _PAGE_EXTRACTION_EMPTY_MESSAGE, False
            # 非致命错误仍可使用已解析实体做对比
        return compiled, None, False
    except ValueError as exc:
        return None, str(exc), True
    valid, expected, reason = validate_index(project_root, stored)
    # 先判关键空集：否则已有旧落盘索引时，新增错误码会让 stored != expected，
    # 原因被“索引内容与 Design 文件的确定性编译结果不一致”这类泛化描述掩盖，
    # 调用方会往错误方向排查。page_extraction_empty 与 unsupported_format 互斥，不会误伤旧格式降级。
    if _has_page_extraction_empty(expected):
        return None, _PAGE_EXTRACTION_EMPTY_MESSAGE, True
    if not valid:
        if _is_unsupported_format(expected):
            return expected, None, True
        return None, reason, True
    return expected, None, True


def _transition_roles(raw: str) -> set[str]:
    return {part.strip() for part in _ROLE_SPLIT_RE.split(raw or "") if part.strip()}


def _state_machine_diagnostics(data: dict[str, Any]) -> list[dict[str, Any]]:
    """状态机的非阻断结构诊断，只报疑似结构问题，不改退出码。"""
    diagnostics: list[dict[str, Any]] = []
    for machine in data.get("state_machines", []):
        if not isinstance(machine, dict) or machine.get("legacy_state_table"):
            continue
        obj = str(machine.get("entity") or "")
        source_file_id = machine.get("source_file_id")
        transitions = [t for t in machine.get("transitions", []) if isinstance(t, dict)]
        states = [s for s in machine.get("states", []) if isinstance(s, dict)]
        state_names = {str(s.get("name")) for s in states}
        terminal_names = {
            str(s.get("name")) for s in states
            if s.get("is_terminal") or s.get("terminal")
        }
        forward_edges: dict[str, set[str]] = {}
        for trans in transitions:
            for from_state in trans.get("from_states", []):
                forward_edges.setdefault(str(from_state), set()).update(
                    str(to_state) for to_state in trans.get("to_states", [])
                )

        groups: dict[tuple[tuple[str, ...], tuple[str, ...]], list[dict[str, Any]]] = {}
        for trans in transitions:
            from_states = tuple(trans.get("from_states", []))
            to_states = tuple(trans.get("to_states", []))
            if not from_states or not to_states:
                continue
            key = (tuple(sorted(from_states)), tuple(sorted(to_states)))
            groups.setdefault(key, []).append(trans)
        for (from_key, to_key), group in groups.items():
            for index, first in enumerate(group):
                for second in group[index + 1:]:
                    roles = _transition_roles(str(first.get("operator") or "")) & _transition_roles(str(second.get("operator") or ""))
                    if not roles:
                        continue
                    human_roles = roles - {"系统"}
                    severity = "warning" if human_roles else "info"
                    diagnostics.append({
                        "code": "state_dup_transition",
                        "severity": severity,
                        "message": (
                            f"对象“{obj}”存在同前置、同目标的重复迁移："
                            f"“{'、'.join(from_key)}”→“{'、'.join(to_key)}”，执行角色交集："
                            f"{'、'.join(sorted(roles))}"
                        ),
                        "object": obj,
                        "state": "→".join((("、".join(from_key)), ("、".join(to_key)))),
                        "line": second.get("line"),
                        "source_file_id": source_file_id,
                        "actions": [first.get("action"), second.get("action")],
                        "roles": sorted(roles),
                    })

        for trans in transitions:
            from_states = [str(item) for item in trans.get("from_states", [])]
            if not from_states:
                continue
            for failure_state in dict.fromkeys(str(item) for item in trans.get("failure_states", [])):
                if failure_state not in state_names:
                    continue
                if failure_state in terminal_names:
                    continue
                if failure_state in from_states:
                    continue
                reachable = {failure_state}
                queue = [failure_state]
                while queue:
                    current = queue.pop()
                    for next_state in forward_edges.get(current, set()):
                        if next_state in reachable:
                            continue
                        reachable.add(next_state)
                        queue.append(next_state)
                if reachable & set(from_states):
                    continue
                diagnostics.append({
                    "code": "reverse_edge_no_forward_path",
                    "severity": "warning",
                    "message": (
                        f"对象“{obj}”的失败或逆向状态“{failure_state}”无法沿正向流转回到前置状态"
                        f"“{'、'.join(from_states)}”，回退后没有正向出路"
                    ),
                    "object": obj,
                    "state": failure_state,
                    "line": trans.get("line"),
                    "source_file_id": source_file_id,
                    "action": trans.get("action"),
                })

    diagnostics.sort(key=lambda item: (
        str(item.get("source_file_id") or ""),
        str(item.get("object") or ""),
        int(item.get("line") or 0),
        str(item.get("code") or ""),
    ))
    return diagnostics


def _extraction_diagnostics(project_root: Path, data: dict[str, Any]) -> list[dict[str, Any]]:
    """CLI 层提取诊断：让「输入非空但输出为空」与「确实没有实体」在输出上可区分。

    只出现在命令输出里，不写入索引文件——写索引会改变指纹，导致既有落盘索引被判失效，
    反而把项目推回 legacy 回退路径。
    """
    diagnostics: list[dict[str, Any]] = []
    try:
        manifest = json.loads((project_root / MANIFEST_RELATIVE_PATH).read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return diagnostics
    files = manifest.get("files") if isinstance(manifest, dict) else None
    if not isinstance(files, list):
        return diagnostics
    typed = [e for e in files if isinstance(e, dict) and e.get("type") in ("module", "system", "contract")]
    summary = data.get("summary") or {}
    entity_total = sum(int(summary.get(k) or 0) for k in ("pages", "blocks", "fields", "operations"))
    if typed and entity_total == 0:
        diagnostics.append({
            "code": "no_entities_extracted",
            "message": (f"清单含 {len(typed)} 个非 map 正式文件，但未提取到任何页面/区块/字段/操作实体；"
                        f"请确认这些文件是否符合当前 Design 模板结构"),
        })
    legacy_machines = [
        machine for machine in data.get("state_machines", [])
        if isinstance(machine, dict) and machine.get("legacy_state_table")
    ]
    if legacy_machines:
        diagnostics.append({
            "code": "legacy_state_table",
            "message": f"检测到 {len(legacy_machines)} 个旧六列状态机，已兼容解析；建议升级到 8 列状态清单 + 7 列流转表",
            "entities": [str(machine.get("entity", "")) for machine in legacy_machines],
        })
    contract_entries = [e for e in typed if e.get("type") == "contract"]
    for entry in contract_entries:
        rel = entry.get("path")
        if not isinstance(rel, str):
            continue
        path = (project_root / DESIGN_ROOT / rel).resolve()
        if not path.is_file():
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        tables = [
            table for table in _iter_markdown_tables(content)
            if _header_has(table["headers"], "上游模块") and _header_has(table["headers"], "下游模块")
        ]
        if tables and not any(_header_has(table["headers"], "传递字段清单") for table in tables):
            diagnostics.append({
                "code": "legacy_contract_table",
                "message": f"契约“{rel}”仍是旧表头，缺少「传递字段清单」列，已跳过跨模块字段校验",
                "contract_file": rel,
            })
    module_entries = [e for e in typed if e.get("type") == "module"]
    contract_has_field_list = False
    for entry in contract_entries:
        rel = entry.get("path")
        if not isinstance(rel, str):
            continue
        path = (project_root / DESIGN_ROOT / rel).resolve()
        if not path.is_file():
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if any(_header_has(table["headers"], "传递字段清单") for table in _iter_markdown_tables(content)):
            contract_has_field_list = True
            break
    if module_entries and contract_has_field_list:
        for entry in module_entries:
            rel = entry.get("path")
            key = _module_key(entry)
            if not isinstance(rel, str) or not key:
                continue
            path = (project_root / DESIGN_ROOT / rel).resolve()
            if not path.is_file():
                continue
            try:
                content = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            status, _ = _module_field_evidence(content, set())
            if status == "compact_unparsed":
                diagnostics.append({
                    "code": "contract_field_unverifiable",
                    "message": (
                        f"模块“{rel}”的字段证据是非空紧凑描述，但无法解析出字段名；"
                        f"本轮跳过该模块的跨模块传递字段比对"
                    ),
                    "module": key,
                    "file": rel,
                })
    return diagnostics + _state_machine_diagnostics(data)


def _print_json(value: dict[str, Any]) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True))


def main() -> int:
    parser = argparse.ArgumentParser(description="Design 索引编译与确定性检查")
    subparsers = parser.add_subparsers(dest="command", required=True)
    for command in ("compile", "check"):
        sub = subparsers.add_parser(command)
        sub.add_argument("--project-root", required=True)
        sub.add_argument("--require-current-format", action="store_true")
    args = parser.parse_args()
    root = Path(args.project_root).resolve()

    if args.command == "compile":
        try:
            data = compile_index(root, require_current_format=args.require_current_format)
            target = write_index(root, data)
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            _print_json({"ok": False, "command": "compile", "error": str(exc)})
            return 2
        result = {
            "ok": not bool(data["errors"]),
            "command": "compile",
            "index_path": str(target),
            "file_sha256": data["file_sha256"],
            "summary": data["summary"],
            "errors": data["errors"],
            "diagnostics": _extraction_diagnostics(root, data),
        }
        _print_json(result)
        return 0 if result["ok"] else 1

    try:
        stored = load_index(root)
    except (OSError, ValueError) as exc:
        _print_json({"ok": False, "command": "check", "error": str(exc)})
        return 2
    valid, expected, reason = validate_index(root, stored, require_current_format=args.require_current_format)
    result = {
        "ok": valid,
        "command": "check",
        "index_path": str(index_path(root)),
        "file_sha256": expected.get("file_sha256", {}),
        "summary": expected.get("summary", {}),
        "errors": expected.get("errors", []),
        "diagnostics": _extraction_diagnostics(root, expected),
    }
    if reason:
        result["error"] = reason
    _print_json(result)
    return 0 if valid else 1


if __name__ == "__main__":
    sys.exit(main())
