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
    # 基础事实型：用户常问的单字段问题，主要检验结构化元数据回答。
    TestCase("A-F01", "基础事实型", "太空电梯工程设计专项赛报名截止到哪天？", ["2024年7月15日"], ["12_", "太空电梯"], "单赛项报名截止时间。"),
    TestCase("A-F02", "基础事实型", "泰迪杯数据挖掘挑战赛的官网是什么？", ["https://www.tipdm.org"], ["03_", "泰迪杯"], "单赛项官网。"),
    TestCase("A-F03", "基础事实型", "无人驾驶智能车专项赛是什么类型？", ["学科竞赛类"], ["14_", "无人驾驶"], "单赛项类型。"),
    TestCase("A-F04", "基础事实型", "机器人工程设计专项赛属于哪个类别？", ["文体艺术类"], ["05_", "机器人工程"], "单赛项类别。"),
    TestCase("A-F05", "基础事实型", "智能芯片与计算思维专项赛由哪个单位组织？", ["中国少年儿童发展服务中心"], ["18_", "智能芯片"], "单赛项组织单位。"),
    TestCase("A-F06", "基础事实型", "虚拟仿真平台创新设计专项赛报名什么时候截止？", ["2024年5月15日"], ["15_", "虚拟仿真"], "单赛项报名截止时间。"),
    TestCase("A-F07", "基础事实型", "极地资源勘探专项赛的报名截止时间是什么？", ["2024年5月15日"], ["06_", "极地资源"], "单赛项报名截止时间。"),
    TestCase("A-F08", "基础事实型", "智慧城市主题设计专项赛官网链接是什么？", ["https://aiic.china61.org.cn"], ["16_", "智慧城市"], "单赛项官网。"),
    TestCase("A-F09", "基础事实型", "生成式人工智能应用专项赛的赛道/类型是什么？", ["文体艺术类"], ["11_", "生成式人工智能"], "单赛项类型。"),
    TestCase("A-F10", "基础事实型", "开源鸿蒙机器人专项赛的组织单位是哪一个？", ["中国少年儿童发展服务中心"], ["08_", "开源鸿蒙"], "单赛项组织单位。"),
    # 列表归纳型：检验跨 PDF 归纳和主题匹配，主要体现结构化列表能力。
    TestCase("A-L01", "列表归纳型", "机器人相关竞赛有哪些？", ["机器人工程设计专项赛", "竞技机器人专项赛", "开源鸿蒙机器人专项赛"], ["05_", "07_", "08_"], "主题列表：机器人。"),
    TestCase("A-L02", "列表归纳型", "人工智能方向有哪些竞赛？", ["人工智能综合创新专项赛", "生成式人工智能应用专项赛"], ["09_", "11_"], "主题列表：人工智能。"),
    TestCase("A-L03", "列表归纳型", "有哪些和太空有关的竞赛？", ["太空电梯工程设计专项赛", "太空探索智能机器人专项赛"], ["12_", "13_"], "主题列表：太空。"),
    TestCase("A-L04", "列表归纳型", "数据方向可以参加哪些竞赛？", ["泰迪杯", "智能数据采集装置设计专项赛"], ["03_", "17_"], "主题列表：数据。"),
    TestCase("A-L05", "列表归纳型", "编程相关竞赛有哪些？", ["3D编程模型创新设计专项赛", "编程创作与信息学专项赛"], ["02_", "04_"], "主题列表：编程。"),
    TestCase("A-L06", "列表归纳型", "设计类竞赛有哪些？", ["机器人工程设计专项赛", "智慧城市主题设计专项赛"], ["05_", "16_"], "主题列表：设计。"),
    TestCase("A-L07", "列表归纳型", "校园或城市主题的赛项有哪些？", ["未来校园", "智慧城市主题设计专项赛"], ["01_", "16_"], "主题列表：校园/城市。"),
    TestCase("A-L08", "列表归纳型", "芯片和计算思维相关赛项有哪些？", ["智能芯片与计算思维专项赛"], ["18_"], "主题列表：芯片。"),
    TestCase("A-L09", "列表归纳型", "车辆方向有什么竞赛？", ["无人驾驶智能车专项赛"], ["14_"], "主题列表：车辆。"),
    TestCase("A-L10", "列表归纳型", "哪些竞赛是中国少年儿童发展服务中心组织的？", ["未来校园", "人工智能综合创新专项赛"], ["01_", "09_"], "按组织单位归纳。"),
    # 规则细节型：检验原 PDF 规则条款 RAG 能力，不只依赖结构化元数据。
    TestCase("A-R01", "规则细节型", "三维程序创意设计专项赛的评审邮箱是什么？", ["aiic3Dcoding@163.com"], ["10_", "三维程序"], "PDF 规则细节：评审邮箱。"),
    TestCase("A-R02", "规则细节型", "三维程序创意设计专项赛压缩文件大小建议不超过多少？", ["100MB"], ["10_", "三维程序"], "PDF 规则细节：压缩包大小。"),
    TestCase("A-R03", "规则细节型", "三维程序创意设计专项赛每队最多可以有几名指导老师？", ["2"], ["10_", "三维程序"], "PDF 规则细节：指导老师人数。"),
    TestCase("A-R04", "规则细节型", "三维程序创意设计专项赛每个团队展示和提问各限时多久？", ["5分钟", "10分钟"], ["10_", "三维程序"], "PDF 规则细节：展示与总用时。"),
    TestCase("A-R05", "规则细节型", "开源鸿蒙机器人专项赛机器人最大尺寸是多少？", ["30cm", "30cm", "30cm"], ["08_", "开源鸿蒙"], "PDF 规则细节：机器人尺寸。"),
    TestCase("A-R06", "规则细节型", "开源鸿蒙机器人专项赛电源输出电压不得超过多少？", ["12V"], ["08_", "开源鸿蒙"], "PDF 规则细节：电压。"),
    TestCase("A-R07", "规则细节型", "开源鸿蒙机器人专项赛每支队伍允许几台机器人在场地内运行？", ["1台"], ["08_", "开源鸿蒙"], "PDF 规则细节：机器人数量。"),
    TestCase("A-R08", "规则细节型", "人工智能综合创新专项赛参赛作品字数要求是多少？", ["不少于500字", "不超过3000字"], ["09_", "人工智能综合"], "PDF 规则细节：作品字数。"),
    TestCase("A-R09", "规则细节型", "人工智能综合创新专项赛团队人数要求是多少？", ["2", "3"], ["09_", "人工智能综合"], "PDF 规则细节：团队人数。"),
    TestCase("A-R10", "规则细节型", "极地资源勘探专项赛团队人数是多少？", ["2-4人"], ["06_", "极地资源"], "PDF 规则细节：团队人数。"),
    # 边界拒答型：检验系统面对知识库外问题是否如实拒答。
    TestCase("A-B01", "边界拒答型", "学校篮球联赛什么时候报名？", ["未找到相关竞赛信息"], [], "知识库外体育赛事。"),
    TestCase("A-B02", "边界拒答型", "英语演讲比赛决赛时间是什么？", ["未找到相关竞赛信息"], [], "知识库外语言赛事。"),
    TestCase("A-B03", "边界拒答型", "国家奖学金申请截止时间是什么？", ["未找到相关竞赛信息"], [], "知识库外奖学金。"),
    TestCase("A-B04", "边界拒答型", "考研预报名入口在哪里？", ["未找到相关竞赛信息"], [], "知识库外考试信息。"),
    TestCase("A-B05", "边界拒答型", "医保报销需要哪些材料？", ["未找到相关竞赛信息"], [], "知识库外生活服务。"),
    TestCase("A-B06", "边界拒答型", "校园歌手大赛有哪些奖项？", ["未找到相关竞赛信息"], [], "知识库外文娱活动。"),
    TestCase("A-B07", "边界拒答型", "托福考试报名费用是多少？", ["未找到相关竞赛信息"], [], "知识库外外部考试。"),
    TestCase("A-B08", "边界拒答型", "今天食堂晚餐吃什么？", ["未找到相关竞赛信息"], [], "知识库外生活问答。"),
    TestCase("A-B09", "边界拒答型", "本周实习招聘会有哪些企业？", ["未找到相关竞赛信息"], [], "知识库外招聘信息。"),
    TestCase("A-B10", "边界拒答型", "摄影比赛作品提交截止时间是什么？", ["未找到相关竞赛信息"], [], "知识库外摄影比赛。"),
]


def main() -> None:
    config = AppConfig.from_env()
    ensure_runtime_dirs(config)

    results = [_run_case(test_case, config) for test_case in TEST_CASES]
    payload = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "test_name": "actual_accuracy_40_questions",
        "model": config.llm_model,
        "embedding_model": config.embedding_model_name,
        "use_llm_api": config.use_llm_api,
        "summary": _summary(results),
        "results": results,
    }

    report_dir = PROJECT_ROOT / "data" / "eval_reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = report_dir / f"qa_actual_accuracy_{timestamp}.json"
    md_path = report_dir / f"qa_actual_accuracy_{timestamp}.md"
    latest_path = PROJECT_ROOT / "QA_ACTUAL_ACCURACY_REPORT.md"

    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    report = _render_markdown_report(payload)
    md_path.write_text(report, encoding="utf-8")
    latest_path.write_text(report, encoding="utf-8")

    print(json.dumps(payload["summary"], ensure_ascii=False, indent=2))
    print(f"JSON: {json_path}")
    print(f"Markdown: {md_path}")
    print(f"Latest actual report: {latest_path}")


def _run_case(test_case: TestCase, config: AppConfig) -> dict[str, Any]:
    start = time.time()
    result = answer_competition_question(test_case.question, config)
    total_seconds = time.time() - start
    answer_keyword_hit = _contains_all(result.answer, test_case.expected_keywords)
    source_hit = _source_hit(result.sources, test_case.expected_source_keywords)
    if test_case.category == "边界拒答型":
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
    answer_hits = sum(1 for result in results if result["answer_keyword_hit"])
    source_hits = sum(1 for result in results if result["source_hit"])
    avg_seconds = sum(float(result["total_seconds"]) for result in results) / max(total, 1)
    by_category: dict[str, Any] = {}
    for category in ["基础事实型", "列表归纳型", "规则细节型", "边界拒答型"]:
        items = [result for result in results if result["category"] == category]
        count = len(items)
        passed_count = sum(1 for result in items if result["passed"])
        answer_hit_count = sum(1 for result in items if result["answer_keyword_hit"])
        source_hit_count = sum(1 for result in items if result["source_hit"])
        by_category[category] = {
            "total_cases": count,
            "passed_cases": passed_count,
            "accuracy": round(passed_count / max(count, 1), 4),
            "answer_keyword_hit_rate": round(answer_hit_count / max(count, 1), 4),
            "source_hit_rate": round(source_hit_count / max(count, 1), 4),
        }
    by_route: dict[str, int] = {}
    failed_ids = []
    for result in results:
        route = str(result.get("route", "unknown"))
        by_route[route] = by_route.get(route, 0) + 1
        if not result["passed"]:
            failed_ids.append(result["case_id"])
    return {
        "total_cases": total,
        "passed_cases": passed,
        "failed_cases": total - passed,
        "accuracy": round(passed / max(total, 1), 4),
        "answer_keyword_hit_rate": round(answer_hits / max(total, 1), 4),
        "source_hit_rate": round(source_hits / max(total, 1), 4),
        "average_seconds": round(avg_seconds, 2),
        "by_category": by_category,
        "by_route": by_route,
        "failed_case_ids": failed_ids,
    }


def _render_markdown_report(payload: dict[str, Any]) -> str:
    summary = payload["summary"]
    lines = [
        "# 智能问答真实准确率评估报告",
        "",
        "## 一、测试目的",
        "",
        "本轮测试不以优化分数为目标，而是模拟面试展示时的真实提问场景，直接统计当前产品的实际回答正确率。",
        "",
        "## 二、测试方法",
        "",
        "1. 固定构造 40 个问题，分为 4 类，每类 10 道。",
        "2. 全部问题直接调用当前前端使用的统一问答入口 `answer_competition_question()`。",
        "3. 测试过程中不修改产品逻辑、不补充规则、不重写答案。",
        "4. 判定标准为自动初评：答案必须包含预期关键词，且非边界问题必须命中预期来源 PDF；边界问题必须回复“未找到相关竞赛信息”且不返回来源。",
        "5. 该结果反映当前测试集下的实际表现，未通过项会完整保留。",
        "",
        "## 三、测试环境",
        "",
        f"- 测试时间：{payload['generated_at']}",
        f"- 大语言模型：{payload['model']}",
        f"- Embedding：{payload['embedding_model']}",
        f"- 是否调用大模型 API：{payload['use_llm_api']}",
        "- 知识库数据：当前已入库 PDF 与 `data/registry.json`",
        "",
        "## 四、总体结果",
        "",
        f"- 测试问题数：{summary['total_cases']}",
        f"- 通过问题数：{summary['passed_cases']}",
        f"- 未通过问题数：{summary['failed_cases']}",
        f"- 实际准确率：{summary['accuracy'] * 100:.1f}%",
        f"- 答案关键词命中率：{summary['answer_keyword_hit_rate'] * 100:.1f}%",
        f"- 来源 PDF 命中率：{summary['source_hit_rate'] * 100:.1f}%",
        f"- 平均耗时：{summary['average_seconds']} 秒/题",
        f"- 路由分布：{', '.join(f'{route}={count}' for route, count in summary['by_route'].items())}",
        f"- 未通过题号：{', '.join(summary['failed_case_ids']) if summary['failed_case_ids'] else '无'}",
        "",
        "## 五、分类型结果",
        "",
        "| 类型 | 测试数 | 通过数 | 准确率 | 答案关键词命中率 | 来源命中率 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for category, item in summary["by_category"].items():
        lines.append(
            "| {category} | {total} | {passed} | {accuracy:.1f}% | {answer_hit:.1f}% | {source_hit:.1f}% |".format(
                category=category,
                total=item["total_cases"],
                passed=item["passed_cases"],
                accuracy=item["accuracy"] * 100,
                answer_hit=item["answer_keyword_hit_rate"] * 100,
                source_hit=item["source_hit_rate"] * 100,
            )
        )
    lines.extend(
        [
            "",
            "## 六、逐题结果",
            "",
            "| ID | 类型 | 问题 | 路由 | 判定 | 来源命中 | 答案命中 | 耗时 |",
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
    lines.extend(["", "## 七、未通过详情", ""])
    failed = [result for result in payload["results"] if not result["passed"]]
    if not failed:
        lines.append("本轮自动初评没有发现未通过题目。")
    for result in failed:
        lines.extend(
            [
                f"### {result['case_id']} {result['category']}",
                "",
                f"- 问题：{result['question']}",
                f"- 判定：未通过",
                f"- 路由：{result['route']}",
                f"- 预期关键词：{', '.join(result['expected_keywords'])}",
                f"- 预期来源关键词：{', '.join(result['expected_source_keywords']) if result['expected_source_keywords'] else '无'}",
                f"- 实际来源：{', '.join(result['sources']) if result['sources'] else '无'}",
                "- 实际回答：",
                "",
                result["answer"],
                "",
            ]
        )
    lines.extend(
        [
            "## 八、结论",
            "",
            "本报告应作为面试展示中的真实评估材料：它展示当前产品在固定 40 题测试集上的实际准确率，同时保留未通过项，便于说明系统可靠性边界和后续优化方向。",
        ]
    )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
