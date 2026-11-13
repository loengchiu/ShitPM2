#!/usr/bin/env python3
"""PRD 文风检查的十二类针对性回归测试（含新格式语义坏味道）。"""

import importlib.util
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

## 总体说明

订单：业务订单的处理对象。

### 术语定义

| 术语 | 定义 |
|---|---|
| 订单 | 业务订单的处理对象 |

## 功能需求

### 订单处理业务闭环

订单处理模块承接订单查询和处理结果。

#### 处理阶段

###### 订单列表

订单列表展示当前用户可见的订单，用户可以按订单编号查询，查询结果保留当前筛选条件。


**确认订单**

运营人员在订单处于草稿状态时确认订单；确认成功后订单进入已完成状态，失败时不改变原状态。


| 字段 | 类型/取值 | 使用说明 |
|---|---|---|
| 订单编号 | 字符串 | 订单唯一编号 |
"""

CASES = {
    "STYLE001": "**关键动作：** 点击保存",
    "STYLE002": "1. 点击查询\n2. 选择条件\n3. 保存结果",
    "STYLE003": "## 功能需求\n\n### 订单处理业务闭环\n\n| 字段 | 类型 | 使用说明 |\n|---|---|---|\n| 订单编号 | 字符串 | 编号 |\n| 状态 | 枚举 | 状态 |\n| 创建时间 | 时间 | 创建时间 |",
    "STYLE004": "## 总体说明\n订单：业务订单。\n\n## 功能需求\n### 订单处理业务闭环\n**1.1 订单列表**\n**1.1 订单详情**",
    "STYLE005": "## 总体说明\n订单：业务订单。\n\n## 功能需求\n查询规则详见 3.2。",
    "STYLE006": "## 总体说明\n订单：业务订单。\n\n## 功能需求\n内部标识 FIELD-design-001 不展示给用户。",
    "STYLE007": "## 总体说明\n订单：业务订单。\n\n## 功能需求\n根据我的理解，这里展示订单。",
    "STYLE008": "## 总体说明\n订单：业务订单。\n\n## 功能需求\n字段说明：待补充。",
    "STYLE009": "# 订单 PRD\n\n## 功能需求\n订单处理模块展示订单。",
    "STYLE010": "## 功能需求\n### 订单处理业务闭环\n###### 订单列表\n页面职责：展示订单。\n使用对象：运营人员。\n入口与返回：菜单进入。\n区块清单：列表、筛选。",
    "STYLE011": "## 功能需求\n### 订单处理业务闭环\n###### 订单列表\n**返回**",
    "STYLE012": "## 功能需求\n### 订单处理业务闭环\n###### 订单列表\n字段名：订单编号。\n来源：用户输入。\n结果：列表展示。",
    "STYLE013": "· 这是一个超长列表项测试" * 15,
    "STYLE014": "## 4. 功能需求\n\n### 4.5.6 模块名\n",
    "STYLE015": "## 4. 功能需求\n\n### 4.1 模块名\n\n##### 4.1.6.2 子标题\n",
}



def codes(issues):
    return {issue.code for issue in issues}


def main() -> int:
    valid_issues = STYLE.run_lint(VALID)
    errors = [issue for issue in valid_issues if issue.severity == "error"]
    if errors:
        raise AssertionError(f"完整样本不应有 error: {valid_issues}")

    for code, sample in CASES.items():
        found = codes(STYLE.run_lint(sample))
        if code not in found:
            raise AssertionError(f"未识别 {code}: {found}")

    # 标题编号解绑：功能需求章节和模块编号使用非 4.x 时，不应因旧前缀产生结构性 error。
    renumbered = "## 总体说明\n\n### 术语定义\n\n订单：业务订单。\n\n## 7. 功能需求\n\n### 7.3 订单处理业务闭环\n\n#### 7.3.1 模块概览\n\n##### 业务过程\n\n订单创建后进入处理。\n"
    renumbered_errors = [issue for issue in STYLE.run_lint(renumbered) if issue.severity == "error"]
    if renumbered_errors:
        raise AssertionError(f"重编号功能需求不应产生结构 error: {renumbered_errors}")

    # STYLE005 收窄：引用目标真实存在时不再产生提示（旧版对全部引用刷 info 是低价值噪音）。
    valid_ref = "## 总体说明\n订单：业务订单。\n\n## 功能需求\n### 3.2 订单查询\n查询规则详见 3.2。"
    style005_valid = [issue for issue in STYLE.run_lint(valid_ref) if issue.code == "STYLE005"]
    if style005_valid:
        raise AssertionError(f"目标存在的内部引用不应再提示: {style005_valid}")
    # 引用目标不存在才报 error。
    broken_ref = "## 总体说明\n订单：业务订单。\n\n## 功能需求\n查询规则详见 9.9。"
    style005_broken = [issue for issue in STYLE.run_lint(broken_ref) if issue.code == "STYLE005"]
    if not style005_broken or style005_broken[0].severity != "error":
        raise AssertionError(f"引用目标不存在应报 error: {style005_broken}")
    # 裸引用回归：见 §6.8 / （§10.1） / 按 §13.5 被识别为裸引用问题；
    # 目标不是当前 PRD 章节且未写 Design 前缀时报 error。
    bare_refs = "## 总体说明\n订单：业务订单。\n\n## 功能需求\n查询规则见 §6.8；时间口径（§10.1）按 Design 处理；导出按 §13.5 限制。"
    bare_issues = [issue for issue in STYLE.run_lint(bare_refs) if issue.code == "STYLE005" and issue.severity == "error"]
    if len(bare_issues) < 3:
        raise AssertionError(f"见 §6.8 /（§10.1）/ 按 §13.5 应被识别为裸引用: {bare_issues}")
    # “Design §6.8” 显式上游引用不误报。
    design_ref = "## 总体说明\n订单：业务订单。\n\n## 功能需求\n状态机见 Design §6.8。"
    design_issues = [issue for issue in STYLE.run_lint(design_ref) if issue.code == "STYLE005"]
    if design_issues:
        raise AssertionError(f"Design §x.x 显式上游引用不应误报: {design_issues}")
    # 裸引用目标是当前 PRD 真实章节时通过。
    valid_bare_ref = "## 总体说明\n订单：业务订单。\n\n## 功能需求\n### 6.8 告警规则\n告警规则见 §6.8。"
    valid_bare_issues = [issue for issue in STYLE.run_lint(valid_bare_ref) if issue.code == "STYLE005"]
    if valid_bare_issues:
        raise AssertionError(f"目标存在的裸引用不应误报: {valid_bare_issues}")

    # STYLE009 正向：模板合规的 H3「术语定义」章节应通过（不报 STYLE009）；
    # 旧名「名词说明」也应兼容通过。去掉「总体说明」别名后，无术语章节才报错。
    glossary_ok = "## 总体说明\n订单：业务订单。\n\n### 术语定义\n\n| 术语 | 定义 |\n|---|---|\n| 订单 | 业务订单 |\n\n## 功能需求\n订单处理模块展示订单。"
    if "STYLE009" in codes(STYLE.run_lint(glossary_ok)):
        raise AssertionError("含 H3 术语定义章节的样本不应报 STYLE009")
    glossary_old = "## 总体说明\n订单：业务订单。\n\n## 名词说明\n订单：业务订单。\n\n## 功能需求\n订单处理模块展示订单。"
    if "STYLE009" in codes(STYLE.run_lint(glossary_old)):
        raise AssertionError("含旧名名词说明章节的样本不应报 STYLE009")

    # STYLE010 回归：少于 3 个元数据标签行不报（元数据事实可融入语境）。
    meta_ok = "## 功能需求\n### 订单处理业务闭环\n###### 订单列表\n页面职责：展示订单。\n列表按订单编号排序。"
    if any(issue.code == "STYLE010" for issue in STYLE.run_lint(meta_ok)):
        raise AssertionError("少于 3 个元数据标签行不应判为元数据块")

    # STYLE011 回归：动作标题带业务结果（返回车辆列表）不误报。
    action_ok = "## 功能需求\n### 订单处理业务闭环\n###### 订单列表\n**返回车辆列表**"
    if any(issue.code == "STYLE011" for issue in STYLE.run_lint(action_ok)):
        raise AssertionError("带业务结果的动作标题不应误报 UI 动作词")

    # STYLE012 回归：单行或两行偶发冒号句不判为键值对模板。
    kv_ok = "## 功能需求\n### 订单处理业务闭环\n###### 订单列表\n字段名：订单编号。\n来源：用户输入。"
    if any(issue.code == "STYLE012" for issue in STYLE.run_lint(kv_ok)):
        raise AssertionError("少于 3 行的冒号句不应判为键值对模板")
    # 字段来源：作为页面元数据标签时按 STYLE010 连续块识别。
    meta_source = "## 功能需求\n### 订单处理业务闭环\n###### 订单列表\n页面职责：展示订单。\n使用对象：运营人员。\n字段来源：车辆记录。\n入口与返回：菜单进入。"
    if not any(issue.code == "STYLE010" for issue in STYLE.run_lint(meta_source)):
        raise AssertionError("字段来源：应参与页面元数据连续块识别")

    leading_label = "## 功能需求\n\n### 订单处理业务闭环\n\n**确认订单**\n\n触发：卡口摄像头推送数据。\n\n处理：系统创建订单。\n\n成功结果：订单可见。\n\n失败与恢复：识别失败进入异常。"
    leading_issues = STYLE.run_lint(leading_label)
    leading_errors = [issue for issue in leading_issues if issue.code == "STYLE001" and issue.severity == "error"]
    if len(leading_errors) < 4:
        raise AssertionError(f"行首标签式正文应识别 4 处以上: {leading_issues}")
    # 行中自然出现的"处理："（如"系统处理：xxx"）不得误报
    inline_sample = "## 总体说明\n订单：业务订单。\n\n## 功能需求\n系统处理：按规则执行。"
    inline = [i for i in STYLE.run_lint(inline_sample) if i.code == "STYLE001"]
    if inline:
        raise AssertionError(f"行中“系统处理：”不应判为行首标签: {inline}")

    # 外置冒号加粗标签（- **默认排序**：按账期倒序）应识别为 STYLE001
    label_out = "## 功能需求\n\n### 订单处理业务闭环\n\n- **默认排序**：按账期倒序。\n"
    label_out_issues = STYLE.run_lint(label_out)
    if "STYLE001" not in codes(label_out_issues):
        raise AssertionError(f"外置冒号加粗标签未识别为 STYLE001: {label_out_issues}")

    # 块长形态退化（自然段 > 250 字）应识别为 STYLE013
    long_para_sample = "## 功能需求\n\n" + ("测试超长自然段落事实堆叠" * 25) + "\n"
    long_para_issues = STYLE.run_lint(long_para_sample)
    if "STYLE013" not in codes(long_para_issues):
        raise AssertionError(f"超长自然段未识别为 STYLE013: {long_para_issues}")

    # STYLE016 回归：叙述句超过 sentence_max_chars 报 warning，操作步骤句超过 step_max_chars 报 warning。
    # 括号内的句末标点不切分句子（提示语原文、枚举值常含括号）。
    long_sent = "## 总体说明\n订单：业务订单。\n\n## 功能需求\n### 订单处理业务闭环\n###### 订单列表\n服务区管理员在订单处于待服务区核对状态且完成与商户的线下核验后，在详情页核对区域选择核对结果并上传线下核对凭证，然后点击页面底部的提交按钮。\n"
    s16 = [i for i in STYLE.run_lint(long_sent) if i.code == "STYLE016"]
    if not s16 or s16[0].severity != "warning":
        raise AssertionError(f"超长叙述句未识别为 STYLE016 warning: {s16}")
    if "叙述句过长" not in s16[0].message:
        raise AssertionError(f"STYLE016 未标注叙述句类型: {s16[0].message}")
    if "句长上限" not in s16[0].suggestion or "禁止把逗号机械替换为句号" not in s16[0].suggestion:
        raise AssertionError(f"STYLE016 未提示先压缩再拆句: {s16[0].suggestion}")
    # 合规自然句不报
    ok_sent = "## 总体说明\n订单：业务订单。\n\n## 功能需求\n### 订单处理业务闭环\n###### 订单列表\n服务区管理员提交核对。账单进入待区域审核。\n"
    if any(i.code == "STYLE016" for i in STYLE.run_lint(ok_sent)):
        raise AssertionError("合规自然句不应报 STYLE016")
    compound_ok = "## 总体说明\n订单：业务订单。\n\n## 功能需求\n### 订单处理业务闭环\n###### 订单列表\n服务区管理员负责账单核对、到账登记与多缴处理，区域中心与经营部依次负责审核确认。\n"
    if any(i.code == "STYLE016" for i in STYLE.run_lint(compound_ok)):
        raise AssertionError("阈值内的自然复合句不应报 STYLE016")
    # 动作标题之后的正文按操作步骤句判定（阈值更低）
    step_sample = ("## 总体说明\n订单：业务订单。\n\n## 功能需求\n### 订单处理业务闭环\n###### 订单列表\n"
                   "**提交核对**\n\n服务区管理员在订单处于待服务区核对状态且完成与商户的线下核验后，在详情页核对区域选择核对结果。\n")
    step16 = [i for i in STYLE.run_lint(step_sample) if i.code == "STYLE016"]
    if not step16 or "操作步骤句过长" not in step16[0].message:
        raise AssertionError(f"动作标题后正文应按操作步骤句判定: {step16}")
    # 括号内标点不切分：条件前置的合规形态（含括号）不应因括号内逗号被误判为两句
    paren_ok = "## 总体说明\n订单：业务订单。\n\n## 功能需求\n### 订单处理业务闭环\n###### 订单列表\n取高账单无论处于何种业务处理状态（含已关闭），系统均在本期租金账单卡片展示关联账单信息。\n"
    paren16 = [i for i in STYLE.run_lint(paren_ok) if i.code == "STYLE016"]
    if paren16:
        raise AssertionError(f"括号内逗号不应被当作句读切分: {paren16}")
    # 字段枚举句豁免：连续顿号并列的字段清单不判超长
    enum_ok = "## 总体说明\n订单：业务订单。\n\n## 功能需求\n### 订单处理业务闭环\n###### 订单列表\n合同与账期区域展示账单编号、合同编号、商户名称、店铺名称、所属服务区、所属区域、所属服务中心、租期起始日、合同终止日、缴租周期、应交时间及计租起止日。\n"
    if any(i.code == "STYLE016" for i in STYLE.run_lint(enum_ok)):
        raise AssertionError("字段枚举句不应报 STYLE016")

    # test-fixture 固化反例片段断言
    fixture_neg = ROOT / "test-fixture/output/prd/prd-style-negative-cases.md"
    if fixture_neg.exists():
        neg_issues = STYLE.run_lint(fixture_neg.read_text(encoding="utf-8"))
        neg_codes = codes(neg_issues)
        for expected in ("STYLE001", "STYLE013", "STYLE014", "STYLE015"):
            if expected not in neg_codes:
                raise AssertionError(f"固化反例片段缺少预期错误 {expected}: {neg_codes}")

    warning_only = VALID + "\n字段按配置决定展示。\n"
    warning_issues = STYLE.run_lint(warning_only)
    if not warning_issues or any(issue.severity == "error" for issue in warning_issues):
        raise AssertionError(f"只有 warning/info 的样本结果不正确: {warning_issues}")
    if not any(issue.code == "STYLE008" and issue.severity == "warning" for issue in warning_issues):
        raise AssertionError(f"高误报占位表达未降为 warning: {warning_issues}")

    with tempfile.TemporaryDirectory() as temp_dir:
        prd = Path(temp_dir) / "prd.md"
        prd.write_text(VALID, encoding="utf-8")
        ok = subprocess.run([sys.executable, str(SCRIPT), str(prd)], capture_output=True, text=True, encoding="utf-8")
        if ok.returncode != 0:
            raise AssertionError(f"完整样本退出码应为 0: {ok.returncode}\n{ok.stdout}\n{ok.stderr}")
        warning_prd = Path(temp_dir) / "warning.md"
        warning_prd.write_text(warning_only, encoding="utf-8")
        warning = subprocess.run([sys.executable, str(SCRIPT), str(warning_prd)], capture_output=True, text=True, encoding="utf-8")
        if warning.returncode != 0:
            raise AssertionError(f"只有 warning/info 时退出码应为 0: {warning.returncode}\n{warning.stdout}")
        error_prd = Path(temp_dir) / "error.md"
        error_prd.write_text(VALID + "\n待补充。\n", encoding="utf-8")
        error = subprocess.run([sys.executable, str(SCRIPT), str(error_prd)], capture_output=True, text=True, encoding="utf-8")
        if error.returncode != 1:
            raise AssertionError(f"确定性 error 时退出码应为 1: {error.returncode}")

    missing = subprocess.run([sys.executable, str(SCRIPT), str(ROOT / "does-not-exist-prd.md")], capture_output=True, text=True, encoding="utf-8")
    if missing.returncode != 2:
        raise AssertionError(f"文件不存在时退出码应为 2: {missing.returncode}")

    # 规范自证：references/prd-writing-examples.md 是写作示范，自身必须遵守行首标签规则。
    # 背景：该文件曾用 `输入与校验规则：`/`系统处理与并发保护：` 写行首标签，而 lint 全程漏报——
    # 行首标签本质是「属性标签封闭词表」（形态判定会把正常散文「本期覆盖十个功能模块：…」误判，
    # 实测单项目 94 条误报），因此正确的结构性保障是让规范示例与词表保持一致，而不是放宽规则。
    examples = ROOT / "references/prd-writing-examples.md"
    if examples.exists():
        ex_label = [i for i in STYLE.run_lint(examples.read_text(encoding="utf-8")) if i.code == "STYLE001"]
        if ex_label:
            raise AssertionError(
                "规范示例自身不得使用行首标签式正文（否则规范与 lint 词表不同步）: "
                + str([(i.line, i.message) for i in ex_label])
            )

    print("test-prd-style-lint: PASS（十二类问题、严重级别、退出码与规范示例自证）")
    return 0


def test_prd_style_lint() -> None:
    assert main() == 0


if __name__ == "__main__":
    raise SystemExit(main())
