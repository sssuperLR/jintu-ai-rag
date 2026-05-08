from __future__ import annotations

import argparse
from dataclasses import dataclass, asdict
from datetime import datetime
import json
from pathlib import Path
import sys
import time
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import AppConfig, ensure_runtime_dirs
from src.retrieval.hybrid_retriever import hybrid_retrieve
from src.services.qa_service import answer_competition_question


@dataclass(frozen=True)
class TestCase:
    case_id: str
    category: str
    question: str
    expected_keywords: list[str]
    expected_source_keywords: list[str]
    note: str


TEST_CASES = [
    # 事实型：核验单文档事实抽取能力。
    TestCase("F01", "事实型", "“未来校园”智能应用专项赛报名截止时间是什么？", ["2024年5月15日"], ["01_", "未来校园"], "核验单一 PDF 中的报名截止时间。"),
    TestCase("F02", "事实型", "泰迪杯数据挖掘挑战赛报名截止时间是什么？", ["2024年4月12日"], ["03_", "泰迪杯"], "核验泰迪杯通知中的报名截止时间。"),
    TestCase("F03", "事实型", "3D编程模型创新设计专项赛报名截止时间是什么？", ["2024年5月15日"], ["02_", "3D编程模型"], "核验 3D 编程赛项报名截止时间。"),
    TestCase("F04", "事实型", "人工智能综合创新专项赛报名截止时间是什么？", ["2024年5月15日"], ["09_", "人工智能综合"], "核验人工智能综合创新专项赛报名截止时间。"),
    TestCase("F05", "事实型", "生成式人工智能应用专项赛报名截止时间是什么？", ["2024年5月15日"], ["11_", "生成式人工智能"], "核验生成式人工智能应用专项赛报名截止时间。"),
    TestCase("F06", "事实型", "无人驾驶智能车专项赛报名截止时间是什么？", ["2024年5月15日"], ["14_", "无人驾驶"], "核验无人驾驶智能车专项赛报名截止时间。"),
    TestCase("F07", "事实型", "开源鸿蒙机器人专项赛报名截止时间是什么？", ["2024年5月15日"], ["08_", "开源鸿蒙"], "核验开源鸿蒙机器人专项赛报名截止时间。"),
    TestCase("F08", "事实型", "太空电梯工程设计专项赛报名截止时间是什么？", ["2024年7月15日"], ["12_", "太空电梯"], "核验太空电梯工程设计专项赛报名截止时间。"),
    TestCase("F09", "事实型", "“未来校园”智能应用专项赛的组织单位是什么？", ["中国少年儿童发展服务中心"], ["01_", "未来校园"], "核验结构化元数据是否能进入问答上下文。"),
    TestCase("F10", "事实型", "泰迪杯数据挖掘挑战赛的组织单位是什么？", ["广东泰迪智能科技股份有限公司"], ["03_", "泰迪杯"], "核验泰迪杯通知中的组织单位。"),

    # 列表型：核验跨文档归纳能力。
    TestCase("L01", "列表型", "赛项名称中包含人工智能的竞赛有哪些？", ["人工智能综合创新专项赛", "生成式人工智能应用专项赛"], ["09_", "11_"], "核验名称中含人工智能的赛项归纳。"),
    TestCase("L02", "列表型", "有哪些机器人相关的竞赛？", ["机器人工程设计专项赛", "竞技机器人专项赛", "开源鸿蒙机器人专项赛"], ["05_", "07_", "08_"], "核验机器人主题归纳。"),
    TestCase("L03", "列表型", "有哪些编程相关的竞赛？", ["3D编程模型创新设计专项赛", "编程创作与信息学专项赛"], ["02_", "04_"], "核验编程主题归纳。"),
    TestCase("L04", "列表型", "有哪些太空相关的竞赛？", ["太空电梯工程设计专项赛", "太空探索智能机器人专项赛"], ["12_", "13_"], "核验太空主题归纳。"),
    TestCase("L05", "列表型", "有哪些数据相关的竞赛？", ["泰迪杯", "智能数据采集装置设计专项赛"], ["03_", "17_"], "核验数据主题归纳。"),
    TestCase("L06", "列表型", "有哪些城市或校园主题的竞赛？", ["未来校园", "智慧城市"], ["01_", "16_"], "核验城市和校园主题归纳。"),
    TestCase("L07", "列表型", "有哪些芯片或计算思维相关的竞赛？", ["智能芯片与计算思维专项赛"], ["18_"], "核验芯片与计算思维主题归纳。"),
    TestCase("L08", "列表型", "有哪些设计类竞赛？", ["机器人工程设计专项赛", "智慧城市主题设计专项赛"], ["05_", "16_"], "核验设计类赛项归纳。"),
    TestCase("L09", "列表型", "有哪些智能方向的竞赛？", ["人工智能综合创新专项赛", "智能数据采集装置设计专项赛"], ["09_", "17_"], "核验智能方向赛项归纳。"),
    TestCase("L10", "列表型", "有哪些车辆相关的竞赛？", ["无人驾驶智能车专项赛"], ["14_"], "核验车辆主题赛项归纳。"),

    # 条件筛选型：核验带条件的多文档问答能力。
    TestCase("C01", "条件筛选型", "哪些竞赛报名截止时间是2024年5月15日？请列举几个。", ["未来校园", "3D编程模型", "人工智能综合创新"], ["01_", "02_", "09_"], "核验同一报名截止时间的多文档归纳。"),
    TestCase("C02", "条件筛选型", "哪些竞赛的报名时间是2024年4月15日到5月15日？", ["未来校园", "开源鸿蒙机器人", "竞技机器人"], ["01_", "07_", "08_"], "核验报名时间区间筛选。"),
    TestCase("C03", "条件筛选型", "哪些竞赛可以通过人工智能创新挑战赛网站报名？", ["未来校园", "3D编程模型"], ["01_", "02_"], "核验报名网站条件筛选。"),
    TestCase("C04", "条件筛选型", "哪些竞赛要求或允许指导老师？", ["未来校园", "3D编程模型"], ["01_", "02_"], "核验参赛条件中的指导老师信息。"),
    TestCase("C05", "条件筛选型", "哪些竞赛在2024年7月15日后可以查询成绩？", ["未来校园", "人工智能综合创新"], ["01_", "09_"], "核验成绩查询时间条件。"),
    TestCase("C06", "条件筛选型", "哪些竞赛面向小学、初中、高中学生？", ["未来校园", "人工智能综合创新"], ["01_", "09_"], "核验参赛对象条件。"),
    TestCase("C07", "条件筛选型", "哪些竞赛是线上选拔赛？", ["3D编程模型", "编程创作与信息学"], ["02_", "04_"], "核验线上选拔赛条件。"),
    TestCase("C08", "条件筛选型", "哪些竞赛报名截止时间是2024年4月12日？", ["泰迪杯"], ["03_"], "核验泰迪杯特殊报名截止时间。"),
    TestCase("C09", "条件筛选型", "哪些竞赛的组织单位是中国少年儿童发展服务中心？", ["未来校园", "人工智能综合创新"], ["01_", "09_"], "核验结构化组织单位条件筛选。"),
    TestCase("C10", "条件筛选型", "哪些竞赛需要在赛事网站完成报名？", ["未来校园", "3D编程模型"], ["01_", "02_"], "核验网站报名条件。"),

    # 边界型：核验无关问题拒答能力。
    TestCase("B01", "边界型", "知识库里有没有篮球比赛？", ["未找到相关竞赛信息"], [], "核验无关体育赛事是否拒答。"),
    TestCase("B02", "边界型", "知识库里有没有英语演讲比赛？", ["未找到相关竞赛信息"], [], "核验无关语言类赛事是否拒答。"),
    TestCase("B03", "边界型", "学校奖学金申请截止时间是什么？", ["未找到相关竞赛信息"], [], "核验奖学金类无关问题是否拒答。"),
    TestCase("B04", "边界型", "考研报名时间是什么？", ["未找到相关竞赛信息"], [], "核验考试类无关问题是否拒答。"),
    TestCase("B05", "边界型", "医保报销流程是什么？", ["未找到相关竞赛信息"], [], "核验生活服务类无关问题是否拒答。"),
    TestCase("B06", "边界型", "知识库里有没有足球比赛？", ["未找到相关竞赛信息"], [], "核验无关体育赛事是否拒答。"),
    TestCase("B07", "边界型", "校园歌手大赛报名时间是什么？", ["未找到相关竞赛信息"], [], "核验文娱活动类无关问题是否拒答。"),
    TestCase("B08", "边界型", "托福考试报名入口在哪里？", ["未找到相关竞赛信息"], [], "核验外部考试类无关问题是否拒答。"),
    TestCase("B09", "边界型", "今天食堂菜单是什么？", ["未找到相关竞赛信息"], [], "核验生活问答类无关问题是否拒答。"),
    TestCase("B10", "边界型", "本周有哪些实习招聘会？", ["未找到相关竞赛信息"], [], "核验招聘类无关问题是否拒答。"),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="评估竞赛 RAG 问答准确率并生成报告")
    parser.add_argument("--limit", type=int, default=0, help="只运行前 N 条测试；0 表示全部运行")
    parser.add_argument("--skip-llm", action="store_true", help="只测试检索来源，不调用大模型")
    args = parser.parse_args()

    config = AppConfig.from_env()
    ensure_runtime_dirs(config)

    selected_cases = TEST_CASES[: args.limit] if args.limit else TEST_CASES
    results = [_run_case(test_case, config, skip_llm=args.skip_llm) for test_case in selected_cases]

    report_dir = PROJECT_ROOT / "data" / "eval_reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = report_dir / f"qa_accuracy_{timestamp}.json"
    md_path = report_dir / f"qa_accuracy_{timestamp}.md"
    latest_path = PROJECT_ROOT / "QA_ACCURACY_REPORT.md"

    payload = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "model": config.llm_model,
        "embedding_model": config.embedding_model_name,
        "use_llm_api": config.use_llm_api,
        "skip_llm": args.skip_llm,
        "summary": _summary(results),
        "results": results,
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    report = _render_markdown_report(payload)
    md_path.write_text(report, encoding="utf-8")
    latest_path.write_text(report, encoding="utf-8")

    print(json.dumps(payload["summary"], ensure_ascii=False, indent=2))
    print(f"JSON: {json_path}")
    print(f"Markdown: {md_path}")
    print(f"Latest report: {latest_path}")


def _run_case(test_case: TestCase, config: AppConfig, skip_llm: bool) -> dict[str, Any]:
    start = time.time()
    if skip_llm:
        documents = hybrid_retrieve(test_case.question, config)
        retrieval_seconds = time.time() - start
        sources = _document_sources(documents)
        answer = "未调用大模型，仅测试检索来源。"
        route = "retrieval-only"
        retrieved_count = len(documents)
    else:
        result = answer_competition_question(test_case.question, config)
        retrieval_seconds = time.time() - start
        sources = result.sources
        answer = result.answer
        route = result.route
        retrieved_count = len(result.sources)
    total_seconds = time.time() - start

    answer_keyword_hit = _contains_all(answer, test_case.expected_keywords)
    source_hit = _source_hit(sources, test_case.expected_source_keywords)
    passed = answer_keyword_hit and source_hit

    if test_case.case_id.startswith("B"):
        source_hit = not sources if test_case.expected_source_keywords else True
        passed = answer_keyword_hit

    return {
        **asdict(test_case),
        "answer": answer,
        "sources": sources,
        "route": route,
        "retrieved_count": retrieved_count,
        "retrieval_seconds": round(retrieval_seconds, 2),
        "total_seconds": round(total_seconds, 2),
        "answer_keyword_hit": answer_keyword_hit,
        "source_hit": source_hit,
        "passed": passed,
    }


def _document_sources(documents) -> list[str]:
    sources: list[str] = []
    for document in documents:
        filename = str(document.metadata.get("filename", "未知文件"))
        if filename not in sources:
            sources.append(filename)
    return sources


def _contains_all(answer: str, expected_keywords: list[str]) -> bool:
    return all(keyword in answer for keyword in expected_keywords)


def _source_hit(sources: list[str], expected_source_keywords: list[str]) -> bool:
    if not expected_source_keywords:
        return True
    source_text = " ".join(sources)
    return all(keyword in source_text for keyword in expected_source_keywords)


def _summary(results: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(results)
    passed = sum(1 for result in results if result["passed"])
    answer_keyword_hits = sum(1 for result in results if result["answer_keyword_hit"])
    source_hits = sum(1 for result in results if result["source_hit"])
    avg_seconds = sum(float(result["total_seconds"]) for result in results) / max(total, 1)
    by_category: dict[str, Any] = {}
    for category in sorted({result["category"] for result in results}):
        category_results = [result for result in results if result["category"] == category]
        category_total = len(category_results)
        category_passed = sum(1 for result in category_results if result["passed"])
        category_answer_hits = sum(1 for result in category_results if result["answer_keyword_hit"])
        category_source_hits = sum(1 for result in category_results if result["source_hit"])
        by_category[category] = {
            "total_cases": category_total,
            "passed_cases": category_passed,
            "accuracy": round(category_passed / max(category_total, 1), 4),
            "answer_keyword_hit_rate": round(category_answer_hits / max(category_total, 1), 4),
            "source_hit_rate": round(category_source_hits / max(category_total, 1), 4),
        }
    by_route: dict[str, int] = {}
    for result in results:
        route = str(result.get("route", "unknown"))
        by_route[route] = by_route.get(route, 0) + 1
    return {
        "total_cases": total,
        "passed_cases": passed,
        "accuracy": round(passed / max(total, 1), 4),
        "answer_keyword_hit_rate": round(answer_keyword_hits / max(total, 1), 4),
        "source_hit_rate": round(source_hits / max(total, 1), 4),
        "average_seconds": round(avg_seconds, 2),
        "by_category": by_category,
        "by_route": by_route,
    }


def _render_markdown_report(payload: dict[str, Any]) -> str:
    summary = payload["summary"]
    lines = [
        "# 智能问答准确率测试报告",
        "",
        "## 一、测试目的",
        "",
        "验证大学生竞赛 PDF 知识库 RAG 问答系统在固定测试集上的回答准确性、来源可追溯性和边界问题处理能力。",
        "",
        "## 二、测试环境",
        "",
        f"- 测试时间：{payload['generated_at']}",
        f"- 大语言模型：{payload['model']}",
        f"- Embedding：{payload['embedding_model']}",
        f"- 是否调用大模型 API：{payload['use_llm_api'] and not payload['skip_llm']}",
        "- 知识库数据：当前 `data/registry.json` 中已入库的竞赛 PDF",
        "",
        "## 三、测试方法",
        "",
        "1. 预先构造固定测试集，覆盖事实型、列表型、条件筛选型和边界型问题。",
        "2. 每个问题先经过结构化问答路由：报名时间、组织单位、官网、赛项列表、条件筛选等问题优先查询 `registry.json`。",
        "3. 结构化数据无法覆盖的问题，再调用系统现有 `hybrid_retrieve()` 和 `answer_with_rag()` 回退到 PDF RAG。",
        "4. 使用两类指标自动判定：",
        "   - 答案关键词命中：回答中是否包含标准答案关键词。",
        "   - 来源命中：检索来源中是否包含预期 PDF 文件。",
        "5. 同时记录每题耗时、检索来源、模型回答和判定结果。",
        "",
        "## 四、测试结果汇总",
        "",
        f"- 测试问题数：{summary['total_cases']}",
        f"- 通过问题数：{summary['passed_cases']}",
        f"- 综合准确率：{summary['accuracy'] * 100:.1f}%",
        f"- 答案关键词命中率：{summary['answer_keyword_hit_rate'] * 100:.1f}%",
        f"- 来源命中率：{summary['source_hit_rate'] * 100:.1f}%",
        f"- 平均耗时：{summary['average_seconds']} 秒/题",
        f"- 路由分布：{', '.join(f'{route}={count}' for route, count in summary['by_route'].items())}",
        "",
        "### 按题型统计",
        "",
        "| 题型 | 测试数 | 通过数 | 准确率 | 答案关键词命中率 | 来源命中率 |",
        "|---|---:|---:|---:|---:|---:|",
    ]

    for category, item in summary["by_category"].items():
        lines.append(
            f"| {category} | {item['total_cases']} | {item['passed_cases']} | "
            f"{item['accuracy'] * 100:.1f}% | {item['answer_keyword_hit_rate'] * 100:.1f}% | "
            f"{item['source_hit_rate'] * 100:.1f}% |"
        )

    lines.extend(
        [
            "",
        "## 五、逐题结果",
        "",
        "| ID | 类型 | 问题 | 判定 | 来源命中 | 答案关键词命中 | 耗时 |",
        "|---|---|---|---|---|---|---|",
        ]
    )

    for result in payload["results"]:
        lines.append(
            "| {case_id} | {category} | {question} | {passed} | {source_hit} | {answer_keyword_hit} | {seconds}s |".format(
                case_id=result["case_id"],
                category=result["category"],
                question=result["question"].replace("|", "｜"),
                passed="通过" if result["passed"] else "未通过",
                source_hit="是" if result["source_hit"] else "否",
                answer_keyword_hit="是" if result["answer_keyword_hit"] else "否",
                seconds=result["total_seconds"],
            )
        )

    lines.extend(
        [
            "",
            "## 六、详细记录",
            "",
        ]
    )
    for result in payload["results"]:
        lines.extend(
            [
                f"### {result['case_id']} {result['category']}",
                "",
                f"**问题：** {result['question']}",
                "",
                f"**标准关键词：** {', '.join(result['expected_keywords'])}",
                "",
                f"**预期来源：** {', '.join(result['expected_source_keywords']) or '无'}",
                "",
                "**实际检索来源：**",
                "",
                *(f"- {source}" for source in result["sources"]),
                "",
                "**系统回答：**",
                "",
                result["answer"],
                "",
                f"**结论：** {'通过' if result['passed'] else '未通过'}。{result['note']}",
                "",
            ]
        )

    lines.extend(
        [
            "## 七、测试结论",
            "",
            _conclusion(summary),
            "",
            "## 八、面试展示建议",
            "",
            "- 现场优先演示事实型问题，如报名截止时间，结果稳定、容易核验。",
            "- 展示列表型问题时，先说明“相关”的口径，例如是否包含机器人、无人驾驶等智能方向。",
            "- 边界型问题用于说明系统仍需继续优化无关问题拒答能力，体现对产品风险的认知。",
        ]
    )
    return "\n".join(lines)


def _conclusion(summary: dict[str, Any]) -> str:
    accuracy = summary["accuracy"]
    if accuracy >= 0.85:
        return (
            "本轮测试显示，系统在已入库竞赛 PDF 范围内具备较好的事实问答和来源追溯能力，"
            "适合用于竞赛信息查询、报名时间查询和多文档竞赛归纳。后续可继续优化无关问题拒答和宽泛问题的检索排序。"
        )
    if accuracy >= 0.7:
        return (
            "本轮测试显示，系统对事实型问题表现较好，但列表归纳或边界问题仍存在一定误差。"
            "建议继续优化检索排序、问题分类和拒答策略。"
        )
    return (
        "本轮测试显示，系统当前准确率仍需提升。建议优先更换更强的中文 Embedding、增加 Rerank，"
        "并针对边界问题增加拒答判断。"
    )


if __name__ == "__main__":
    main()

