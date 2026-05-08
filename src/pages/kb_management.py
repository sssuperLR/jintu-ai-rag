from __future__ import annotations

from html import escape

import streamlit as st

from src.config import AppConfig
from src.parsers.pdf_parser import PdfTextParseError
from src.services.ingestion import delete_ingested_pdf, ingest_pdf_bytes
from src.utils.file_utils import load_registry


def render_knowledge_base_page(config: AppConfig) -> None:
    st.markdown(
        """
        <section class="kb-header illustrated-hero">
            <div>
                <h2 class="section-title kb-title">知识库管理</h2>
                <div class="section-line kb-line"></div>
            </div>
            <div class="sticker-cluster sticker-kb" aria-hidden="true">
                <span class="sticker-shape green"><span class="sticker-book"></span></span>
                <span class="sticker-shape peach"><span class="sticker-upload"></span></span>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="soft-alert kb-alert">仅支持可复制文字版 PDF；扫描图片版 PDF 可后续接入 OCR 或外部 PDF 解析 API。</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<h3 class="kb-subtitle">上传竞赛通知 PDF</h3>', unsafe_allow_html=True)
    st.caption("支持批量上传；同名 PDF 会按更新处理，无需全量重建向量库。")

    uploaded_files = st.file_uploader(
        "选择 PDF 文件",
        type=["pdf"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )

    col_ingest, col_hint = st.columns([1, 3])
    with col_ingest:
        if st.button("解析并增量入库", type="primary", disabled=not uploaded_files, use_container_width=True):
            with st.spinner("正在解析 PDF、提取信息并写入知识库..."):
                for uploaded_file in uploaded_files or []:
                    _ingest_uploaded_pdf(uploaded_file, config)
            st.rerun()
    with col_hint:
        st.markdown('<div class="soft-alert kb-inline-hint">上传后系统会自动完成文本清洗、分块、元数据提取与 Chroma 写入。</div>', unsafe_allow_html=True)

    _render_registered_files(config)


def _ingest_uploaded_pdf(uploaded_file, config: AppConfig) -> None:
    try:
        result = ingest_pdf_bytes(uploaded_file.getvalue(), uploaded_file.name, config)
    except PdfTextParseError as error:
        st.error(f"{uploaded_file.name} 解析失败：{error}")
        return
    except Exception as error:
        st.error(f"{uploaded_file.name} 入库失败：{error}")
        return

    st.success(f"{result.filename} 已入库，共 {result.chunk_count} 个文本块。")


def _render_registered_files(config: AppConfig) -> None:
    registry = load_registry(config.registry_path)
    st.markdown('<h2 class="section-title kb-title">已入库文件</h2><div class="section-line kb-line"></div>', unsafe_allow_html=True)

    if not registry:
        st.markdown(
            """
            <div class="empty-state">
                <strong>知识库暂时为空</strong>
        上传竞赛通知 PDF 后，这里会展示已入库赛项名称。
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    st.markdown(
        """
        <div class="table-wrap" style="margin-bottom: 16px;">
            <table class="lux-table">
                <thead>
                    <tr>
                        <th>赛项名称</th>
                        <th>操作</th>
                    </tr>
                </thead>
            </table>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for file_id, item in registry.items():
        st.markdown('<div class="row-card">', unsafe_allow_html=True)
        col_name, col_action = st.columns([3, 0.6])
        col_name.markdown(f"**{escape(item.get('competition_name', '未明确'))}**")
        with col_action:
            st.markdown('<div class="danger-button">', unsafe_allow_html=True)
            if st.button("删除", key=f"delete_{file_id}", use_container_width=True):
                _delete_registered_file(config, file_id, item)
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)


def _delete_registered_file(config: AppConfig, file_id: str, item: dict) -> None:
    delete_ingested_pdf(config, file_id, item)
    st.success("已删除该 PDF 对应的知识库内容。")
