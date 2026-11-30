#!/usr/bin/env python3
"""Prototype 与 Design 的确定性一致性检查。

在零构建 + 共享组件自动输出 DOM 锚点架构下，静态脚本只做低误报的确定性比对：
校验 `routes.jsx` / `routes.js` 路由页面与 `workflow.js` 状态/动作是否全部落在已验证 Design Index 授权集合内。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from shared_md import load_sibling


EXCLUDED_DIRS = {".pages-upload", "dist", "node_modules", "prototype-p0", "vendor"}
FIXTURE_SOURCE_PREFIXES = ("modules/demo/",)
CLASSIFICATION_TYPES = ("deterministic_conflicts",)
MANUAL_ANCHOR_RE = re.compile(r"(?<![A-Za-z0-9_-])(data-(?:page|field|operation|state))\s*=")


def _empty_classification() -> dict[str, list[dict[str, Any]]]:
    return {key: [] for key in CLASSIFICATION_TYPES}


def _fatal(message: str, source: dict[str, Any] | None = None) -> int:
    result: dict[str, Any] = {
        "ok": False,
        "source": source or {},
        "classification": _empty_classification(),
        "summary": {key: 0 for key in CLASSIFICATION_TYPES},
        "exit_reason": "fatal_input_error",
        "error": message,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 2


def _item(
    code: str,
    message: str,
    *,
    entity_type: str | None = None,
    name: str | None = None,
    source: str | None = None,
    path: str | None = None,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    value: dict[str, Any] = {"code": code, "message": message}
    for key, entry in (("entity_type", entity_type), ("name", name), ("source", source), ("path", path)):
        if entry is not None:
            value[key] = entry
    if extra:
        value.update(extra)
    return value


def _strip_js_comments(text: str) -> str:
    output: list[str] = []
    state = "normal"
    escaped = False
    idx = 0
    length = len(text)
    while idx < length:
        ch = text[idx]
        nxt = text[idx + 1] if idx + 1 < length else ""
        if state == "line_comment":
            if ch == "\n":
                output.append("\n")
                state = "normal"
            else:
                output.append(" ")
            idx += 1
            continue
        if state == "block_comment":
            if ch == "*" and nxt == "/":
                output.extend([" ", " "])
                idx += 2
                state = "normal"
                continue
            output.append("\n" if ch == "\n" else " ")
            idx += 1
            continue
        if state in {"single", "double", "template"}:
            output.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif (state == "single" and ch == "'") or (state == "double" and ch == '"') or (state == "template" and ch == "`"):
                state = "normal"
            idx += 1
            continue
        if ch == "/" and nxt == "/":
            output.extend([" ", " "])
            state = "line_comment"
            idx += 2
            continue
        if ch == "/" and nxt == "*":
            output.extend([" ", " "])
            state = "block_comment"
            idx += 2
            continue
        if ch == "'":
            state = "single"
        elif ch == '"':
            state = "double"
        elif ch == "`":
            state = "template"
        output.append(ch)
        idx += 1
    return "".join(output)


def _strip_comments_and_strings(text: str) -> str:
    clean = _strip_js_comments(text)
    output: list[str] = []
    state = "normal"
    escaped = False
    for ch in clean:
        if state == "normal":
            output.append(ch)
            if ch == "'":
                state = "single"
            elif ch == '"':
                state = "double"
            elif ch == "`":
                state = "template"
            continue
        output.append("\n" if ch == "\n" else " ")
        if escaped:
            escaped = False
        elif ch == "\\":
            escaped = True
        elif (state == "single" and ch == "'") or (state == "double" and ch == '"') or (state == "template" and ch == "`"):
            state = "normal"
    return "".join(output)


def _find_manual_dom_anchors(proto_src: Path, root: Path) -> list[dict[str, Any]]:
    modules_dir = proto_src / "modules"
    if not modules_dir.is_dir():
        return []
    conflicts: list[dict[str, Any]] = []
    for path in sorted(modules_dir.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".js", ".jsx", ".ts", ".tsx"}:
            continue
        if any(part in EXCLUDED_DIRS for part in path.parts):
            continue
        rel_src = path.relative_to(proto_src).as_posix()
        if rel_src.startswith(FIXTURE_SOURCE_PREFIXES):
            continue
        try:
            raw_text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise ValueError(f"业务源码无法读取: {path}: {exc}") from exc
        clean = _strip_comments_and_strings(raw_text)
        rel_root = path.relative_to(root).as_posix() if path.is_relative_to(root) else str(path)
        for match in MANUAL_ANCHOR_RE.finditer(clean):
            attr = match.group(1)
            line_no = clean.count("\n", 0, match.start()) + 1
            conflicts.append(_item(
                "manual_dom_anchor",
                f"业务页面禁止手写 DOM 锚点属性 {attr}（应由壳层或共享组件自动输出）",
                entity_type="anchor",
                name=attr,
                source=rel_root,
                extra={"line": line_no},
            ))
    return conflicts


class _JsParser:
    def __init__(self, text: str, start_pos: int = 0) -> None:
        self.text = text
        self.pos = start_pos
        self.length = len(text)

    def skip_ws(self) -> None:
        while self.pos < self.length and self.text[self.pos].isspace():
            self.pos += 1

    def peek(self) -> str:
        return self.text[self.pos] if self.pos < self.length else ""

    def parse_string(self) -> str:
        quote = self.text[self.pos]
        self.pos += 1
        chars: list[str] = []
        while self.pos < self.length:
            ch = self.text[self.pos]
            self.pos += 1
            if ch == "\\" and self.pos < self.length:
                esc = self.text[self.pos]
                self.pos += 1
                escape_map = {"n": "\n", "r": "\r", "t": "\t", "\\": "\\", "'": "'", '"': '"', "`": "`"}
                chars.append(escape_map.get(esc, esc))
                continue
            if ch == quote:
                return "".join(chars)
            chars.append(ch)
        raise ValueError("JS 字符串字面量未闭合")

    def parse_ident(self) -> str:
        start = self.pos
        while self.pos < self.length and (self.text[self.pos].isalnum() or self.text[self.pos] in "_$"):
            self.pos += 1
        return self.text[start:self.pos]

    def skip_jsx(self) -> tuple[str, str]:
        self.pos += 1  # skip '<'
        start = self.pos
        while self.pos < self.length and (self.text[self.pos].isalnum() or self.text[self.pos] in "_$."):
            self.pos += 1
        tag_name = self.text[start:self.pos] or "JSX"
        tag_depth = 1
        brace_depth = 0
        in_attr = True
        while self.pos < self.length and tag_depth > 0:
            ch = self.text[self.pos]
            if ch in {"'", '"', "`"}:
                self.parse_string()
                continue
            if ch == "{":
                brace_depth += 1
                self.pos += 1
                continue
            if ch == "}" and brace_depth > 0:
                brace_depth -= 1
                self.pos += 1
                continue
            if brace_depth == 0:
                if in_attr and ch == "/" and self.pos + 1 < self.length and self.text[self.pos + 1] == ">":
                    tag_depth -= 1
                    self.pos += 2
                    in_attr = False
                    continue
                if in_attr and ch == ">":
                    in_attr = False
                    self.pos += 1
                    continue
                if not in_attr and ch == "<":
                    if self.pos + 1 < self.length and self.text[self.pos + 1] == "/":
                        tag_depth -= 1
                        close_end = self.text.find(">", self.pos + 2)
                        self.pos = (close_end + 1) if close_end != -1 else self.length
                        continue
                    if self.pos + 1 < self.length and (self.text[self.pos + 1].isalpha() or self.text[self.pos + 1] in "_$"):
                        tag_depth += 1
                        in_attr = True
                        self.pos += 1
                        continue
            self.pos += 1
        return ("jsx", tag_name)

    def skip_to_delim(self, delims: str) -> None:
        paren = 0
        brace = 0
        bracket = 0
        while self.pos < self.length:
            ch = self.text[self.pos]
            if ch in {"'", '"', "`"}:
                self.parse_string()
                continue
            if ch == "(":
                paren += 1
            elif ch == ")" and paren > 0:
                paren -= 1
            elif ch == "{":
                brace += 1
            elif ch == "}" and brace > 0:
                brace -= 1
            elif ch == "[":
                bracket += 1
            elif ch == "]" and bracket > 0:
                bracket -= 1
            elif paren == 0 and brace == 0 and bracket == 0 and ch in delims:
                return
            self.pos += 1

    def parse_value(self) -> Any:
        self.skip_ws()
        ch = self.peek()
        if not ch:
            raise ValueError("JS 字面量意外结束")
        if ch == "{":
            return self.parse_object()
        if ch == "[":
            return self.parse_array()
        if ch in {"'", '"', "`"}:
            return self.parse_string()
        if ch == "<" and self.pos + 1 < self.length and (self.text[self.pos + 1].isalpha() or self.text[self.pos + 1] in "_$"):
            return self.skip_jsx()
        if ch.isalpha() or ch in "_$":
            ident = self.parse_ident()
            if ident == "true":
                return True
            if ident == "false":
                return False
            if ident in {"null", "undefined"}:
                return None
            return ("ident", ident)
        if ch.isdigit() or (ch == "-" and self.pos + 1 < self.length and self.text[self.pos + 1].isdigit()):
            start = self.pos
            if ch == "-":
                self.pos += 1
            while self.pos < self.length and (self.text[self.pos].isdigit() or self.text[self.pos] == "."):
                self.pos += 1
            raw = self.text[start:self.pos]
            return float(raw) if "." in raw else int(raw)
        self.skip_to_delim(",}]")
        return None

    def parse_object(self) -> dict[str, Any]:
        if self.peek() != "{":
            raise ValueError("期望 '{'")
        self.pos += 1
        result: dict[str, Any] = {}
        while self.pos < self.length:
            self.skip_ws()
            ch = self.peek()
            if ch == "}":
                self.pos += 1
                return result
            if ch == ",":
                self.pos += 1
                continue
            if self.text.startswith("...", self.pos):
                self.skip_to_delim(",}")
                continue
            if ch in {"'", '"', "`"}:
                key = self.parse_string()
            elif ch == "[":
                self.skip_to_delim(":")
                if self.peek() == ":":
                    self.pos += 1
                self.skip_to_delim(",}")
                continue
            elif ch.isalpha() or ch in "_$":
                key = self.parse_ident()
            else:
                raise ValueError(f"无法解析对象键名，位置 {self.pos}")
            self.skip_ws()
            if self.peek() != ":":
                self.skip_to_delim(",}")
                continue
            self.pos += 1
            value = self.parse_value()
            self.skip_ws()
            if self.peek() not in {",", "}"}:
                self.skip_to_delim(",}")
                value = None
            result[key] = value
        raise ValueError("对象字面量缺少闭合 '}'")

    def parse_array(self) -> list[Any]:
        if self.peek() != "[":
            raise ValueError("期望 '['")
        self.pos += 1
        items: list[Any] = []
        while self.pos < self.length:
            self.skip_ws()
            ch = self.peek()
            if ch == "]":
                self.pos += 1
                return items
            if ch == ",":
                self.pos += 1
                continue
            value = self.parse_value()
            self.skip_ws()
            if self.peek() not in {",", "]"}:
                self.skip_to_delim(",]")
                value = None
            items.append(value)
        raise ValueError("数组字面量缺少闭合 ']'")


def _find_fixture_files(proto_src: Path, root: Path) -> list[str]:
    if not proto_src.is_dir():
        raise FileNotFoundError(f"Prototype 源码目录不存在: {proto_src}")
    fixtures: list[str] = []
    for path in sorted(proto_src.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".js", ".jsx", ".ts", ".tsx"}:
            continue
        if any(part in EXCLUDED_DIRS for part in path.parts):
            continue
        rel_src = path.relative_to(proto_src).as_posix()
        if rel_src.startswith(FIXTURE_SOURCE_PREFIXES):
            rel_root = path.relative_to(root).as_posix() if path.is_relative_to(root) else str(path)
            fixtures.append(rel_root)
    return fixtures


def _parse_routes(path: Path, root: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        raise FileNotFoundError(f"路由注册表不存在: {path}")
    try:
        raw_text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"路由注册表无法读取: {path}: {exc}") from exc
    clean = _strip_js_comments(raw_text)
    match = re.search(r"\broutes\s*=\s*\[", clean) or re.search(r"\bexport\s+default\s*\[", clean)
    if not match:
        raise ValueError(f"路由注册表未发现 routes 数组定义: {path}")
    parser = _JsParser(clean, match.end() - 1)
    raw_items = parser.parse_array()
    source_rel = path.relative_to(root).as_posix() if path.is_relative_to(root) else str(path)
    routes: list[dict[str, Any]] = []
    for entry in raw_items:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            continue
        comp = entry.get("component")
        elem = entry.get("element")
        component_name: str | None = None
        if isinstance(comp, tuple) and len(comp) == 2 and comp[0] == "ident":
            component_name = comp[1]
        elif isinstance(comp, str):
            component_name = comp
        elif isinstance(elem, tuple) and len(elem) == 2 and elem[0] == "jsx":
            component_name = elem[1]
        title_val = entry.get("title")
        module_val = entry.get("module")
        placeholder_val = entry.get("placeholder")
        routes.append({
            "path": entry["path"].strip(),
            "title": title_val.strip() if isinstance(title_val, str) else None,
            "module": module_val.strip() if isinstance(module_val, str) else None,
            "pinned": bool(entry.get("pinned") is True),
            "component": component_name,
            "placeholder": placeholder_val.strip() if isinstance(placeholder_val, str) else None,
            "source": source_rel,
        })
    if not routes:
        raise ValueError(f"路由注册表未发现 path 登记项: {path}")
    return routes


def _parse_workflows(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        raw_text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"状态机定义无法读取: {path}: {exc}") from exc
    clean = _strip_js_comments(raw_text)
    match = re.search(r"\bworkflows\s*=\s*\{", clean) or re.search(r"\bexport\s+default\s*\{", clean)
    if not match:
        raise ValueError(f"状态机定义未发现 workflows 对象: {path}")
    parser = _JsParser(clean, match.end() - 1)
    parsed = parser.parse_object()
    if not isinstance(parsed, dict):
        raise ValueError(f"状态机定义格式非法: {path}")
    return parsed


def _load_verified_index(root: Path) -> tuple[dict[str, Any] | None, str | None, bool]:
    index_path = root / ".workflow" / "runtime" / "context" / "design" / "index" / "design-index.json"
    if not index_path.is_file():
        return None, f"Design 索引不存在: {index_path}", False
    return load_sibling("design-index.py", "design_index_for_proto").load_verified_index(root)


def _expected_sets(index: dict[str, Any]) -> dict[str, set[str]]:
    pages = {
        str(item.get("name", "")).strip()
        for item in index.get("pages", [])
        if isinstance(item, dict) and str(item.get("name", "")).strip()
    }
    states = {
        str(item.get("name", "")).strip()
        for item in index.get("states", [])
        if isinstance(item, dict) and str(item.get("name", "")).strip()
    }
    operations = {
        str(item.get("name", "")).strip()
        for item in index.get("operations", [])
        if isinstance(item, dict) and str(item.get("name", "")).strip()
    }
    for machine in index.get("state_machines", []):
        if not isinstance(machine, dict):
            continue
        for state in machine.get("states", []):
            if isinstance(state, dict) and str(state.get("name", "")).strip():
                states.add(str(state.get("name", "")).strip())
        for trans in machine.get("transitions", []):
            if not isinstance(trans, dict):
                continue
            trigger = str(trans.get("trigger", "")).strip()
            if trigger and trigger not in {"—", "-", "无"}:
                operations.add(trigger)
    return {"page": pages, "state": states, "operation": operations}


def _is_fixture_route(route: dict[str, Any], fixture_files: list[str]) -> bool:
    component = route.get("component")
    if not component:
        return False
    return any(Path(item).stem.lower() == component.lower() for item in fixture_files)


def _run(root: Path, prototype_src: Path | None = None, design_manifest: Path | None = None) -> tuple[dict[str, Any], int]:
    proto_src = (prototype_src or (root / "output" / "prototype" / "src")).resolve()
    manifest_path = (design_manifest or (root / "output" / "design" / "设计集清单.json")).resolve()
    routes_path = proto_src / "routes.jsx"
    if not routes_path.is_file():
        routes_fallback = proto_src / "routes.js"
        if routes_fallback.is_file():
            routes_path = routes_fallback
    workflow_path = proto_src / "workflow.js"
    workflow_rel = workflow_path.relative_to(root).as_posix() if workflow_path.is_relative_to(root) else str(workflow_path)
    source: dict[str, Any] = {
        "design_manifest": manifest_path.relative_to(root).as_posix() if manifest_path.is_relative_to(root) else str(manifest_path),
        "design_index": ".workflow/runtime/context/design/index/design-index.json",
        "prototype_source": proto_src.relative_to(root).as_posix() if proto_src.is_relative_to(root) else str(proto_src),
        "routes": routes_path.relative_to(root).as_posix() if routes_path.is_relative_to(root) else str(routes_path),
        "workflow": workflow_rel if workflow_path.is_file() else None,
        "workflow_present": workflow_path.is_file(),
        "excluded_dirs": sorted(EXCLUDED_DIRS),
        "fixture_source_prefixes": sorted(FIXTURE_SOURCE_PREFIXES),
    }
    if not manifest_path.is_file():
        _fatal(f"设计集清单不存在: {manifest_path}", source)
        return {}, 2
    try:
        json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        _fatal(f"设计集清单无法解析: {manifest_path}: {exc}", source)
        return {}, 2
    try:
        index, index_error, index_from_file = _load_verified_index(root)
    except Exception as exc:
        _fatal(f"Design Index 无法验证: {type(exc).__name__}: {exc}", source)
        return {}, 2
    if index is None or index_error:
        _fatal(index_error or "Design Index 无法验证", source)
        return {}, 2
    source["design_index_from_file"] = index_from_file

    try:
        fixture_files = _find_fixture_files(proto_src, root)
        routes = _parse_routes(routes_path, root)
        workflows = _parse_workflows(workflow_path)
    except (OSError, UnicodeDecodeError, ValueError, FileNotFoundError) as exc:
        _fatal(str(exc), source)
        return {}, 2

    source["fixture_files"] = fixture_files
    expected = _expected_sets(index)
    classification = _empty_classification()
    classification["deterministic_conflicts"].extend(_find_manual_dom_anchors(proto_src, root))
    fixture_routes: list[str] = []
    shell_home_routes: list[str] = []

    for route in routes:
        if route["path"] == "*":
            continue
        if _is_fixture_route(route, fixture_files):
            fixture_routes.append(route["path"])
            continue
        title = route.get("title")
        if (
            route["path"] == "/"
            and title == "首页"
            and route.get("pinned") is True
            and route.get("module") is None
            and "首页" not in expected["page"]
        ):
            shell_home_routes.append(route["path"])
            continue
        if not title or title not in expected["page"]:
            classification["deterministic_conflicts"].append(_item(
                "unregistered_route",
                f"路由“{title or route['path']}”未登记在 Design 页面索引中",
                entity_type="page",
                name=title or route["path"],
                source=route["source"],
                path=route["path"],
                extra={"module": route.get("module"), "component": route.get("component")},
            ))

    if workflows is not None:
        for flow_key, flow_def in workflows.items():
            if not isinstance(flow_def, dict):
                continue
            states_map = flow_def.get("states")
            if states_map is None:
                states_map = {}
            if not isinstance(states_map, dict):
                _fatal(f"workflow.js 中流程“{flow_key}”的 states 必须是对象", source)
                return {}, 2
            defined_state_keys = set(states_map.keys())
            for state_key, state_spec in states_map.items():
                raw_label = state_spec.get("label") if isinstance(state_spec, dict) else None
                state_name = str(raw_label if isinstance(raw_label, str) and raw_label.strip() else state_key).strip()
                if state_name and state_name not in expected["state"]:
                    classification["deterministic_conflicts"].append(_item(
                        "unknown_workflow_state",
                        f"workflow.js 状态“{state_name}”不在 Design Index 中",
                        entity_type="state",
                        name=state_name,
                        source=workflow_rel,
                        extra={"flow": flow_key, "state_key": state_key},
                    ))
            actions_list = flow_def.get("actions") or []
            if not isinstance(actions_list, list):
                _fatal(f"workflow.js 中流程“{flow_key}”的 actions 必须是数组", source)
                return {}, 2
            for action in actions_list:
                if not isinstance(action, dict):
                    continue
                raw_op = action.get("operation")
                raw_label = action.get("label")
                raw_key = action.get("key")
                op_name = ""
                for candidate in (raw_op, raw_label, raw_key):
                    if isinstance(candidate, str) and candidate.strip():
                        op_name = candidate.strip()
                        break
                if op_name and op_name not in expected["operation"]:
                    classification["deterministic_conflicts"].append(_item(
                        "unknown_workflow_operation",
                        f"workflow.js 操作“{op_name}”不在 Design Index 中",
                        entity_type="operation",
                        name=op_name,
                        source=workflow_rel,
                        extra={"flow": flow_key, "action_key": raw_key if isinstance(raw_key, str) else None},
                    ))
                from_states = action.get("from") or []
                if isinstance(from_states, list):
                    for from_key in from_states:
                        if isinstance(from_key, str) and from_key not in defined_state_keys:
                            classification["deterministic_conflicts"].append(_item(
                                "unknown_workflow_transition_state",
                                f"workflow.js 动作“{op_name or raw_key}”引用了未定义状态键“{from_key}”",
                                entity_type="state",
                                name=from_key,
                                source=workflow_rel,
                                extra={"flow": flow_key, "action": op_name or raw_key},
                            ))

    source["fixture_routes"] = fixture_routes
    source["shell_home_routes"] = shell_home_routes
    summary = {key: len(classification[key]) for key in CLASSIFICATION_TYPES}
    if summary["deterministic_conflicts"]:
        exit_reason, exit_code = "deterministic_conflict", 1
    else:
        exit_reason, exit_code = "no_static_conflict", 0
    return {
        "ok": not bool(summary["deterministic_conflicts"]),
        "source": source,
        "classification": classification,
        "summary": summary,
        "exit_reason": exit_reason,
    }, exit_code


def main() -> int:
    parser = argparse.ArgumentParser(description="Prototype Design 确定性一致性检查（routes/workflow 对账）")
    parser.add_argument("--project-root", required=True, help="项目根目录")
    parser.add_argument("--prototype-src", type=Path, default=None,
                        help="覆盖 Prototype 源码目录（默认 <project-root>/output/prototype/src）")
    parser.add_argument("--design-manifest", type=Path, default=None,
                        help="覆盖设计集清单路径（默认 <project-root>/output/design/设计集清单.json）")
    args = parser.parse_args()
    try:
        result, code = _run(
            Path(args.project_root).resolve(),
            prototype_src=(Path(args.prototype_src).resolve() if args.prototype_src else None),
            design_manifest=(Path(args.design_manifest).resolve() if args.design_manifest else None),
        )
    except Exception as exc:
        return _fatal(f"Prototype 一致性检查无法执行: {type(exc).__name__}: {exc}")
    if result:
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
