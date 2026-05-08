from __future__ import annotations

import requests
from langchain_core.documents import Document

from src.config import AppConfig
from src.prompts import RAG_SYSTEM_PROMPT, RAG_USER_TEMPLATE


def answer_with_rag(question: str, documents: list[Document], config: AppConfig) -> str:
    """统一问答入口：API 开启时调用大模型，否则使用保守抽取式答案。"""
    if not documents:
        return "知识库中没有找到相关信息。"

    context = format_context(documents)
    if config.use_llm_api and config.llm_api_key:
        try:
            return _call_openai_compatible_chat(question, context, config)
        except Exception:
            return (
                "抱歉，当前服务暂时不可用。"
                "我已为你检索到相关参考片段，请参考下方内容"
            )

    return _extractive_answer(context)


def format_context(documents: list[Document]) -> str:
    blocks: list[str] = []
    for index, document in enumerate(documents, start=1):
        filename = document.metadata.get("filename", "未知文件")
        chunk_index = document.metadata.get("chunk_index", "未知片段")
        blocks.append(
            f"[{index}] 来源文件：{filename}；片段：{chunk_index}\n"
            f"{document.page_content}"
        )
    return "\n\n".join(blocks)


def _call_openai_compatible_chat(question: str, context: str, config: AppConfig) -> str:
    """调用 DeepSeek/通义千问/Kimi 等 OpenAI 兼容 Chat Completions API。"""
    endpoint = config.llm_api_base.rstrip("/") + "/chat/completions"
    payload = {
        "model": config.llm_model,
        "temperature": config.llm_temperature,
        "messages": [
            {"role": "system", "content": RAG_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": RAG_USER_TEMPLATE.format(question=question, context=context),
            },
        ],
    }
    session = requests.Session()
    session.trust_env = False
    response = session.post(
        endpoint,
        headers={
            "Authorization": f"Bearer {config.llm_api_key}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=config.llm_timeout_seconds,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"].strip()


def _extractive_answer(context: str) -> str:
    """无外部大模型时的本地兜底：只展示检索依据，不生成未验证结论。"""
    del context
    return "我已为你检索到相关参考片段，请参考下方内容"
