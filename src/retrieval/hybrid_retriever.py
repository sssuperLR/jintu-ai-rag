from __future__ import annotations

import re
from typing import Iterable

import requests
from langchain_core.documents import Document
from rank_bm25 import BM25Okapi

from src.config import AppConfig
from src.vectorstore.chroma_store import get_all_documents, get_vectorstore


def hybrid_retrieve(question: str, config: AppConfig) -> list[Document]:
    """向量语义检索 + BM25 关键词检索，多路召回后去重合并。"""
    vector_docs = _vector_search(question, config)
    bm25_docs = _bm25_search(question, config)
    merged = _merge_documents(vector_docs, bm25_docs)

    if config.use_rerank_api and config.rerank_api_url:
        merged = _rerank_documents(question, merged, config)

    return merged[: config.final_top_k]


def _vector_search(question: str, config: AppConfig) -> list[Document]:
    vectorstore = get_vectorstore(config)
    if config.embedding_model_name.lower() in {"local-hash", "local_hash"}:
        documents = vectorstore.similarity_search(question, k=config.vector_top_k)
        for document in documents:
            document.metadata["vector_score"] = "local-hash"
        return documents

    scored_docs = vectorstore.similarity_search_with_relevance_scores(question, k=config.vector_top_k)
    filtered_docs: list[Document] = []

    for document, score in scored_docs:
        document.metadata["vector_score"] = round(float(score), 4)
        if score >= config.min_relevance_score:
            filtered_docs.append(document)

    return filtered_docs


def _bm25_search(question: str, config: AppConfig) -> list[Document]:
    documents = get_all_documents(config)
    if not documents:
        return []

    tokenized_corpus = [_tokenize(document.page_content) for document in documents]
    tokenized_query = _tokenize(question)
    if not tokenized_query:
        return []

    bm25 = BM25Okapi(tokenized_corpus)
    scores = bm25.get_scores(tokenized_query)
    ranked_indexes = sorted(range(len(scores)), key=lambda index: scores[index], reverse=True)

    results: list[Document] = []
    for index in ranked_indexes[: config.bm25_top_k]:
        if scores[index] <= 0:
            continue
        document = documents[index]
        document.metadata["bm25_score"] = round(float(scores[index]), 4)
        results.append(document)
    return results


def _tokenize(text: str) -> list[str]:
    """轻量中文关键词切分：中文按字粒度，英文和数字按词粒度。"""
    tokens = re.findall(r"[\u4e00-\u9fff]|[A-Za-z0-9_]+", text.lower())
    stopwords = {"的", "了", "和", "与", "及", "在", "是", "有", "为", "对", "请", "吗"}
    return [token for token in tokens if token not in stopwords]


def _merge_documents(*groups: Iterable[Document]) -> list[Document]:
    seen: set[str] = set()
    merged: list[Document] = []

    for group in groups:
        for document in group:
            key = f"{document.metadata.get('file_id')}::{document.metadata.get('chunk_index')}"
            if key in seen:
                continue
            seen.add(key)
            merged.append(document)
    return merged


def _rerank_documents(question: str, documents: list[Document], config: AppConfig) -> list[Document]:
    """预留 Rerank API 接入位置。接口异常时保留原排序，避免影响主流程。"""
    try:
        response = requests.post(
            config.rerank_api_url,
            headers={"Authorization": f"Bearer {config.rerank_api_key}"},
            json={
                "query": question,
                "documents": [document.page_content for document in documents],
            },
            timeout=30,
        )
        response.raise_for_status()
        indexes = response.json().get("indexes", [])
        reranked = [documents[index] for index in indexes if isinstance(index, int) and index < len(documents)]
        return reranked or documents
    except requests.RequestException:
        return documents
