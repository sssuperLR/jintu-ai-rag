from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import re

import pdfplumber


class PdfTextParseError(RuntimeError):
    """PDF 无法解析为可用文本时抛出。"""


@dataclass(frozen=True)
class PdfParseResult:
    """PDF 解析结果，包含正文、表格和基础质量指标。"""

    text: str
    page_count: int
    table_count: int
    image_count: int
    scanned_page_count: int


def parse_pdf_text(pdf_path: Path) -> str:
    """解析可复制文字版 PDF。

    当前本地版本只处理文本型 PDF；扫描图片版需要 OCR 或外部解析 API，接口预留在页面层配置。
    """
    return parse_pdf_document(pdf_path).text


def parse_pdf_document(pdf_path: Path) -> PdfParseResult:
    """解析 PDF 正文和表格。

    正文保守清洗，表格单独抽取并转 Markdown，避免列关系在普通文本抽取中丢失。
    """
    page_texts: list[str] = []
    table_blocks: list[str] = []
    image_count = 0
    scanned_page_count = 0

    with pdfplumber.open(str(pdf_path)) as pdf:
        page_count = len(pdf.pages)
        for page_index, page in enumerate(pdf.pages, start=1):
            text = page.extract_text(x_tolerance=1.5, y_tolerance=3) or ""
            if not text.strip() and getattr(page, "images", None):
                scanned_page_count += 1
            image_count += len(getattr(page, "images", []) or [])
            page_texts.append(text)

            tables = _extract_page_tables(page)
            for table_index, table in enumerate(tables, start=1):
                markdown_table = _table_to_markdown(table)
                if markdown_table:
                    table_blocks.append(f"【第{page_index}页 表格{table_index}】\n{markdown_table}")

    if not any(text.strip() for text in page_texts) and not table_blocks:
        raise PdfTextParseError("未提取到可复制文本，可能是扫描图片版 PDF。")

    cleaned_text = clean_pdf_text(page_texts)
    sections = []
    if cleaned_text:
        sections.append(cleaned_text)
    if table_blocks:
        sections.append("【PDF表格内容】\n" + "\n\n".join(table_blocks))
    final_text = "\n\n".join(sections).strip()

    return PdfParseResult(
        text=final_text,
        page_count=page_count,
        table_count=len(table_blocks),
        image_count=image_count,
        scanned_page_count=scanned_page_count,
    )


def clean_pdf_text(page_texts: list[str]) -> str:
    """清洗页眉页脚、空行和异常换行，尽量保留条款结构。"""
    repeated_lines = _find_repeated_header_footer_lines(page_texts)
    cleaned_pages: list[str] = []

    for page_index, page_text in enumerate(page_texts, start=1):
        raw_lines = [line.strip() for line in page_text.splitlines()]
        lines = [_normalize_pdf_line(line) for line in raw_lines]
        lines = [line for line in lines if line and line not in repeated_lines]
        page_body = _merge_wrapped_lines(lines)
        if page_body:
            cleaned_pages.append(f"【第{page_index}页】\n{page_body}")

    text = "\n\n".join(page for page in cleaned_pages if page.strip())
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _find_repeated_header_footer_lines(page_texts: list[str]) -> set[str]:
    """识别多页重复出现的页眉页脚，避免污染检索结果。"""
    counter: Counter[str] = Counter()
    total_pages = len(page_texts)

    for page_text in page_texts:
        lines = [line.strip() for line in page_text.splitlines() if line.strip()]
        candidates = lines[:2] + lines[-2:]
        counter.update(set(candidates))

    threshold = max(2, total_pages // 2)
    return {
        line
        for line, count in counter.items()
        if count >= threshold and not _looks_like_content_line(line)
    }


def _looks_like_content_line(line: str) -> bool:
    """避免误删“报名时间”“参赛对象”等短但有价值的条款行。"""
    content_keywords = ("报名", "参赛", "竞赛", "比赛", "专业", "奖项", "时间", "要求", "对象")
    return any(keyword in line for keyword in content_keywords)


def _merge_wrapped_lines(lines: list[str]) -> str:
    """合并 PDF 抽取导致的断行，同时保留标题和列表项换行。"""
    merged: list[str] = []
    buffer = ""

    for line in lines:
        if _is_new_block(line):
            if buffer:
                merged.append(buffer)
                buffer = ""
            merged.append(line)
            continue

        if not buffer:
            buffer = line
        elif _should_join(buffer, line):
            buffer += line
        else:
            merged.append(buffer)
            buffer = line

    if buffer:
        merged.append(buffer)
    return "\n".join(merged)


def _is_new_block(line: str) -> bool:
    patterns = [
        r"^第[一二三四五六七八九十\d]+[章节条]",
        r"^[一二三四五六七八九十]+[、.]",
        r"^\d+[、.]",
        r"^\(\d+\)",
        r"^[（(][一二三四五六七八九十\d]+[）)]",
        r"^[\u2022·●◆■□▪▫\-]\s*",
        r"^",
        r"^附件[:：]?",
    ]
    return any(re.match(pattern, line) for pattern in patterns)


def _should_join(previous: str, current: str) -> bool:
    if previous.endswith(("。", "；", ";", "：", ":", "！", "？", "）", ")")):
        return False
    if re.search(r"(时间|日期|截止|报名|提交|竞赛|比赛|对象|专业|年级|奖项|费用)[:：]", previous):
        return False
    if re.search(r"(时间|日期|截止|报名|提交|竞赛|比赛|对象|专业|年级|奖项|费用)[:：]", current):
        return False
    if _is_new_block(current):
        return False
    if len(previous) > 80:
        return False
    return True


def _normalize_pdf_line(line: str) -> str:
    """保守清理 PDF 抽取中的异常空白和项目符号。"""
    line = line.strip()
    line = line.replace("\uf0d8", "·").replace("", "·")
    line = re.sub(r"[ \t]+", " ", line)
    line = re.sub(r"(?<=\d)\s+(?=年|月|日|:|：|-|—)", "", line)
    line = re.sub(r"(?<=年)\s+(?=\d)", "", line)
    line = re.sub(r"(?<=月)\s+(?=\d)", "", line)
    return line


def _table_to_markdown(table: list[list[str | None]]) -> str:
    """将 PDF 表格转 Markdown，保留列关系，便于检索和大模型理解。"""
    rows = [
        [_clean_table_cell(cell) for cell in row]
        for row in table
        if row and any(_clean_table_cell(cell) for cell in row)
    ]
    if not rows:
        return ""

    max_columns = max(len(row) for row in rows)
    normalized_rows = [row + [""] * (max_columns - len(row)) for row in rows]
    header = normalized_rows[0]
    if not any(header):
        header = [f"列{index}" for index in range(1, max_columns + 1)]
    body = normalized_rows[1:] if normalized_rows[0] == header else normalized_rows

    markdown_lines = [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join(["---"] * max_columns) + " |",
    ]
    for row in body:
        markdown_lines.append("| " + " | ".join(row) + " |")
    return "\n".join(markdown_lines)


def _clean_table_cell(cell: str | None) -> str:
    if cell is None:
        return ""
    value = re.sub(r"\s+", " ", str(cell)).strip()
    return value.replace("|", "｜")


def _extract_page_tables(page) -> list[list[list[str | None]]]:
    """先按线框表格抽取，失败时用文本对齐策略兜底。"""
    line_tables = page.extract_tables(
        table_settings={
            "vertical_strategy": "lines",
            "horizontal_strategy": "lines",
            "snap_tolerance": 3,
            "join_tolerance": 3,
            "intersection_tolerance": 5,
        }
    ) or []
    if line_tables:
        return line_tables

    text_tables = page.extract_tables(
        table_settings={
            "vertical_strategy": "text",
            "horizontal_strategy": "text",
            "snap_tolerance": 3,
            "join_tolerance": 3,
            "min_words_vertical": 2,
            "min_words_horizontal": 1,
        }
    ) or []
    return [table for table in text_tables if _looks_like_real_text_table(table)]


def _looks_like_real_text_table(table: list[list[str | None]]) -> bool:
    """过滤文本策略把普通段落误识别成表格的情况。"""
    rows = [
        [_clean_table_cell(cell) for cell in row]
        for row in table
        if row and any(_clean_table_cell(cell) for cell in row)
    ]
    if len(rows) < 2:
        return False

    max_columns = max(len(row) for row in rows)
    if max_columns < 3:
        return False

    multi_cell_rows = sum(1 for row in rows if sum(1 for cell in row if cell) >= 2)
    if multi_cell_rows < 2:
        return False

    non_empty_cells = [cell for row in rows for cell in row if cell]
    average_cell_length = sum(len(cell) for cell in non_empty_cells) / max(1, len(non_empty_cells))
    return average_cell_length <= 40
