from __future__ import annotations

import json
import re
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
    # 基础事实型：25题
    TestCase("T100-F01", "基础事实型", "“未来校园”智能应用专项赛报名截止时间是什么？", ["2024年5月15日"], ["01_", "未来校园"], "报名截止时间。"),
    TestCase("T100-F02", "基础事实型", "泰迪杯数据挖掘挑战赛报名截止到哪一天？", ["2024年4月12日"], ["03_", "泰迪杯"], "报名截止时间。"),
    TestCase("T100-F03", "基础事实型", "太空电梯工程设计专项赛什么时候报名截止？", ["2024年7月15日"], ["12_", "太空电梯"], "报名截止时间。"),
    TestCase("T100-F04", "基础事实型", "生成式人工智能应用专项赛官网链接是什么？", ["china61.org.cn"], ["11_", "生成式人工智能"], "官网链接。"),
    TestCase("T100-F05", "基础事实型", "无人驾驶智能车专项赛官网网址是多少？", ["aiic.china61.org.cn"], ["14_", "无人驾驶"], "官网链接。"),
    TestCase("T100-F06", "基础事实型", "智能数据采集装置设计专项赛的官网是什么？", ["aiic.china61.org.cn"], ["17_", "智能数据"], "官网链接。"),
    TestCase("T100-F07", "基础事实型", "机器人工程设计专项赛属于什么类型？", ["文体艺术类"], ["05_", "机器人工程"], "类型。"),
    TestCase("T100-F08", "基础事实型", "竞技机器人专项赛是什么赛道？", ["技能实践类"], ["07_", "竞技机器人"], "赛道。"),
    TestCase("T100-F09", "基础事实型", "开源鸿蒙机器人专项赛的类别是什么？", ["学科竞赛类"], ["08_", "开源鸿蒙"], "类别。"),
    TestCase("T100-F10", "基础事实型", "极地资源勘探专项赛是什么类型？", ["文体艺术类"], ["06_", "极地资源"], "类型。"),
    TestCase("T100-F11", "基础事实型", "智能芯片与计算思维专项赛由哪个单位组织？", ["中国少年儿童发展服务中心"], ["18_", "智能芯片"], "组织单位。"),
    TestCase("T100-F12", "基础事实型", "泰迪杯数据挖掘挑战赛的组织单位是哪家？", ["广东泰迪智能科技股份有限公司"], ["03_", "泰迪杯"], "组织单位。"),
    TestCase("T100-F13", "基础事实型", "编程创作与信息学专项赛是谁组织的？", ["中国少年儿童发展服务中心"], ["04_", "编程创作"], "组织单位。"),
    TestCase("T100-F14", "基础事实型", "虚拟仿真平台创新设计专项赛报名截止时间是什么？", ["2024年5月15日"], ["15_", "虚拟仿真"], "报名截止时间。"),
    TestCase("T100-F15", "基础事实型", "智慧城市主题设计专项赛属于哪类竞赛？", ["文体艺术类"], ["16_", "智慧城市"], "类型自然问法。"),
    TestCase("T100-F16", "基础事实型", "3D编程模型创新设计专项赛官网是什么？", ["aiic.china61.org.cn"], ["02_", "3D编程"], "官网链接。"),
    TestCase("T100-F17", "基础事实型", "三维程序创意设计专项赛报名到哪天结束？", ["2024年5月15日"], ["10_", "三维程序"], "报名截止自然问法。"),
    TestCase("T100-F18", "基础事实型", "太空探索智能机器人专项赛组织单位是什么？", ["中国少年儿童发展服务中心"], ["13_", "太空探索"], "组织单位。"),
    TestCase("T100-F19", "基础事实型", "人工智能综合创新专项赛的赛道/类型是什么？", ["技能实践类"], ["09_", "人工智能综合"], "类型。"),
    TestCase("T100-F20", "基础事实型", "智能芯片与计算思维专项赛报名截止到什么时候？", ["2024年5月15日"], ["18_", "智能芯片"], "报名截止时间。"),
    TestCase("T100-F21", "基础事实型", "极地资源勘探专项赛官网在哪里？", ["aiic.china61.org.cn"], ["06_", "极地资源"], "官网链接。"),
    TestCase("T100-F22", "基础事实型", "太空电梯工程设计专项赛属于哪类？", ["技能实践类"], ["12_", "太空电梯"], "类型自然问法。"),
    TestCase("T100-F23", "基础事实型", "智慧城市主题设计专项赛组织单位是哪一个？", ["中国少年儿童发展服务中心"], ["16_", "智慧城市"], "组织单位。"),
    TestCase("T100-F24", "基础事实型", "智能数据采集装置设计专项赛属于什么赛道？", ["文体艺术类"], ["17_", "智能数据"], "赛道。"),
    TestCase("T100-F25", "基础事实型", "开源鸿蒙机器人专项赛报名到哪天结束？", ["2024年5月15日"], ["08_", "开源鸿蒙"], "报名截止自然问法。"),
    # 列表归纳型：25题
    TestCase("T100-L01", "列表归纳型", "机器人相关竞赛有哪些？", ["机器人工程设计专项赛", "竞技机器人专项赛", "开源鸿蒙机器人专项赛"], ["05_", "07_", "08_"], "机器人主题。"),
    TestCase("T100-L02", "列表归纳型", "人工智能方向有哪些竞赛？", ["人工智能综合创新专项赛", "生成式人工智能应用专项赛"], ["09_", "11_"], "人工智能主题。"),
    TestCase("T100-L03", "列表归纳型", "太空主题的竞赛有哪些？", ["太空电梯工程设计专项赛", "太空探索智能机器人专项赛"], ["12_", "13_"], "太空主题。"),
    TestCase("T100-L04", "列表归纳型", "数据相关的竞赛有哪些？", ["泰迪杯", "智能数据采集装置设计专项赛"], ["03_", "17_"], "数据主题。"),
    TestCase("T100-L05", "列表归纳型", "编程相关赛项有哪些？", ["3D编程模型创新设计专项赛", "编程创作与信息学专项赛"], ["02_", "04_"], "编程主题。"),
    TestCase("T100-L06", "列表归纳型", "设计类竞赛有哪些？", ["机器人工程设计专项赛", "智慧城市主题设计专项赛"], ["05_", "16_"], "设计主题。"),
    TestCase("T100-L07", "列表归纳型", "城市或校园主题竞赛有哪些？", ["未来校园", "智慧城市主题设计专项赛"], ["01_", "16_"], "城市校园主题。"),
    TestCase("T100-L08", "列表归纳型", "芯片和计算思维相关竞赛有哪些？", ["智能芯片与计算思维专项赛"], ["18_"], "芯片主题。"),
    TestCase("T100-L09", "列表归纳型", "车辆方向有哪些竞赛？", ["无人驾驶智能车专项赛"], ["14_"], "车辆主题。"),
    TestCase("T100-L10", "列表归纳型", "哪些竞赛由中国少年儿童发展服务中心组织？", ["未来校园", "人工智能综合创新专项赛"], ["01_", "09_"], "组织单位归纳。"),
    TestCase("T100-L11", "列表归纳型", "哪些竞赛由广东泰迪智能科技股份有限公司组织？", ["泰迪杯"], ["03_"], "组织单位归纳。"),
    TestCase("T100-L12", "列表归纳型", "报名截止为2024年7月15日的竞赛有哪些？", ["太空电梯工程设计专项赛"], ["12_"], "按日期筛选。"),
    TestCase("T100-L13", "列表归纳型", "报名截止为2024年4月12日的竞赛有哪些？", ["泰迪杯"], ["03_"], "按日期筛选。"),
    TestCase("T100-L14", "列表归纳型", "哪些竞赛需要在网站上完成报名？", ["未来校园", "3D编程模型创新设计专项赛"], ["01_", "02_"], "网站报名归纳。"),
    TestCase("T100-L15", "列表归纳型", "哪些竞赛支持线上选拔？", ["3D编程模型创新设计专项赛", "编程创作与信息学专项赛"], ["02_", "04_"], "线上选拔归纳。"),
    TestCase("T100-L16", "列表归纳型", "哪些竞赛提到了指导老师？", ["未来校园", "3D编程模型创新设计专项赛"], ["01_", "02_"], "指导老师归纳。"),
    TestCase("T100-L17", "列表归纳型", "哪些竞赛属于技能实践类？", ["未来校园", "竞技机器人专项赛"], ["01_", "07_"], "类型归纳。"),
    TestCase("T100-L18", "列表归纳型", "哪些竞赛属于文体艺术类？", ["机器人工程设计专项赛", "智慧城市主题设计专项赛"], ["05_", "16_"], "类型归纳。"),
    TestCase("T100-L19", "列表归纳型", "哪些竞赛属于学科竞赛类？", ["3D编程模型创新设计专项赛", "开源鸿蒙机器人专项赛"], ["02_", "08_"], "类型归纳。"),
    TestCase("T100-L20", "列表归纳型", "哪些竞赛在2024年7月15日后可以查询选拔赛成绩？", ["未来校园", "人工智能综合创新专项赛"], ["01_", "09_"], "成绩查询时间归纳。"),
    TestCase("T100-L21", "列表归纳型", "哪些赛项名称里包含智能？", ["未来校园", "人工智能综合创新专项赛"], ["01_", "09_"], "智能关键词。"),
    TestCase("T100-L22", "列表归纳型", "哪些竞赛报名截止时间是2024年5月15日？", ["未来校园", "3D编程模型创新设计专项赛"], ["01_", "02_"], "日期筛选。"),
    TestCase("T100-L23", "列表归纳型", "有哪些和探索相关的竞赛？", ["极地资源勘探专项赛", "太空探索智能机器人专项赛"], ["06_", "13_"], "探索主题。"),
    TestCase("T100-L24", "列表归纳型", "有哪些和仿真平台相关的竞赛？", ["虚拟仿真平台创新设计专项赛"], ["15_"], "仿真主题。"),
    TestCase("T100-L25", "列表归纳型", "有哪些和智慧城市相关的竞赛？", ["智慧城市主题设计专项赛"], ["16_"], "智慧城市主题。"),
    # 规则细节型：25题
    TestCase("T100-R01", "规则细节型", "三维程序创意设计专项赛评审邮箱是什么？", ["aiic3Dcoding@163.com"], ["10_", "三维程序"], "评审邮箱。"),
    TestCase("T100-R02", "规则细节型", "三维程序创意设计专项赛压缩文件大小建议不超过多少？", ["100MB"], ["10_", "三维程序"], "压缩包大小。"),
    TestCase("T100-R03", "规则细节型", "三维程序创意设计专项赛每队最多几名指导老师？", ["2名指导老师"], ["10_", "三维程序"], "指导老师人数。"),
    TestCase("T100-R04", "规则细节型", "三维程序创意设计专项赛展示和提问时间怎么规定？", ["5分钟", "10分钟"], ["10_", "三维程序"], "展示与提问时间。"),
    TestCase("T100-R05", "规则细节型", "三维程序创意设计专项赛队员数量要求是多少？", ["1-3人"], ["10_", "三维程序"], "团队人数。"),
    TestCase("T100-R06", "规则细节型", "开源鸿蒙机器人专项赛机器人最大尺寸是多少？", ["30cm", "30cm", "30cm"], ["08_", "开源鸿蒙"], "机器人尺寸。"),
    TestCase("T100-R07", "规则细节型", "开源鸿蒙机器人专项赛电源输出电压不得超过多少？", ["12V"], ["08_", "开源鸿蒙"], "电压限制。"),
    TestCase("T100-R08", "规则细节型", "开源鸿蒙机器人专项赛每支队伍允许几台机器人在场地运行？", ["1台"], ["08_", "开源鸿蒙"], "运行数量。"),
    TestCase("T100-R09", "规则细节型", "开源鸿蒙机器人专项赛初高中组推荐用什么完成程序设计任务？", ["AI摄像头"], ["08_", "开源鸿蒙"], "传感器建议。"),
    TestCase("T100-R10", "规则细节型", "太空探索智能机器人专项赛工作电压和电机总数限制是什么？", ["9V", "4"], ["13_", "太空探索"], "电压和电机数。"),
    TestCase("T100-R11", "规则细节型", "太空探索智能机器人专项赛每队最多几名指导老师？", ["2名指导老师"], ["13_", "太空探索"], "指导老师人数。"),
    TestCase("T100-R12", "规则细节型", "极地资源勘探专项赛机器人初始最大尺寸是多少？", ["20cm", "20cm", "30cm"], ["06_", "极地资源"], "机器人尺寸。"),
    TestCase("T100-R13", "规则细节型", "极地资源勘探专项赛电源输出电压不得超过多少？", ["9V"], ["06_", "极地资源"], "电压限制。"),
    TestCase("T100-R14", "规则细节型", "极地资源勘探专项赛团队为几人一组？", ["2-4人"], ["06_", "极地资源"], "团队人数。"),
    TestCase("T100-R15", "规则细节型", "人工智能综合创新专项赛参赛作品字数要求是多少？", ["不少于500字", "不超过3000字"], ["09_", "人工智能综合"], "作品字数。"),
    TestCase("T100-R16", "规则细节型", "人工智能综合创新专项赛团队人数要求是多少？", ["2-3人"], ["09_", "人工智能综合"], "团队人数。"),
    TestCase("T100-R17", "规则细节型", "人工智能综合创新专项赛辅助演示照片视频压缩文件不超过多少？", ["20M"], ["09_", "人工智能综合"], "附件大小。"),
    TestCase("T100-R18", "规则细节型", "编程创作与信息学专项赛是个人赛还是团队赛？", ["个人赛"], ["04_", "编程创作"], "赛制。"),
    TestCase("T100-R19", "规则细节型", "编程创作与信息学专项赛Python组适合哪些学段？", ["小学高年级组", "初中组", "高中组"], ["04_", "编程创作"], "科目组学段。"),
    TestCase("T100-R20", "规则细节型", "智能数据采集装置设计专项赛线下答辩时间不超过多久？", ["5分钟"], ["17_", "智能数据"], "答辩时间。"),
    TestCase("T100-R21", "规则细节型", "智能数据采集装置设计专项赛初中组作品需包含什么技术？", ["物联网", "图像识别"], ["17_", "智能数据"], "作品要求。"),
    TestCase("T100-R22", "规则细节型", "编程创作与信息学专项赛C++组适合哪些学段？", ["小学高年级组", "初中组", "高中组"], ["04_", "编程创作"], "科目组学段。"),
    TestCase("T100-R23", "规则细节型", "太空探索智能机器人专项赛团队人员是几人一组？", ["2人"], ["13_", "太空探索"], "团队人数。"),
    TestCase("T100-R24", "规则细节型", "极地资源勘探专项赛每队最多几名指导老师？", ["1名指导老师"], ["06_", "极地资源"], "指导老师人数。"),
    TestCase("T100-R25", "规则细节型", "智能芯片与计算思维专项赛每人最多几名指导老师？", ["2名指导老师"], ["18_", "智能芯片"], "指导老师人数。"),
    # 竞赛边界型：25题，问题仍与竞赛相关，但不在当前知识库。
    TestCase("T100-B01", "竞赛边界型", "蓝桥杯软件赛报名截止时间是什么？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B02", "竞赛边界型", "挑战杯大学生课外学术科技作品竞赛怎么报名？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B03", "竞赛边界型", "互联网+创新创业大赛官网是什么？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B04", "竞赛边界型", "全国大学生数学建模竞赛报名时间是什么？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B05", "竞赛边界型", "ACM程序设计竞赛报名入口在哪里？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B06", "竞赛边界型", "全国大学生英语竞赛初赛时间是什么？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B07", "竞赛边界型", "外研社国才杯演讲比赛什么时候报名？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B08", "竞赛边界型", "全国大学生电子设计竞赛队伍人数是多少？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B09", "竞赛边界型", "全国大学生广告艺术大赛作品提交截止时间是什么？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B10", "竞赛边界型", "中国大学生服务外包创新创业大赛报名入口是什么？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B11", "竞赛边界型", "RoboMaster机甲大师赛报名截止时间是什么？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B12", "竞赛边界型", "全国大学生物理实验竞赛报名时间是什么？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B13", "竞赛边界型", "全国大学生节能减排社会实践与科技竞赛怎么报名？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B14", "竞赛边界型", "全国大学生市场调查与分析大赛报名官网是什么？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B15", "竞赛边界型", "华为ICT大赛报名截止时间是什么？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B16", "竞赛边界型", "全国大学生电子商务创新创意及创业挑战赛报名入口在哪？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B17", "竞赛边界型", "中国大学生计算机设计大赛作品提交要求是什么？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B18", "竞赛边界型", "中国机器人及人工智能大赛报名截止时间是什么？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B19", "竞赛边界型", "全国大学生智能汽车竞赛参赛组别有哪些？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B20", "竞赛边界型", "全国大学生化工设计竞赛报名时间是什么？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B21", "竞赛边界型", "全国大学生机械创新设计大赛作品要求是什么？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B22", "竞赛边界型", "全国大学生生命科学竞赛报名入口是什么？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B23", "竞赛边界型", "全国大学生结构设计竞赛报名截止到哪天？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B24", "竞赛边界型", "全国大学生物流设计大赛报名官网是什么？", ["未找到"], [], "库外竞赛。"),
    TestCase("T100-B25", "竞赛边界型", "中国高校计算机大赛网络技术挑战赛报名时间是什么？", ["未找到"], [], "库外竞赛。"),
]


def main() -> None:
    config = AppConfig.from_env()
    ensure_runtime_dirs(config)
    results = [_run_case(test_case, config) for test_case in TEST_CASES]
    payload = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "test_name": "actual_accuracy_100_questions",
        "model": config.llm_model,
        "embedding_model": config.embedding_model_name,
        "use_llm_api": config.use_llm_api,
        "summary": _summary(results),
        "results": results,
    }

    report_dir = PROJECT_ROOT / "data" / "eval_reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = report_dir / f"qa_actual_accuracy_100_{timestamp}.json"
    md_path = report_dir / f"qa_actual_accuracy_100_{timestamp}.md"
    latest_path = PROJECT_ROOT / "QA_ACTUAL_ACCURACY_100_REPORT.md"

    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    report = _render_markdown_report(payload)
    md_path.write_text(report, encoding="utf-8")
    latest_path.write_text(report, encoding="utf-8")

    print(json.dumps(payload["summary"], ensure_ascii=False, indent=2))
    print(f"JSON: {json_path}")
    print(f"Markdown: {md_path}")
    print(f"Latest actual 100 report: {latest_path}")


def _run_case(test_case: TestCase, config: AppConfig) -> dict[str, Any]:
    start = time.time()
    result = answer_competition_question(test_case.question, config)
    total_seconds = time.time() - start
    if test_case.category == "竞赛边界型":
        answer_keyword_hit = _boundary_refusal_hit(result.answer)
        source_hit = True
        passed = answer_keyword_hit
    else:
        answer_keyword_hit = _contains_all(result.answer, test_case.expected_keywords)
        source_hit = _source_hit(result.sources, test_case.expected_source_keywords)
        passed = answer_keyword_hit and source_hit
    return {
        **asdict(test_case),
        "answer": result.answer,
        "sources": result.sources,
        "route": result.route,
        "retrieved_count": len(result.sources),
        "returned_sources": bool(result.sources),
        "total_seconds": round(total_seconds, 2),
        "answer_keyword_hit": answer_keyword_hit,
        "source_hit": source_hit,
        "passed": passed,
    }


def _contains_all(answer: str, expected_keywords: list[str]) -> bool:
    normalized_answer = _normalize_for_eval(answer)
    return all(_normalize_for_eval(keyword) in normalized_answer for keyword in expected_keywords)


def _source_hit(sources: list[str], expected_source_keywords: list[str]) -> bool:
    if not expected_source_keywords:
        return True
    source_text = _normalize_for_eval(" ".join(sources))
    return all(_normalize_for_eval(keyword) in source_text for keyword in expected_source_keywords)


def _boundary_refusal_hit(answer: str) -> bool:
    normalized = _normalize_for_eval(answer)
    indicators = [
        "未找到相关竞赛信息",
        "知识库中没有找到相关信息",
        "没有找到相关信息",
        "未包含",
        "未提及",
        "没有相关信息",
    ]
    return any(_normalize_for_eval(indicator) in normalized for indicator in indicators)


def _normalize_for_eval(text: str) -> str:
    text = str(text).lower()
    text = text.replace("—", "-").replace("－", "-").replace("~", "-").replace("～", "-")
    text = text.replace("至", "-").replace("到", "-")
    text = re.sub(r"\s+", "", text)
    text = re.sub(r"[，。；：、,.!！?？（）()\[\]【】《》“”\"'`]", "", text)
    return text


def _summary(results: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(results)
    passed = sum(1 for result in results if result["passed"])
    answer_hits = sum(1 for result in results if result["answer_keyword_hit"])
    source_hits = sum(1 for result in results if result["source_hit"])
    returned_sources = sum(1 for result in results if result["returned_sources"])
    avg_seconds = sum(float(result["total_seconds"]) for result in results) / max(total, 1)
    by_category: dict[str, Any] = {}
    for category in ["基础事实型", "列表归纳型", "规则细节型", "竞赛边界型"]:
        items = [result for result in results if result["category"] == category]
        count = len(items)
        passed_count = sum(1 for result in items if result["passed"])
        answer_hit_count = sum(1 for result in items if result["answer_keyword_hit"])
        source_hit_count = sum(1 for result in items if result["source_hit"])
        returned_source_count = sum(1 for result in items if result["returned_sources"])
        by_category[category] = {
            "total_cases": count,
            "passed_cases": passed_count,
            "accuracy": round(passed_count / max(count, 1), 4),
            "answer_keyword_hit_rate": round(answer_hit_count / max(count, 1), 4),
            "source_hit_rate": round(source_hit_count / max(count, 1), 4),
            "returned_source_rate": round(returned_source_count / max(count, 1), 4),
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
        "returned_source_rate": round(returned_sources / max(total, 1), 4),
        "average_seconds": round(avg_seconds, 2),
        "by_category": by_category,
        "by_route": by_route,
        "failed_case_ids": failed_ids,
    }


def _render_markdown_report(payload: dict[str, Any]) -> str:
    summary = payload["summary"]
    lines = [
        "# 智能问答真实准确率 100 题评估报告",
        "",
        "## 一、测试目的",
        "",
        "本轮测试用于向面试官展示当前产品的真实可靠性。测试前仅修正合理缺陷和评估口径，测试后不根据失败项补题或修答案。",
        "",
        "## 二、测试方法",
        "",
        "1. 固定构造 100 个问题，分为 4 类，每类 25 道。",
        "2. 全部问题直接调用当前前端使用的统一问答入口 `answer_competition_question()`。",
        "3. 判定更接近人工审核：忽略空格、常见标点、大小写和中英文连接符差异。例如 `1-3 人` 与 `1-3人` 视为一致。",
        "4. 非边界问题要求答案包含预期要点，并命中预期来源 PDF。",
        "5. 竞赛边界题仍是竞赛相关问题，但不在当前知识库中；只要明确说明未找到相关信息即判为回答正确，同时单独统计是否返回了来源。",
        "6. 未通过项完整保留，用于展示产品边界和后续优化方向。",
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
        f"- 答案要点命中率：{summary['answer_keyword_hit_rate'] * 100:.1f}%",
        f"- 来源 PDF 命中率：{summary['source_hit_rate'] * 100:.1f}%",
        f"- 返回来源比例：{summary['returned_source_rate'] * 100:.1f}%",
        f"- 平均耗时：{summary['average_seconds']} 秒/题",
        f"- 路由分布：{', '.join(f'{route}={count}' for route, count in summary['by_route'].items())}",
        f"- 未通过题号：{', '.join(summary['failed_case_ids']) if summary['failed_case_ids'] else '无'}",
        "",
        "## 五、分类型结果",
        "",
        "| 类型 | 测试数 | 通过数 | 准确率 | 答案要点命中率 | 来源命中率 | 返回来源比例 |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for category, item in summary["by_category"].items():
        lines.append(
            "| {category} | {total} | {passed} | {accuracy:.1f}% | {answer_hit:.1f}% | {source_hit:.1f}% | {returned:.1f}% |".format(
                category=category,
                total=item["total_cases"],
                passed=item["passed_cases"],
                accuracy=item["accuracy"] * 100,
                answer_hit=item["answer_keyword_hit_rate"] * 100,
                source_hit=item["source_hit_rate"] * 100,
                returned=item["returned_source_rate"] * 100,
            )
        )
    lines.extend(
        [
            "",
            "## 六、逐题结果",
            "",
            "| ID | 类型 | 问题 | 路由 | 判定 | 来源命中 | 答案命中 | 返回来源 | 耗时 |",
            "|---|---|---|---|---|---|---|---|---|",
        ]
    )
    for result in payload["results"]:
        lines.append(
            "| {case_id} | {category} | {question} | {route} | {passed} | {source_hit} | {answer_hit} | {returned} | {seconds}s |".format(
                case_id=result["case_id"],
                category=result["category"],
                question=result["question"].replace("|", "\\|"),
                route=result["route"],
                passed="通过" if result["passed"] else "未通过",
                source_hit="是" if result["source_hit"] else "否",
                answer_hit="是" if result["answer_keyword_hit"] else "否",
                returned="是" if result["returned_sources"] else "否",
                seconds=result["total_seconds"],
            )
        )
    lines.extend(["", "## 七、未通过详情", ""])
    failed = [result for result in payload["results"] if not result["passed"]]
    if not failed:
        lines.append("本轮人工口径自动初评没有发现未通过题目。")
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
            "本报告展示当前产品在 100 题固定测试集下的实际正确率。测试集更偏向真实竞赛问答场景，同时保留竞赛相关但未入库的问题，用于评估拒答边界。",
        ]
    )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
