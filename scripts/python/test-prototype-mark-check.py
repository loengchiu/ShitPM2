#!/usr/bin/env python3
"""prototype-mark-check.py 的正反例夹具测试。"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PYTHON = sys.executable
SCRIPT = ROOT / "scripts/python/prototype-mark-check.py"


ROUTES = """export const routes = [
  {
    path: "/order",
    title: "订单审核工作台",
    page: "order",
    menu: true,
    roles: null
  },
  {
    path: "*",
    title: "页面不存在",
    page: null,
    menu: false
  }
];
"""

PAGE = """export function render() {
  return `
  <div data-page="订单审核工作台">
    <table>
      <thead><tr><th data-field="订单编号">订单编号</th></tr></thead>
    </table>
    <input data-field="订单编号" />
    <input data-field="审核意见" />
    <div data-operation="审核通过">审核通过</div>
    <section data-mark-scope="审核弹窗">
      <textarea data-field="驳回理由"></textarea>
      <button data-operation="驳回">驳回</button>
    </section>
  </div>`;
}
"""

APP = """export function mount(route) {
  const page = document.createElement("div");
  page.setAttribute("data-page", route.title);
  return page;
}
"""

VALID_NOTES = """# 订单审核工作台

## 1 订单编号 field

### 口径
- 订单编号为订单唯一业务编号。

## 2 订单编号 input

### 校验
- 订单编号只允许输入 8 位数字。

## 3 审核通过 action

### 权限
- 普通操作员可见。

## 4 驳回 action 审核弹窗

### 结果
- 成功后返回列表并提示已驳回。

## 5 订单审核工作台 page

### 口径
- 默认按提交时间倒序，每页 20 条。
"""


def write_project(root: Path, *, notes: str | None = VALID_NOTES, page: str = PAGE, routes: str = ROUTES, app: str = APP) -> None:
    prototype = root / "output" / "prototype"
    (prototype / "src" / "pages").mkdir(parents=True)
    (prototype / "mark").mkdir(parents=True)
    (prototype / "src" / "routes.js").write_text(routes, encoding="utf-8")
    (prototype / "src" / "app.js").write_text(app, encoding="utf-8")
    (prototype / "src" / "workflow.js").write_text("export const workflows = {};\n", encoding="utf-8")
    (prototype / "src" / "pages" / "order.js").write_text(page, encoding="utf-8")
    if notes is not None:
        (prototype / "mark" / "notes.md").write_text(notes, encoding="utf-8")


def run_notes(notes: str | None, *, page: str = PAGE, routes: str = ROUTES, app: str = APP) -> tuple[int, dict]:
    with tempfile.TemporaryDirectory(prefix="spm-mark-check-") as temp:
        root = Path(temp)
        write_project(root, notes=notes, page=page, routes=routes, app=app)
        result = subprocess.run(
            [PYTHON, str(SCRIPT), "--project-root", str(root)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        return result.returncode, json.loads(result.stdout)


def codes(payload: dict) -> set[str]:
    return {item.get("code") for item in payload.get("errors", []) if isinstance(item, dict)}


def test_valid_notes_pass() -> None:
    code, payload = run_notes(VALID_NOTES)
    assert code == 0 and payload["ok"] is True, payload
    assert payload["stats"]["entries"] == 5, payload


def test_entry_format_requires_three_or_four_segments() -> None:
    notes = VALID_NOTES.replace("## 1 订单编号 field\n", "## 1 订单编号\n")
    code, payload = run_notes(notes)
    assert code == 1 and "notes_entry_format" in codes(payload), payload


def test_entry_format_rejects_five_segments() -> None:
    notes = VALID_NOTES.replace("## 1 订单编号 field\n", "## 1 订单编号 field 区块 多余\n")
    code, payload = run_notes(notes)
    assert code == 1 and "notes_entry_format" in codes(payload), payload


def test_duplicate_id_and_category_order_fail() -> None:
    notes = VALID_NOTES.replace("## 2 订单编号 input", "## 1 订单编号 input")
    code, payload = run_notes(notes)
    assert code == 1 and "notes_id_duplicate" in codes(payload), payload
    notes = """# 订单审核工作台

## 1 订单编号 field

### 校验
- 只允许 8 位数字。

### 口径
- 订单唯一业务编号。
"""
    code, payload = run_notes(notes)
    assert code == 1 and "notes_category_order" in codes(payload), payload


def test_unknown_page_and_anchor_fail() -> None:
    code, payload = run_notes(VALID_NOTES.replace("# 订单审核工作台", "# 不存在的页面", 1))
    assert code == 1 and "notes_page_unknown" in codes(payload), payload
    notes = VALID_NOTES.replace("## 1 订单编号 field", "## 1 不存在的字段 field")
    code, payload = run_notes(notes)
    assert code == 1 and "anchor_missing" in codes(payload), payload


def test_field_and_input_do_not_cross() -> None:
    notes = VALID_NOTES.replace("## 2 订单编号 input", "## 2 审核意见 field")
    code, payload = run_notes(notes)
    assert code == 1 and "anchor_missing" in codes(payload), payload
    notes = VALID_NOTES.replace("## 1 订单编号 field", "## 1 审核意见 field")
    code, payload = run_notes(notes)
    assert code == 1 and "anchor_missing" in codes(payload), payload


def test_action_maps_to_data_operation() -> None:
    notes = VALID_NOTES.replace("## 3 审核通过 action", "## 3 审核通过 field")
    code, payload = run_notes(notes)
    assert code == 1 and "anchor_missing" in codes(payload), payload
    notes = VALID_NOTES.replace("## 4 驳回 action 审核弹窗", "## 4 驳回 action 错误区块")
    code, payload = run_notes(notes)
    assert code == 1 and "anchor_missing" in codes(payload), payload


def test_dynamic_anchor_is_local_and_static_missing_still_fails() -> None:
    page = PAGE.replace(
        '<input data-field="审核意见" />',
        '<section data-mark-scope="动态区"><input data-field="${fieldName}" /></section>',
    )
    notes = """# 订单审核工作台

## 1 订单编号 input

### 校验
- 订单编号只允许输入 8 位数字。

## 2 审核意见 input 动态区

### 校验
- 审核意见在同一动态区块内渲染。
"""
    code, payload = run_notes(notes, page=page)
    assert code == 0 and payload["ok"] is True, payload
    assert any(item.get("code") == "entry_dynamic_anchor" for item in payload["warnings"]), payload

    page = page.replace('<input data-field="订单编号" />', "")
    code, payload = run_notes(notes, page=page)
    assert code == 1 and "anchor_missing" in codes(payload), payload
    missing = next(item for item in payload["errors"] if item.get("code") == "anchor_missing")
    assert missing.get("anchor") == "input" and missing.get("scope") == "", missing


def test_routes_title_and_result_pages() -> None:
    notes = VALID_NOTES.replace("# 订单审核工作台", "# 订单审核台", 1)
    code, payload = run_notes(notes)
    assert code == 1 and "notes_page_unknown" in codes(payload), payload
    routes = ROUTES.replace(
        '    path: "*",\n    title: "页面不存在",',
        '    path: "/forbidden",\n    title: "无权访问",\n    page: "forbidden",\n  },\n  {\n    path: "*",\n    title: "页面不存在",',
    )
    code, payload = run_notes(VALID_NOTES, routes=routes)
    assert code == 0 and payload["ok"] is True, payload
    assert len(payload["errors"]) == 0, payload


def test_no_notes_skips() -> None:
    code, payload = run_notes(None)
    assert code == 0 and payload["ok"] is True and payload["skipped"] is True, payload


def main() -> int:
    tests = [
        test_valid_notes_pass,
        test_entry_format_requires_three_or_four_segments,
        test_entry_format_rejects_five_segments,
        test_duplicate_id_and_category_order_fail,
        test_unknown_page_and_anchor_fail,
        test_field_and_input_do_not_cross,
        test_action_maps_to_data_operation,
        test_dynamic_anchor_is_local_and_static_missing_still_fails,
        test_routes_title_and_result_pages,
        test_no_notes_skips,
    ]
    failures = []
    for test in tests:
        try:
            test()
        except Exception as exc:
            failures.append(f"{test.__name__}: {exc}")
    if failures:
        print(f"Prototype Mark 校验测试失败：{len(failures)}/{len(tests)}")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print(f"Prototype Mark 校验测试通过：{len(tests)} 个用例")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
