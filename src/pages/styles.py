from __future__ import annotations

import streamlit as st


def inject_luxury_academic_css() -> None:
    """样式改动部分：注入极简克制浅色 UI，仅改变视觉，不改变任何功能逻辑。"""
    st.markdown(
        """
        <style>
        :root {
            --brand: #3B82F6;
            --brand-hover: #2563EB;
            --bg: #F8FAFC;
            --sidebar-bg: #F1F5F9;
            --card: #FFFFFF;
            --muted-card: #F8FAFC;
            --line: #E2E8F0;
            --line-soft: #EEF2F7;
            --title: #1E293B;
            --text: #475569;
            --muted: #94A3B8;
            --danger: #DC2626;
            --danger-bg: #FEF2F2;
            --danger-border: #FECACA;
            --radius: 12px;
            --shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
        }

        html, body, [data-testid="stAppViewContainer"], .stApp {
            min-height: 100vh;
            background: var(--bg);
            color: var(--text);
            font-family: "Microsoft YaHei", "PingFang SC", "Helvetica Neue", Arial, sans-serif;
        }

        .block-container {
            max-width: none !important;
            padding: 0 !important;
        }

        header[data-testid="stHeader"] {
            background: transparent;
            height: 0;
        }

        [data-testid="stSidebar"],
        [data-testid="stSidebarCollapsedControl"] {
            display: none !important;
        }

        [data-testid="stSidebar"] {
            background: var(--sidebar-bg);
            border-right: 1px solid var(--line);
            box-shadow: none;
        }

        [data-testid="stSidebar"] > div:first-child {
            padding: 20px 14px;
        }

        [data-testid="stSidebarCollapsedControl"] {
            border-radius: var(--radius);
            background: var(--card);
            border: 1px solid var(--line);
            box-shadow: var(--shadow);
        }

        .main-shell {
            max-width: 1220px;
            margin: 0 auto;
            padding: 24px 40px 40px;
        }

        .top-nav-shell {
            position: sticky;
            top: 0;
            z-index: 50;
            padding: 12px max(32px, calc((100vw - 1220px) / 2 + 32px));
            background: #FFFFFF;
            border-bottom: 1px solid var(--line-soft);
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        }

        .top-nav-shell [data-testid="stHorizontalBlock"] {
            align-items: center;
        }

        .top-logo {
            display: flex;
            align-items: center;
            gap: 12px;
            min-height: 38px;
            color: #0B5EC8;
            font-size: 24px;
            font-weight: 900;
            letter-spacing: 0;
            white-space: nowrap;
            overflow: visible;
        }

        .top-logo::before {
            display: none;
        }

        .brand-svg-logo {
            width: 58px;
            height: 44px;
            flex: 0 0 58px;
            display: block;
        }

        .brand-full-logo {
            width: 172px;
            height: 44px;
            flex: 0 0 172px;
            display: block;
        }

        .brand-image-logo {
            width: 58px;
            height: 43px;
            flex: 0 0 58px;
            display: block;
            border-radius: 6px;
            box-shadow: 0 3px 10px rgba(11, 94, 200, 0.16);
        }

        .brand-name {
            display: inline-block;
            color: #0B5EC8;
            font-weight: 900;
            line-height: 1;
            text-shadow: 0 1px 0 #FFFFFF, 0 2px 8px rgba(11, 94, 200, 0.12);
        }

        .brand-sticker-logo {
            display: none;
        }

        .brand-sticker-logo::before {
            display: none;
        }

        .brand-sticker-logo::after {
            display: none;
        }

        .brand-logo-core {
            display: none;
        }

        .brand-logo-paper {
            display: none;
        }

        .brand-logo-paper::after {
            display: none;
        }

        .brand-logo-lines {
            display: none;
        }

        .top-nav-shell div.stButton > button {
            min-height: 42px;
            padding: 0 12px !important;
            background: transparent !important;
            color: #111827 !important;
            border: 1px solid transparent !important;
            box-shadow: none !important;
            font-size: 16px;
            font-weight: 700;
            display: inline-flex;
            align-items: center;
            justify-content: flex-start;
            letter-spacing: 0;
            text-align: left;
        }

        .top-nav-shell div.stButton > button:hover {
            background: #F1F5F9 !important;
            border-color: transparent !important;
            color: #111827 !important;
            transform: none !important;
        }

        .top-nav-shell .nav-find div.stButton > button {
            background: transparent !important;
        }

        .top-nav-shell .nav-qa div.stButton > button {
            background: transparent !important;
        }

        .top-nav-shell .nav-kb div.stButton > button {
            background: transparent !important;
        }

        .top-nav-shell .nav-icon-button div.stButton > button p {
            display: inline-flex;
            align-items: center;
            gap: 10px;
            color: inherit;
            font-size: 16px;
            font-weight: 700;
        }

        .top-nav-shell .nav-icon-button div.stButton > button p::first-letter {
            color: #111827;
        }

        .top-nav-shell .nav-find div.stButton > button p::before,
        .top-nav-shell .nav-qa div.stButton > button p::before,
        .top-nav-shell .nav-kb div.stButton > button p::before {
            content: "";
            width: 30px;
            height: 30px;
            flex: 0 0 30px;
            display: inline-block;
            margin-right: -2px;
            border-radius: 40% 60% 48% 52% / 52% 44% 56% 48%;
            background-repeat: no-repeat;
            background-position: center;
            box-shadow: 0 4px 10px rgba(15, 23, 42, 0.06);
        }

        .top-nav-shell .nav-find div.stButton > button p::before {
            background-color: #D9F99D;
            background-image:
                radial-gradient(circle at 12px 11px, #111827 0 2px, transparent 2.2px),
                radial-gradient(circle at 19px 11px, #111827 0 2px, transparent 2.2px),
                linear-gradient(45deg, transparent 45%, #111827 46% 54%, transparent 55%),
                linear-gradient(-45deg, transparent 45%, #111827 46% 54%, transparent 55%);
            background-size: 30px 30px, 30px 30px, 12px 12px, 12px 12px;
            background-position: center, center, 8px 17px, 15px 17px;
        }

        .top-nav-shell .nav-qa div.stButton > button p::before {
            background-color: #E9D5FF;
            clip-path: polygon(50% 0%, 58% 10%, 71% 5%, 77% 18%, 91% 19%, 91% 34%, 100% 43%, 91% 55%, 96% 69%, 82% 76%, 80% 91%, 64% 90%, 54% 100%, 42% 91%, 27% 96%, 20% 82%, 5% 80%, 9% 64%, 0% 54%, 9% 42%, 5% 28%, 18% 21%, 21% 7%, 37% 9%);
            background-image:
                linear-gradient(115deg, transparent 38%, #111827 39% 49%, transparent 50%),
                linear-gradient(65deg, transparent 46%, #111827 47% 57%, transparent 58%);
            background-size: 24px 24px;
        }

        .top-nav-shell .nav-kb div.stButton > button p::before {
            background-color: #BFF7E8;
            clip-path: polygon(50% 0%, 93% 25%, 93% 75%, 50% 100%, 7% 75%, 7% 25%);
            background-image:
                linear-gradient(#111827, #111827),
                linear-gradient(#111827, #111827),
                linear-gradient(#111827, #111827);
            background-size: 14px 3px, 14px 3px, 14px 3px;
            background-position: 8px 9px, 8px 15px, 8px 21px;
        }

        .qing-topbar {
            height: 68px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0 32px 0 48px;
            background: var(--card);
            border-bottom: 1px solid var(--line-soft);
        }

        .model-select {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            color: var(--title);
            font-size: 18px;
            font-weight: 700;
        }

        .top-actions {
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .upgrade-pill {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 9px 14px;
            border-radius: var(--radius);
            background: #EFF6FF;
            color: var(--brand);
            font-size: 14px;
            font-weight: 700;
            border: 1px solid #DBEAFE;
        }

        .avatar-dot {
            width: 40px;
            height: 40px;
            display: grid;
            place-items: center;
            border-radius: 999px;
            background: #EFF6FF;
            color: var(--brand);
            font-size: 18px;
            font-weight: 700;
        }

        .brand-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 2px 8px 18px;
        }

        .brand-mark {
            display: flex;
            align-items: center;
            gap: 10px;
            color: var(--title);
            font-size: 22px;
            font-weight: 800;
            letter-spacing: -0.03em;
        }

        .brand-logo {
            width: 32px;
            height: 32px;
            border-radius: 999px;
            background: #DBEAFE;
            border: 6px solid var(--brand);
            box-shadow: none;
        }

        .sidebar-icons {
            display: flex;
            gap: 10px;
            color: var(--text);
            font-size: 18px;
        }

        .new-chat-card {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 14px 16px;
            margin: 0 0 18px;
            border-radius: var(--radius);
            border: 1px solid var(--line);
            background: var(--card);
            box-shadow: var(--shadow);
            color: var(--title);
            font-size: 16px;
            font-weight: 700;
        }

        .side-section {
            margin: 22px 0 10px;
            padding: 0 14px;
            color: var(--muted);
            font-size: 14px;
            font-weight: 600;
        }

        .side-item {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 10px 14px;
            margin: 4px 0;
            border-radius: var(--radius);
            color: var(--text);
            font-size: 15px;
            font-weight: 600;
            transition: background 160ms ease, color 160ms ease;
        }

        .side-item:hover {
            background: #E2E8F0;
            color: var(--title);
            transform: none;
        }

        .side-icon {
            width: 26px;
            height: 26px;
            display: grid;
            place-items: center;
            border-radius: 8px;
            background: #E2E8F0;
            color: var(--text);
            font-size: 13px;
        }

        .side-beta {
            display: inline-flex;
            margin-left: 4px;
            padding: 1px 7px;
            border-radius: 8px;
            border: 1px solid var(--line);
            color: var(--muted);
            font-size: 11px;
            font-weight: 700;
        }

        .sidebar-bottom {
            margin-top: 32px;
            padding: 12px 14px;
            color: var(--text);
            font-size: 15px;
            font-weight: 600;
        }

        [data-testid="stSidebar"] .stRadio {
            margin: -6px 0 8px;
        }

        [data-testid="stSidebar"] .stRadio > label {
            display: none;
        }

        [data-testid="stSidebar"] [role="radiogroup"] {
            gap: 4px;
        }

        [data-testid="stSidebar"] [role="radio"] {
            padding: 10px 14px;
            border-radius: var(--radius);
            color: var(--text);
            font-size: 15px;
            font-weight: 700;
        }

        [data-testid="stSidebar"] [role="radio"][aria-checked="true"] {
            background: #DBEAFE;
            color: var(--brand);
        }

        [data-testid="stSidebar"] [role="radio"] p {
            font-size: 15px;
            font-weight: 700;
        }

        .hero {
            position: relative;
            padding: 92px 48px 42px;
            min-height: 260px;
            text-align: center;
            background:
                radial-gradient(circle at 50% 0%, rgba(59, 130, 246, 0.08), transparent 36%),
                var(--bg);
            color: var(--title);
        }

        .minimal-hero {
            position: relative;
            max-width: 960px;
            margin: 22px auto 16px;
            text-align: center;
            overflow: hidden;
            padding: 8px 120px 10px;
        }

        .minimal-hero h1 {
            position: relative;
            z-index: 1;
            margin: 0;
            color: #000000;
            font-size: 30px;
            line-height: 1.18;
            font-weight: 800;
            letter-spacing: -0.04em;
        }

        .minimal-hero p {
            position: relative;
            z-index: 1;
            margin: 10px auto 0;
            max-width: 760px;
            color: var(--muted);
            font-size: 14px;
            line-height: 1.6;
        }

        .find-hero {
            position: relative;
            max-width: 820px;
            margin: 18px auto 18px;
            text-align: center;
            overflow: hidden;
            padding: 8px 120px 10px;
        }

        .illustrated-hero {
            isolation: isolate;
        }

        .sticker-cluster,
        .sticker-shape,
        .sticker-orbit {
            pointer-events: none;
        }

        .sticker-cluster {
            position: absolute;
            z-index: 0;
            width: 150px;
            height: 96px;
            opacity: 0.96;
        }

        .kb-header {
            position: relative;
            min-height: 70px;
            margin: 4px 0 2px;
            display: flex;
            align-items: flex-start;
            justify-content: space-between;
            overflow: hidden;
            padding-right: 150px;
        }

        .kb-header > div:first-child {
            position: relative;
            z-index: 1;
        }

        .sticker-find {
            right: 2px;
            top: 0;
        }

        .sticker-qa {
            right: 8px;
            top: 0;
        }

        .sticker-kb {
            right: 4px;
            top: -8px;
        }

        .sticker-shape {
            position: absolute;
            display: block;
            border: 1px solid rgba(15, 23, 42, 0.06);
            box-shadow: 0 8px 18px rgba(15, 23, 42, 0.06);
        }

        .sticker-shape.mint {
            width: 66px;
            height: 58px;
            right: 66px;
            top: 24px;
            border-radius: 34% 66% 52% 48% / 58% 44% 56% 42%;
            background: #BFF7E8;
            transform: rotate(-8deg);
        }

        .sticker-shape.lavender {
            width: 54px;
            height: 54px;
            right: 24px;
            top: 8px;
            border-radius: 48% 52% 42% 58% / 48% 42% 58% 52%;
            background: #E9D5FF;
            transform: rotate(9deg);
        }

        .sticker-shape.lemon {
            width: 58px;
            height: 58px;
            right: 76px;
            top: 8px;
            border-radius: 50%;
            background: #FEF3C7;
            transform: rotate(-8deg);
        }

        .sticker-shape.blue {
            width: 54px;
            height: 54px;
            right: 22px;
            top: 32px;
            border-radius: 45% 55% 52% 48% / 54% 42% 58% 46%;
            background: #BFDBFE;
            transform: rotate(8deg);
        }

        .sticker-shape.green {
            width: 66px;
            height: 58px;
            right: 70px;
            top: 14px;
            border-radius: 32% 68% 50% 50% / 54% 44% 56% 46%;
            background: #BBF7D0;
            transform: rotate(-6deg);
        }

        .sticker-shape.peach {
            width: 50px;
            height: 50px;
            right: 24px;
            top: 38px;
            border-radius: 48% 52% 44% 56% / 50% 42% 58% 50%;
            background: #FED7AA;
            transform: rotate(10deg);
        }

        .sticker-lines {
            position: absolute;
            left: 18px;
            top: 20px;
            width: 30px;
            height: 4px;
            border-radius: 999px;
            background: #111827;
            box-shadow: 0 11px 0 #111827;
        }

        .sticker-lines::before {
            content: "";
            position: absolute;
            left: -8px;
            top: 2px;
            width: 8px;
            height: 8px;
            background: #111827;
            clip-path: polygon(50% 0%, 62% 38%, 100% 50%, 62% 62%, 50% 100%, 38% 62%, 0% 50%, 38% 38%);
        }

        .sticker-trophy {
            position: absolute;
            left: 18px;
            top: 14px;
            width: 18px;
            height: 22px;
            border: 4px solid #111827;
            border-top-width: 5px;
            border-radius: 4px 4px 10px 10px;
        }

        .sticker-trophy::before,
        .sticker-trophy::after {
            content: "";
            position: absolute;
            top: 2px;
            width: 9px;
            height: 12px;
            border: 3px solid #111827;
            border-radius: 999px;
        }

        .sticker-trophy::before {
            left: -11px;
            border-right: 0;
        }

        .sticker-trophy::after {
            right: -11px;
            border-left: 0;
        }

        .sticker-orbit {
            position: absolute;
            right: 4px;
            bottom: 5px;
            width: 38px;
            height: 10px;
            border: 5px solid #111827;
            border-radius: 999px;
            transform: rotate(-12deg);
            opacity: 0.9;
        }

        .sticker-pencil {
            position: absolute;
            left: 25px;
            top: 16px;
            width: 8px;
            height: 32px;
            border-radius: 999px;
            background: #111827;
            transform: rotate(-34deg);
        }

        .sticker-pencil::before {
            content: "";
            position: absolute;
            left: -3px;
            top: -8px;
            width: 14px;
            height: 10px;
            clip-path: polygon(50% 0, 100% 100%, 0 100%);
            background: #111827;
        }

        .sticker-search {
            position: absolute;
            left: 15px;
            top: 13px;
            width: 22px;
            height: 22px;
            border: 4px solid #111827;
            border-radius: 50%;
        }

        .sticker-search::after {
            content: "";
            position: absolute;
            width: 16px;
            height: 4px;
            right: -13px;
            bottom: -8px;
            border-radius: 999px;
            background: #111827;
            transform: rotate(45deg);
        }

        .sticker-book {
            position: absolute;
            left: 18px;
            top: 15px;
            width: 30px;
            height: 26px;
            border: 4px solid #111827;
            border-radius: 4px 8px 8px 4px;
            background: rgba(255, 255, 255, 0.42);
        }

        .sticker-book::before {
            content: "";
            position: absolute;
            left: 7px;
            top: -4px;
            width: 4px;
            height: 34px;
            background: #111827;
            border-radius: 999px;
        }

        .sticker-upload {
            position: absolute;
            left: 15px;
            top: 18px;
            width: 22px;
            height: 18px;
            border: 4px solid #111827;
            border-top: 0;
            border-radius: 0 0 6px 6px;
        }

        .sticker-upload::before {
            content: "";
            position: absolute;
            left: 7px;
            top: -16px;
            width: 4px;
            height: 22px;
            border-radius: 999px;
            background: #111827;
        }

        .sticker-upload::after {
            content: "";
            position: absolute;
            left: 3px;
            top: -17px;
            width: 12px;
            height: 12px;
            border-left: 4px solid #111827;
            border-top: 4px solid #111827;
            transform: rotate(45deg);
        }

        .find-hero h1 {
            position: relative;
            z-index: 1;
            margin: 0;
            color: var(--title);
            font-size: 34px;
            line-height: 1.2;
            font-weight: 800;
            letter-spacing: 0;
        }

        .find-hero p {
            position: relative;
            z-index: 1;
            max-width: 680px;
            margin: 10px auto 0;
            color: var(--muted);
            font-size: 14px;
            line-height: 1.6;
            font-weight: 400;
        }

        .find-section-title {
            margin: 18px 0 8px;
            color: var(--title);
            font-size: 15px;
            font-weight: 700;
        }

        .search-panel {
            padding: 12px;
            margin: 0 0 10px;
            border-radius: var(--radius);
            background: var(--card);
            border: 1px solid var(--line);
            box-shadow: var(--shadow);
        }

        .summary-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 12px;
            margin: 18px 0 18px;
        }

        .summary-card {
            padding: 14px 16px;
            border-radius: 12px;
            background: var(--card);
            border: 1px solid var(--line);
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);
        }

        .summary-card span {
            display: block;
            color: var(--muted);
            font-size: 12px;
            margin-bottom: 4px;
        }

        .summary-card strong {
            color: var(--title);
            font-size: 20px;
            font-weight: 800;
            word-break: break-word;
        }

        [data-testid="stDataFrame"] {
            overflow: hidden;
            border-radius: 12px;
            border: 1px solid var(--line);
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);
            background: var(--card);
        }

        .competition-card {
            padding: 12px;
            margin: 8px 0;
            border-radius: var(--radius);
            background: var(--card);
            border: 1px solid var(--line);
            box-shadow: var(--shadow);
        }

        .competition-main h3 {
            margin: 0 0 12px;
            color: var(--title);
            font-size: 16px;
            line-height: 1.5;
            font-weight: 800;
        }

        .competition-meta {
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
        }

        .meta-pill {
            display: inline-flex;
            padding: 6px 10px;
            border-radius: 999px;
            background: #F1F5F9;
            color: var(--text);
            font-size: 12px;
            font-weight: 600;
        }

        .competition-detail {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 14px;
            margin-top: 16px;
        }

        .competition-detail div {
            padding: 14px;
            border-radius: var(--radius);
            background: #F8FAFC;
            border: 1px solid var(--line-soft);
        }

        .competition-detail span {
            display: block;
            color: var(--muted);
            font-size: 13px;
            margin-bottom: 6px;
        }

        .competition-detail p {
            margin: 0;
            color: var(--text);
            font-size: 14px;
            line-height: 1.7;
        }

        .hero::after {
            display: none;
        }

        .hero h1 {
            position: relative;
            z-index: 1;
            margin: 0;
            color: var(--title);
            font-size: clamp(34px, 4vw, 48px);
            line-height: 1.16;
            font-weight: 800;
            letter-spacing: -0.04em;
        }

        .hero p {
            position: relative;
            z-index: 1;
            margin: 16px auto 0;
            max-width: 760px;
            color: var(--muted);
            font-size: 16px;
            line-height: 1.8;
        }

        .home-composer {
            max-width: 1040px;
            margin: -10px auto 0;
            padding: 22px;
            border-radius: var(--radius);
            background: var(--card);
            border: 1px solid var(--line);
            box-shadow: var(--shadow);
        }

        .composer-placeholder {
            min-height: 76px;
            color: var(--muted);
            font-size: 17px;
            line-height: 1.7;
        }

        .composer-tools, .tool-group, .quick-actions {
            display: flex;
            align-items: center;
            gap: 10px;
            flex-wrap: wrap;
        }

        .composer-tools {
            justify-content: space-between;
        }

        .quick-actions {
            justify-content: center;
            margin: 30px auto 0;
        }

        .tool-pill {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 9px 13px;
            border-radius: var(--radius);
            border: 1px solid var(--line);
            background: var(--card);
            color: var(--text);
            font-size: 14px;
            font-weight: 600;
            box-shadow: none;
        }

        .tool-pill.active {
            background: #DBEAFE;
            color: var(--brand);
            border-color: #BFDBFE;
        }

        .send-dot {
            width: 42px;
            height: 42px;
            display: grid;
            place-items: center;
            border-radius: var(--radius);
            background: var(--brand);
            color: #FFFFFF;
            font-size: 17px;
            font-weight: 700;
        }

        .section-title {
            margin: 0 0 5px;
            color: var(--title);
            font-size: 20px;
            font-weight: 800;
            letter-spacing: -0.03em;
        }

        .section-line {
            width: 44px;
            height: 2px;
            margin: 0 0 10px;
            border-radius: 999px;
            background: var(--line);
        }

        .kb-title {
            font-size: 20px;
            margin-bottom: 4px;
        }

        .kb-line {
            margin-bottom: 10px;
        }

        .kb-subtitle {
            margin: 18px 0 6px;
            color: var(--title);
            font-size: 18px;
            line-height: 1.3;
            font-weight: 800;
        }

        .glass-card, .art-card, .filter-card, .upload-card, .rule-card {
            border: 1px solid var(--line);
            background: var(--card);
            border-radius: var(--radius);
            box-shadow: var(--shadow);
        }

        .art-card {
            min-height: 150px;
            padding: 16px;
            transition: transform 160ms ease, box-shadow 160ms ease, border-color 160ms ease;
        }

        .art-card:hover {
            transform: translateY(-2px);
            box-shadow: var(--shadow);
            border-color: #CBD5E1;
        }

        .art-card .icon {
            width: 42px;
            height: 42px;
            display: grid;
            place-items: center;
            border-radius: var(--radius);
            background: #F1F5F9;
            color: var(--text);
            font-size: 20px;
        }

        .art-card h3 {
            margin: 12px 0 6px;
            color: var(--title);
            font-size: 20px;
            font-weight: 800;
        }

        .art-card p {
            margin: 0;
            color: var(--muted);
            line-height: 1.75;
            font-size: 14px;
        }

        .gradient-pill {
            display: none;
        }

        .upload-card, .filter-card, .rule-card {
            padding: 10px;
            margin-bottom: 10px;
        }

        .upload-card {
            max-width: 100%;
            padding: 12px 14px;
        }

        .filter-card {
            padding: 10px 12px;
        }

        .soft-alert {
            padding: 6px 10px;
            border-radius: 10px;
            background: transparent;
            border: 1px solid var(--line);
            color: var(--muted);
            font-size: 12px;
            font-weight: 500;
        }

        .kb-alert {
            margin-bottom: 12px;
        }

        .kb-inline-hint {
            min-height: 34px;
            display: flex;
            align-items: center;
        }

        .empty-state {
            padding: 18px 14px;
            text-align: center;
            color: var(--muted);
            border-radius: 10px;
            background: var(--card);
            border: 1px dashed #CBD5E1;
            box-shadow: var(--shadow);
        }

        .empty-state strong {
            display: block;
            margin-bottom: 6px;
            color: var(--title);
            font-size: 16px;
        }

        .table-wrap {
            overflow: hidden;
            border-radius: var(--radius);
            box-shadow: var(--shadow);
            border: 1px solid var(--line);
            background: var(--card);
        }

        .table-wrap + .row-card {
            margin-top: 0;
        }

        table.lux-table {
            width: 100%;
            border-collapse: collapse;
            table-layout: fixed;
            font-size: 14px;
        }

        .lux-table thead th {
            padding: 9px 10px;
            text-align: left;
            color: var(--title);
            background: #F1F5F9;
            font-weight: 700;
            border: none;
        }

        .lux-table tbody td {
            padding: 9px 10px;
            border: none;
            color: var(--text);
            vertical-align: top;
            line-height: 1.45;
            word-break: break-word;
        }

        .lux-table tbody tr:nth-child(even) {
            background: #F8FAFC;
        }

        .lux-table tbody tr:hover {
            background: #F1F5F9;
        }

        .row-card {
            padding: 7px 10px;
            margin-bottom: 0;
            border-radius: 0;
            background: var(--card);
            box-shadow: none;
            border: 1px solid var(--line);
            border-top: 0;
            transition: background 160ms ease, border-color 160ms ease;
        }

        .row-card:nth-of-type(even) {
            background: #F8FAFC;
        }

        .row-card:hover {
            transform: none;
            border-color: #CBD5E1;
            box-shadow: var(--shadow);
        }

        .chat-panel {
            position: relative;
            max-width: 960px;
            min-height: 34vh;
            margin: 0 auto;
            padding: 22px;
            border-radius: var(--radius);
            background: var(--card);
            border: 1px solid var(--line);
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
            overflow: hidden;
            isolation: isolate;
        }

        .chat-panel-stickers {
            position: absolute;
            inset: 0;
            z-index: 0;
            pointer-events: none;
            overflow: hidden;
        }

        .chat-sticker {
            position: absolute;
            display: block;
            opacity: 0.5;
            filter: drop-shadow(0 10px 18px rgba(15, 23, 42, 0.08));
        }

        .chat-sticker-note {
            right: 64px;
            top: 76px;
            width: 70px;
            height: 62px;
            border-radius: 34% 66% 48% 52% / 54% 42% 58% 46%;
            background: #BFF7E8;
            transform: rotate(-8deg);
        }

        .chat-sticker-note::before {
            content: "";
            position: absolute;
            left: 20px;
            top: 20px;
            width: 32px;
            height: 5px;
            border-radius: 999px;
            background: #111827;
            box-shadow: 0 13px 0 #111827;
        }

        .chat-sticker-note::after {
            content: "";
            position: absolute;
            left: 12px;
            top: 23px;
            width: 8px;
            height: 8px;
            background: #111827;
            clip-path: polygon(50% 0%, 62% 38%, 100% 50%, 62% 62%, 50% 100%, 38% 62%, 0% 50%, 38% 38%);
        }

        .chat-sticker-face {
            right: 154px;
            top: 118px;
            width: 56px;
            height: 56px;
            border-radius: 50%;
            background: #FEF3C7;
            transform: rotate(8deg);
        }

        .chat-sticker-face::before {
            content: "";
            position: absolute;
            left: 16px;
            top: 19px;
            width: 6px;
            height: 8px;
            border-radius: 999px;
            background: #111827;
            box-shadow: 18px 0 0 #111827;
        }

        .chat-sticker-face::after {
            content: "";
            position: absolute;
            left: 20px;
            top: 34px;
            width: 18px;
            height: 9px;
            border-bottom: 4px solid #111827;
            border-radius: 0 0 999px 999px;
        }

        .chat-sticker-search-mini {
            right: 22px;
            top: 150px;
            width: 58px;
            height: 58px;
            border-radius: 45% 55% 52% 48% / 54% 42% 58% 46%;
            background: #BFDBFE;
            transform: rotate(8deg);
        }

        .chat-sticker-search-mini::before {
            content: "";
            position: absolute;
            left: 15px;
            top: 14px;
            width: 23px;
            height: 23px;
            border: 5px solid #111827;
            border-radius: 50%;
        }

        .chat-sticker-search-mini::after {
            content: "";
            position: absolute;
            left: 37px;
            top: 37px;
            width: 18px;
            height: 5px;
            border-radius: 999px;
            background: #111827;
            transform: rotate(48deg);
        }

        .chat-sticker-spark {
            left: 52px;
            bottom: 54px;
            width: 56px;
            height: 56px;
            border-radius: 44% 56% 50% 50% / 58% 42% 58% 42%;
            background: #E9D5FF;
            transform: rotate(-10deg);
            opacity: 0.42;
        }

        .chat-sticker-spark::before {
            content: "";
            position: absolute;
            left: 19px;
            top: 18px;
            width: 18px;
            height: 18px;
            background: #111827;
            clip-path: polygon(50% 0%, 62% 38%, 100% 50%, 62% 62%, 50% 100%, 38% 62%, 0% 50%, 38% 38%);
        }

        .chat-sticker-spark::after {
            content: "";
            position: absolute;
            left: 18px;
            top: 39px;
            width: 22px;
            height: 4px;
            border-radius: 999px;
            background: #111827;
        }

        .chat-sticker-ring {
            right: 230px;
            bottom: 52px;
            width: 44px;
            height: 12px;
            border: 6px solid #111827;
            border-radius: 999px;
            transform: rotate(-14deg);
            opacity: 0.22;
        }

        .chat-panel::after {
            content: "";
            position: absolute;
            right: 72px;
            bottom: 0;
            width: 210px;
            height: 28px;
            border-radius: 90px 90px 0 0;
            background: #FED7AA;
            opacity: 0.32;
            z-index: 0;
            pointer-events: none;
        }

        .web-search-hint {
            max-width: 960px;
            margin: 0 auto 10px;
            padding: 8px 12px;
            border-radius: 12px;
            background: #FFFFFF;
            border: 1px solid #DBEAFE;
            color: #1E3A8A;
            font-size: 13px;
            font-weight: 600;
        }

        .custom-chat-spacer {
            height: 18px;
        }

        .custom-chat-shell {
            max-width: 960px;
            margin: 0 auto 14px;
            padding: 0;
            border-radius: 0;
            background: transparent;
            border: 0;
            box-shadow: none;
        }

        .custom-chat-shell [data-testid="stHorizontalBlock"] {
            gap: 8px;
            align-items: center;
        }

        .custom-chat-shell [data-testid="stForm"] {
            border: 0 !important;
            padding: 0 !important;
            background: transparent !important;
        }

        .custom-chat-shell div.stButton > button,
        .custom-chat-shell div.stFormSubmitButton > button {
            min-height: 42px;
            border-radius: 11px !important;
            box-shadow: none !important;
            transform: none !important;
            white-space: nowrap;
        }

        .custom-chat-shell div.stButton > button {
            background: #FFFFFF !important;
            color: #1E3A8A !important;
            border: 1px solid #BFDBFE !important;
            font-size: 13px;
        }

        .custom-chat-shell div.stFormSubmitButton > button {
            background: var(--brand) !important;
            color: #FFFFFF !important;
            border: 1px solid var(--brand) !important;
            font-size: 18px;
            font-weight: 800;
        }

        .custom-chat-shell .stTextInput {
            margin: 0;
        }

        .custom-chat-shell .stTextInput input {
            min-height: 42px;
            border-radius: 11px !important;
            border: 1px solid #CBD5E1 !important;
            background: #F8FAFC !important;
            color: #111827 !important;
            box-shadow: none !important;
            font-size: 14px;
        }

        .custom-chat-shell .stTextInput input:focus,
        .custom-chat-shell .stTextInput input:focus-visible,
        .custom-chat-shell .stTextInput input[aria-invalid="true"] {
            border: 1px solid #CBD5E1 !important;
            outline: none !important;
            box-shadow: none !important;
        }

        .custom-chat-shell .stTextInput input::placeholder {
            color: #64748B !important;
        }

        .chat-panel-title {
            position: relative;
            z-index: 1;
            display: flex;
            align-items: center;
            gap: 14px;
            padding: 0 0 12px;
            color: var(--muted);
            font-size: 14px;
        }

        .chat-panel-title strong {
            color: #000000;
            font-size: 18px;
            font-weight: 800;
        }

        .chat-panel-title strong::after {
            content: "";
            display: inline-block;
            width: 1px;
            height: 18px;
            margin-left: 14px;
            background: var(--line);
            vertical-align: -5px;
        }

        .chat-row {
            position: relative;
            z-index: 2;
            display: flex;
            margin: 12px 0;
        }

        .chat-row.user {
            justify-content: flex-end;
        }

        .chat-row.assistant {
            justify-content: flex-start;
        }

        .bubble {
            max-width: 72%;
            padding: 12px 14px;
            border-radius: var(--radius);
            line-height: 1.65;
            white-space: pre-wrap;
            box-shadow: none;
            font-size: 14px;
        }

        .chat-row.user .bubble {
            background: #EFF6FF;
            color: #1E3A8A;
            border: 1px solid #DBEAFE;
        }

        .chat-row.assistant .bubble {
            background: var(--card);
            border: 1px solid var(--line);
            color: var(--text);
        }

        .status-row {
            margin-top: 14px;
        }

        .chat-row.assistant .status-bubble {
            max-width: 520px;
            background: #E5E7EB;
            border: 1px solid #CBD5E1;
            color: #475569;
            font-size: 14px;
        }

        .reference-list {
            max-width: 860px;
            margin: 4px 0 18px;
        }

        .chat-panel [data-testid="stExpander"] {
            position: relative;
            z-index: 2;
            max-width: 860px;
            margin: 8px 0 10px;
            border: 1px solid var(--line) !important;
            border-radius: 12px !important;
            background: #F8FAFC !important;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
            overflow: hidden;
        }

        .chat-panel [data-testid="stExpander"] details {
            background: #F8FAFC !important;
        }

        .chat-panel [data-testid="stExpander"] summary {
            color: var(--title) !important;
            font-size: 13px !important;
            font-weight: 700 !important;
        }

        .reference-card {
            margin: 10px 0 0;
            padding: 12px 14px;
            border-radius: 12px;
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        }

        .reference-title {
            margin-bottom: 8px;
            color: var(--title);
            font-size: 13px;
            font-weight: 700;
        }

        .reference-body {
            color: var(--text);
            font-size: 13px;
            line-height: 1.7;
            white-space: pre-wrap;
        }

        .source-chip {
            display: inline-flex;
            margin: 8px 8px 0 0;
            padding: 5px 8px;
            border-radius: 8px;
            background: #FFFFFF;
            color: #1E3A8A;
            border: 1px solid #BFDBFE;
            font-size: 12px;
            font-weight: 600;
        }

        .inline-source {
            margin: 0 4px;
            vertical-align: baseline;
            font-family: inherit;
            white-space: nowrap;
        }

        .footer {
            margin: 24px 0 6px;
            text-align: center;
            color: var(--muted);
            font-size: 13px;
        }

        div.stButton > button, div.stDownloadButton > button {
            border: none;
            border-radius: var(--radius);
            padding: 0.44rem 0.75rem;
            background: var(--brand);
            color: #FFFFFF;
            font-weight: 700;
            box-shadow: var(--shadow);
            transition: background 160ms ease, transform 160ms ease;
        }

        div.stButton > button:hover, div.stDownloadButton > button:hover {
            transform: translateY(-1px);
            background: var(--brand-hover);
            color: #FFFFFF;
            box-shadow: var(--shadow);
        }

        div.stButton > button:disabled {
            background: #CBD5E1;
            color: #FFFFFF;
            opacity: 1;
        }

        .danger-button div.stButton > button {
            background: var(--danger-bg);
            color: var(--danger);
            border: 1px solid var(--danger-border);
            box-shadow: none;
        }

        .danger-button div.stButton > button:hover {
            background: #FEE2E2;
            color: #B91C1C;
        }

        [data-testid="stFileUploader"] {
            padding: 0;
            border-radius: var(--radius);
            background: transparent;
            border: none;
        }

        [data-testid="stFileUploaderDropzone"] {
            border-radius: 10px;
            border: 1px solid #CBD5E1;
            background: var(--card);
            min-height: 40px;
            padding: 8px 12px !important;
        }

        [data-testid="stFileUploaderDropzone"]::before {
            content: "▣  PDF上传";
            color: var(--muted);
            font-size: 14px;
            font-weight: 500;
        }

        .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {
            border-radius: var(--radius) !important;
            border-color: var(--line) !important;
            background: var(--card) !important;
            box-shadow: none !important;
            color: var(--text) !important;
        }

        .stTextInput input:focus, .stTextArea textarea:focus {
            border-color: var(--brand) !important;
            box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.12) !important;
        }

        [data-testid="stChatInput"] {
            border-radius: var(--radius);
            background: #F1F5F9;
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.06);
            border: 1px solid var(--line) !important;
            max-width: 960px;
            margin: 0 auto 14px;
        }

        [data-testid="stChatInput"]:focus,
        [data-testid="stChatInput"]:focus-within {
            border-color: var(--line) !important;
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.06) !important;
            outline: none !important;
        }

        [data-testid="stChatInput"] *,
        [data-testid="stChatInput"] *:focus,
        [data-testid="stChatInput"] *:focus-visible,
        [data-testid="stChatInput"] *:focus-within {
            border-color: var(--line) !important;
            outline-color: transparent !important;
            box-shadow: none !important;
        }

        [data-testid="stChatInput"] textarea {
            background: #F1F5F9 !important;
            color: #111827 !important;
            caret-color: #111827 !important;
            -webkit-text-fill-color: #111827 !important;
            border: none !important;
            outline: none !important;
            box-shadow: none !important;
        }

        [data-testid="stChatInput"] textarea::placeholder {
            color: #64748B !important;
        }

        [data-testid="stChatInput"] button {
            background: var(--brand) !important;
            color: #FFFFFF !important;
            border-radius: 10px !important;
            border: none !important;
        }

        [data-testid="stChatInput"] button:hover {
            background: var(--brand-hover) !important;
        }

        [data-testid="stBottomBlockContainer"],
        [data-testid="stBottom"] {
            background: #E5E7EB !important;
        }

        @media (max-width: 900px) {
            .main-shell {
                padding: 20px 16px 28px;
            }
            .qing-topbar {
                padding: 0 16px;
            }
            .top-nav-shell {
                padding: 16px;
            }
            .top-logo {
                font-size: 21px;
                gap: 9px;
            }
            .brand-svg-logo {
                width: 50px;
                height: 38px;
                flex-basis: 50px;
            }
            .brand-full-logo {
                width: 148px;
                height: 38px;
                flex-basis: 148px;
            }
            .hero {
                padding: 64px 20px 36px;
            }
            .minimal-hero {
                margin: 36px auto 24px;
                padding: 8px 12px 10px;
            }
            .find-hero {
                padding: 8px 12px 10px;
            }
            .sticker-cluster {
                display: none;
            }
            .chat-panel-stickers,
            .chat-panel::after {
                display: none;
            }
            .kb-header {
                min-height: 0;
                padding-right: 0;
            }
            .summary-grid, .competition-detail {
                grid-template-columns: 1fr;
            }
            .bubble {
                max-width: 92%;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_shell_start() -> None:
    st.markdown('<main class="main-shell">', unsafe_allow_html=True)


def page_shell_end() -> None:
    st.markdown("</main>", unsafe_allow_html=True)
