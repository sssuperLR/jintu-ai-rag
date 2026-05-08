from __future__ import annotations

from html import escape

import streamlit as st

from src.config import AppConfig
from src.pages.kb_management import _delete_registered_file, _ingest_uploaded_pdf
from src.utils.file_utils import load_registry


def render_kb_competition_page(config: AppConfig) -> None:
    """页面整合：知识库管理 + 竞赛筛选列表，复用原入库和删除逻辑。"""
    st.markdown('<div class="upload-card">', unsafe_allow_html=True)
    col_upload, col_button = st.columns([3.8, 1])
    with col_upload:
        uploaded_files = st.file_uploader(
            "PDF上传",
            type=["pdf"],
            accept_multiple_files=True,
            label_visibility="collapsed",
        )
    with col_button:
        if st.button("解析并增量入库", type="primary", disabled=not uploaded_files, use_container_width=True):
            with st.spinner("正在解析 PDF、提取竞赛信息并写入知识库..."):
                for uploaded_file in uploaded_files or []:
                    _ingest_uploaded_pdf(uploaded_file, config)
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    registry = load_registry(config.registry_path)
    items = list(registry.items())

    st.markdown('<div class="filter-card">', unsafe_allow_html=True)
    col_major, col_grade, col_search = st.columns(3, gap="large")
    with col_major:
        major_filter = st.selectbox("按专业筛选", _build_options([item for _, item in items], "applicable_major"), index=0)
    with col_grade:
        grade_filter = st.selectbox("按年级筛选", _build_options([item for _, item in items], "grade_limit"), index=0)
    with col_search:
        keyword = st.text_input("搜索竞赛名称", placeholder="输入竞赛名称或 PDF 文件名")
    st.markdown("</div>", unsafe_allow_html=True)

    filtered_items = _filter_items(items, major_filter, grade_filter, keyword)
    if not filtered_items:
        st.markdown(
            """
            <div class="empty-state">
                <strong>暂无匹配数据</strong>
                上传 PDF 或调整筛选条件后，这里会展示竞赛名称、适用专业、年级限制、截止时间和文件操作。
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    st.markdown(
        """
        <div class="table-wrap" style="margin-bottom: 12px;">
            <table class="lux-table">
                <thead>
                    <tr>
                        <th style="width: 24%;">竞赛信息</th>
                        <th style="width: 18%;">适用专业</th>
                        <th style="width: 18%;">年级限制</th>
                        <th style="width: 14%;">截止时间</th>
                        <th style="width: 18%;">来源PDF</th>
                        <th style="width: 8%;">质量</th>
                        <th style="width: 8%;">操作</th>
                    </tr>
                </thead>
            </table>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for file_id, item in filtered_items:
        st.markdown('<div class="row-card">', unsafe_allow_html=True)
        col_name, col_major_value, col_grade_value, col_deadline, col_file, col_quality, col_action = st.columns([2.0, 1.6, 1.6, 1.1, 2.0, 0.8, 0.7])
        col_name.markdown(f"**{escape(item.get('competition_name', '未明确'))}**")
        col_major_value.write(item.get("applicable_major", "未明确"))
        col_grade_value.write(item.get("grade_limit", "未明确"))
        col_deadline.write(item.get("registration_deadline", "未明确"))
        col_file.write(item.get("filename", "未知文件"))
        col_quality.caption(f"表{item.get('table_count', '-')}/图{item.get('image_count', '-')}")
        with col_action:
            st.markdown('<div class="danger-button">', unsafe_allow_html=True)
            if st.button("删除", key=f"merged_delete_{file_id}", use_container_width=True):
                _delete_registered_file(config, file_id, item)
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)


def _build_options(items: list[dict], field: str) -> list[str]:
    values = sorted(
        {
            str(item.get(field, "")).strip()
            for item in items
            if str(item.get(field, "")).strip() and str(item.get(field, "")).strip() != "未明确"
        }
    )
    return ["全部"] + values


def _filter_items(items: list[tuple[str, dict]], major_filter: str, grade_filter: str, keyword: str) -> list[tuple[str, dict]]:
    keyword = keyword.strip().lower()
    filtered = []
    for file_id, item in items:
        major = str(item.get("applicable_major", ""))
        grade = str(item.get("grade_limit", ""))
        name = str(item.get("competition_name", ""))
        filename = str(item.get("filename", ""))
        if major_filter != "全部" and major != major_filter:
            continue
        if grade_filter != "全部" and grade != grade_filter:
            continue
        if keyword and keyword not in name.lower() and keyword not in filename.lower():
            continue
        filtered.append((file_id, item))
    return filtered
