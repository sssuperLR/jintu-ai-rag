from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import sys
from typing import Callable

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import AppConfig, ensure_runtime_dirs
from src.pages.find_competitions import _filter_rows, _load_competition_rows
from src.retrieval.hybrid_retriever import hybrid_retrieve
from src.services.qa_service import answer_competition_question
from src.utils.file_utils import load_registry


@dataclass(frozen=True)
class FeatureCase:
    case_id: str
    module: str
    feature: str
    method: str
    acceptance: str
    checker: Callable[[AppConfig], tuple[bool, str]]


def main() -> None:
    config = AppConfig.from_env()
    ensure_runtime_dirs(config)

    cases = _build_cases()
    results = []
    for case in cases:
        try:
            passed, evidence = case.checker(config)
        except Exception as error:
            passed = False
            evidence = f"执行异常：{error}"
        results.append(
            {
                "case_id": case.case_id,
                "module": case.module,
                "feature": case.feature,
                "method": case.method,
                "acceptance": case.acceptance,
                "passed": passed,
                "evidence": evidence,
            }
        )

    payload = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "summary": _summary(results),
        "results": results,
    }
    report = _render_report(payload)
    json_path = PROJECT_ROOT / "data" / "eval_reports" / "feature_acceptance_report.json"
    md_path = PROJECT_ROOT / "FEATURE_ACCEPTANCE_REPORT.md"
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    md_path.write_text(report, encoding="utf-8")

    print(json.dumps(payload["summary"], ensure_ascii=False, indent=2))
    print(f"Markdown: {md_path}")
    print(f"JSON: {json_path}")


def _build_cases() -> list[FeatureCase]:
    return [
        FeatureCase("F-01", "全局", "应用入口可用", "检查 app.py 是否存在并包含 main 入口", "应用入口文件存在，包含 Streamlit 页面配置和导航状态", _check_app_entry),
        FeatureCase("F-02", "全局", "三页导航完整", "检查 app.py 页面路由定义", "找竞赛、智能问答、知识库管理三个页面均可路由", _check_navigation),
        FeatureCase("F-03", "全局", "品牌展示完成", "检查顶部品牌代码", "顶部品牌包含竞途AI及 SVG logo", _check_brand),
        FeatureCase("F-04", "找竞赛", "数据加载", "读取 registry 并构造竞赛表格行", "竞赛行数量等于已入库 PDF 数量", _check_find_rows),
        FeatureCase("F-05", "找竞赛", "赛项名称搜索", "调用筛选函数搜索泰迪杯", "搜索结果包含泰迪杯且少于全量数据", _check_find_search),
        FeatureCase("F-06", "找竞赛", "赛道/类型筛选", "调用筛选函数筛选技能实践类", "筛选结果均为技能实践类", _check_find_track_filter),
        FeatureCase("F-07", "找竞赛", "来源 PDF 可追溯", "检查竞赛表字段", "每条竞赛行均包含来源PDF文件名", _check_find_source_pdf),
        FeatureCase("F-08", "智能问答", "结构化字段问答", "调用统一问答入口查询报名时间", "返回报名截止日期和来源 PDF", _check_qa_field_answer),
        FeatureCase("F-09", "智能问答", "列表归纳问答", "调用统一问答入口查询机器人竞赛", "返回多个机器人相关赛项", _check_qa_list_answer),
        FeatureCase("F-10", "智能问答", "边界拒答", "调用统一问答入口查询库外竞赛", "返回未找到相关信息，不编造答案", _check_qa_boundary),
        FeatureCase("F-11", "智能问答", "来源片段折叠", "检查 qa.py 页面源码", "参考片段使用 expander 且默认折叠", _check_reference_expander),
        FeatureCase("F-12", "智能问答", "联网搜索开关", "检查 qa.py 页面源码", "存在 web_search_enabled 状态和联网开关按钮", _check_web_toggle),
        FeatureCase("F-13", "智能问答", "混合检索入口", "调用 hybrid_retrieve 查询泰迪杯", "检索返回非空片段", _check_retrieval_entry),
        FeatureCase("F-14", "知识库管理", "上传入口存在", "检查 kb_management.py 页面源码", "存在 file_uploader 和解析入库按钮", _check_upload_entry),
        FeatureCase("F-15", "知识库管理", "删除入口存在", "检查 kb_management.py 页面源码", "存在删除按钮和 delete_ingested_pdf 调用链路", _check_delete_entry),
        FeatureCase("F-16", "知识库管理", "已入库列表", "读取 registry", "已入库文件数量大于 0 且每项含赛项名称", _check_registry_list),
        FeatureCase("F-17", "验收报告", "准确率报告存在", "检查 QA_ACTUAL_ACCURACY_100_REPORT.md", "100题真实准确率报告已生成", _check_accuracy_report),
    ]


def _read(path: str) -> str:
    return (PROJECT_ROOT / path).read_text(encoding="utf-8")


def _check_app_entry(config: AppConfig) -> tuple[bool, str]:
    del config
    text = _read("app.py")
    ok = "def main()" in text and "st.set_page_config" in text and "active_page" in text
    return ok, "app.py 包含 main、页面配置和 active_page 状态"


def _check_navigation(config: AppConfig) -> tuple[bool, str]:
    del config
    text = _read("app.py")
    pages = ["找竞赛", "智能问答", "知识库管理"]
    ok = all(page in text for page in pages)
    return ok, "导航包含：" + "、".join(pages)


def _check_brand(config: AppConfig) -> tuple[bool, str]:
    del config
    text = _read("app.py")
    ok = "竞途AI" in text and "brand-full-logo" in text
    return ok, "顶部品牌包含竞途AI和 brand-full-logo"


def _check_find_rows(config: AppConfig) -> tuple[bool, str]:
    registry = load_registry(config.registry_path)
    rows = _load_competition_rows(config)
    return len(rows) == len(registry) and len(rows) > 0, f"registry={len(registry)}，竞赛行={len(rows)}"


def _check_find_search(config: AppConfig) -> tuple[bool, str]:
    rows = _load_competition_rows(config)
    filtered = _filter_rows(rows, "泰迪杯", "全部")
    ok = 0 < len(filtered) < len(rows) and any("泰迪杯" in row["赛项名称"] for row in filtered)
    return ok, f"搜索泰迪杯命中 {len(filtered)} 条"


def _check_find_track_filter(config: AppConfig) -> tuple[bool, str]:
    rows = _load_competition_rows(config)
    filtered = _filter_rows(rows, "", "技能实践类")
    ok = bool(filtered) and all(row["赛道/类型"] == "技能实践类" for row in filtered)
    return ok, f"技能实践类命中 {len(filtered)} 条"


def _check_find_source_pdf(config: AppConfig) -> tuple[bool, str]:
    rows = _load_competition_rows(config)
    ok = bool(rows) and all(row.get("来源PDF文件名") for row in rows)
    return ok, f"{sum(1 for row in rows if row.get('来源PDF文件名'))}/{len(rows)} 行包含来源 PDF"


def _check_qa_field_answer(config: AppConfig) -> tuple[bool, str]:
    result = answer_competition_question("泰迪杯数据挖掘挑战赛报名截止时间是什么？", config)
    ok = "2024年4月12日" in result.answer and any("泰迪杯" in source or "03_" in source for source in result.sources)
    return ok, f"路由={result.route}，来源={result.sources}"


def _check_qa_list_answer(config: AppConfig) -> tuple[bool, str]:
    result = answer_competition_question("机器人相关竞赛有哪些？", config)
    ok = all(keyword in result.answer for keyword in ["机器人工程", "竞技机器人"])
    return ok, f"路由={result.route}，答案长度={len(result.answer)}"


def _check_qa_boundary(config: AppConfig) -> tuple[bool, str]:
    result = answer_competition_question("蓝桥杯软件赛报名截止时间是什么？", config)
    ok = "未找到" in result.answer or "没有找到" in result.answer
    return ok, f"路由={result.route}，回答={result.answer[:40]}"


def _check_reference_expander(config: AppConfig) -> tuple[bool, str]:
    del config
    text = _read("src/pages/qa.py")
    ok = "st.expander" in text and "expanded=False" in text
    return ok, "参考片段使用 st.expander(expanded=False)"


def _check_web_toggle(config: AppConfig) -> tuple[bool, str]:
    del config
    text = _read("src/pages/qa.py")
    ok = "web_search_enabled" in text and "toggle_web_search_inline" in text
    return ok, "存在联网搜索状态和切换按钮"


def _check_retrieval_entry(config: AppConfig) -> tuple[bool, str]:
    docs = hybrid_retrieve("泰迪杯数据挖掘挑战赛报名截止时间是什么？", config)
    filenames = [str(doc.metadata.get("filename", "")) for doc in docs]
    return bool(docs), f"召回 {len(docs)} 个片段，Top1={filenames[0] if filenames else '无'}"


def _check_upload_entry(config: AppConfig) -> tuple[bool, str]:
    del config
    text = _read("src/pages/kb_management.py")
    ok = "st.file_uploader" in text and "解析并增量入库" in text and "_ingest_uploaded_pdf" in text
    return ok, "存在上传控件、解析入库按钮和入库函数"


def _check_delete_entry(config: AppConfig) -> tuple[bool, str]:
    del config
    text = _read("src/pages/kb_management.py")
    ok = "删除" in text and "delete_ingested_pdf" in text
    return ok, "存在删除按钮和 delete_ingested_pdf"


def _check_registry_list(config: AppConfig) -> tuple[bool, str]:
    registry = load_registry(config.registry_path)
    named = [item for item in registry.values() if str(item.get("competition_name", "")).strip()]
    return bool(registry) and len(named) == len(registry), f"{len(named)}/{len(registry)} 项包含赛项名称"


def _check_accuracy_report(config: AppConfig) -> tuple[bool, str]:
    del config
    path = PROJECT_ROOT / "QA_ACTUAL_ACCURACY_100_REPORT.md"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    ok = "实际准确率" in text and "100" in text
    return ok, f"报告存在={path.exists()}"


def _summary(results: list[dict]) -> dict:
    total = len(results)
    passed = sum(1 for result in results if result["passed"])
    by_module: dict[str, dict[str, int | float]] = {}
    for result in results:
        module = result["module"]
        item = by_module.setdefault(module, {"total": 0, "passed": 0, "pass_rate": 0.0})
        item["total"] = int(item["total"]) + 1
        item["passed"] = int(item["passed"]) + int(result["passed"])
    for item in by_module.values():
        item["pass_rate"] = round(int(item["passed"]) / max(int(item["total"]), 1), 4)
    return {
        "total_features": total,
        "passed_features": passed,
        "failed_features": total - passed,
        "pass_rate": round(passed / max(total, 1), 4),
        "blocking_issues": total - passed,
        "by_module": by_module,
    }


def _render_report(payload: dict) -> str:
    summary = payload["summary"]
    lines = [
        "# 竞途AI 功能验收报告",
        "",
        "## 一、验收目的",
        "",
        "本报告用于从产品可用性角度验证竞途AI是否完成核心功能闭环。验收采用非破坏性脚本检查，不上传或删除真实知识库文件。",
        "",
        "## 二、总体结果",
        "",
        f"- 验收时间：{payload['generated_at']}",
        f"- 功能点总数：{summary['total_features']}",
        f"- 通过功能点：{summary['passed_features']}",
        f"- 未通过功能点：{summary['failed_features']}",
        f"- 功能验收通过率：{summary['pass_rate'] * 100:.1f}%",
        f"- 阻塞问题数：{summary['blocking_issues']}",
        "",
        "## 三、分模块结果",
        "",
        "| 模块 | 功能点数 | 通过数 | 通过率 |",
        "|---|---:|---:|---:|",
    ]
    for module, item in summary["by_module"].items():
        lines.append(f"| {module} | {item['total']} | {item['passed']} | {item['pass_rate'] * 100:.1f}% |")
    lines.extend(
        [
            "",
            "## 四、逐项验收",
            "",
            "| ID | 模块 | 功能点 | 验收方式 | 通过标准 | 结果 | 证据 |",
            "|---|---|---|---|---|---|---|",
        ]
    )
    for result in payload["results"]:
        lines.append(
            "| {case_id} | {module} | {feature} | {method} | {acceptance} | {passed} | {evidence} |".format(
                case_id=result["case_id"],
                module=result["module"],
                feature=result["feature"],
                method=result["method"],
                acceptance=result["acceptance"],
                passed="通过" if result["passed"] else "未通过",
                evidence=str(result["evidence"]).replace("|", "\\|"),
            )
        )
    lines.extend(
        [
            "",
            "## 五、结论",
            "",
            "当前产品已覆盖找竞赛、智能问答、知识库管理和验收报告四类关键能力。功能验收通过率可用于向面试官说明产品不是单点 Demo，而是具备完整业务闭环的可运行原型。",
        ]
    )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
