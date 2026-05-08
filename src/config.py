from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv


@dataclass(frozen=True)
class AppConfig:
    """集中管理项目配置，便于后续切换模型、API 和存储路径。"""

    app_title: str
    data_dir: Path
    pdf_dir: Path
    parsed_text_dir: Path
    chroma_dir: Path
    registry_path: Path
    embedding_model_name: str
    chunk_size: int
    chunk_overlap: int
    vector_top_k: int
    bm25_top_k: int
    final_top_k: int
    min_relevance_score: float
    use_llm_api: bool
    llm_provider: str
    llm_api_base: str
    llm_api_key: str
    llm_model: str
    llm_temperature: float
    llm_timeout_seconds: int
    use_pdf_parse_api: bool
    pdf_parse_api_url: str
    pdf_parse_api_key: str
    use_image_ocr_api: bool
    image_ocr_api_url: str
    image_ocr_api_key: str
    image_ocr_model: str
    image_ocr_max_pages: int
    use_rerank_api: bool
    rerank_api_url: str
    rerank_api_key: str

    @classmethod
    def from_env(cls) -> "AppConfig":
        load_dotenv()
        return cls(
            app_title=os.getenv("APP_TITLE", "大学生竞赛PDF知识库RAG问答系统"),
            data_dir=Path(os.getenv("DATA_DIR", "data")),
            pdf_dir=Path(os.getenv("PDF_DIR", "data/pdfs")),
            parsed_text_dir=Path(os.getenv("PARSED_TEXT_DIR", "data/parsed_texts")),
            chroma_dir=Path(os.getenv("CHROMA_DIR", "data/chroma_db")),
            registry_path=Path(os.getenv("REGISTRY_PATH", "data/registry.json")),
            embedding_model_name=os.getenv("EMBEDDING_MODEL_NAME", "BAAI/bge-small-zh-v1.5"),
            chunk_size=int(os.getenv("CHUNK_SIZE", "900")),
            chunk_overlap=int(os.getenv("CHUNK_OVERLAP", "150")),
            vector_top_k=int(os.getenv("VECTOR_TOP_K", "8")),
            bm25_top_k=int(os.getenv("BM25_TOP_K", "8")),
            final_top_k=int(os.getenv("FINAL_TOP_K", "6")),
            min_relevance_score=float(os.getenv("MIN_RELEVANCE_SCORE", "0.18")),
            use_llm_api=os.getenv("USE_LLM_API", "false").lower() == "true",
            llm_provider=os.getenv("LLM_PROVIDER", "deepseek"),
            llm_api_base=os.getenv("LLM_API_BASE", "https://api.deepseek.com/v1"),
            llm_api_key=os.getenv("LLM_API_KEY", ""),
            llm_model=os.getenv("LLM_MODEL", "deepseek-chat"),
            llm_temperature=float(os.getenv("LLM_TEMPERATURE", "0.1")),
            llm_timeout_seconds=int(os.getenv("LLM_TIMEOUT_SECONDS", "60")),
            use_pdf_parse_api=os.getenv("USE_PDF_PARSE_API", "false").lower() == "true",
            pdf_parse_api_url=os.getenv("PDF_PARSE_API_URL", ""),
            pdf_parse_api_key=os.getenv("PDF_PARSE_API_KEY", ""),
            use_image_ocr_api=os.getenv("USE_IMAGE_OCR_API", "false").lower() == "true",
            image_ocr_api_url=os.getenv("IMAGE_OCR_API_URL", ""),
            image_ocr_api_key=os.getenv("IMAGE_OCR_API_KEY", ""),
            image_ocr_model=os.getenv("IMAGE_OCR_MODEL", "qwen-vl-ocr"),
            image_ocr_max_pages=int(os.getenv("IMAGE_OCR_MAX_PAGES", "5")),
            use_rerank_api=os.getenv("USE_RERANK_API", "false").lower() == "true",
            rerank_api_url=os.getenv("RERANK_API_URL", ""),
            rerank_api_key=os.getenv("RERANK_API_KEY", ""),
        )


def ensure_runtime_dirs(config: AppConfig) -> None:
    """确保本地运行目录存在。"""
    config.data_dir.mkdir(parents=True, exist_ok=True)
    config.pdf_dir.mkdir(parents=True, exist_ok=True)
    config.parsed_text_dir.mkdir(parents=True, exist_ok=True)
    config.chroma_dir.mkdir(parents=True, exist_ok=True)
    config.registry_path.parent.mkdir(parents=True, exist_ok=True)
