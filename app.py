import streamlit as st

from src.config import AppConfig, ensure_runtime_dirs
from src.pages.find_competitions import render_find_competitions_page
from src.pages.kb_management import render_knowledge_base_page
from src.pages.qa_home import render_qa_home_page
from src.pages.styles import inject_luxury_academic_css, page_shell_end, page_shell_start


def main() -> None:
    """Streamlit 应用入口。"""
    config = AppConfig.from_env()
    ensure_runtime_dirs(config)

    st.set_page_config(
        page_title=config.app_title,
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    inject_luxury_academic_css()

    pages = {"找竞赛", "智能问答", "知识库管理"}
    if "active_page" not in st.session_state or st.session_state["active_page"] not in pages:
        st.session_state["active_page"] = "找竞赛"

    st.markdown('<div class="top-nav-shell">', unsafe_allow_html=True)
    nav_col_logo, nav_col_a, nav_col_b, nav_col_c = st.columns([6, 1.05, 1.15, 1.25])
    with nav_col_logo:
        st.markdown(
            """
            <div class="top-logo">
                <svg class="brand-full-logo" viewBox="0 0 218 56" aria-label="竞途AI" role="img" focusable="false">
                    <rect width="218" height="56" fill="#FFFFFF"/>
                    <g fill="#3B82F6">
                        <path d="M31 8A20 20 0 0 1 51 28H39A8 8 0 0 0 31 20Z"/>
                        <path d="M51 28A20 20 0 0 1 31 48V36A8 8 0 0 0 39 28Z"/>
                        <path d="M31 48A20 20 0 0 1 11 28H23A8 8 0 0 0 31 36Z"/>
                        <path d="M11 28A20 20 0 0 1 31 8V20A8 8 0 0 0 23 28Z"/>
                    </g>
                    <g fill="#FFFFFF">
                        <rect x="29" y="6" width="4" height="44"/>
                        <rect x="9" y="26" width="44" height="4"/>
                        <rect x="45" y="11" width="5" height="16" transform="rotate(45 47.5 19)"/>
                    </g>
                    <circle cx="31" cy="28" r="8" fill="#FFFFFF"/>
                    <text x="68" y="38" fill="#3B82F6" font-family="Microsoft YaHei, PingFang SC, Helvetica Neue, Arial, sans-serif" font-size="30" font-weight="900" letter-spacing="1">竞途AI</text>
                </svg>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with nav_col_a:
        st.markdown('<div class="nav-icon-button nav-find">', unsafe_allow_html=True)
        if st.button("找竞赛", key="nav_find", use_container_width=True):
            st.session_state["active_page"] = "找竞赛"
        st.markdown("</div>", unsafe_allow_html=True)
    with nav_col_b:
        st.markdown('<div class="nav-icon-button nav-qa">', unsafe_allow_html=True)
        if st.button("智能问答", key="nav_qa", use_container_width=True):
            st.session_state["active_page"] = "智能问答"
        st.markdown("</div>", unsafe_allow_html=True)
    with nav_col_c:
        st.markdown('<div class="nav-icon-button nav-kb">', unsafe_allow_html=True)
        if st.button("知识库管理", key="nav_kb", use_container_width=True):
            st.session_state["active_page"] = "知识库管理"
        st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    page_shell_start()
    if st.session_state["active_page"] == "找竞赛":
        render_find_competitions_page(config)
    elif st.session_state["active_page"] == "智能问答":
        render_qa_home_page(config)
    else:
        render_knowledge_base_page(config)
    page_shell_end()


if __name__ == "__main__":
    main()
