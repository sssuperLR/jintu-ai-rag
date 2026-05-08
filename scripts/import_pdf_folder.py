from __future__ import annotations

import argparse
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import AppConfig, ensure_runtime_dirs
from src.services.ingestion import ingest_pdf_file


def main() -> None:
    parser = argparse.ArgumentParser(description="批量导入本地 PDF 目录到 Chroma 知识库")
    parser.add_argument(
        "pdf_dir",
        nargs="?",
        default=r"C:\Users\14916\Desktop\codex\数据集pdf文件",
        help="包含竞赛通知 PDF 的目录",
    )
    args = parser.parse_args()

    source_dir = Path(args.pdf_dir)
    if not source_dir.exists():
        raise FileNotFoundError(f"PDF 目录不存在：{source_dir}")

    config = AppConfig.from_env()
    ensure_runtime_dirs(config)

    pdf_files = sorted(source_dir.glob("*.pdf"))
    if not pdf_files:
        print(f"未找到 PDF：{source_dir}")
        return

    success_count = 0
    failed_count = 0
    for pdf_path in pdf_files:
        try:
            result = ingest_pdf_file(pdf_path, config)
            success_count += 1
            print(f"[OK] {result.filename} -> {result.chunk_count} chunks")
        except Exception as error:
            failed_count += 1
            print(f"[FAILED] {pdf_path.name}: {error}")

    print(f"导入完成：成功 {success_count} 个，失败 {failed_count} 个。")


if __name__ == "__main__":
    main()
