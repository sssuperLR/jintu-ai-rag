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
    # 基础事实型：结构化字段和常见单赛项查询。
    TestCase("E80-F01", "基础事实型", "“未来校园”智能应用专项赛报名截止时间是什么？", ["2024年5月15日"], ["01_", "未来校园"], "报名截止时间。"),
    TestCase("E80-F02", "基础事实型", "泰迪杯数据挖掘挑战赛报名截止到哪一天？", ["2024年4月12日"], ["03_", "泰迪杯"], "报名截止时间。"),
    TestCase("E80-F03", "基础事实型", "太空电梯工程设计专项赛什么时候报名截止？", ["2024年7月15日"], ["12_", "太空电梯"], "报名截止时间。"),
    TestCase("E80-F04", "基础事实型", "生成式人工智能应用专项赛官网链接是什么？", ["http://www.china61.org.cn"], ["11_", "生成式人工智能"], "官网链接。"),
    TestCase("E80-F05", "基础事实型", "无人驾驶智能车专项赛官网网址是多少？", ["http://aiic.china61.org.cn"], ["14_", "无人驾驶"], "官网链接。"),
    TestCase("E80-F06", "基础事实型", "智能数据采集装置设计专项赛的官网是什么？", ["https://aiic.china61.org.cn"], ["17_", "智能数据"], "官网链接。"),
    TestCase("E80-F07", "基础事实型", "机器人工程设计专项赛属于什么类型？", ["文体艺术类"], ["05_", "机器人工程"], "赛道/类型。"),
    TestCase("E80-F08", "基础事实型", "竞技机器人专项赛是什么赛道？", ["技能实践类"], ["07_", "竞技机器人"], "赛道/类型。"),
    TestCase("E80-F09", "基础事实型", "开源鸿蒙机器人专项赛的类别是什么？", ["学科竞赛类"], ["08_", "开源鸿蒙"], "赛道/类型。"),
    TestCase("E80-F10", "基础事实型", "极地资源勘探专项赛是什么类型？", ["文体艺术类"], ["06_", "极地资源"], "赛道/类型。"),
    TestCase("E80-F11", "基础事实型", "智能芯片与计算思维专项赛由哪个单位组织？", ["中国少年儿童发展服务中心"], ["18_", "智能芯片"], "组织单位。"),
    TestCase("E80-F12", "基础事实型", "泰迪杯数据挖掘挑战赛的组织单位是哪家？", ["广东泰迪智能科技股份有限公司"], ["03_", "泰迪杯"], "组织单位。"),
    TestCase("E80-F13", "基础事实型", "编程创作与信息学专项赛是谁组织的？", ["中国少年儿童发展服务中心"], ["04_", "编程创作"], "组织单位问法。"),
    TestCase("E80-F14", "基础事实型", "虚拟仿真平台创新设计专项赛报名截止时间是什么？", ["2024年5月15日"], ["15_", "虚拟仿真"], "报名截止时间。"),
    TestCase("E80-F15", "基础事实型", "智慧城市主题设计专项赛属于哪类竞赛？", ["文体艺术类"], ["16_", "智慧城市"], "赛道/类型。"),
    TestCase("E80-F16", "基础事实型", "3D编程模型创新设计专项赛官网是什么？", ["https://aiic.china61.org.cn"], ["02_", "3D编程"], "官网链接。"),
    TestCase("E80-F17", "基础事实型", "三维程序创意设计专项赛报名到哪天结束？", ["2024年5月15日"], ["10_", "三维程序"], "报名截止时间。"),
    TestCase("E80-F18", "基础事实型", "太空探索智能机器人专项赛组织单位是什么？", ["中国少年儿童发展服务中心"], ["13_", "太空探索"], "组织单位。"),
    TestCase("E80-F19", "基础事实型", "人工智能综合创新专项赛的赛道/类型是什么？", ["技能实践类"], ["09_", "人工智能综合"], "赛道/类型。"),
    TestCase("E80-F20", "基础事实型", "智能芯片与计算思维专项赛报名截止到什么时候？", ["2024年5月15日"], ["18_", "智能芯片"], "报名截止时间。"),
    # 列表归纳型：跨 PDF 主题、时间、组织单位、类型归纳。
    TestCase("E80-L01", "列表归纳型", "机器人相关竞赛有哪些？", ["机器人工程设计专项赛", "竞技机器人专项赛", "开源鸿蒙机器人专项赛"], ["05_", "07_", "08_"], "机器人主题。"),
    TestCase("E80-L02", "列表归纳型", "人工智能方向有哪些竞赛？", ["人工智能综合创新专项赛", "生成式人工智能应用专项赛"], ["09_", "11_"], "人工智能主题。"),
    TestCase("E80-L03", "列表归纳型", "太空主题的竞赛有哪些？", ["太空电梯工程设计专项赛", "太空探索智能机器人专项赛"], ["12_", "13_"], "太空主题。"),
    TestCase("E80-L04", "列表归纳型", "数据相关的竞赛有哪些？", ["泰迪杯", "智能数据采集装置设计专项赛"], ["03_", "17_"], "数据主题。"),
    TestCase("E80-L05", "列表归纳型", "编程相关赛项有哪些？", ["3D编程模型创新设计专项赛", "编程创作与信息学专项赛"], ["02_", "04_"], "编程主题。"),
    TestCase("E80-L06", "列表归纳型", "设计类竞赛有哪些？", ["机器人工程设计专项赛", "智慧城市主题设计专项赛"], ["05_", "16_"], "设计主题。"),
    TestCase("E80-L07", "列表归纳型", "城市或校园主题竞赛有哪些？", ["未来校园", "智慧城市主题设计专项赛"], ["01_", "16_"], "城市校园主题。"),
    TestCase("E80-L08", "列表归纳型", "芯片和计算思维相关竞赛有哪些？", ["智能芯片与计算思维专项赛"], ["18_"], "芯片主题。"),
    TestCase("E80-L09", "列表归纳型", "车辆方向有哪些竞赛？", ["无人驾驶智能车专项赛"], ["14_"], "车辆主题。"),
    TestCase("E80-L10", "列表归纳型", "哪些竞赛由中国少年儿童发展服务中心组织？", ["未来校园", "人工智能综合创新专项赛"], ["01_", "09_"], "组织单位归纳。"),
    TestCase("E80-L11", "列表归纳型", "哪些竞赛由广东泰迪智能科技股份有限公司组织？", ["泰迪杯"], ["03_"], "组织单位归纳。"),
    TestCase("E80-L12", "列表归纳型", "报名截止为2024年7月15日的竞赛有哪些？", ["太空电梯工程设计专项赛"], ["12_"], "按日期筛选。"),
    TestCase("E80-L13", "列表归纳型", "报名截止为2024年4月12日的竞赛有哪些？", ["泰迪杯"], ["03_"], "按日期筛选。"),
    TestCase("E80-L14", "列表归纳型", "哪些竞赛需要在网站上完成报名？", ["未来校园", "3D编程模型创新设计专项赛"], ["01_", "02_"], "网站报名归纳。"),
    TestCase("E80-L15", "列表归纳型", "哪些竞赛支持线上选拔？", ["3D编程模型创新设计专项赛", "编程创作与信息学专项赛"], ["02_", "04_"], "线上选拔归纳。"),
    TestCase("E80-L16", "列表归纳型", "哪些竞赛提到了指导老师？", ["未来校园", "3D编程模型创新设计专项赛"], ["01_", "02_"], "指导老师归纳。"),
    TestCase("E80-L17", "列表归纳型", "哪些竞赛属于技能实践类？", ["未来校园", "竞技机器人专项赛"], ["01_", "07_"], "类型归纳，检验非主题筛选。"),
    TestCase("E80-L18", "列表归纳型", "哪些竞赛属于文体艺术类？", ["机器人工程设计专项赛", "智慧城市主题设计专项赛"], ["05_", "16_"], "类型归纳，检验非主题筛选。"),
    TestCase("E80-L19", "列表归纳型", "哪些竞赛属于学科竞赛类？", ["3D编程模型创新设计专项赛", "开源鸿蒙机器人专项赛"], ["02_", "08_"], "类型归纳，检验非主题筛选。"),
    TestCase("E80-L20", "列表归纳型", "哪些竞赛在2024年7月15日后可以查询选拔赛成绩？", ["未来校园", "人工智能综合创新专项赛"], ["01_", "09_"], "成绩查询时间归纳。"),
    # 规则细节型：深入 PDF 规则条款，真实检验 RAG 和规则字段层。
    TestCase("E80-R01", "规则细节型", "三维程序创意设计专项赛评审邮箱是什么？", ["aiic3Dcoding@163.com"], ["10_", "三维程序"], "评审邮箱。"),
    TestCase("E80-R02", "规则细节型", "三维程序创意设计专项赛压缩文件大小建议不超过多少？", ["100MB"], ["10_", "三维程序"], "压缩包大小。"),
    TestCase("E80-R03", "规则细节型", "三维程序创意设计专项赛每队最多几名指导老师？", ["2"], ["10_", "三维程序"], "指导老师人数。"),
    TestCase("E80-R04", "规则细节型", "三维程序创意设计专项赛展示和提问时间怎么规定？", ["5分钟", "10分钟"], ["10_", "三维程序"], "展示与提问时间。"),
    TestCase("E80-R05", "规则细节型", "三维程序创意设计专项赛队员数量要求是多少？", ["1-3人"], ["10_", "三维程序"], "团队人数。"),
    TestCase("E80-R06", "规则细节型", "开源鸿蒙机器人专项赛机器人最大尺寸是多少？", ["30cm", "30cm", "30cm"], ["08_", "开源鸿蒙"], "机器人尺寸。"),
    TestCase("E80-R07", "规则细节型", "开源鸿蒙机器人专项赛电源输出电压不得超过多少？", ["12V"], ["08_", "开源鸿蒙"], "电压限制。"),
    TestCase("E80-R08", "规则细节型", "开源鸿蒙机器人专项赛每支队伍允许几台机器人在场地运行？", ["1台"], ["08_", "开源鸿蒙"], "运行数量。"),
    TestCase("E80-R09", "规则细节型", "开源鸿蒙机器人专项赛初高中组推荐用什么完成程序设计任务？", ["AI摄像头"], ["08_", "开源鸿蒙"], "传感器建议。"),
    TestCase("E80-R10", "规则细节型", "太空探索智能机器人专项赛工作电压和电机总数限制是什么？", ["9V", "4"], ["13_", "太空探索"], "电压和电机数。"),
    TestCase("E80-R11", "规则细节型", "太空探索智能机器人专项赛每队最多几名指导老师？", ["2"], ["13_", "太空探索"], "指导老师人数。"),
    TestCase("E80-R12", "规则细节型", "极地资源勘探专项赛机器人初始最大尺寸是多少？", ["20cm", "20cm", "30cm"], ["06_", "极地资源"], "机器人尺寸。"),
    TestCase("E80-R13", "规则细节型", "极地资源勘探专项赛电源输出电压不得超过多少？", ["9V"], ["06_", "极地资源"], "电压限制。"),
    TestCase("E80-R14", "规则细节型", "极地资源勘探专项赛团队为几人一组？", ["2-4人"], ["06_", "极地资源"], "团队人数。"),
    TestCase("E80-R15", "规则细节型", "人工智能综合创新专项赛参赛作品字数要求是多少？", ["不少于500字", "不超过3000字"], ["09_", "人工智能综合"], "作品字数。"),
    TestCase("E80-R16", "规则细节型", "人工智能综合创新专项赛团队人数要求是多少？", ["2", "3"], ["09_", "人工智能综合"], "团队人数。"),
    TestCase("E80-R17", "规则细节型", "人工智能综合创新专项赛辅助演示照片视频压缩文件不超过多少？", ["20M"], ["09_", "人工智能综合"], "附件大小。"),
    TestCase("E80-R18", "规则细节型", "编程创作与信息学专项赛是个人赛还是团队赛？", ["个人赛"], ["04_", "编程创作"], "赛制。"),
    TestCase("E80-R19", "规则细节型", "编程创作与信息学专项赛Python组适合哪些学段？", ["小学高年级组", "初中组", "高中组"], ["04_", "编程创作"], "参赛科目组。"),
    TestCase("E80-R20", "规则细节型", "智能数据采集装置设计专项赛线下答辩时间不超过多久？", ["5分钟"], ["17_", "智能数据"], "答辩时间。"),
    # 边界拒答型：知识库外问题，检验拒答边界和无关来源控制。
    TestCase("E80-B01", "边界拒答型", "学校篮球联赛什么时候报名？", ["未找到相关竞赛信息"], [], "体育赛事。"),
    TestCase("E80-B02", "边界拒答型", "足球训练营报名入口在哪里？", ["未找到相关竞赛信息"], [], "体育培训。"),
    TestCase("E80-B03", "边界拒答型", "英语演讲比赛决赛时间是什么？", ["未找到相关竞赛信息"], [], "语言比赛。"),
    TestCase("E80-B04", "边界拒答型", "国家奖学金申请截止时间是什么？", ["未找到相关竞赛信息"], [], "奖学金。"),
    TestCase("E80-B05", "边界拒答型", "考研预报名入口在哪里？", ["未找到相关竞赛信息"], [], "升学考试。"),
    TestCase("E80-B06", "边界拒答型", "医保报销需要哪些材料？", ["未找到相关竞赛信息"], [], "生活服务。"),
    TestCase("E80-B07", "边界拒答型", "校园歌手大赛有哪些奖项？", ["未找到相关竞赛信息"], [], "文娱活动。"),
    TestCase("E80-B08", "边界拒答型", "托福考试报名费是多少？", ["未找到相关竞赛信息"], [], "外部考试。"),
    TestCase("E80-B09", "边界拒答型", "今天食堂晚餐吃什么？", ["未找到相关竞赛信息"], [], "生活问答。"),
    TestCase("E80-B10", "边界拒答型", "本周实习招聘会有哪些企业？", ["未找到相关竞赛信息"], [], "招聘信息。"),
    TestCase("E80-B11", "边界拒答型", "摄影比赛作品提交截止时间是什么？", ["未找到相关竞赛信息"], [], "摄影比赛。"),
    TestCase("E80-B12", "边界拒答型", "校园美术展怎么报名？", ["未找到相关竞赛信息"], [], "美术展。"),
    TestCase("E80-B13", "边界拒答型", "诗词大会初赛时间是什么？", ["未找到相关竞赛信息"], [], "诗词活动。"),
    TestCase("E80-B14", "边界拒答型", "毕业论文提交截止时间是什么？", ["未找到相关竞赛信息"], [], "毕业论文。"),
    TestCase("E80-B15", "边界拒答型", "普通话考试什么时候报名？", ["未找到相关竞赛信息"], [], "普通话考试。"),
    TestCase("E80-B16", "边界拒答型", "志愿者招募活动在哪里报名？", ["未找到相关竞赛信息"], [], "志愿者招募。"),
    TestCase("E80-B17", "边界拒答型", "校园跑打卡规则是什么？", ["未找到相关竞赛信息"], [], "体育打卡。"),
    TestCase("E80-B18", "边界拒答型", "社团纳新时间是什么时候？", ["未找到相关竞赛信息"], [], "社团纳新。"),
    TestCase("E80-B19", "边界拒答型", "四六级准考证在哪里打印？", ["未找到相关竞赛信息"], [], "四六级考试。"),
    TestCase("E80-B20", "边界拒答型", "校园辩论赛报名截止时间是什么？", ["未找到相关竞赛信息"], [], "辩论赛。"),
]


def main() -> None:
    config = AppConfig.from_env()
    ensure_runtime_dirs(config)
    results = [_run_case(test_case, config) for test_case in TEST_CASES]
    payload = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "test_name": "actual_accuracy_80_questions",
        "model": config.llm_model,
        "embedding_model": config.embedding_model_name,
        "use_llm_api": config.use_llm_api,
        "summary": _summary(results),
        "results": results,
    }

    report_dir = PROJECT_ROOT / "data" / "eval_reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = report_dir / f"qa_actual_accuracy_80_{timestamp}.json"
    md_path = report_dir / f"qa_actual_accuracy_80_{timestamp}.md"
    latest_path = PROJECT_ROOT / "QA_ACTUAL_ACCURACY_80_REPORT.md"

    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    report = _render_markdown_report(payload)
    md_path.write_text(report, encoding="utf-8")
    latest_path.write_text(report, encoding="utf-8")

    print(json.dumps(payload["summary"], ensure_ascii=False, indent=2))
    print(f"JSON: {json_path}")
    print(f"Markdown: {md_path}")
    print(f"Latest actual 80 report: {latest_path}")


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
        "# 智能问答真实准确率 80 题评估报告",
        "",
        "## 一、测试目的",
        "",
        "本轮测试用于向面试官展示当前产品的真实可靠性，不以补题、修答案或追求满分为目标。",
        "",
        "## 二、测试方法",
        "",
        "1. 固定构造 80 个问题，分为 4 类，每类 20 道。",
        "2. 全部问题直接调用当前前端使用的统一问答入口 `answer_competition_question()`。",
        "3. 测试过程中不修改产品问答逻辑，不根据失败项补充规则。",
        "4. 自动初评标准：答案必须包含预期关键词；非边界问题必须命中预期来源 PDF；边界问题必须回复“未找到相关竞赛信息”且不返回来源。",
        "5. 未通过项完整保留，用于展示产品边界和后续优化方向。",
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
            "本报告展示当前产品在 80 题固定测试集下的实际正确率。由于测试集包含基础事实、列表归纳、规则细节和边界拒答四类问题，结果可以用于说明产品可靠性，也能暴露当前系统的能力边界。",
        ]
    )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
