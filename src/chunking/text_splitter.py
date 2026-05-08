from __future__ import annotations

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from src.config import AppConfig


def split_competition_document(text: str, metadata: dict[str, str], config: AppConfig) -> list[Document]:
    """递归分层分块，优先沿章节、条款、段落边界切分。"""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.chunk_size,
        chunk_overlap=config.chunk_overlap,
        separators=[
            "\n第",
            "\n一、",
            "\n二、",
            "\n三、",
            "\n四、",
            "\n五、",
            "\n六、",
            "\n七、",
            "\n八、",
            "\n九、",
            "\n十、",
            "\n\n",
            "\n",
            "。",
            "；",
            "，",
            " ",
            "",
        ],
    )
    documents = splitter.create_documents([text], metadatas=[metadata])

    for index, document in enumerate(documents):
        document.metadata["chunk_index"] = index
        document.metadata["chunk_count"] = len(documents)

    return documents
