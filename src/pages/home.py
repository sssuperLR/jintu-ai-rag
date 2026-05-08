from __future__ import annotations

import streamlit as st

from src.config import AppConfig


def render_home_page(config: AppConfig) -> None:
    del config
    st.markdown(
        """
        <section class="hero">
            <h1>有什么竞赛信息我能帮你查的吗？ 🤩</h1>
            <p>上传通知、管理知识库、筛选竞赛项目，或直接询问报名时间、适用专业和年级限制。</p>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<main class="main-shell" style="padding-top: 0;">', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="home-composer">
            <div class="composer-placeholder">和我聊聊竞赛通知吧</div>
            <div class="composer-tools">
                <div class="tool-group">
                    <span class="tool-pill">📎</span>
                    <span class="tool-pill">⌘</span>
                    <span class="tool-pill active">🧠 思考</span>
                    <span class="tool-pill">🌐 联网</span>
                </div>
                <div class="tool-group">
                    <span class="tool-pill">🔗 Agent</span>
                    <span class="send-dot">➤</span>
                </div>
            </div>
        </div>
        <div class="quick-actions">
            <span class="tool-pill">🔬 研究模式</span>
            <span class="tool-pill">📁 知识库管理</span>
            <span class="tool-pill">📊 数据分析</span>
            <span class="tool-pill">更多⌄</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<div style="height: 46px;"></div>', unsafe_allow_html=True)
    col_a, col_b, col_c = st.columns(3, gap="large")

    with col_a:
        st.markdown(
            """
            <div class="art-card">
                <div class="icon">📁</div>
                <h3>知识库管理</h3>
                <p>上传、解析、增量入库与单文件删除，让竞赛通知资料保持清晰有序。</p>
                <div class="gradient-pill">进入管理空间</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("打开知识库管理", use_container_width=True):
            st.session_state["active_page"] = "知识库管理"
            st.rerun()

    with col_b:
        st.markdown(
            """
            <div class="art-card">
                <div class="icon">🏆</div>
                <h3>竞赛列表</h3>
                <p>按专业、年级与名称快速筛选赛事，查看截止时间与来源 PDF。</p>
                <div class="gradient-pill">浏览竞赛数据</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("打开竞赛列表", use_container_width=True):
            st.session_state["active_page"] = "竞赛列表"
            st.rerun()

    with col_c:
        st.markdown(
            """
            <div class="art-card">
                <div class="icon">💬</div>
                <h3>智能问答</h3>
                <p>基于检索文档回答问题，强制标注来源 PDF，未知信息不编造。</p>
                <div class="gradient-pill">开始智能问答</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("打开智能问答", use_container_width=True):
            st.session_state["active_page"] = "智能问答"
            st.rerun()

    st.markdown(
        '<div class="footer">© 2026 竞赛项目智能助手 · 学术知识库与可信 AI 问答体验</div>',
        unsafe_allow_html=True,
    )
    st.markdown("</main>", unsafe_allow_html=True)
