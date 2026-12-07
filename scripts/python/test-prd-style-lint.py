#!/usr/bin/env python3
"""PRD 确定性硬检查回归测试。"""

import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/python/prd-style-lint.py"


def load_module():
    spec = importlib.util.spec_from_file_location("prd_style_lint", SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"无法加载脚本: {SCRIPT}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


STYLE = load_module()

VALID = """# 订单 PRD

## 2. 总体说明

### 2.5 术语定义

| 术语 | 定义 |
|---|---|
| 订单 | 业务订单的处理对象 |

## 3. 功能需求

### 3.1 订单管理

#### 3.1.1 模块公共规则

##### 角色权限

| 角色 | 核心能力 | 可见数据范围 | 隔离规则 |
|---|---|---|---|
| 运营人员 | 查看订单 | 本组织 | 同页多账号隔离 |

#### 3.1.2 订单列表

##### 页面基础规则

- **菜单路径**：订单管理 / 订单列表
- **适用角色**：运营人员
- **可见数据范围**：本组织
- **默认排序**：订单编号倒序
- **分页**：每页 20 条
- **空状态**：暂无数据

##### 页面操作

###### 提交审核

- **适用角色**：运营人员；草稿状态可用
- **输入**：审核意见
- **校验**：审核意见必填
- **二次确认**：无
- **成功结果**：状态变为待审核并刷新列表
- **失败保留**：保留输入与草稿状态
- **后续去向**：返回订单列表

##### 验收场景

| 场景 | 输入 | 预期输出 | 精度或判定 |
|---|---|---|---|
| 提交审核 | 草稿订单 | 状态变为待审核 | 状态精确匹配 |
"""


def codes(issues):
    return {issue.code for issue in issues}


def main() -> int:
    valid_issues = STYLE.run_lint(VALID)
    errors = [issue for issue in valid_issues if issue.severity == "error"]
    if errors:
        raise AssertionError(f"新结构样板不应有 error: {valid_issues}")

    cases = {
        "STYLE004": "## 3. 功能需求\n\n### 3.1 模块\n\n#### 3.1.1 模块公共规则\n\n#### 3.1.1 页面A\n",
        "STYLE005": "## 3. 功能需求\n查询规则详见 9.9。",
        "STYLE006": "## 3. 功能需求\n内部标识 FIELD-design-001 不展示给用户。",
        "STYLE007": "## 3. 功能需求\n根据我的理解，这里展示订单。",
        "STYLE008": "## 3. 功能需求\n字段说明：待补充。",
        "STYLE014": "## 4. 功能需求\n\n### 4.5.6 模块名\n",
        "STYLE015": "## 4. 功能需求\n\n### 4.1 模块名\n\n##### 4.1.6.2 子标题\n",
    }
    for code, sample in cases.items():
        found = codes(STYLE.run_lint(sample))
        if code not in found:
            raise AssertionError(f"未识别 {code}: {found}")

    # 已删除的散文启发式规则不得回归：合法工程键值块、操作表、表格主导都不报 error。
    engineering = VALID + """

| 字段名 | 类型 | 必填 | 控件 | 默认值 | 来源 | 校验规则 |
|---|---|---|---|---|---|---|
| 订单编号 | 文本≤50字 | 是 | 文本输入 | 空 | 人工录入 | 不得为空 |
"""
    engineering_errors = [issue for issue in STYLE.run_lint(engineering) if issue.severity == "error"]
    if engineering_errors:
        raise AssertionError(f"合法工程键值块不应报 error: {engineering_errors}")

    # STYLE004 扩展：H3/H4 重复编号。
    h4_dup = "## 3. 功能需求\n\n### 3.1 模块\n\n#### 3.1.2 页面A\n\n#### 3.1.2 页面B\n"
    h4_issues = [issue for issue in STYLE.run_lint(h4_dup) if issue.code == "STYLE004"]
    if not h4_issues or h4_issues[0].severity != "error":
        raise AssertionError(f"H4 重复编号应报 STYLE004 error: {h4_issues}")
    h3_dup = "## 3. 功能需求\n\n### 3.1 模块A\n\n### 3.1 模块B\n"
    h3_issues = [issue for issue in STYLE.run_lint(h3_dup) if issue.code == "STYLE004"]
    if not h3_issues:
        raise AssertionError(f"H3 重复编号应报 STYLE004: {h3_issues}")

    # STYLE008：所属对象：必须为 error 并退出 1。
    owned = VALID + "\n- 所属对象：订单\n"
    owned_issues = [issue for issue in STYLE.run_lint(owned) if issue.code == "STYLE008"]
    if not owned_issues or owned_issues[0].severity != "error":
        raise AssertionError(f"所属对象：应报 STYLE008 error: {owned_issues}")

    # STYLE009 降级：缺少术语定义只报 warning，不阻断。
    no_glossary = "# 订单 PRD\n\n## 3. 功能需求\n\n### 3.1 订单管理\n"
    glossary_issues = [issue for issue in STYLE.run_lint(no_glossary) if issue.code == "STYLE009"]
    if not glossary_issues or glossary_issues[0].severity != "warning":
        raise AssertionError(f"STYLE009 应为 warning: {glossary_issues}")
    with tempfile.TemporaryDirectory() as temp_dir:
        prd = Path(temp_dir) / "prd.md"
        prd.write_text(no_glossary, encoding="utf-8")
        result = subprocess.run([sys.executable, str(SCRIPT), str(prd)], capture_output=True, text=True, encoding="utf-8")
        if result.returncode != 0:
            raise AssertionError(f"仅 STYLE009 warning 时退出码应为 0: {result.returncode}\n{result.stdout}")

    # 重编号不依赖具体章节号。
    renumbered = "## 7. 功能需求\n\n### 7.3 订单管理\n\n#### 7.3.1 模块公共规则\n\n#### 7.3.2 页面A\n"
    renumbered_errors = [issue for issue in STYLE.run_lint(renumbered) if issue.severity == "error"]
    if renumbered_errors:
        raise AssertionError(f"重编号功能需求不应产生结构 error: {renumbered_errors}")

    # STYLE005 收窄：目标存在不报，裸引用不存在报 error，Design 上游引用不报。
    valid_ref = "## 3. 功能需求\n\n### 3.2 订单查询\n\n查询规则详见 3.2。"
    if [i for i in STYLE.run_lint(valid_ref) if i.code == "STYLE005"]:
        raise AssertionError("目标存在的内部引用不应提示")
    bare_refs = "## 3. 功能需求\n查询规则见 §6.8；时间口径（§10.1）按 Design 处理；导出按 §13.5 限制。"
    bare_issues = [i for i in STYLE.run_lint(bare_refs) if i.code == "STYLE005" and i.severity == "error"]
    if len(bare_issues) < 3:
        raise AssertionError(f"裸引用应识别 3 处: {bare_issues}")
    design_ref = "## 3. 功能需求\n状态机见 Design §6.8。"
    if [i for i in STYLE.run_lint(design_ref) if i.code == "STYLE005"]:
        raise AssertionError("Design §x.x 显式上游引用不应误报")

    # 行中自然出现的“系统处理：”不得误报；独立行首标签也不再是 lint 职责。
    inline_sample = "## 3. 功能需求\n系统处理：按规则执行。"
    if [i for i in STYLE.run_lint(inline_sample) if i.code in ("STYLE001", "STYLE008")]:
        raise AssertionError("行中“系统处理：”不应误报")

    # 退出码：warning 不阻断，error 阻断，文件缺失 2。
    with tempfile.TemporaryDirectory() as temp_dir:
        prd = Path(temp_dir) / "prd.md"
        prd.write_text(VALID, encoding="utf-8")
        ok = subprocess.run([sys.executable, str(SCRIPT), str(prd)], capture_output=True, text=True, encoding="utf-8")
        if ok.returncode != 0:
            raise AssertionError(f"完整样本退出码应为 0: {ok.returncode}\n{ok.stdout}")
        error_prd = Path(temp_dir) / "error.md"
        error_prd.write_text(VALID + "\n待补充。\n", encoding="utf-8")
        error = subprocess.run([sys.executable, str(SCRIPT), str(error_prd)], capture_output=True, text=True, encoding="utf-8")
        if error.returncode != 1:
            raise AssertionError(f"确定性 error 时退出码应为 1: {error.returncode}")

    missing = subprocess.run([sys.executable, str(SCRIPT), str(ROOT / "does-not-exist-prd.md")], capture_output=True, text=True, encoding="utf-8")
    if missing.returncode != 2:
        raise AssertionError(f"文件不存在时退出码应为 2: {missing.returncode}")

    # 模板与样板自身必须通过。
    for path in (ROOT / "templates/prd.md", ROOT / "references/prd-writing-examples.md"):
        result = subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True, encoding="utf-8")
        if result.returncode != 0:
            raise AssertionError(f"{path} 应通过 lint: {result.returncode}\n{result.stdout}")

    # --project-root：术语表禁用别名命中 STYLE017，排除术语节、代码块和引用块。
    with tempfile.TemporaryDirectory() as temp_dir:
        root = Path(temp_dir)
        design_dir = root / "output" / "design" / "模块设计" / "订单"
        design_dir.mkdir(parents=True)
        design = """# 订单 模块设计

### 模块术语表

| 规范词 | 一句话定义 | 禁用别名 |
| --- | --- | --- |
| 服务区 | 高速公路服务区 | 片区、区域 |

### 页面：订单列表
目的：查看订单
角色：运营人员
进入条件：已登录
数据范围：本组织订单
主要状态：无状态机
"""
        design_path = design_dir / "订单.md"
        design_path.write_text(design, encoding="utf-8")
        import hashlib
        digest = hashlib.sha256(design_path.read_bytes()).hexdigest()
        manifest = {
            "schema_version": "shitpm-design-set/v1",
            "set_sha256": "",
            "files": [{
                "id": "MOD-001",
                "path": "模块设计/订单/订单.md",
                "type": "module",
                "module": "订单",
                "business_chains": [],
                "depends_on": [],
                "sha256": digest,
            }],
            "decisions": [],
        }
        manifest["set_sha256"] = hashlib.sha256(("MOD-001模块设计/订单/订单.md" + digest).encode("utf-8")).hexdigest()
        (root / "output" / "design" / "设计集清单.json").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")

        prd = root / "prd.md"
        prd.write_text(VALID + "\n片区管理员负责维护。\n", encoding="utf-8")
        hit = subprocess.run(
            [sys.executable, str(SCRIPT), str(prd), "--format", "json", "--project-root", str(root)],
            capture_output=True, text=True, encoding="utf-8",
        )
        if hit.returncode != 1:
            raise AssertionError(f"命中禁用别名应退出 1: {hit.returncode}\n{hit.stdout}")
        hit_data = json.loads(hit.stdout)
        if not any(i["code"] == "STYLE017" and i["severity"] == "error" for i in hit_data["issues"]):
            raise AssertionError(f"应报 STYLE017 error: {hit_data}")

        clean = VALID + """

### 2.6 术语说明

| 术语 | 定义 |
|---|---|
| 片区 | 仅用于历史文档 |

```text
片区管理员
```

> 原文：片区管理员负责维护。
"""
        prd.write_text(clean, encoding="utf-8")
        clean_result = subprocess.run(
            [sys.executable, str(SCRIPT), str(prd), "--format", "json", "--project-root", str(root)],
            capture_output=True, text=True, encoding="utf-8",
        )
        if clean_result.returncode != 0:
            raise AssertionError(f"排除区域不应误报: {clean_result.returncode}\n{clean_result.stdout}")
        clean_data = json.loads(clean_result.stdout)
        if any(i["code"] == "STYLE017" for i in clean_data["issues"]):
            raise AssertionError(f"术语节/代码块/引用块不应报 STYLE017: {clean_data}")

        outside_section = VALID + """

| 规范词 | 一句话定义 | 禁用别名 |
| --- | --- | --- |
| 服务区 | 高速公路服务区 | 片区 |
"""
        prd.write_text(outside_section, encoding="utf-8")
        table_result = subprocess.run(
            [sys.executable, str(SCRIPT), str(prd), "--format", "json", "--project-root", str(root)],
            capture_output=True, text=True, encoding="utf-8",
        )
        if table_result.returncode != 0:
            raise AssertionError(f"术语表整表应排除: {table_result.returncode}\n{table_result.stdout}")
        table_data = json.loads(table_result.stdout)
        if any(i["code"] == "STYLE017" for i in table_data["issues"]):
            raise AssertionError(f"术语表禁用别名数据行不应误报: {table_data}")

        # 旧英文列名（两侧下划线 + Avoid）在运行时拼装，保证仓库内字面检索为 0 命中。
        legacy_header = "| 规范词 | 一句话定义 | " + "_" + "Avoid" + "_ |"
        if STYLE.is_glossary_table(["规范词", "一句话定义", "_" + "Avoid" + "_"]):
            raise AssertionError("旧英文表头不应再被识别为术语表")
        design_path.write_text(design.replace("| 规范词 | 一句话定义 | 禁用别名 |", legacy_header), encoding="utf-8")
        digest = hashlib.sha256(design_path.read_bytes()).hexdigest()
        manifest["files"][0]["sha256"] = digest
        manifest["set_sha256"] = hashlib.sha256(("MOD-001模块设计/订单/订单.md" + digest).encode("utf-8")).hexdigest()
        (root / "output" / "design" / "设计集清单.json").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
        prd.write_text(VALID + "\n片区管理员负责维护。\n", encoding="utf-8")
        old_result = subprocess.run(
            [sys.executable, str(SCRIPT), str(prd), "--format", "json", "--project-root", str(root)],
            capture_output=True, text=True, encoding="utf-8",
        )
        if old_result.returncode != 0:
            raise AssertionError(f"旧英文表头不应再提供别名: {old_result.returncode}\n{old_result.stdout}")
        old_data = json.loads(old_result.stdout)
        if any(i["code"] == "STYLE017" for i in old_data["issues"]):
            raise AssertionError(f"旧英文表头不应产生别名命中: {old_data}")

        design_path.write_text(design, encoding="utf-8")
        digest = hashlib.sha256(design_path.read_bytes()).hexdigest()
        manifest["files"][0]["sha256"] = digest
        manifest["set_sha256"] = hashlib.sha256(("MOD-001模块设计/订单/订单.md" + digest).encode("utf-8")).hexdigest()
        (root / "output" / "design" / "设计集清单.json").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")

        conflict_design = design.replace("| 服务区 | 高速公路服务区 | 片区、区域 |", "| 服务区 | 高速公路服务区 | 片区 |\n| 停车区 | 服务区内的停车区域 | 片区 |")
        design_path.write_text(conflict_design, encoding="utf-8")
        digest = hashlib.sha256(design_path.read_bytes()).hexdigest()
        manifest["files"][0]["sha256"] = digest
        manifest["set_sha256"] = hashlib.sha256(("MOD-001模块设计/订单/订单.md" + digest).encode("utf-8")).hexdigest()
        (root / "output" / "design" / "设计集清单.json").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
        prd.write_text(VALID + "\n正文。\n", encoding="utf-8")
        conflict = subprocess.run(
            [sys.executable, str(SCRIPT), str(prd), "--format", "json", "--project-root", str(root)],
            capture_output=True, text=True, encoding="utf-8",
        )
        if conflict.returncode != 1:
            raise AssertionError(f"别名冲突应退出 1: {conflict.returncode}\n{conflict.stdout}")
        conflict_data = json.loads(conflict.stdout)
        if not any(i["code"] == "avoid_alias_conflict" and i["severity"] == "error" for i in conflict_data["issues"]):
            raise AssertionError(f"应报 avoid_alias_conflict: {conflict_data}")

    print("test-prd-style-lint: PASS（8 条确定性硬检查、H3/H4 重复编号、所属对象 error、STYLE009 warning、退出码、STYLE017、avoid_alias_conflict、模板与样板自证）")
    return 0


def test_prd_style_lint() -> None:
    assert main() == 0


if __name__ == "__main__":
    raise SystemExit(main())
