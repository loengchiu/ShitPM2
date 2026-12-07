#!/usr/bin/env python3
"""prd-style-lint.py — PRD 确定性硬检查

职责：只检查可机械识别、且与业务语义无关的硬问题；不做散文启发式裁判。

用法：python prd-style-lint.py <prd_file_path> [--format text|json] [--output <path>]

问题类型：
  STYLE004 - 明确页面编号或 page-id 重复
  STYLE005 - 跨节引用目标不存在
  STYLE006 - 机读字段泄漏
  STYLE007 - AI 痕迹
  STYLE008 - 空占位与模糊表述
  STYLE009 - 缺少术语定义章节（warning，不阻断）
  STYLE014 - 模块编号层级错配
  STYLE015 - 编号标题跳级
"""

import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from shared_md import (
    build_alias_map,
    find_named_heading_ranges,
    find_stable_id_leaks,
    is_glossary_table,
    load_design_manifest,
    load_json,
    parse_glossary_terms,
    parse_headings,
    strip_code_blocks,
)


@dataclass
class Issue:
    code: str
    severity: str  # error / warning / info
    line: int
    message: str
    suggestion: str


_PROFILE_PATH = Path(__file__).resolve().parent.parent.parent / "contracts" / "prd-writing.profile.json"
_PROFILE = load_json(_PROFILE_PATH) or {}
_PROFILE_FORBIDDEN = _PROFILE.get("constraints", {}).get("forbidden_expressions", [])
_PROFILE_METRICS = _PROFILE.get("metrics", {})
SCOPE_FUNC_REQ_KEYWORDS = _PROFILE_METRICS.get("functional_requirements_scope_keywords", ["功能需求"])

_PLACEHOLDER_FALLBACK = [
    "按配置", "按规范", "同常规", "待补充", "需支持", "需考虑",
    "详见原型", "待定", "按业务规则", "具体数值见", "用于承载", "用于支撑",
    "方便用户", "避免用户", "符合操作", "TBD", "TODO",
]

# 原因腔词：只有后接特定上下文才报，避免误伤正常描述。
_CAUSE_VERB_CHARS = "操|作|查|看|浏|览|输|入|编|辑|删|除|添|加|修|改|选|择|点|击|提|交|保|存|取|消|关|闭|打|开|使|用"
CAUSE_PHRASE_PATTERNS = {
    "方便用户": re.compile(r'方便用户(?:' + _CAUSE_VERB_CHARS + r')'),
    "避免用户": re.compile(r'避免用户(?:' + _CAUSE_VERB_CHARS + r')'),
    "需支持": re.compile(r'需支持(?:[。，；、,\s]|$)'),
    "需考虑": re.compile(r'需考虑(?:[。，；、,\s]|$)'),
}
_CAUSE_PHRASE_WORDS = set(CAUSE_PHRASE_PATTERNS.keys())
PLACEHOLDER_PATTERNS = [
    w for w in _PROFILE_FORBIDDEN if not w.startswith("**") and w not in _CAUSE_PHRASE_WORDS
] or _PLACEHOLDER_FALLBACK

# 只有明确的空占位才硬阻断；其余模糊词作为 warning 交给 AI 判断。
_PLACEHOLDER_ERROR_TERMS = {"待补充", "待定", "TBD", "TODO", "所属对象："}
PLACEHOLDER_RULES = {
    "待定": re.compile(r'(?<![\u4e00-\u9fa5])待定(?!性|稿|人|项|状态|原因|结论|计划|方案)'),
    "待补充": re.compile(r'(?<![\u4e00-\u9fa5])待补充(?!说明|材料|资料|附件|内容|信息|证据|记录|明细|清单)'),
}

AI_PATTERNS = [
    "作为AI", "作为 AI", "根据我的理解",
    "I will", "Let me", "Here is",
    "需要注意的是", "值得一提的是",
]


def check_duplicate_page_ids(lines: list) -> list:
    """STYLE004: 明确写出的编号、H3/H4 标题编号或 page-id 不得重复。"""
    issues = []
    seen = {}
    patterns = [
        re.compile(r'^\*\*(\d+(?:\.\d+)+)\s+.+?\*\*\s*$'),
        re.compile(r'<!--\s*page[-_]?id\s*[:=]\s*([A-Za-z0-9_.-]+)'),
        re.compile(r'^#{3,4}\s+(\d+(?:\.\d+)+)\s+'),
    ]
    for i, line in enumerate(lines):
        stripped = line.strip()
        for pattern in patterns:
            match = pattern.search(stripped)
            if not match:
                continue
            pid = match.group(1)
            if pid in seen:
                issues.append(Issue(
                    code="STYLE004",
                    severity="error",
                    line=i + 1,
                    message=f"标题或页面编号重复：{pid}（首次出现在第 {seen[pid]} 行）",
                    suggestion="确保章节编号与页面编号唯一；同一编号只能出现一次",
                ))
            else:
                seen[pid] = i + 1
            break
    return issues


def check_cross_section_refs(lines: list) -> list:
    """STYLE005: 只对“引用目标在当前 PRD 不存在”报错。"""
    issues = []
    cross_ref_pattern = re.compile(r'(?:见|参见|详见)\s*(\d+(?:\.\d+)*)')
    bare_ref_pattern = re.compile(r'(?<!Design)(?<!Design\s)§\s*(\d+(?:\.\d+)*)')
    heading_numbers = set()
    for line in lines:
        match = re.match(r'^#{1,6}\s+(\d+(?:\.\d+)*)\s+', line.strip())
        if match:
            heading_numbers.add(match.group(1))

    in_fence = False
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for match in cross_ref_pattern.finditer(line):
            target = match.group(1)
            if target in heading_numbers:
                continue
            issues.append(Issue(
                code="STYLE005",
                severity="error",
                line=i + 1,
                message=f"内部引用目标不存在：见 {target}",
                suggestion="修正为当前 prd.md 中真实存在的章节编号，或明确写成 Design 上游来源",
            ))
        for match in bare_ref_pattern.finditer(line):
            target = match.group(1)
            if target in heading_numbers:
                continue
            issues.append(Issue(
                code="STYLE005",
                severity="error",
                line=i + 1,
                message=f"裸引用目标不存在：§{target}",
                suggestion="若为当前 PRD 内部章节请修正编号；若引用 Design 上游章节，请明确写成 Design §" + target,
            ))
    return issues


def check_stable_id_leak(lines: list) -> list:
    """STYLE006: 机读字段泄漏"""
    issues = []
    for line_no, _match in find_stable_id_leaks('\n'.join(lines)):
        issues.append(Issue(
            code="STYLE006",
            severity="error",
            line=line_no,
            message="机读字段泄漏：稳定 ID 出现在正文",
            suggestion="稳定 ID 只存在于外置机读物，不得出现在人读正文",
        ))
    return issues


def check_ai_traces(lines: list) -> list:
    """STYLE007: AI 痕迹"""
    issues = []
    for i, line in enumerate(lines):
        for pattern in AI_PATTERNS:
            if pattern in line:
                issues.append(Issue(
                    code="STYLE007",
                    severity="warning",
                    line=i + 1,
                    message=f"AI 痕迹：发现 '{pattern}'",
                    suggestion="使用正式产品规格说明文风，避免 AI 对话痕迹",
                ))
    return issues


def check_cause_phrase(lines: list) -> list:
    """检查原因腔表述（属于 STYLE008 的子检查）。"""
    issues = []
    for i, line in enumerate(lines):
        for word, pattern in CAUSE_PHRASE_PATTERNS.items():
            if pattern.search(line):
                issues.append(Issue(
                    code="STYLE008",
                    severity="warning",
                    line=i + 1,
                    message=f"原因腔表述：发现 '{word}'",
                    suggestion="改用具体规则描述，不用原因腔",
                ))
    return issues


def check_placeholders(lines: list) -> list:
    """STYLE008: 空占位与模糊表述；明确空占位报 error，模糊词报 warning。"""
    issues = []
    for i, line in enumerate(lines):
        for pattern in PLACEHOLDER_PATTERNS:
            rule = PLACEHOLDER_RULES.get(pattern)
            hit = bool(rule.search(line)) if rule else pattern in line
            if not hit:
                continue
            issues.append(Issue(
                code="STYLE008",
                severity="error" if pattern in _PLACEHOLDER_ERROR_TERMS else "warning",
                line=i + 1,
                message=f"占位符：发现 '{pattern}'",
                suggestion="填写具体内容；若该表达只是规则引用，改为明确说明或由 AI 确认误报",
            ))
    issues.extend(check_cause_phrase(lines))
    return issues


def check_glossary_section(lines: list) -> list:
    """STYLE009: 缺少术语定义章节（warning，不阻断单模块简单项目）。"""
    issues = []
    has_glossary = any(
        re.match(r'^#{1,3}\s.*(名词说明|术语说明|术语定义)', line.strip())
        for line in lines
    )
    if not has_glossary:
        issues.append(Issue(
            code="STYLE009",
            severity="warning",
            line=1,
            message="缺少术语定义章节",
            suggestion="按需补充术语定义章节（### x.x 术语定义），只收录角色术语、业务专有名词和易误解状态",
        ))
    return issues


def check_module_heading_level(lines: list) -> list:
    """STYLE014: 功能需求章节内 H3 模块标题编号必须为两段。"""
    issues = []
    in_func_req = False
    for i, line in enumerate(lines):
        m_title = re.match(r'^(#{1,6})\s+(.*)', line.strip())
        if not m_title:
            continue
        hashes, title_text = m_title.groups()
        level = len(hashes)
        if level == 2:
            in_func_req = any(kw in title_text for kw in SCOPE_FUNC_REQ_KEYWORDS)
        elif level < 2:
            in_func_req = False
        if in_func_req and level == 3:
            m_t_num = re.match(r'^(\d+(?:\.\d+)+)\s+(.*)', title_text)
            if m_t_num and len(m_t_num.group(1).split('.')) != 2:
                issues.append(Issue(
                    code="STYLE014",
                    severity="error",
                    line=i + 1,
                    message=f"模块编号层级错配：### 级模块标题编号应为两段，实际为 {m_t_num.group(1)}",
                    suggestion="修正为两段模块编号（如 ### 4.1 或 ### 7.3），保持结构统一",
                ))
    return issues


def check_heading_level_jumps(lines: list) -> list:
    """STYLE015: 功能需求章节内相邻编号标题层级跳跃 >1。"""
    issues = []
    in_func_req = False
    last_numbered_title = None
    for i, line in enumerate(lines):
        m_title = re.match(r'^(#{1,6})\s+(.*)', line.strip())
        if not m_title:
            continue
        hashes, title_text = m_title.groups()
        level = len(hashes)
        if level == 2:
            in_func_req = any(kw in title_text for kw in SCOPE_FUNC_REQ_KEYWORDS)
            last_numbered_title = None
        elif level < 2:
            in_func_req = False
            last_numbered_title = None
        if in_func_req:
            m_t_num = re.match(r'^(\d+(?:\.\d+)+)\s+(.*)', title_text)
            if m_t_num:
                num_str = m_t_num.group(1)
                if last_numbered_title:
                    prev_level, prev_num, prev_line = last_numbered_title
                    if level - prev_level > 1:
                        issues.append(Issue(
                            code="STYLE015",
                            severity="error",
                            line=i + 1,
                            message=f"编号标题跳级：H{prev_level}（第 {prev_line} 行 {prev_num}）直接跳至 H{level}（{num_str}）",
                            suggestion="补充中间层级标题，保持相邻编号标题层级连续",
                        ))
                last_numbered_title = (level, num_str, i + 1)
    return issues


def _excluded_glossary_ranges(content: str) -> list:
    """术语定义章节的行区间，用于避免把术语表自身当正文扫描。"""
    headings = parse_headings(content)
    return find_named_heading_ranges(
        headings,
        ("术语表", "术语定义", "术语说明", "名词说明", "模块术语表"),
    )


def _glossary_table_lines(content: str) -> set[int]:
    """术语表整表的行号，避免术语表数据行被当正文扫描。"""
    lines = content.split("\n")
    fences = _fence_lines(lines)
    rows: set[int] = set()
    index = 0
    while index < len(lines):
        if fences[index] or not lines[index].strip().startswith("|"):
            index += 1
            continue
        start = index
        block = []
        while index < len(lines) and not fences[index] and lines[index].strip().startswith("|"):
            block.append(lines[index])
            index += 1
        if len(block) < 3:
            continue
        headers = [cell.strip() for cell in block[0].strip().strip("|").split("|")]
        if not is_glossary_table(headers):
            continue
        rows.update(range(start + 1, start + len(block) + 1))
    return rows


def _in_ranges(line_no: int, ranges: list) -> bool:
    for start, end, _level in ranges:
        if start <= line_no and (end is None or line_no < end):
            return True
    return False


def _fence_lines(lines: list) -> list:
    flags = []
    in_fence = False
    for line in lines:
        if line.strip().startswith("```"):
            flags.append(True)
            in_fence = not in_fence
            continue
        flags.append(in_fence)
    return flags


def _load_project_glossary(project_root: str | None) -> tuple[dict, list]:
    """读取设计集清单登记的 system/module 文件术语表 → (alias_map, conflicts)。"""
    if not project_root:
        return {}, []
    manifest, files, error = load_design_manifest(project_root)
    if error or not files:
        return {}, []
    terms = []
    for entry in files:
        if not isinstance(entry, dict) or entry.get("type") not in ("system", "module"):
            continue
        rel = entry.get("path")
        if not isinstance(rel, str):
            continue
        path = Path(project_root) / "output" / "design" / rel
        if not path.is_file():
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        terms.extend(parse_glossary_terms(content))
    return build_alias_map(terms)


def check_avoid_aliases(content: str, alias_map: dict, conflicts: list) -> list:
    """STYLE017: PRD 正文命中术语表禁用别名；别名冲突单独报 avoid_alias_conflict。"""
    issues = []
    for conflict in conflicts:
        alias = conflict.get("alias", "")
        canonicals = conflict.get("canonicals", [])
        issues.append(Issue(
            code="avoid_alias_conflict",
            severity="error",
            line=1,
            message=f"术语别名冲突：{alias} 同时指向 {'、'.join(canonicals)}",
            suggestion="每个别名只能指向一个规范词；别名不得与另一规范词同名",
        ))
    if not alias_map:
        return issues
    lines = content.split("\n")
    fences = _fence_lines(lines)
    excluded = _excluded_glossary_ranges(content)
    glossary_rows = _glossary_table_lines(content)
    for index, line in enumerate(lines, 1):
        if fences[index - 1] or index in glossary_rows or _in_ranges(index, excluded):
            continue
        stripped = line.lstrip()
        if stripped.startswith(">"):
            continue
        if stripped.startswith("|") and "禁用别名" in stripped:
            continue
        for alias, canonical in alias_map.items():
            if not alias or alias == canonical:
                continue
            for match in re.finditer(re.escape(alias), line):
                issues.append(Issue(
                    code="STYLE017",
                    severity="error",
                    line=index,
                    message=f"禁用别名“{alias}”出现在正文，应使用规范词“{canonical}”",
                    suggestion=f"将“{alias}”改为“{canonical}”；如属引用原文，改为引用块并保留来源",
                ))
    return issues


ALL_CHECKS = [
    check_duplicate_page_ids,
    check_cross_section_refs,
    check_stable_id_leak,
    check_ai_traces,
    check_placeholders,
    check_glossary_section,
    check_module_heading_level,
    check_heading_level_jumps,
]


def run_lint(content: str) -> list:
    lines = content.split('\n')
    all_issues = []
    for check_fn in ALL_CHECKS:
        all_issues.extend(check_fn(lines))
    return all_issues


def run_lint_with_project(content: str, project_root: str | None = None) -> list:
    issues = run_lint(content)
    alias_map, conflicts = _load_project_glossary(project_root)
    issues.extend(check_avoid_aliases(content, alias_map, conflicts))
    return issues


def format_text(issues: list) -> str:
    if not issues:
        return "无问题"
    lines = []
    for issue in issues:
        lines.append(f"[{issue.severity.upper()}] {issue.code} L{issue.line}: {issue.message}")
        lines.append(f"  建议: {issue.suggestion}")
        lines.append("")
    error_count = sum(1 for i in issues if i.severity == "error")
    warning_count = sum(1 for i in issues if i.severity == "warning")
    info_count = sum(1 for i in issues if i.severity == "info")
    lines.append(f"汇总: {error_count} error, {warning_count} warning, {info_count} info")
    return "\n".join(lines)


def format_json(issues: list) -> str:
    return json.dumps({
        "issues": [asdict(i) for i in issues],
        "summary": {
            "error": sum(1 for i in issues if i.severity == "error"),
            "warning": sum(1 for i in issues if i.severity == "warning"),
            "info": sum(1 for i in issues if i.severity == "info"),
        },
    }, ensure_ascii=False, indent=2)


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="PRD 确定性硬检查：STYLE004/005/006/007/008/009/014/015。",
    )
    parser.add_argument("prd_file", help="PRD 文件路径")
    parser.add_argument("--format", choices=["text", "json"], default="text", help="输出格式（默认 text）")
    parser.add_argument("--output", type=Path, default=None, help="将 JSON 结果写入指定路径")
    parser.add_argument("--project-root", default=None, help="项目根目录；提供时读取 Design 术语表检查禁用别名")
    args = parser.parse_args()

    prd_path = Path(args.prd_file).resolve()
    if not prd_path.exists():
        print(f"错误: 文件不存在: {prd_path}", file=sys.stderr)
        sys.exit(2)

    with open(prd_path, encoding="utf-8") as f:
        content = f.read()

    issues = run_lint_with_project(content, args.project_root)
    json_output = format_json(issues)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(json_output)

    if args.format == "json":
        print(json_output)
    else:
        print(format_text(issues))

    if any(i.severity == "error" for i in issues):
        sys.exit(1)


if __name__ == "__main__":
    main()
