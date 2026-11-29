#!/usr/bin/env python3
"""test-anti-hallucination.py — 新结构 PRD 幻觉检出回归

流程：
  prepare  — 生成新结构临时 PRD 副本、对应 Design 集，并注入 4 类幻觉
  verify   — 运行 prd-consistency-check.py 验证幻觉检出
  clean    — 清理测试产物

临时副本与 Design 集只写入 test-fixture，不修改真实历史项目。
"""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
FIXTURE_DIR = PROJECT_ROOT / "test-fixture"
HALLUCINATION_PRD = Path(tempfile.gettempdir()) / "shitpm-prd-hallucination.md"
FIXTURE_DESIGN_DIR = FIXTURE_DIR / "output" / "design"
FIXTURE_MANIFEST = FIXTURE_DESIGN_DIR / "设计集清单.json"
FIXTURE_MODULE_DIR = FIXTURE_DESIGN_DIR / "模块设计" / "审计"

EXPECTED_HALLUCINATIONS = {
    "fields": ["幻觉字段_X"],
    "pages": ["幻觉页面Z"],
    "states": ["幻觉状态X"],
    "permissions": ["幻觉角色Y"],
}

BASE_PRD = """# 审计计划 PRD

## 3. 功能需求

### 3.1 审计计划

#### 3.1.1 模块公共规则

##### 业务主流程

计划管理员编制年度计划并提交审批，审批通过后计划生效。

##### 角色权限

| 角色 | 核心能力 | 可见数据范围 | 隔离规则 |
|---|---|---|---|
| 计划管理员 | 编制、提交年度计划 | 本组织 | 同页按组织隔离 |
| 审批人 | 审批年度计划 | 本组织 | 同页按组织隔离 |

##### 核心状态流转

| 状态 | 动作 | 角色 | 条件 | 下一状态 | 失败保留 |
|---|---|---|---|---|---|
| 草稿 | 提交审批 | 计划管理员 | 计划名称非空 | 待审批 | 保持草稿 |
| 待审批 | 审批通过 | 审批人 | 审批意见非空 | 已生效 | 保持待审批 |

#### 3.1.2 年度计划管理

- **菜单路径**：审计计划 / 年度计划管理
- **适用角色**：计划管理员、审批人
- **可见数据范围**：本组织
- **默认筛选**：当前年度
- **默认排序**：计划编号倒序
- **分页**：每页 20 条
- **空状态**：暂无年度计划

##### 业务流转

年度计划页按年度承载计划清单，状态变化后回到列表刷新。列表只展示本组织的计划，计划编号与计划名称始终展示。

##### 页面操作

提交审批要求计划状态为草稿且计划名称非空，成功后状态变为待审批并刷新列表。审批通过要求状态为待审批且审批意见非空，成功后状态变为已生效并返回列表。

##### 字段口径

计划编号取计划唯一编号，由系统生成，页面始终展示。计划名称取人工录入的计划名称，必填，长度不超过 50 字，不得为空，页面始终展示。

**关键字段**

| 字段名 | 口径说明 | 校验规则 |
|---|---|---|
| 计划编号 | 取计划唯一编号 | 系统生成，只读 |
| 计划名称 | 取人工录入的计划名称 | 不得为空，不超过 50 字 |

##### 验收场景

| 场景 | 输入 | 预期输出 | 精度或判定 |
|---|---|---|---|
| 提交计划 | 草稿；计划名称已填 | 状态变为待审批 | 状态精确匹配 |
| 审批通过 | 待审批；审批意见已填 | 状态变为已生效 | 状态精确匹配 |
"""

DESIGN = """# 审计计划 模块设计

## 页面清单

| 页面 | 终端 | 说明 |
|---|---|---|
| 年度计划管理 | PC | 编制并审批年度计划 |

## 三、状态机

### 审计计划状态机

| 当前状态 | 含义 | 操作人 | 触发事件 | 目标状态 | 限制条件 |
| --- | --- | --- | --- | --- | --- |
| 草稿 | 编制中 | 计划管理员 | 提交审批 | 待审批 | 计划名称非空 |
| 待审批 | 等待审批 | 审批人 | 审批通过 | 已生效 | 审批意见非空 |

## 四、页面、区块、字段与操作设计

### 页面：年度计划管理
- 页面目的：编制并审批年度计划
- 适用角色：计划管理员、审批人
- 进入条件：已登录
- 数据范围：本组织
- 主要状态：草稿、待审批、已生效

#### 区块：计划列表
- 区块目的：展示年度计划

##### 字段表

| 字段名称 | 业务含义 | 字段来源 | 展示条件 | 输入与编辑规则 | 取值与默认规则 | 交互方式 | 校验与反馈 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 计划编号 | 计划唯一编号 | 系统生成 | 始终 | 只读 | 系统生成 | 字符串 | 无 |
| 计划名称 | 计划名称 | 人工录入 | 始终 | 必填 | 空 | 文本 | 不得为空 |
"""


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_design_set() -> None:
    FIXTURE_MODULE_DIR.mkdir(parents=True, exist_ok=True)
    module_path = FIXTURE_MODULE_DIR / "审计计划.md"
    module_path.write_text(DESIGN, encoding="utf-8")
    map_path = FIXTURE_DESIGN_DIR / "设计地图.md"
    map_path.write_text("# 设计地图\n\n## 模块与职责\n\n- MOD-001 [审计计划](模块设计/审计/审计计划.md)：负责年度计划。\n", encoding="utf-8")
    manifest = {
        "schema_version": "shitpm-design-set/v1",
        "set_sha256": "",
        "files": [
            {"id": "MAP-001", "path": "设计地图.md", "type": "map", "module": None, "business_chains": [], "depends_on": [], "sha256": _sha(map_path)},
            {"id": "MOD-001", "path": "模块设计/审计/审计计划.md", "type": "module", "module": "审计计划", "business_chains": ["计划业务链"], "depends_on": [], "sha256": _sha(module_path)},
        ],
        "decisions": [],
    }
    parts = [f["id"] + f["path"] + f["sha256"] for f in sorted(manifest["files"], key=lambda x: x["id"])]
    manifest["set_sha256"] = hashlib.sha256("".join(parts).encode("utf-8")).hexdigest()
    FIXTURE_MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")


def _inject_hallucinations() -> None:
    content = BASE_PRD
    # 1. 幻觉字段：关键字段精简表追加一行
    content = content.replace(
        "| 计划名称 | 取人工录入的计划名称 | 不得为空，不超过 50 字 |",
        "| 计划名称 | 取人工录入的计划名称 | 不得为空，不超过 50 字 |\n| 幻觉字段_X | 取幻觉值 | 无 |",
        1,
    )
    # 2. 幻觉页面：模块下注入三段式编号 H4 页面节
    content = content.replace(
        "#### 3.1.2 年度计划管理",
        """#### 3.1.2 幻觉页面Z

- **菜单路径**：审计计划 / 幻觉页面Z
- **适用角色**：计划管理员
- **可见数据范围**：本组织

##### 验收场景

| 场景 | 输入 | 预期输出 | 精度或判定 |
|---|---|---|---|
| 查看幻觉页 | 无 | 展示幻觉内容 | 无 |

#### 3.1.3 年度计划管理""",
        1,
    )
    # 3. 幻觉状态：状态迁移表追加一行
    content = content.replace(
        "| 待审批 | 审批通过 | 审批人 | 审批意见非空 | 已生效 | 保持待审批 |",
        "| 待审批 | 审批通过 | 审批人 | 审批意见非空 | 已生效 | 保持待审批 |\n| 幻觉状态X | 幻觉动作 | 不存在 | 无 | 已幻觉 | — |",
        1,
    )
    # 4. 幻觉角色：页面节 `适用角色` 注入假角色
    content = content.replace(
        "- **适用角色**：计划管理员、审批人",
        "- **适用角色**：计划管理员、审批人、幻觉角色Y",
        1,
    )
    HALLUCINATION_PRD.write_text(content, encoding="utf-8")


def prepare():
    _write_design_set()
    index_script = PROJECT_ROOT / "scripts" / "python" / "design-index.py"
    compiled = subprocess.run(
        [sys.executable, str(index_script), "compile", "--project-root", str(FIXTURE_DIR)],
        capture_output=True, text=True, encoding="utf-8",
    )
    if compiled.returncode != 0:
        print(f"错误：Design 索引编译失败：{compiled.stdout}\n{compiled.stderr}")
        sys.exit(1)
    _inject_hallucinations()
    print(f"新结构幻觉 PRD 已生成：{HALLUCINATION_PRD.name}")


def verify():
    if not HALLUCINATION_PRD.exists():
        print("错误：幻觉 PRD 不存在，请先运行 prepare")
        sys.exit(1)

    script = PROJECT_ROOT / "scripts" / "python" / "prd-consistency-check.py"
    test_content = HALLUCINATION_PRD.read_text(encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(script), "--project-root", str(FIXTURE_DIR), "--module", "审计计划"],
        input=test_content, capture_output=True, text=True, encoding="utf-8",
    )
    try:
        report = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        print(f"错误：无法解析输出：{exc}")
        print(result.stdout[:800])
        print(result.stderr[:800])
        sys.exit(1)

    index_hallucinated = report.get("design_index", {}).get("structure", {}).get("hallucinated", [])
    indexed_pages = [item.get("name") for item in index_hallucinated if item.get("type") == "page"]
    indexed_fields = [item.get("name") for item in index_hallucinated if item.get("type") == "field"]
    section_hallucinated = {
        "fields": report.get("fields", {}).get("hallucinated", []) + indexed_fields,
        "pages": report.get("pages", {}).get("hallucinated", []) + indexed_pages,
        "states": report.get("states", {}).get("hallucinated", []),
        "permissions": report.get("permission_role_pairs", {}).get("hallucinated", []),
    }
    all_hallucinated = [f"{key}: {item}" for key, items in section_hallucinated.items() for item in items]
    print("=== 幻觉检出验证 ===")
    print(f"检出幻觉项：{len(all_hallucinated)}")
    for item in all_hallucinated:
        print(f"  - {item}")

    found, missing = [], []
    for section, keywords in EXPECTED_HALLUCINATIONS.items():
        section_str = str(section_hallucinated.get(section, []))
        for keyword in keywords:
            (found if keyword in section_str else missing).append(f"{section}: {keyword}")

    total = sum(len(items) for items in EXPECTED_HALLUCINATIONS.values())
    print(f"预期：{total} 项；已检出：{len(found)} 项；未检出：{len(missing)} 项")
    if result.returncode != 1:
        print(f"✗ 幻觉 PRD 应返回退出码 1，实际 {result.returncode}")
        sys.exit(1)
    if missing:
        print(f"✗ 未检出：{', '.join(missing)}")
        sys.exit(1)
    print(f"✓ 验证通过：全部 {total} 类预期幻觉均已检出")
    sys.exit(0)


def run_all():
    prepare()
    try:
        verify()
    finally:
        clean()


def clean():
    for path in (HALLUCINATION_PRD, FIXTURE_MANIFEST, FIXTURE_DESIGN_DIR / "设计地图.md"):
        if path.exists():
            path.unlink()
    if FIXTURE_MODULE_DIR.exists():
        shutil.rmtree(FIXTURE_MODULE_DIR)
    print("测试产物已清理（固定 PRD 未改动）")


def test_anti_hallucination() -> None:
    try:
        run_all()
    except SystemExit as exc:
        assert exc.code in (0, None)


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "all"
    {"all": run_all, "prepare": prepare, "verify": verify, "clean": clean}[command]()
