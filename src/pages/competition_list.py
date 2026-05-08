from __future__ import annotations

from html import escape

import streamlit as st

from src.config import AppConfig
from src.utils.file_utils import load_registry


def render_competition_list_page(config: AppConfig) -> None:
    st.markdown('<h2 class="section-title">竞赛列表</h2><div class="section-line"></div>', unsafe_allow_html=True)

    registry = load_registry(config.registry_path)
    items = list(registry.values())

    st.markdown('<div class="filter-card">', unsafe_allow_html=True)
    col_major, col_grade, col_search = st.columns(3, gap="large")
    with col_major:
        major_filter = st.selectbox("按专业", _build_options(items, "applicable_major"), index=0)
    with col_grade:
        grade_filter = st.selectbox("按年级", _build_options(items, "grade_limit"), index=0)
    with col_search:
        keyword = st.text_input("搜索竞赛名称", placeholder="输入竞赛名称关键词")
    st.markdown("</div>", unsafe_allow_html=True)

    filtered_items = _filter_items(items, major_filter, grade_filter, keyword)
    if not filtered_items:
        st.markdown(
            """
            <div class="empty-state">
                <strong>暂未找到匹配竞赛</strong>
                可尝试放宽专业、年级或名称关键词，系统会实时刷新筛选结果。
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    rows = []
    for item in filtered_items:
        rows.append(
            "<tr>"
            f"<td>{escape(item.get('competition_name', '未明确'))}</td>"
            f"<td>{escape(item.get('applicable_major', '未明确'))}</td>"
            f"<td>{escape(item.get('grade_limit', '未明确'))}</td>"
            f"<td>{escape(item.get('registration_deadline', '未明确'))}</td>"
            f"<td>{escape(item.get('filename', '未知文件'))}</td>"
            "</tr>"
        )

    st.markdown(
        f"""
        <div class="table-wrap">
            <table class="lux-table">
                <thead>
                    <tr>
                        <th>竞赛名称</th>
                        <th>适用专业</th>
                        <th>年级限制</th>
                        <th>截止时间</th>
                        <th>来源PDF</th>
                    </tr>
                </thead>
                <tbody>{''.join(rows)}</tbody>
            </table>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _build_options(items: list[dict], field: str) -> list[str]:
    values = sorted(
        {
            str(item.get(field, "")).strip()
            for item in items
            if str(item.get(field, "")).strip() and str(item.get(field, "")).strip() != "未明确"
        }
    )
    return ["全部"] + values


def _filter_items(items: list[dict], major_filter: str, grade_filter: str, keyword: str) -> list[dict]:
    keyword = keyword.strip().lower()
    filtered = []
    for item in items:
        major = str(item.get("applicable_major", ""))
        grade = str(item.get("grade_limit", ""))
        name = str(item.get("competition_name", ""))
        if major_filter != "全部" and major != major_filter:
            continue
        if grade_filter != "全部" and grade != grade_filter:
            continue
        if keyword and keyword not in name.lower():
            continue
        filtered.append(item)
    return filtered
