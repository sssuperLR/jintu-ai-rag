from __future__ import annotations

import streamlit as st

from src.config import AppConfig
from src.pages.qa import render_qa_page


def render_qa_home_page(config: AppConfig) -> None:
    """页面整合：智能问答首页 = 欢迎说明 + 原智能问答组件。"""
    st.markdown(
        """
        <section class="minimal-hero illustrated-hero">
            <div class="sticker-cluster sticker-qa" aria-hidden="true">
                <span class="sticker-shape lemon"><span class="sticker-pencil"></span></span>
                <span class="sticker-shape blue"><span class="sticker-search"></span></span>
            </div>
            <h1>欢迎使用竞赛项目智能助手，请问有什么可以帮助您？</h1>
            <p>查询竞赛报名时间、适用专业、年级限制和赛事规则，回答仅依据已入库 PDF。</p>
        </section>
        """,
        unsafe_allow_html=True,
    )
    render_qa_page(config)
