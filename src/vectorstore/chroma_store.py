from __future__ import annotations

from functools import lru_cache

from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.embeddings import Embeddings
from langchain_core.documents import Document

from src.config import AppConfig
from src.vectorstore.local_embeddings import LocalHashEmbeddings


COLLECTION_NAME = "competition_pdf_knowledge_base"


@lru_cache(maxsize=2)
def get_embeddings(config: AppConfig) -> Embeddings:
    """创建中文 Embedding 模型。normalize_embeddings 有利于余弦相似度稳定。"""
    if config.embedding_model_name.lower() in {"local-hash", "local_hash"}:
        return LocalHashEmbeddings()

    return HuggingFaceEmbeddings(
        model_name=config.embedding_model_name,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )


@lru_cache(maxsize=2)
def get_vectorstore(config: AppConfig) -> Chroma:
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=get_embeddings(config),
        persist_directory=str(config.chroma_dir),
    )


def add_documents_for_file(config: AppConfig, file_id: str, documents: list[Document]) -> int:
    """先删除同 file_id 的旧块再写入新块，实现单 PDF 更新而非全量重建。"""
    vectorstore = get_vectorstore(config)
    delete_documents_by_file_id(config, file_id)
    ids = [f"{file_id}_{document.metadata['chunk_index']}" for document in documents]
    vectorstore.add_documents(documents=documents, ids=ids)
    return len(documents)


def delete_documents_by_file_id(config: AppConfig, file_id: str) -> None:
    vectorstore = get_vectorstore(config)
    vectorstore._collection.delete(where={"file_id": file_id})


def get_all_documents(config: AppConfig) -> list[Document]:
    """读取 Chroma 中全部文本块，用于 BM25 索引构建。"""
    vectorstore = get_vectorstore(config)
    raw = vectorstore._collection.get(include=["documents", "metadatas"])
    documents = raw.get("documents") or []
    metadatas = raw.get("metadatas") or []
    return [
        Document(page_content=content, metadata=metadata or {})
        for content, metadata in zip(documents, metadatas)
        if content
    ]
