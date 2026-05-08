from __future__ import annotations

from html import escape
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from src.config import AppConfig
from src.parsers.metadata_extractor import extract_competition_metadata
from src.utils.file_utils import load_registry


DISPLAY_COLUMNS = [
    "赛项名称",
    "赛道/类型",
    "发布时间",
    "报名时间/截止时间",
    "组织单位",
    "官网链接",
    "来源PDF文件名",
]


def render_find_competitions_page(config: AppConfig) -> None:
    """学生侧默认页：搜索、筛选和浏览竞赛。"""
    rows = _load_competition_rows(config)

    st.markdown(
        """
        <section class="find-hero illustrated-hero">
            <div class="sticker-cluster sticker-find" aria-hidden="true">
                <span class="sticker-shape mint"><span class="sticker-lines"></span></span>
                <span class="sticker-shape lavender"><span class="sticker-trophy"></span></span>
                <span class="sticker-orbit"></span>
            </div>
            <h1>找到适合你的竞赛</h1>
            <p>按赛项名称、赛道和专业快速筛选，所有信息均来自已入库竞赛通知 PDF。</p>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="find-section-title">筛选竞赛</div>', unsafe_allow_html=True)
    col_keyword, col_track = st.columns([2.2, 1], gap="small")
    with col_keyword:
        keyword = st.text_input("赛项名称", placeholder="搜索赛项名称", label_visibility="collapsed")
    with col_track:
        track_filter = st.selectbox("赛道/类型", _build_options(rows, "赛道/类型"), label_visibility="collapsed")

    filtered_rows = _filter_rows(rows, keyword, track_filter)
    _render_summary(rows, filtered_rows)

    if not filtered_rows:
        st.markdown(
            """
            <div class="empty-state">
                <strong>没有找到匹配竞赛</strong>
                可以换一个关键词，或到「知识库管理」上传更多竞赛通知 PDF。
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    st.markdown('<div class="find-section-title">竞赛信息表</div>', unsafe_allow_html=True)
    _render_competition_table(filtered_rows)


def _load_competition_rows(config: AppConfig) -> list[dict[str, str]]:
    registry = load_registry(config.registry_path)
    rows: list[dict[str, str]] = []

    for item in registry.values():
        metadata = _hydrate_metadata_from_parsed_text(item)
        rows.append(
            {
                "赛项名称": _field(metadata, "competition_name"),
                "赛道/类型": _field(metadata, "competition_type"),
                "发布时间": _field(metadata, "publish_date"),
                "报名时间/截止时间": _field(metadata, "registration_deadline"),
                "组织单位": _field(metadata, "organizer"),
                "官网链接": _website_field(metadata),
                "来源PDF文件名": _field(metadata, "filename"),
                "专业": _field(metadata, "applicable_major"),
                "文本块": str(item.get("chunk_count", "0")),
                "入库时间": str(item.get("ingested_at", "")),
            }
        )

    return rows


def _hydrate_metadata_from_parsed_text(item: dict) -> dict[str, str]:
    metadata = {key: str(value) for key, value in item.items()}
    parsed_text_path = Path(str(item.get("parsed_text_path", "")))

    if parsed_text_path.is_file():
        extracted = extract_competition_metadata(
            parsed_text_path.read_text(encoding="utf-8"),
            str(item.get("filename", "")),
        )
        for key, value in extracted.items():
            if _is_missing(metadata.get(key, "")) and not _is_missing(value):
                metadata[key] = value

    return metadata


def _render_summary(rows: list[dict[str, str]], filtered_rows: list[dict[str, str]]) -> None:
    total_chunks = sum(int(row.get("文本块", "0") or "0") for row in rows)
    latest_time = max((row.get("入库时间", "") for row in rows), default="暂无")
    st.markdown(
        f"""
        <div class="summary-grid">
            <div class="summary-card"><span>已入库竞赛</span><strong>{len(rows)}</strong></div>
            <div class="summary-card"><span>当前匹配</span><strong>{len(filtered_rows)}</strong></div>
            <div class="summary-card"><span>文本块</span><strong>{total_chunks}</strong></div>
            <div class="summary-card"><span>最近入库</span><strong>{latest_time or '暂无'}</strong></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_competition_table(rows: list[dict[str, str]]) -> None:
    table_rows = "\n".join(_render_table_row(row) for row in rows)
    table_height = min(760, 92 + len(rows) * 46)
    components.html(
        f"""
        <style>
            body {{
                margin: 0;
                background: transparent;
                font-family: "Microsoft YaHei", "PingFang SC", "Helvetica Neue", Arial, sans-serif;
                color: #1E293B;
            }}
            .competition-table-wrap {{
                overflow: auto;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                background: #FFFFFF;
                box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);
            }}
            table {{
                width: 100%;
                min-width: 1080px;
                border-collapse: collapse;
                table-layout: fixed;
                font-size: 14px;
            }}
            thead th {{
                position: sticky;
                top: 0;
                z-index: 1;
                padding: 13px 14px;
                text-align: left;
                color: #334155;
                background: #F1F5F9;
                border-bottom: 1px solid #E2E8F0;
                font-weight: 700;
            }}
            tbody td {{
                padding: 12px 14px;
                color: #475569;
                border-bottom: 1px solid #EEF2F7;
                line-height: 1.55;
                vertical-align: top;
                word-break: break-word;
            }}
            tbody tr:nth-child(even) td {{
                background: #F8FAFC;
            }}
            tbody tr:hover td {{
                background: #EFF6FF;
            }}
            .name-cell {{
                color: #0F172A;
                font-weight: 700;
            }}
            .muted {{
                color: #94A3B8;
            }}
            a {{
                color: #2563EB;
                text-decoration: none;
                font-weight: 600;
            }}
            a:hover {{
                text-decoration: underline;
            }}
        </style>
        <div class="competition-table-wrap">
            <table>
                <thead>
                    <tr>
                        <th style="width: 19%;">赛项名称</th>
                        <th style="width: 11%;">赛道/类型</th>
                        <th style="width: 10%;">发布时间</th>
                        <th style="width: 12%;">报名时间/截止时间</th>
                        <th style="width: 18%;">组织单位</th>
                        <th style="width: 10%;">官网链接</th>
                        <th style="width: 20%;">来源PDF文件名</th>
                    </tr>
                </thead>
                <tbody>
                    {table_rows}
                </tbody>
            </table>
        </div>
        """,
        height=table_height,
        scrolling=True,
    )


def _render_table_row(row: dict[str, str]) -> str:
    website = row.get("官网链接", "").strip()
    website_html = '<span class="muted">未明确</span>'
    if website.startswith(("http://", "https://")):
        website_html = f'<a href="{escape(website)}" target="_blank" rel="noopener noreferrer">打开官网</a>'

    return (
        "<tr>"
        f'<td class="name-cell">{escape(row["赛项名称"])}</td>'
        f"<td>{escape(row['赛道/类型'])}</td>"
        f"<td>{_muted_if_unknown(row['发布时间'])}</td>"
        f"<td>{escape(row['报名时间/截止时间'])}</td>"
        f"<td>{_muted_if_unknown(row['组织单位'])}</td>"
        f"<td>{website_html}</td>"
        f"<td>{escape(row['来源PDF文件名'])}</td>"
        "</tr>"
    )


def _muted_if_unknown(value: str) -> str:
    if value == "未明确":
        return '<span class="muted">未明确</span>'
    return escape(value)


def _build_options(rows: list[dict[str, str]], field: str) -> list[str]:
    values = sorted(
        {
            row.get(field, "").strip()
            for row in rows
            if row.get(field, "").strip() and row.get(field, "").strip() != "未明确"
        }
    )
    return ["全部"] + values


def _filter_rows(
    rows: list[dict[str, str]],
    keyword: str,
    track_filter: str,
) -> list[dict[str, str]]:
    keyword = keyword.strip().lower()
    filtered = []

    for row in rows:
        if keyword and keyword not in row["赛项名称"].lower():
            continue
        if track_filter != "全部" and row["赛道/类型"] != track_filter:
            continue
        filtered.append(row)

    return filtered


def _field(item: dict, field: str) -> str:
    value = str(item.get(field, "")).strip()
    return value if not _is_missing(value) else "未明确"


def _website_field(item: dict) -> str:
    value = str(item.get("official_website", "")).strip()
    if _is_missing(value):
        return ""
    return value


def _is_missing(value: str) -> bool:
    return not value or value.strip() in {"未明确", "None", "null"}
