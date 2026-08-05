"""
ui.styles
---------
CSS اختصاصی: راست‌چین‌سازی کامل، فونت فارسی و تم بالینی مدرن.
"""

from __future__ import annotations

import streamlit as st

_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;600;700&display=swap');

html, body, [class*="css"], .stMarkdown, .stTextInput, .stTextArea,
.stSelectbox, .stMultiSelect, button, input, textarea, label {
    font-family: 'Vazirmatn', Tahoma, "Segoe UI", sans-serif !important;
}

/* راست‌چین‌سازی بدنهٔ اصلی و نوار کناری */
section.main .block-container, section[data-testid="stSidebar"] > div {
    direction: rtl;
    text-align: right;
}
section.main .block-container { padding-top: 1.6rem; max-width: 1250px; }

/* هدر برنامه */
.app-header {
    background: linear-gradient(120deg, #0F766E 0%, #0891B2 55%, #1E40AF 100%);
    color: #fff; padding: 22px 28px; border-radius: 18px; margin-bottom: 18px;
    box-shadow: 0 10px 28px rgba(15,118,110,.22);
}
.app-header h1 { margin: 0; font-size: 27px; font-weight: 700; }
.app-header p  { margin: 6px 0 0; opacity: .92; font-size: 14px; }

/* کارت‌ها و کادر بخش‌ها */
.section-card {
    background:#fff; border:1px solid #E2E8F0; border-radius:14px;
    padding:18px 20px; margin-bottom:14px; box-shadow:0 2px 10px rgba(15,23,42,.05);
}
.section-title { font-weight:700; color:#0F766E; font-size:17px; margin-bottom:6px; }

/* نشان وضعیت اتصال */
.badge { display:inline-block; padding:4px 12px; border-radius:999px;
         font-size:12px; font-weight:600; }
.badge-ok   { background:#DCFCE7; color:#166534; }
.badge-err  { background:#FEE2E2; color:#991B1B; }
.badge-warn { background:#FEF3C7; color:#92400E; }

/* هشدار بالینی */
.clinical-note {
    background:#FFFBEB; border-right:5px solid #F59E0B; border-radius:10px;
    padding:12px 16px; font-size:13px; color:#78350F; margin:10px 0;
}

/* تب‌ها */
.stTabs [data-baseweb="tab-list"] { gap: 6px; direction: rtl; }
.stTabs [data-baseweb="tab"] {
    background:#F1F5F9; border-radius:10px 10px 0 0; padding:10px 18px; font-weight:600;
}
.stTabs [aria-selected="true"] { background:#0F766E !important; color:#fff !important; }

/* دکمه‌ها */
.stButton > button {
    border-radius:10px; font-weight:600; border:1px solid #0F766E;
    transition: all .15s ease-in-out;
}
.stButton > button:hover { transform: translateY(-1px); }

/* پیام‌های چت */
[data-testid="stChatMessage"] { direction: rtl; text-align: right; border-radius:14px; }

/* جداول خروجی مدل */
.stMarkdown table { width:100%; border-collapse:collapse; font-size:14px; }
.stMarkdown th, .stMarkdown td { border:1px solid #CBD5E1; padding:7px 9px; text-align:right; }
.stMarkdown th { background:#F0FDFA; }

#MainMenu, footer { visibility: hidden; }
</style>
"""


def inject_css() -> None:
    """تزریق استایل‌ها در ابتدای اجرای برنامه."""
    st.markdown(_CSS, unsafe_allow_html=True)


def app_header(title: str, subtitle: str) -> None:
    """هدر گرافیکی بالای صفحه."""
    st.markdown(
        f"<div class='app-header'><h1>🧠 {title}</h1><p>{subtitle}</p></div>",
        unsafe_allow_html=True,
    )


def clinical_note(text: str) -> None:
    """نمایش یادداشت/هشدار بالینی."""
    st.markdown(f"<div class='clinical-note'>⚠️ {text}</div>", unsafe_allow_html=True)
