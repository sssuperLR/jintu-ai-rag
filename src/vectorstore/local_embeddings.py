from __future__ import annotations

from collections import Counter
import hashlib
import math
import re

from langchain_core.embeddings import Embeddings


class LocalHashEmbeddings(Embeddings):
    """零下载本地 Embedding 兜底。

    它基于字符 n-gram 的哈希向量，语义能力弱于 BGE，但足以配合 BM25 完成本地离线检索。
    生产使用建议将 EMBEDDING_MODEL_NAME 改为本地 BGE 模型目录。
    """

    def __init__(self, dimension: int = 768) -> None:
        self.dimension = dimension

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._embed(text)

    def _embed(self, text: str) -> list[float]:
        tokens = _extract_features(text)
        counts = Counter(tokens)
        vector = [0.0] * self.dimension

        for token, count in counts.items():
            digest = hashlib.md5(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "little") % self.dimension
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[index] += sign * (1.0 + math.log(count))

        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector
        return [value / norm for value in vector]


def _extract_features(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", "", text.lower())
    chinese_chars = re.findall(r"[\u4e00-\u9fff]", cleaned)
    latin_words = re.findall(r"[a-z0-9_]+", text.lower())

    features: list[str] = []
    features.extend(chinese_chars)
    features.extend("".join(chinese_chars)[index : index + 2] for index in range(max(0, len(chinese_chars) - 1)))
    features.extend("".join(chinese_chars)[index : index + 3] for index in range(max(0, len(chinese_chars) - 2)))
    features.extend(latin_words)
    return [feature for feature in features if feature]
