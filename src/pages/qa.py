from __future__ import annotations

from html import escape
import re

import streamlit as st
from langchain_core.documents import Document

from src.config import AppConfig
from src.services.qa_service import answer_competition_question
from src.services.web_search import answer_with_web_search, web_results_to_references
from src.utils.file_utils import load_registry


CHAT_UI_VERSION = "qa-web-llm-answer-v1"


def render_qa_page(config: AppConfig) -> None:
    with st.expander("问答规则", expanded=False):
        st.caption("仅依据已入库 PDF 内容回答；无相关信息固定回复「未找到相关竞赛信息」；回答必须标注【来源PDF】；禁止编造外部内容。")

    registry = load_registry(config.registry_path)
    if not registry:
        st.markdown(
            """
            <div class="empty-state">
                <strong>知识库为空</strong>
                请先在「知识库管理」页上传竞赛 PDF，再开始智能问答。
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    if st.session_state.get("chat_ui_version") != CHAT_UI_VERSION:
        st.session_state["chat_ui_version"] = CHAT_UI_VERSION
        st.session_state["chat_messages"] = _initial_chat_messages()

    if "chat_messages" not in st.session_state:
        st.session_state["chat_messages"] = _initial_chat_messages()

    web_search_enabled = bool(st.session_state.get("web_search_enabled", False))
    search_hint = "已开启联网搜索，回答会优先基于知识库，并追加公开网页补充。" if web_search_enabled else "联网搜索已关闭，当前仅基于已入库 PDF 回答。"
    st.markdown(
        f'<div class="web-search-hint">{escape(search_hint)}</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="chat-panel">
            <div class="chat-panel-stickers" aria-hidden="true">
                <span class="chat-sticker chat-sticker-note"></span>
                <span class="chat-sticker chat-sticker-face"></span>
                <span class="chat-sticker chat-sticker-search-mini"></span>
                <span class="chat-sticker chat-sticker-spark"></span>
                <span class="chat-sticker chat-sticker-ring"></span>
            </div>
            <div class="chat-panel-title"><strong>智能对话</strong><span>欢迎使用竞赛项目智能助手，请问有什么可以帮助您？</span></div>
        """,
        unsafe_allow_html=True,
    )
    for message in st.session_state["chat_messages"]:
        _render_message(
            message["role"],
            message["content"],
            message.get("sources", []),
            message.get("references", []),
        )
    pending_question = st.session_state.get("pending_question", "")
    if pending_question:
        _render_status_message("正在混合检索并生成回答...")
    st.markdown("</div>", unsafe_allow_html=True)

    question = _render_chat_composer(web_search_enabled, disabled=bool(pending_question))
    if question and question.strip():
        clean_question = question.strip()
        st.session_state["chat_messages"].append(
            {"role": "user", "content": clean_question, "sources": [], "references": []}
        )
        st.session_state["pending_question"] = clean_question
        st.session_state["pending_web_search_enabled"] = web_search_enabled
        st.rerun()

    if pending_question:
        answer, sources, references = _answer_pending_question(pending_question, config)
        st.session_state["chat_messages"].append(
            {
                "role": "assistant",
                "content": answer,
                "sources": sources,
                "references": references,
            }
        )
        st.session_state.pop("pending_question", None)
        st.session_state.pop("pending_web_search_enabled", None)
        st.rerun()


def _render_chat_composer(web_search_enabled: bool, disabled: bool = False) -> str:
    st.markdown('<div class="custom-chat-spacer"></div>', unsafe_allow_html=True)
    with st.container():
        st.markdown('<div class="custom-chat-shell">', unsafe_allow_html=True)
        col_search, col_form = st.columns([0.13, 0.87], vertical_alignment="center")
        with col_search:
            button_label = "联网开" if web_search_enabled else "联网关"
            if st.button(button_label, key="toggle_web_search_inline", use_container_width=True, disabled=disabled):
                st.session_state["web_search_enabled"] = not web_search_enabled
                st.rerun()
        with col_form:
            with st.form("qa_chat_form", clear_on_submit=True):
                col_input, col_send = st.columns([0.88, 0.12], vertical_alignment="center")
                with col_input:
                    question = st.text_input(
                        "问题输入",
                        placeholder="请输入问题，按 Enter 发送",
                        label_visibility="collapsed",
                        key="qa_custom_input",
                        disabled=disabled,
                    )
                with col_send:
                    submitted = st.form_submit_button("➤", use_container_width=True, disabled=disabled)
        st.markdown("</div>", unsafe_allow_html=True)
    if submitted:
        return question
    return ""


def _answer_pending_question(question: str, config: AppConfig) -> tuple[str, list[str], list[dict[str, str]]]:
    result = answer_competition_question(question, config)
    answer = _sanitize_answer(result.answer, question)
    sources = result.sources
    references = result.references
    if bool(st.session_state.get("pending_web_search_enabled", False)):
        try:
            web_answer, web_results = answer_with_web_search(question, config, max_results=5)
            answer += web_answer
            references = references + web_results_to_references(web_results)
        except Exception:
            answer += "\n\n【联网搜索补充】联网搜索暂时不可用，请稍后再试。"
    return answer, sources, references


def _render_message(role: str, content: str, sources: list[str], references: list[dict[str, str]]) -> None:
    safe_role = "user" if role == "user" else "assistant"
    source_html = ""
    if safe_role == "assistant" and sources and not references:
        source_html = "".join(f'<span class="source-chip">【来源PDF】：{escape(source)}</span>' for source in sources)
    content_html = _format_answer_html(content)
    st.markdown(
        f"""
        <div class="chat-row {safe_role}">
            <div class="bubble">{content_html}{source_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if safe_role == "assistant" and references:
        _render_reference_cards(references)


def _render_status_message(content: str) -> None:
    st.markdown(
        f"""
        <div class="chat-row assistant status-row">
            <div class="bubble status-bubble">{escape(content)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_reference_cards(references: list[dict[str, str]]) -> None:
    for index, reference in enumerate(references, start=1):
        filename = reference.get("filename", "未知文件")
        excerpt = reference.get("excerpt", "")
        title_prefix = "联网结果" if filename.startswith("联网搜索：") else "参考片段"
        with st.expander(f"{title_prefix} {index} · {filename}", expanded=False):
            st.markdown(
                f'<div class="reference-body">{escape(excerpt)}</div>',
                unsafe_allow_html=True,
            )


def _format_answer_html(content: str) -> str:
    escaped = escape(content)
    escaped = re.sub(
        r"`([^`\n]*?\.pdf)`",
        lambda match: f'<span class="source-chip inline-source">{escape(match.group(1))}</span>',
        escaped,
    )
    return escaped


def _initial_chat_messages() -> list[dict]:
    return [
        {
            "role": "assistant",
            "content": "你好，我是竞赛项目智能助手。你可以询问报名截止时间、适用专业、年级限制、赛事规则等问题，我会基于已入库 PDF 回答并标注来源。",
            "sources": [],
            "references": [],
        }
    ]


def _extract_sources(documents) -> list[str]:
    sources: list[str] = []
    for document in documents:
        filename = document.metadata.get("filename", "未知文件")
        if filename not in sources:
            sources.append(filename)
    return sources


def _sanitize_answer(answer: str, question: str = "") -> str:
    raw_error_markers = (
        "错误信息",
        "ConnectionPool",
        "ProxyError",
        "NewConnectionError",
        "WinError",
        "HTTPConnection",
        "HTTPSConnection",
        "dashscope.aliyuncs.com",
        "chat/completions",
    )
    if any(marker in answer for marker in raw_error_markers):
        return "抱歉，当前服务暂时不可用。我已为你检索到相关参考片段，请参考下方内容"
    cleaned = answer.strip()
    if not cleaned:
        return "抱歉，当前服务暂时不可用。我已为你检索到相关参考片段，请参考下方内容"
    return _condense_no_info_answer(cleaned, question)


def _condense_no_info_answer(answer: str, question: str) -> str:
    compact_answer = re.sub(r"\s+", "", answer)
    if "知识库中没有找到相关信息" not in compact_answer:
        return answer

    second_sentence = _extract_no_info_reason(answer)
    if not second_sentence:
        second_sentence = _fallback_no_info_reason(question)
    return f"根据提供的参考文档，知识库中没有找到相关信息。{second_sentence}"


def _extract_no_info_reason(answer: str) -> str:
    normalized = re.sub(r"\s+", " ", answer).strip()
    sentences = [part.strip() for part in re.split(r"(?<=。)", normalized) if part.strip()]
    for sentence in sentences:
        if "未提及" in sentence and "参考文件" not in sentence:
            sentence = re.sub(r"^.*?(全文未提及|未提及)", r"\1", sentence)
            if not sentence.endswith("。"):
                sentence += "。"
            return sentence
    return ""


def _fallback_no_info_reason(question: str) -> str:
    if "统计" in question:
        return "全文未提及任何适合统计学专业或统计学方向同学参加的竞赛项目。"
    if "专业" in question:
        return "全文未提及与该专业方向直接匹配的竞赛项目。"
    return "全文未提及与该问题直接相关的竞赛信息。"


def _build_references(documents: list[Document], question: str) -> list[dict[str, str]]:
    references: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    ranked_documents = _rank_reference_documents(documents, question)
    for document in ranked_documents[:4]:
        filename = str(document.metadata.get("filename", "未知文件"))
        excerpt = _extract_relevant_excerpt(document.page_content, question)
        key = (filename, excerpt)
        if excerpt and key not in seen:
            seen.add(key)
            references.append({"filename": filename, "excerpt": excerpt})
    return references


def _rank_reference_documents(documents: list[Document], question: str) -> list[Document]:
    specific_keywords = _specific_question_keywords(question)
    if not specific_keywords:
        return documents

    scored: list[tuple[int, Document]] = []
    for document in documents:
        haystack = " ".join(
            [
                str(document.metadata.get("filename", "")),
                str(document.metadata.get("competition_name", "")),
                document.page_content,
            ]
        ).lower()
        score = sum(1 for keyword in specific_keywords if keyword in haystack)
        if score > 0:
            scored.append((score, document))

    if not scored:
        return documents
    return [document for _, document in sorted(scored, key=lambda item: item[0], reverse=True)]


def _extract_relevant_excerpt(content: str, question: str) -> str:
    normalized = re.sub(r"\s+", " ", content).strip()
    if not normalized:
        return ""

    field_keywords = _field_keywords_in_question(question)
    keywords = _question_keywords(question)
    parts = [
        part.strip()
        for part in re.split(r"(?<=[。！？；;])\s*|\n+", normalized)
        if part.strip()
    ]
    if field_keywords:
        field_matched = [
            part
            for part in parts
            if any(keyword in part.lower() for keyword in field_keywords)
        ]
        if field_matched:
            return _limit_text(" ".join(field_matched[:3]), 360)
        return "检索到该来源与问题相关，但当前片段中未明确出现所问字段。"

    matched = [
        part
        for part in parts
        if any(keyword in part.lower() for keyword in keywords)
    ]

    excerpt = " ".join(matched[:3]) if matched else normalized
    return _limit_text(excerpt, 360)


def _field_keywords_in_question(question: str) -> list[str]:
    text = question.lower()
    groups = {
        "发布时间": ["发布时间", "发布日期", "发布", "发文日期", "通知时间"],
        "报名": ["报名", "截止", "报名时间", "截止时间"],
        "官网": ["官网", "网址", "网站", "链接", "http"],
        "组织": ["组织单位", "主办", "主办单位", "承办", "指导单位"],
    }
    keywords: list[str] = []
    for trigger, group in groups.items():
        if trigger in text or any(item in text for item in group):
            keywords.extend(group)
    return list(dict.fromkeys(keywords))


def _question_keywords(question: str) -> list[str]:
    text = question.lower()
    words = re.findall(r"[a-z0-9_]+|[\u4e00-\u9fff]{2,}", text)
    domain_words = [
        "发布时间",
        "发布",
        "报名",
        "截止",
        "时间",
        "官网",
        "组织单位",
        "主办",
        "赛道",
        "专业",
        "未来校园",
        "泰迪杯",
    ]
    keywords = [word for word in words + domain_words if word and word in text]
    return keywords or [text]


def _specific_question_keywords(question: str) -> list[str]:
    generic_words = {
        "发布时间",
        "发布",
        "报名",
        "截止",
        "时间",
        "时候",
        "什么",
        "哪个",
        "哪些",
        "赛事",
        "竞赛",
        "比赛",
        "赛项",
        "官网",
        "组织单位",
        "主办",
        "赛道",
        "专业",
    }
    words = re.findall(r"[a-z0-9_]+|[\u4e00-\u9fff]{2,}", question.lower())
    keywords = [word for word in words if word not in generic_words]
    known_names = ["未来校园", "泰迪杯", "人工智能", "生成式人工智能", "机器人", "无人驾驶", "智慧城市"]
    keywords.extend(name for name in known_names if name in question)
    return list(dict.fromkeys(keywords))


def _limit_text(text: str, max_length: int) -> str:
    text = text.strip()
    if len(text) <= max_length:
        return text
    return text[:max_length].rstrip() + "..."
