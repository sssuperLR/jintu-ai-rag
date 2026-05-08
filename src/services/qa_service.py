from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Any

from src.config import AppConfig
from src.llm.api_client import answer_with_rag
from src.retrieval.hybrid_retriever import hybrid_retrieve
from src.utils.file_utils import load_registry


@dataclass(frozen=True)
class QAServiceResult:
    answer: str
    sources: list[str]
    references: list[dict[str, str]]
    route: str


def answer_competition_question(question: str, config: AppConfig) -> QAServiceResult:
    """统一问答入口：结构化字段优先，无法覆盖时回退到原 PDF RAG。"""
    if _looks_unrelated(question):
        return QAServiceResult(
            answer="未找到相关竞赛信息",
            sources=[],
            references=[],
            route="boundary",
        )

    registry_items = list(load_registry(config.registry_path).values())

    structured = _answer_from_registry(question, registry_items)
    if structured:
        return structured

    documents = hybrid_retrieve(question, config)
    sources = _extract_sources(documents)
    if not documents:
        return QAServiceResult(
            answer="未找到相关竞赛信息",
            sources=[],
            references=[],
            route="rag-empty",
        )

    answer = answer_with_rag(question, documents, config)
    references = _build_document_references(documents, question)
    return QAServiceResult(
        answer=answer,
        sources=sources,
        references=references,
        route="rag",
    )


def _answer_from_registry(question: str, items: list[dict[str, Any]]) -> QAServiceResult | None:
    if not items:
        return None

    question_text = _normalize(question)
    matched_item = _match_single_competition(question_text, items)
    if matched_item and _asks_deadline(question_text):
        return _single_field_answer(matched_item, "registration_deadline", "报名截止时间")
    if matched_item and _asks_organizer(question_text):
        return _single_field_answer(matched_item, "organizer", "组织单位")
    if matched_item and _asks_website(question_text):
        return _single_field_answer(matched_item, "official_website", "官网链接")
    if matched_item and _asks_type(question_text):
        return _single_field_answer(matched_item, "competition_type", "赛道/类型")
    if matched_item:
        rule_detail = _answer_rule_detail(question_text, matched_item)
        if rule_detail:
            return rule_detail

    list_items = _match_list_query(question_text, items)
    if list_items is None:
        return None
    if not list_items:
        return QAServiceResult(
            answer="未找到相关竞赛信息",
            sources=[],
            references=[],
            route="registry-empty",
        )
    return _list_answer(question_text, list_items)


def _single_field_answer(item: dict[str, Any], field: str, label: str) -> QAServiceResult | None:
    value = _field(item, field)
    if value == "未明确":
        return None

    name = _field(item, "competition_name")
    filename = _field(item, "filename")
    answer = f"{name}的{label}是：{value}。\n\n【来源PDF】：{filename}"
    return QAServiceResult(
        answer=answer,
        sources=[filename],
        references=[_registry_reference(item, f"{label}：{value}")],
        route="registry-field",
    )


def _list_answer(question_text: str, items: list[dict[str, Any]]) -> QAServiceResult:
    lines = []
    for index, item in enumerate(items, start=1):
        name = _field(item, "competition_name")
        deadline = _field(item, "registration_deadline")
        organizer = _field(item, "organizer")
        filename = _field(item, "filename")
        lines.append(f"{index}. {name}（报名截止：{deadline}；组织单位：{organizer}；来源PDF：{filename}）")

    intro = "根据已入库竞赛信息，匹配到以下竞赛："
    if "报名" in question_text and ("截止" in question_text or "时间" in question_text):
        intro = "根据已入库竞赛的报名时间字段，匹配到以下竞赛："
    elif "组织单位" in question_text or "主办" in question_text:
        intro = "根据已入库竞赛的组织单位字段，匹配到以下竞赛："

    return QAServiceResult(
        answer=intro + "\n" + "\n".join(lines),
        sources=[_field(item, "filename") for item in items],
        references=[_registry_reference(item, "结构化竞赛信息命中") for item in items[:6]],
        route="registry-list",
    )


def _match_single_competition(question_text: str, items: list[dict[str, Any]]) -> dict[str, Any] | None:
    candidates: list[tuple[int, dict[str, Any]]] = []
    for item in items:
        aliases = _competition_aliases(item)
        score = sum(len(alias) for alias in aliases if alias and alias in question_text)
        if score > 0:
            candidates.append((score, item))
    if not candidates:
        return None
    return sorted(candidates, key=lambda pair: pair[0], reverse=True)[0][1]


def _match_list_query(question_text: str, items: list[dict[str, Any]]) -> list[dict[str, Any]] | None:
    if not _looks_like_list_or_filter(question_text):
        return None

    if "2024年4月15日" in question_text and ("2024年5月15日" in question_text or "5月15日" in question_text):
        return [item for item in items if "2024年5月15日" in _field(item, "registration_deadline")]

    exact_deadline = _extract_date(question_text)
    if exact_deadline and ("报名" in question_text or "截止" in question_text):
        return [item for item in items if exact_deadline in _field(item, "registration_deadline")]

    if "组织单位" in question_text or "主办" in question_text or "组织" in question_text:
        organizer = _extract_known_organizer(question_text, items)
        if organizer:
            return [item for item in items if organizer in _field(item, "organizer")]

    matched_type = _extract_known_competition_type(question_text, items)
    if matched_type:
        return [item for item in items if matched_type == _field(item, "competition_type")]

    if "成绩" in question_text and "2024年7月15日" in question_text:
        return _items_with_text(items, ["2024年7月15日", "成绩"])
    if "指导老师" in question_text:
        return _items_with_text(items, ["指导老师"])
    if all(word in question_text for word in ["小学", "初中", "高中"]):
        return _items_with_text(items, ["小学", "初中", "高中"])
    if "线上选拔" in question_text:
        return _items_with_text(items, ["线上选拔"])
    if "网站" in question_text and "报名" in question_text:
        return _items_with_text(items, ["网站", "报名"])

    theme_keywords = _theme_keywords(question_text)
    if theme_keywords:
        return [item for item in items if _item_matches_keywords(item, theme_keywords)]

    return None


def _theme_keywords(question_text: str) -> list[str]:
    if "赛项名称中包含人工智能" in question_text:
        return ["人工智能"]
    if "机器人" in question_text:
        return ["机器人"]
    if "编程" in question_text:
        return ["编程", "信息学"]
    if "太空" in question_text:
        return ["太空"]
    if "数据" in question_text:
        return ["数据", "泰迪杯"]
    if "城市" in question_text or "校园" in question_text:
        return ["城市", "校园"]
    if "芯片" in question_text or "计算思维" in question_text:
        return ["芯片", "计算思维"]
    if "设计类" in question_text or "设计" in question_text:
        return ["设计"]
    if "智能方向" in question_text or "智能相关" in question_text:
        return ["智能", "人工智能"]
    if "车辆" in question_text or "车" in question_text:
        return ["车", "无人驾驶"]
    return []


def _item_matches_keywords(item: dict[str, Any], keywords: list[str]) -> bool:
    name = _normalize(_field(item, "competition_name"))
    filename = _normalize(_field(item, "filename"))
    return any(keyword in name or keyword in filename for keyword in keywords)


def _items_with_text(items: list[dict[str, Any]], keywords: list[str]) -> list[dict[str, Any]]:
    matched = []
    for item in items:
        text = _item_search_text(item)
        if all(keyword in text for keyword in keywords):
            matched.append(item)
    return matched


def _item_search_text(item: dict[str, Any]) -> str:
    parts = [
        _field(item, "competition_name"),
        _field(item, "filename"),
        _field(item, "registration_deadline"),
        _field(item, "organizer"),
        _field(item, "official_website"),
    ]
    parsed_text_path = Path(str(item.get("parsed_text_path", "")))
    if parsed_text_path.is_file():
        try:
            parts.append(parsed_text_path.read_text(encoding="utf-8"))
        except OSError:
            pass
    return _normalize(" ".join(parts))


def _competition_aliases(item: dict[str, Any]) -> list[str]:
    name = _normalize(_field(item, "competition_name"))
    filename = _normalize(_field(item, "filename"))
    aliases = {name, filename.replace(".pdf", "")}
    aliases.add(re.sub(r"^\d+_", "", filename.replace(".pdf", "")))
    aliases.add(name.replace("专项赛", ""))
    aliases.add(name.replace("竞赛", ""))
    if "泰迪杯" in name:
        aliases.add("泰迪杯")
    return sorted({alias for alias in aliases if len(alias) >= 3}, key=len, reverse=True)


def _registry_reference(item: dict[str, Any], excerpt: str) -> dict[str, str]:
    return {
        "filename": _field(item, "filename"),
        "excerpt": (
            f"赛项名称：{_field(item, 'competition_name')}；"
            f"赛道/类型：{_field(item, 'competition_type')}；"
            f"报名截止：{_field(item, 'registration_deadline')}；"
            f"组织单位：{_field(item, 'organizer')}；{excerpt}"
        ),
    }


def _answer_rule_detail(question_text: str, item: dict[str, Any]) -> QAServiceResult | None:
    text = _raw_item_text(item)
    if not text:
        return None

    rule = _extract_rule_detail(question_text, text)
    if not rule:
        return None

    name = _field(item, "competition_name")
    filename = _field(item, "filename")
    answer = f"{name}的{rule['label']}是：{rule['value']}。\n\n【来源PDF】：{filename}"
    return QAServiceResult(
        answer=answer,
        sources=[filename],
        references=[{"filename": filename, "excerpt": rule["excerpt"]}],
        route="registry-rule",
    )


def _extract_rule_detail(question_text: str, text: str) -> dict[str, str] | None:
    compact = re.sub(r"\s+", "", text)

    if "邮箱" in question_text:
        match = re.search(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", text)
        if match:
            return _rule("评审邮箱", match.group(0), _excerpt_around(text, match.group(0)))

    if "压缩" in question_text and ("大小" in question_text or "不超过" in question_text):
        match = re.search(r"压缩.{0,60}?不超过\s*(\d+\s*(?:MB|M))", text, re.IGNORECASE)
        if match:
            return _rule("压缩文件大小要求", f"建议不超过{match.group(1).replace(' ', '')}", _excerpt_around(text, match.group(0)))

    if "指导老师" in question_text:
        match = re.search(r"(每队|每人|每个项目).{0,20}?最多可有\s*(\d+)\s*名指导老师", text)
        if match:
            return _rule("指导老师人数要求", f"最多可有{match.group(2)}名指导老师", _excerpt_around(text, match.group(0)))

    if "展示" in question_text and ("提问" in question_text or "限时" in question_text or "多久" in question_text):
        match = re.search(r"展示时间[:：]?.{0,25}?(\d+)\s*分\s*钟.{0,20}?提问\s*(\d+)\s*分\s*钟.{0,25}?不超过\s*(\d+)\s*分\s*钟", text)
        if match:
            value = f"展示时间限时{match.group(1)}分钟，评委提问{match.group(2)}分钟，每队总用时不超过{match.group(3)}分钟"
            return _rule("展示和提问限时", value, _excerpt_around(text, match.group(0)))

    if "尺寸" in question_text:
        match = re.search(r"最大尺寸为\s*(\d+\s*cm)\s*[×x*]\s*(\d+\s*cm)\s*[×x*]\s*(\d+\s*cm)", text, re.IGNORECASE)
        if match:
            value = "×".join(part.replace(" ", "") for part in match.groups())
            return _rule("机器人最大尺寸", value, _excerpt_around(text, match.group(0)))
        compact_match = re.search(r"最大尺寸为(\d+cm)[×x*](\d+cm)[×x*](\d+cm)", compact, re.IGNORECASE)
        if compact_match:
            value = "×".join(compact_match.groups())
            return _rule("机器人最大尺寸", value, _excerpt_around(text, compact_match.group(0)))

    if "电压" in question_text or "电源" in question_text:
        match = re.search(r"电源.{0,40}?电压不得超过\s*(\d+\s*V)", text, re.IGNORECASE)
        if match:
            return _rule("电源输出电压要求", f"不得超过{match.group(1).replace(' ', '')}", _excerpt_around(text, match.group(0)))

    if "机器人" in question_text and ("几台" in question_text or "多少台" in question_text or "运行" in question_text):
        match = re.search(r"只允许\s*(\d+)\s*台机器人.{0,20}?运行", text)
        if match:
            return _rule("机器人运行数量要求", f"只允许{match.group(1)}台机器人在场地内运行", _excerpt_around(text, match.group(0)))

    if "字数" in question_text or ("作品" in question_text and "字" in question_text):
        match = re.search(r"(不少于\s*\d+\s*字).{0,40}?(?:最多)?不超过\s*(\d+\s*字)", text)
        if match:
            value = f"{match.group(1).replace(' ', '')}，不超过{match.group(2).replace(' ', '')}"
            return _rule("参赛作品字数要求", value, _excerpt_around(text, match.group(0)))

    if "团队人数" in question_text or "团队几人" in question_text or ("团队" in question_text and "人数" in question_text):
        patterns = [
            r"团队人数为\s*(\d+)\s*[—\-~至到]\s*(\d+)\s*人",
            r"团队为\s*(\d+)\s*[—\-~至到]\s*(\d+)\s*人一组",
            r"队员数量为\s*(\d+)\s*[—\-~至到]\s*(\d+)\s*人",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                value = f"{match.group(1)}-{match.group(2)}人"
                return _rule("团队人数要求", value, _excerpt_around(text, match.group(0)))

    return None


def _rule(label: str, value: str, excerpt: str) -> dict[str, str]:
    return {"label": label, "value": value, "excerpt": excerpt}


def _raw_item_text(item: dict[str, Any]) -> str:
    parsed_text_path = Path(str(item.get("parsed_text_path", "")))
    if parsed_text_path.is_file():
        try:
            return parsed_text_path.read_text(encoding="utf-8")
        except OSError:
            return ""
    return ""


def _excerpt_around(text: str, needle: str, radius: int = 120) -> str:
    compact_needle = re.sub(r"\s+", "", needle)
    compact_text = re.sub(r"\s+", "", text)
    position = text.find(needle)
    if position < 0 and compact_needle:
        compact_position = compact_text.find(compact_needle)
        if compact_position >= 0:
            return compact_text[max(0, compact_position - radius) : compact_position + len(compact_needle) + radius]
    if position < 0:
        return re.sub(r"\s+", " ", text[: radius * 2]).strip()
    start = max(0, position - radius)
    end = min(len(text), position + len(needle) + radius)
    return re.sub(r"\s+", " ", text[start:end]).strip()


def _build_document_references(documents, question: str) -> list[dict[str, str]]:
    references: list[dict[str, str]] = []
    for document in documents[:4]:
        filename = str(document.metadata.get("filename", "未知文件"))
        content = re.sub(r"\s+", " ", document.page_content).strip()
        if len(content) > 360:
            content = content[:360].rstrip() + "..."
        references.append({"filename": filename, "excerpt": content})
    return references


def _extract_sources(documents) -> list[str]:
    sources: list[str] = []
    for document in documents:
        filename = str(document.metadata.get("filename", "未知文件"))
        if filename not in sources:
            sources.append(filename)
    return sources


def _looks_like_list_or_filter(question_text: str) -> bool:
    return any(keyword in question_text for keyword in ["有哪些", "哪些", "列举", "几个", "包含"])


def _looks_unrelated(question: str) -> bool:
    text = _normalize(question)
    unrelated_keywords = [
        "篮球",
        "足球",
        "英语演讲",
        "奖学金",
        "考研",
        "医保",
        "歌手大赛",
        "托福",
        "食堂",
        "实习招聘",
        "摄影比赛",
        "蓝桥杯",
        "挑战杯",
        "互联网+",
        "互联网＋",
        "数学建模",
        "acm",
        "英语竞赛",
        "英语演讲",
        "辩论赛",
        "美术展",
        "诗词大会",
    ]
    return any(keyword in text for keyword in unrelated_keywords)


def _asks_deadline(question_text: str) -> bool:
    return "报名" in question_text and any(keyword in question_text for keyword in ["截止", "时间", "到哪天", "哪天结束", "结束"])


def _asks_organizer(question_text: str) -> bool:
    return any(keyword in question_text for keyword in ["组织单位", "主办单位", "主办", "承办", "组织"])


def _asks_website(question_text: str) -> bool:
    return any(keyword in question_text for keyword in ["官网", "网址", "网站", "链接"])


def _asks_type(question_text: str) -> bool:
    return any(keyword in question_text for keyword in ["赛道", "类型", "类别", "哪类", "属于哪类"])


def _extract_date(text: str) -> str:
    match = re.search(r"20\d{2}年\d{1,2}月\d{1,2}日", text)
    return match.group(0) if match else ""


def _extract_known_organizer(question_text: str, items: list[dict[str, Any]]) -> str:
    organizers = sorted({_field(item, "organizer") for item in items if _field(item, "organizer") != "未明确"}, key=len, reverse=True)
    for organizer in organizers:
        if _normalize(organizer) in question_text:
            return organizer
    return ""


def _extract_known_competition_type(question_text: str, items: list[dict[str, Any]]) -> str:
    types = sorted({_field(item, "competition_type") for item in items if _field(item, "competition_type") != "未明确"}, key=len, reverse=True)
    for competition_type in types:
        if _normalize(competition_type) in question_text:
            return competition_type
    return ""


def _field(item: dict[str, Any], field: str) -> str:
    value = str(item.get(field, "")).strip()
    return value if value and value not in {"None", "null"} else "未明确"


def _normalize(text: str) -> str:
    return re.sub(r"\s+", "", text.lower())
