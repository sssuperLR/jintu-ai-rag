from pathlib import Path
import stat
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import AppConfig, ensure_runtime_dirs
from src.parsers.metadata_extractor import extract_competition_metadata
from src.parsers.pdf_parser import clean_pdf_text
from src.utils.file_utils import calculate_bytes_sha256, load_registry, save_registry


def main() -> None:
    config = AppConfig.from_env()
    ensure_runtime_dirs(config)

    sample_pages = [
        "大学生竞赛通知\n一、竞赛名称\n2026年大学生创新创业大赛\n二、报名时间\n报名截止时间为2026年6月30日。\n第 1 页",
        "大学生竞赛通知\n三、参赛对象\n面向本科生、研究生，专业不限。\n第 2 页",
    ]
    text = clean_pdf_text(sample_pages)
    metadata = extract_competition_metadata(text, "测试竞赛通知.pdf")

    assert "2026年大学生创新创业大赛" in text
    assert metadata["registration_deadline"] == "2026年6月30日"
    assert calculate_bytes_sha256(b"abc")

    registry_path = config.data_dir / "smoke_registry.json"
    save_registry(registry_path, {"ok": metadata})
    assert load_registry(registry_path)["ok"]["filename"] == "测试竞赛通知.pdf"
    try:
        registry_path.chmod(stat.S_IWRITE | stat.S_IREAD)
        registry_path.unlink(missing_ok=True)
    except PermissionError:
        pass

    print("smoke test passed")


if __name__ == "__main__":
    main()
