from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import base64
from io import BytesIO
from pathlib import Path
import shutil
import stat

import requests

from src.chunking.text_splitter import split_competition_document
from src.config import AppConfig
from src.parsers.metadata_extractor import extract_competition_metadata
from src.parsers.pdf_parser import PdfParseResult, PdfTextParseError, parse_pdf_document
from src.utils.file_utils import calculate_bytes_sha256, load_registry, safe_filename, save_registry
from src.vectorstore.chroma_store import add_documents_for_file, delete_documents_by_file_id


@dataclass(frozen=True)
class IngestionResult:
    """单个 PDF 入库结果。"""

    file_id: str
    filename: str
    chunk_count: int
    text_length: int
    metadata: dict[str, str]


def ingest_pdf_bytes(file_bytes: bytes, original_filename: str, config: AppConfig) -> IngestionResult:
    """入库上传文件内容。"""
    file_id = calculate_bytes_sha256(file_bytes)
    filename = safe_filename(original_filename)
    saved_path = config.pdf_dir / f"{file_id}_{filename}"
    saved_path.write_bytes(file_bytes)
    return _ingest_saved_pdf(saved_path, file_id, filename, config)


def ingest_pdf_file(source_path: Path, config: AppConfig) -> IngestionResult:
    """入库本地 PDF 文件，适合批量导入已有数据集目录。"""
    file_bytes = source_path.read_bytes()
    file_id = calculate_bytes_sha256(file_bytes)
    filename = safe_filename(source_path.name)
    saved_path = config.pdf_dir / f"{file_id}_{filename}"

    if source_path.resolve() != saved_path.resolve():
        if saved_path.exists():
            saved_path.chmod(stat.S_IWRITE | stat.S_IREAD)
        shutil.copy2(source_path, saved_path)
        saved_path.chmod(stat.S_IWRITE | stat.S_IREAD)

    return _ingest_saved_pdf(saved_path, file_id, filename, config)


def delete_ingested_pdf(config: AppConfig, file_id: str, item: dict) -> None:
    """删除单个 PDF 的向量、登记信息和本地副本。"""
    delete_documents_by_file_id(config, file_id)
    _safe_delete_pdf_file(config, item.get("stored_path"))

    registry = load_registry(config.registry_path)
    registry.pop(file_id, None)
    save_registry(config.registry_path, registry)


def _ingest_saved_pdf(saved_path: Path, file_id: str, filename: str, config: AppConfig) -> IngestionResult:
    try:
        parse_result = _parse_pdf(saved_path, config)
        text = parse_result.text
    except Exception:
        saved_path.unlink(missing_ok=True)
        raise

    parsed_text_path = _save_parsed_text_preview(config, file_id, filename, text)

    metadata = extract_competition_metadata(text, filename)
    metadata.update(
        {
            "file_id": file_id,
            "stored_path": str(saved_path),
            "parsed_text_path": str(parsed_text_path),
            "ingested_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
    )
    documents = split_competition_document(text, metadata, config)
    chunk_count = add_documents_for_file(config, file_id, documents)

    registry = load_registry(config.registry_path)
    _remove_previous_versions_by_filename(config, registry, filename, file_id)
    registry[file_id] = {
        **metadata,
        "chunk_count": chunk_count,
        "text_length": len(text),
        "page_count": parse_result.page_count,
        "table_count": parse_result.table_count,
        "image_count": parse_result.image_count,
        "scanned_page_count": parse_result.scanned_page_count,
    }
    save_registry(config.registry_path, registry)

    return IngestionResult(
        file_id=file_id,
        filename=filename,
        chunk_count=chunk_count,
        text_length=len(text),
        metadata=metadata,
    )


def _parse_pdf(pdf_path: Path, config: AppConfig) -> PdfParseResult:
    """PDF 解析入口：默认本地 pdfplumber，配置后可切换外部解析 API。"""
    if not config.use_pdf_parse_api or not config.pdf_parse_api_url:
        result = parse_pdf_document(pdf_path)
        if config.use_image_ocr_api and config.image_ocr_api_url and result.image_count:
            ocr_text = _call_optional_image_ocr_api(pdf_path, config)
            if ocr_text:
                result = PdfParseResult(
                    text=result.text + "\n\n【图片OCR内容】\n" + ocr_text,
                    page_count=result.page_count,
                    table_count=result.table_count,
                    image_count=result.image_count,
                    scanned_page_count=result.scanned_page_count,
                )
        return result

    with pdf_path.open("rb") as file:
        response = requests.post(
            config.pdf_parse_api_url,
            headers={"Authorization": f"Bearer {config.pdf_parse_api_key}"},
            files={"file": (pdf_path.name, file, "application/pdf")},
            timeout=60,
        )
    response.raise_for_status()
    text = response.json().get("text", "").strip()
    if not text:
        raise PdfTextParseError("外部解析 API 未返回有效文本。")
    return PdfParseResult(text=text, page_count=0, table_count=0, image_count=0, scanned_page_count=0)


def _save_parsed_text_preview(config: AppConfig, file_id: str, filename: str, text: str) -> Path:
    """保存解析预览，便于排查 PDF 抽取质量。"""
    preview_path = config.parsed_text_dir / f"{file_id}_{Path(filename).stem}.txt"
    preview_path.write_text(text, encoding="utf-8")
    return preview_path


def _call_optional_image_ocr_api(pdf_path: Path, config: AppConfig) -> str:
    """图片 OCR 可选接口：默认关闭，失败时不影响文本和表格入库。"""
    try:
        page_images = _render_pdf_pages_as_base64_png(pdf_path, max_pages=config.image_ocr_max_pages)
        if not page_images:
            return ""

        content = [{"type": "text", "text": "请提取这些PDF页面图片中的文字和表格，保留原有条目、日期和表格结构，用中文输出。"}]
        for image_base64 in page_images:
            content.append(
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/png;base64,{image_base64}"},
                }
            )

        response = requests.post(
            config.image_ocr_api_url,
            headers={
                "Authorization": f"Bearer {config.image_ocr_api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": config.image_ocr_model,
                "messages": [{"role": "user", "content": content}],
                "temperature": 0,
            },
            timeout=180,
        )
        response.raise_for_status()
        payload = response.json()
        return payload["choices"][0]["message"]["content"].strip()
    except Exception:
        return ""


def _render_pdf_pages_as_base64_png(pdf_path: Path, max_pages: int) -> list[str]:
    """将 PDF 前 N 页渲染为 PNG base64，供 OCR 模型识别图片/扫描内容。"""
    try:
        import pypdfium2 as pdfium

        pdf = pdfium.PdfDocument(str(pdf_path))
        page_count = min(len(pdf), max(0, max_pages))
        images: list[str] = []
        for page_index in range(page_count):
            page = pdf[page_index]
            bitmap = page.render(scale=1.5)
            image = bitmap.to_pil()
            buffer = BytesIO()
            image.save(buffer, format="PNG")
            images.append(base64.b64encode(buffer.getvalue()).decode("utf-8"))
            page.close()
        pdf.close()
        return images
    except Exception:
        return []


def _remove_previous_versions_by_filename(
    config: AppConfig,
    registry: dict,
    filename: str,
    current_file_id: str,
) -> None:
    """同名 PDF 视为更新，删除旧版本向量与本地文件，避免问答命中新旧冲突。"""
    old_file_ids = [
        file_id
        for file_id, item in registry.items()
        if item.get("filename") == filename and file_id != current_file_id
    ]

    for old_file_id in old_file_ids:
        item = registry.pop(old_file_id, {})
        delete_documents_by_file_id(config, old_file_id)
        _safe_delete_pdf_file(config, item.get("stored_path"))


def _safe_delete_pdf_file(config: AppConfig, stored_path: str | None) -> None:
    """只允许删除 PDF 存储目录内的文件，避免误删用户其他路径。"""
    if not stored_path:
        return

    try:
        pdf_root = config.pdf_dir.resolve()
        target = Path(stored_path).resolve()
        if pdf_root in target.parents and target.suffix.lower() == ".pdf":
            target.chmod(stat.S_IWRITE | stat.S_IREAD)
            target.unlink(missing_ok=True)
    except OSError:
        pass
