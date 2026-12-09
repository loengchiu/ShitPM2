#!/usr/bin/env python3
"""只读校验 Prototype Mark 的 notes.md、路由标题和页面 DOM 锚点。

输入固定为 output/prototype/mark/notes.md、src/routes.js、src/pages/**/*.js、
src/app.js。脚本只输出 JSON，不写任何产品文件。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


CATEGORY_ORDER = ("口径", "权限", "流转", "校验", "结果")
ANCHORS = ("field", "input", "action", "page")
RESULT_TITLES = {"页面不存在", "无权访问", "403", "404"}
ENTRY_RE = re.compile(r"^(\d+)\s+([^\s]+)\s+(field|input|action|page)(?:\s+([^\s]+))?$")
TAG_RE = re.compile(r"<\s*(/?)\s*([A-Za-z][\w:-]*)([^<>]*?)(/?)\s*>", re.S)
ATTR_RE = re.compile(
    r"([^\s=/>]+)(?:\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|\{([^}]*)\}|([^\s>]+)))?"
)
SET_ATTR_RE = re.compile(
    r"setAttribute\s*\(\s*[\"'](data-field|data-operation|data-mark-scope)[\"']\s*,\s*([^)]+)\)"
)


def _clean(value: str) -> str:
    return value.replace("`", "").strip()


def _static_value(value: str | None) -> bool:
    return value is not None and "${" not in value


def _parse_attrs(raw: str) -> tuple[dict[str, str | None], set[str]]:
    attrs: dict[str, str | None] = {}
    dynamic: set[str] = set()
    for match in ATTR_RE.finditer(raw):
        name = match.group(1)
        if name in {"/", ">"}:
            continue
        if match.group(2) is not None:
            value = match.group(2)
        elif match.group(3) is not None:
            value = match.group(3)
        elif match.group(4) is not None:
            value = match.group(4)
            dynamic.add(name)
        elif match.group(5) is not None:
            value = match.group(5)
            dynamic.add(name)
        else:
            value = None
        attrs[name] = value
    return attrs, dynamic


def _anchor_type(tag: str, attrs: dict[str, str | None]) -> str | None:
    if "data-field" not in attrs:
        if "data-operation" in attrs:
            return "action"
        return None
    if tag in {"input", "select", "textarea", "label"}:
        return "input"
    if attrs.get("data-field-kind") == "input" or "proto-field-control" in (attrs.get("class") or ""):
        return "input"
    return "field"


def _scan_dom(source: str) -> tuple[dict[str, set[tuple[str, str]]], list[dict[str, Any]], list[dict[str, Any]]]:
    """返回静态锚点、动态锚点、扫描警告。"""
    static: dict[str, set[tuple[str, str]]] = {name: set() for name in ANCHORS}
    dynamic: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    stack: list[tuple[str, str | None]] = []

    for match in TAG_RE.finditer(source):
        closing, tag, raw_attrs, self_closing = match.groups()
        tag = tag.lower()
        line = source.count("\n", 0, match.start()) + 1
        if closing:
            for index in range(len(stack) - 1, -1, -1):
                if stack[index][0] == tag:
                    del stack[index:]
                    break
            continue

        attrs, dynamic_attrs = _parse_attrs(raw_attrs)
        parent_scope = next((scope for _, scope in reversed(stack) if scope), None)
        own_scope = attrs.get("data-mark-scope")
        scope = own_scope if _static_value(own_scope) else parent_scope
        anchor = _anchor_type(tag, attrs)
        if anchor == "action" and attrs.get("data-ignore-anchor") == "true":
            anchor = None
        if anchor:
            key = "data-operation" if anchor == "action" else "data-field"
            value = attrs.get(key)
            if key in dynamic_attrs or not _static_value(value):
                dynamic.append({
                    "type": anchor,
                    "scope": scope or "",
                    "line": line,
                    "value": value,
                })
            elif _clean(value or ""):
                static[anchor].add((_clean(value or ""), scope or ""))

        if tag not in {"br", "hr", "img", "input", "meta", "link", "source", "area", "base", "col", "embed", "param", "track", "wbr"} and not self_closing:
            stack.append((tag, scope))

    for match in SET_ATTR_RE.finditer(source):
        attr, raw_value = match.groups()
        anchor = "action" if attr == "data-operation" else "field"
        value = raw_value.strip()
        literal = re.fullmatch(r"[\"']([^\"']*)[\"']", value)
        line = source.count("\n", 0, match.start()) + 1
        if literal and _static_value(literal.group(1)):
            static[anchor].add((_clean(literal.group(1)), ""))
        else:
            dynamic.append({"type": anchor, "scope": "", "line": line, "value": value})
    return static, dynamic, warnings


def _parse_routes(text: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    routes: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    for block_match in re.finditer(r"\{([^{}]*?)\}", text, re.S):
        block = block_match.group(1)
        if "path:" not in block or "title:" not in block:
            continue
        path = re.search(r"\bpath\s*:\s*[\"'`]([^\"'`]*)[\"'`]", block)
        title = re.search(r"\btitle\s*:\s*[\"'`]([^\"'`]*)[\"'`]", block)
        page = re.search(r"\bpage\s*:\s*(?:[\"'`]([^\"'`]*)[\"'`]|(null))", block)
        if not title:
            continue
        route = {
            "path": path.group(1).strip() if path else "",
            "title": title.group(1).strip(),
            "page": page.group(1).strip() if page and page.group(1) else None,
        }
        if (
            route["path"] == "*"
            or route["page"] is None
            or route["title"] in RESULT_TITLES
            or re.search(r"(?:403|404)", route["title"] + route["path"])
        ):
            continue
        routes.append(route)
    if not routes:
        warnings.append({"code": "routes_empty", "message": "src/routes.js 未解析到任何正常页面路由"})
    return routes, warnings


def _parse_notes(text: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    cleaned = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    entries: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    current_page = ""
    current_entry: dict[str, Any] | None = None
    current_category: str | None = None
    seen_ids: dict[str, int] = {}
    page_heading_line = 0

    for line_no, raw in enumerate(cleaned.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("# "):
            current_page = line[2:].strip()
            current_entry = None
            current_category = None
            page_heading_line = line_no
            if not current_page:
                errors.append({"code": "notes_page_empty", "message": "页面标题为空", "line": line_no})
            continue
        if line.startswith("## "):
            current_category = None
            rest = line[3:].strip()
            if not current_page:
                errors.append({
                    "code": "notes_entry_without_page",
                    "message": f"条目“{rest}”缺少所属页面标题",
                    "line": line_no,
                })
                current_entry = None
                continue
            match = ENTRY_RE.match(rest)
            if not match:
                errors.append({
                    "code": "notes_entry_format",
                    "message": f"标题格式异常“{rest}”，应为 3 段「编号 控件名 锚点」或 4 段「编号 控件名 锚点 区块或弹窗名」",
                    "line": line_no,
                })
                current_entry = None
                continue
            entry_id, label, anchor, scope = match.groups()
            if int(entry_id) <= 0:
                errors.append({
                    "code": "notes_id_invalid",
                    "message": f"编号必须为正整数，实际“{entry_id}”",
                    "line": line_no,
                })
            if entry_id in seen_ids:
                errors.append({
                    "code": "notes_id_duplicate",
                    "message": f"编号 {entry_id} 重复，首次出现在第 {seen_ids[entry_id]} 行",
                    "line": line_no,
                })
            else:
                seen_ids[entry_id] = line_no
            current_entry = {
                "id": entry_id,
                "label": _clean(label),
                "anchor": anchor,
                "scope": _clean(scope or ""),
                "page": current_page,
                "line": line_no,
                "page_line": page_heading_line,
                "categories": [],
                "items": 0,
            }
            entries.append(current_entry)
            continue
        if line.startswith("### "):
            category = line[4:].strip()
            if not current_entry:
                errors.append({
                    "code": "notes_category_without_entry",
                    "message": f"类别“{category}”缺少所属控件标题",
                    "line": line_no,
                })
                current_category = None
                continue
            if category not in CATEGORY_ORDER:
                errors.append({
                    "code": "notes_category_unknown",
                    "message": f"未知类别“{category}”，只允许口径、权限、流转、校验、结果",
                    "line": line_no,
                })
                current_category = None
                continue
            if category in current_entry["categories"]:
                errors.append({
                    "code": "notes_category_duplicate",
                    "message": f"同一控件重复出现类别“{category}”",
                    "line": line_no,
                })
            elif current_entry["categories"]:
                last = CATEGORY_ORDER.index(current_entry["categories"][-1])
                if CATEGORY_ORDER.index(category) < last:
                    errors.append({
                        "code": "notes_category_order",
                        "message": f"类别顺序必须为口径、权限、流转、校验、结果，实际“{category}”排在“{current_entry['categories'][-1]}”之后",
                        "line": line_no,
                    })
            current_entry["categories"].append(category)
            current_category = category
            continue
        if line.startswith("- "):
            item = line[2:].strip()
            if not current_entry or not current_category:
                errors.append({
                    "code": "notes_item_unowned",
                    "message": f"悬空条目“{item[:32]}”",
                    "line": line_no,
                })
                continue
            if item:
                current_entry["items"] += 1
            continue
        errors.append({
            "code": "notes_unrecognized_line",
            "message": f"无法识别的内容“{line[:40]}”",
            "line": line_no,
        })

    for entry in entries:
        if entry["items"] == 0:
            warnings.append({
                "code": "notes_entry_without_items",
                "message": f"条目 {entry['id']}“{entry['label']}”没有任何规则条目",
                "line": entry["line"],
            })
    return entries, errors, warnings


def check(project_root: Path) -> dict[str, Any]:
    prototype = project_root / "output" / "prototype"
    notes_path = prototype / "mark" / "notes.md"
    src = prototype / "src"
    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    stats: dict[str, Any] = {
        "notes": 0,
        "pages": 0,
        "entries": 0,
        "items": 0,
        "static_anchors": {"field": 0, "input": 0, "action": 0},
        "dynamic_anchors": 0,
        "skipped_entries": 0,
    }
    if not notes_path.is_file():
        return {
            "ok": True,
            "skipped": True,
            "errors": [],
            "warnings": [],
            "stats": stats,
            "message": "未找到 output/prototype/mark/notes.md，跳过 Mark 校验",
        }

    routes_path = src / "routes.js"
    app_path = src / "app.js"
    if not routes_path.is_file():
        errors.append({"code": "routes_missing", "message": f"缺少路由文件: {routes_path}"})
        routes: list[dict[str, Any]] = []
    else:
        routes, route_warnings = _parse_routes(routes_path.read_text(encoding="utf-8", errors="replace"))
        warnings.extend(route_warnings)
    page_names = {route["title"] for route in routes}
    stats["pages"] = len(page_names)

    if not app_path.is_file():
        errors.append({"code": "app_missing", "message": f"缺少应用入口: {app_path}"})
    else:
        app_text = app_path.read_text(encoding="utf-8", errors="replace")
        if not re.search(r"setAttribute\s*\(\s*[\"']data-page[\"']", app_text) or "title" not in app_text:
            errors.append({
                "code": "app_page_mechanism_missing",
                "message": "src/app.js 未发现从路由 title 写入 data-page 的运行时机制",
            })

    page_anchors: dict[str, dict[str, set[tuple[str, str]]]] = {}
    page_dynamic: dict[str, list[dict[str, Any]]] = {}
    route_pages = {route["page"]: route["title"] for route in routes if route.get("page")}
    for path in sorted((src / "pages").rglob("*.js")) if (src / "pages").is_dir() else []:
        page_key = path.stem
        title = route_pages.get(page_key)
        if not title:
            title = page_key if page_key in page_names else None
        if not title:
            warnings.append({
                "code": "page_file_unmapped",
                "message": f"页面文件 {path.relative_to(project_root).as_posix()} 未匹配 routes.js 的 title",
            })
            continue
        static, dynamic, _ = _scan_dom(path.read_text(encoding="utf-8", errors="replace"))
        bucket = page_anchors.setdefault(title, {name: set() for name in ANCHORS})
        for anchor in ("field", "input", "action"):
            bucket[anchor].update(static[anchor])
            stats["static_anchors"][anchor] += len(static[anchor])
        page_dynamic.setdefault(title, []).extend(dynamic)
        stats["dynamic_anchors"] += len(dynamic)
        bucket["page"].add((title, ""))

    entries, note_errors, note_warnings = _parse_notes(notes_path.read_text(encoding="utf-8", errors="replace"))
    errors.extend(note_errors)
    warnings.extend(note_warnings)
    stats["notes"] = len(entries)
    stats["entries"] = len(entries)
    stats["items"] = sum(entry["items"] for entry in entries)

    for entry in entries:
        page = entry["page"]
        if page not in page_names:
            errors.append({
                "code": "notes_page_unknown",
                "message": f"页面“{page}”不在 src/routes.js 的正常页面标题中",
                "line": entry["page_line"],
            })
            continue
        if entry["anchor"] == "page":
            if entry["label"] not in page_names:
                errors.append({
                    "code": "page_anchor_unknown",
                    "message": f"页面锚点“{entry['label']}”不是 routes.js 中的正常页面标题",
                    "line": entry["line"],
                })
            continue
        anchor = entry["anchor"]
        static_anchors = page_anchors.get(page, {}).get(anchor, set())
        if (
            (entry["label"], entry["scope"]) in static_anchors
            or (not entry["scope"] and any(label == entry["label"] for label, _ in static_anchors))
        ):
            continue
        dynamic_match = [
            record
            for record in page_dynamic.get(page, [])
            if record.get("type") == anchor
            and (record.get("scope") or "") == entry["scope"]
        ]
        if dynamic_match:
            stats["skipped_entries"] += 1
            warnings.append({
                "code": "entry_dynamic_anchor",
                "message": (
                    f"条目 {entry['id']}“{entry['label']}”在页面“{page}”同 scope 内命中动态锚点，"
                    f"运行时值由页面保证"
                ),
                "line": entry["line"],
                "page": page,
                "scope": entry["scope"],
            })
            continue
        errors.append({
            "code": "anchor_missing",
            "message": f"页面“{page}”缺少 {anchor} 锚点“{entry['label']}”",
            "line": entry["line"],
            "page": page,
            "anchor": anchor,
            "scope": entry["scope"],
        })

    return {
        "ok": not errors,
        "skipped": False,
        "errors": errors,
        "warnings": warnings,
        "stats": stats,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="只读校验 Prototype Mark notes.md 与页面锚点")
    parser.add_argument("--project-root", default=".", help="项目根目录，默认当前目录")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    root = Path(args.project_root).resolve()
    try:
        result = check(root)
    except OSError as exc:
        result = {
            "ok": False,
            "skipped": False,
            "errors": [{"code": "io_error", "message": str(exc)}],
            "warnings": [],
            "stats": {},
        }
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
