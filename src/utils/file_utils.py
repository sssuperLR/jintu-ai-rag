from __future__ import annotations

from datetime import datetime
from pathlib import Path
import hashlib
import json
from typing import Any


def calculate_bytes_sha256(content: bytes) -> str:
    """用文件内容哈希作为稳定文件 ID，支持判断 PDF 是否已经入库。"""
    return hashlib.sha256(content).hexdigest()


def safe_filename(filename: str) -> str:
    """保留中文文件名，同时移除 Windows 文件名不允许的字符。"""
    invalid_chars = '<>:"/\\|?*'
    cleaned = "".join("_" if char in invalid_chars else char for char in filename).strip()
    return cleaned or f"uploaded_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"


def load_registry(registry_path: Path) -> dict[str, Any]:
    if not registry_path.exists():
        return {}
    with registry_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_registry(registry_path: Path, registry: dict[str, Any]) -> None:
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    with registry_path.open("w", encoding="utf-8") as file:
        json.dump(registry, file, ensure_ascii=False, indent=2)
