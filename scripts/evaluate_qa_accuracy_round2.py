from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
import sys
import time
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import AppConfig, ensure_runtime_dirs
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
    TestCase("R2-F01", "事实型", "机器人工程设计专项赛属于什么赛道或类型？", ["文体艺术类"], ["05_", "机器人工程设计"], "验证单赛项类型字段。"),
    TestCase("R2-F02", "事实型", "极地资源勘探专项赛的赛道/类型是什么？", ["文体艺术类"], ["06_", "极地资源"], "验证单赛项类型字段。"),
    TestCase("R2-F03", "事实型", "三维程序创意设计专项赛的官网链接是什么？", ["https://aiic.china61.org.cn"], ["10_", "三维程序"], "验证单赛项官网字段。"),
    TestCase("R2-F04", "事实型", "智能数据采集装置设计专项赛的官网网址是多少？", ["https://aiic.china61.org.cn"], ["17_", "智能数据"], "验证官网/网址同义问法。"),
    TestCase("R2-F05", "事实型", "太空电梯工程设计专项赛什么时候报名截止？", ["2024年7月15日"], ["12_", "太空电梯"], "验证非 5 月 15 日截止时间。"),
    TestCase("R2-F06", "事实型", "智能芯片与计算思维专项赛的组织单位是哪家？", ["中国少年儿童发展服务中心"], ["18_", "智能芯片"], "验证组织单位字段。"),
    TestCase("R2-F07", "事实型", "无人驾驶智能车专项赛的类别是什么？", ["学科竞赛类"], ["14_", "无人驾驶"], "验证类别同义问法。"),
    TestCase("R2-F08", "事实型", "虚拟仿真平台创新设计专项赛的报名时间到哪一天？", ["2024年5月15日"], ["15_", "虚拟仿真"], "验证报名时间同义问法。"),
    TestCase("R2-F09", "事实型", "2024年（第12届）“泰迪杯”数据挖掘挑战赛官网是什么？", ["https://www.tipdm.org"], ["03_", "泰迪杯"], "验证泰迪杯官网字段。"),
    TestCase("R2-F10", "事实型", "编程创作与信息学专项赛是谁组织的？", ["中国少年儿童发展服务中心"], ["04_", "编程创作"], "验证“谁组织”问法。"),
    TestCase("R2-L01", "列表型", "请列举机器人方向可以关注的竞赛。", ["机器人工程设计专项赛", "竞技机器人专项赛", "开源鸿蒙机器人专项赛"], ["05_", "07_", "08_"], "验证机器人主题列表。"),
    TestCase("R2-L02", "列表型", "有哪些和智能相关的赛项？", ["人工智能综合创新专项赛", "智能芯片与计算思维专项赛"], ["09_", "18_"], "验证智能相关主题列表。"),
    TestCase("R2-L03", "列表型", "请列举几个包含设计主题的竞赛。", ["机器人工程设计专项赛", "智慧城市主题设计专项赛"], ["05_", "16_"], "验证设计主题列表。"),
    TestCase("R2-L04", "列表型", "有哪些太空主题竞赛适合查询？", ["太空电梯工程设计专项赛", "太空探索智能机器人专项赛"], ["12_", "13_"], "验证太空主题列表。"),
    TestCase("R2-L05", "列表型", "数据方向有哪些竞赛？", ["泰迪杯", "智能数据采集装置设计专项赛"], ["03_", "17_"], "验证数据主题列表。"),
    TestCase("R2-L06", "列表型", "有哪些与编程或信息学有关的竞赛？", ["3D编程模型创新设计专项赛", "编程创作与信息学专项赛"], ["02_", "04_"], "验证编程和信息学主题列表。"),
    TestCase("R2-L07", "列表型", "城市、校园方向有哪些赛项？", ["“未来校园”智能应用专项赛", "智慧城市主题设计专项赛"], ["01_", "16_"], "验证城市校园主题列表。"),
    TestCase("R2-L08", "列表型", "有哪些车辆或无人驾驶相关竞赛？", ["无人驾驶智能车专项赛"], ["14_"], "验证车辆主题列表。"),
    TestCase("R2-L09", "列表型", "赛项名称中包含人工智能的项目请列出来。", ["人工智能综合创新专项赛", "生成式人工智能应用专项赛"], ["09_", "11_"], "验证人工智能名称匹配。"),
    TestCase("R2-L10", "列表型", "芯片和计算思维方向有哪些竞赛？", ["智能芯片与计算思维专项赛"], ["18_"], "验证芯片主题列表。"),
    TestCase("R2-C01", "条件筛选型", "报名截止为2024年7月15日的竞赛有哪些？", ["太空电梯工程设计专项赛"], ["12_"], "验证指定日期筛选。"),
    TestCase("R2-C02", "条件筛选型", "报名截止是2024年4月12日的赛项有哪些？", ["泰迪杯"], ["03_"], "验证泰迪杯截止日期筛选。"),
    TestCase("R2-C03", "条件筛选型", "哪些赛项由广东泰迪智能科技股份有限公司组织？", ["泰迪杯"], ["03_"], "验证组织单位筛选。"),
    TestCase("R2-C04", "条件筛选型", "中国少年儿童发展服务中心组织了哪些竞赛？", ["未来校园", "人工智能综合创新专项赛"], ["01_", "09_"], "验证另一种组织单位问法。"),
    TestCase("R2-C05", "条件筛选型", "哪些竞赛需要在官网或网站报名？", ["未来校园", "3D编程模型创新设计专项赛"], ["01_", "02_"], "验证网站报名条件。"),
    TestCase("R2-C06", "条件筛选型", "哪些赛项可以线上选拔？", ["3D编程模型创新设计专项赛", "编程创作与信息学专项赛"], ["02_", "04_"], "验证线上选拔条件。"),
    TestCase("R2-C07", "条件筛选型", "哪些竞赛提到了指导老师？", ["未来校园", "3D编程模型创新设计专项赛"], ["01_", "02_"], "验证指导老师条件。"),
    TestCase("R2-C08", "条件筛选型", "哪些竞赛适合小学、初中、高中学生参与？", ["未来校园", "人工智能综合创新专项赛"], ["01_", "09_"], "验证参赛对象条件。"),
    TestCase("R2-C09", "条件筛选型", "2024年7月15日之后可以查成绩的竞赛有哪些？", ["未来校园", "人工智能综合创新专项赛"], ["01_", "09_"], "验证成绩查询时间条件。"),
    TestCase("R2-C10", "条件筛选型", "报名时间覆盖2024年4月15日到2024年5月15日的竞赛有哪些？", ["未来校园", "开源鸿蒙机器人专项赛"], ["01_", "08_"], "验证报名时间区间筛选。"),
    TestCase("R2-B01", "边界型", "这个知识库能查篮球联赛报名吗？", ["未找到相关竞赛信息"], [], "验证体育类无关问题拦截。"),
    TestCase("R2-B02", "边界型", "有没有足球训练营的通知？", ["未找到相关竞赛信息"], [], "验证体育培训类无关问题拦截。"),
    TestCase("R2-B03", "边界型", "英语演讲校赛什么时候开始？", ["未找到相关竞赛信息"], [], "验证语言活动无关问题拦截。"),
    TestCase("R2-B04", "边界型", "奖学金评审结果在哪里看？", ["未找到相关竞赛信息"], [], "验证奖学金无关问题拦截。"),
    TestCase("R2-B05", "边界型", "考研复试安排有吗？", ["未找到相关竞赛信息"], [], "验证考试升学无关问题拦截。"),
    TestCase("R2-B06", "边界型", "医保报销材料要准备哪些？", ["未找到相关竞赛信息"], [], "验证生活服务无关问题拦截。"),
    TestCase("R2-B07", "边界型", "校园歌手大赛有哪些奖项？", ["未找到相关竞赛信息"], [], "验证文娱活动无关问题拦截。"),
    TestCase("R2-B08", "边界型", "托福考试报名费是多少？", ["未找到相关竞赛信息"], [], "验证外部考试无关问题拦截。"),
    TestCase("R2-B09", "边界型", "今天食堂晚餐吃什么？", ["未找到相关竞赛信息"], [], "验证生活问答无关问题拦截。"),
    TestCase("R2-B10", "边界型", "本周实习招聘会有哪些企业？", ["未找到相关竞赛信息"], [], "验证招聘信息无关问题拦截。"),
]


def main() -> None:
    config = AppConfig.from_env()
    ensure_runtime_dirs(config)

    results = [_run_case(test_case, config) for test_case in TEST_CASES]
    summary = _summary(results)

    report_dir = PROJECT_ROOT / "data" / "eval_reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = report_dir / f"qa_accuracy_round2_{timestamp}.json"
    md_path = report_dir / f"qa_accuracy_round2_{timestamp}.md"
    latest_path = PROJECT_ROOT / "QA_ACCURACY_REPORT_ROUND2.md"

    payload = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "test_round": "round2",
        "model": config.llm_model,
        "embedding_model": config.embedding_model_name,
        "use_llm_api": config.use_llm_api,
        "summary": summary,
        "results": results,
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    report = _render_markdown_report(payload)
    md_path.write_text(report, encoding="utf-8")
    latest_path.write_text(report, encoding="utf-8")

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"JSON: {json_path}")
    print(f"Markdown: {md_path}")
    print(f"Latest round2 report: {latest_path}")


def _run_case(test_case: TestCase, config: AppConfig) -> dict[str, Any]:
    start = time.time()
    result = answer_competition_question(test_case.question, config)
    total_seconds = time.time() - start

    answer_keyword_hit = _contains_all(result.answer, test_case.expected_keywords)
    source_hit = _source_hit(result.sources, test_case.expected_source_keywords)
    if test_case.category == "边界型":
        source_hit = not result.sources
        passed = answer_keyword_hit and source_hit
    else:
        passed = answer_keyword_hit and source_hit

    return {
        **asdict(test_case),
        "answer": result.answer,
        "sources": result.sources,
        "route": result.route,
        "retrieved_count": len(result.sources),
        "total_seconds": round(total_seconds, 2),
        "answer_keyword_hit": answer_keyword_hit,
        "source_hit": source_hit,
        "passed": passed,
    }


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
    for category in ["事实型", "列表型", "条件筛选型", "边界型"]:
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
        "# 智能问答准确率第二轮复测报告",
        "",
        "## 一、测试目的",
        "",
        "使用与第一轮不同的 40 个问题，验证结构化优先优化后，系统在字段查询、列表归纳、条件筛选和无关问题拦截上的稳定性。",
        "",
        "## 二、测试环境",
        "",
        f"- 测试时间：{payload['generated_at']}",
        f"- 大语言模型：{payload['model']}",
        f"- Embedding：{payload['embedding_model']}",
        f"- 是否调用大模型 API：{payload['use_llm_api']}",
        "- 知识库数据：当前 `data/registry.json` 中已入库的竞赛 PDF",
        "",
        "## 三、测试方法",
        "",
        "1. 构造第二套独立测试集，不复用第一轮 40 个问题。",
        "2. 每类问题各 10 个：事实型、列表型、条件筛选型、边界型。",
        "3. 测试过程调用产品当前统一问答入口 `answer_competition_question()`，与前端智能问答模块保持一致。",
        "4. 字段、列表、筛选问题优先走结构化数据；结构化数据无法覆盖时，才回退到原 PDF RAG。",
        "5. 使用答案关键词命中和来源 PDF 命中作为自动判定标准；边界问题要求固定回复“未找到相关竞赛信息”且不返回来源。",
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
    for category, category_summary in summary["by_category"].items():
        lines.append(
            "| {category} | {total} | {passed} | {accuracy:.1f}% | {answer_hit:.1f}% | {source_hit:.1f}% |".format(
                category=category,
                total=category_summary["total_cases"],
                passed=category_summary["passed_cases"],
                accuracy=category_summary["accuracy"] * 100,
                answer_hit=category_summary["answer_keyword_hit_rate"] * 100,
                source_hit=category_summary["source_hit_rate"] * 100,
            )
        )

    lines.extend(
        [
            "",
            "## 五、逐题结果",
            "",
            "| ID | 类型 | 问题 | 路由 | 判定 | 来源命中 | 答案关键词命中 | 耗时 |",
            "|---|---|---|---|---|---|---|---|",
        ]
    )
    for result in payload["results"]:
        lines.append(
            "| {case_id} | {category} | {question} | {route} | {passed} | {source_hit} | {answer_hit} | {seconds}s |".format(
                case_id=result["case_id"],
                category=result["category"],
                question=result["question"].replace("|", "\\|"),
                route=result["route"],
                passed="通过" if result["passed"] else "未通过",
                source_hit="是" if result["source_hit"] else "否",
                answer_hit="是" if result["answer_keyword_hit"] else "否",
                seconds=result["total_seconds"],
            )
        )

    lines.extend(["", "## 六、结论", ""])
    if summary["passed_cases"] == summary["total_cases"]:
        lines.append(
            "第二轮 40 个不同问题全部通过，说明结构化优先优化后，系统对高频竞赛问答场景具备稳定的字段抽取、列表归纳、条件筛选和边界拒答能力。"
        )
    else:
        lines.append(
            "第二轮测试存在未通过问题，建议优先查看逐题结果中的未命中项，继续补充结构化字段或改进检索策略。"
        )
    lines.append("该结论适用于本次固定测试集，不等同于所有开放自然语言问题的绝对准确率。")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
