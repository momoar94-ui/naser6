"""
ui.sidebar
----------
نوار کناری: وضعیت موتور محلی، انتخاب مدل، پارامترها و مدیریت پرونده‌ها.
"""

from __future__ import annotations

from typing import Tuple

import streamlit as st

from core import storage
from core.config import (APP_VERSION, CONTEXT_WINDOWS, DEFAULT_HOST,
                         LLMSettings, SUGGESTED_MODELS)
from core.llm_client import OllamaClient
from core.state import collect_case, push_case_to_widgets, reset_all
from ui.components import fetch_models, get_client


def render_sidebar() -> Tuple[OllamaClient, LLMSettings]:
    """رندر نوار کناری و بازگرداندن کلاینت و تنظیمات جاری."""
    settings: LLMSettings = st.session_state.llm

    with st.sidebar:
        st.markdown("### ⚙️ موتور هوش مصنوعی محلی")

        # ---------------------------------------------------- اتصال و مدل
        host = st.text_input("آدرس سرویس Ollama", value=settings.host, key="cfg_host")
        settings.host = host.strip() or DEFAULT_HOST

        c1, c2 = st.columns([3, 1])
        if c2.button("🔄", help="بررسی مجدد اتصال", use_container_width=True):
            fetch_models.clear()

        status = fetch_models(settings.host)
        models = list(status["models"])

        if status["ok"]:
            c1.markdown(
                f"<span class='badge badge-ok'>متصل • {len(models)} مدل نصب‌شده</span>",
                unsafe_allow_html=True,
            )
        else:
            c1.markdown("<span class='badge badge-err'>قطع</span>", unsafe_allow_html=True)
            st.error(status["error"])
            with st.expander("راهنمای رفع مشکل"):
                st.code("ollama serve\nollama pull qwen2.5:14b-instruct", language="bash")

        if models:
            index = models.index(settings.model) if settings.model in models else 0
            settings.model = st.selectbox("مدل زبانی", models, index=index, key="cfg_model")
        else:
            settings.model = st.text_input("نام مدل", value=settings.model, key="cfg_model_txt")

        with st.expander("💡 مدل‌های پیشنهادی"):
            for name, desc in SUGGESTED_MODELS.items():
                st.markdown(f"**`{name}`** — {desc}")

        # ---------------------------------------------------- پارامترها
        with st.expander("🎛 پارامترهای استنتاج"):
            settings.temperature = st.slider(
                "دمای مدل (Temperature)", 0.0, 1.0, settings.temperature, 0.05,
                help="برای کار بالینی مقدار ۰٫۲ تا ۰٫۴ توصیه می‌شود.",
            )
            settings.top_p = st.slider("Top-p", 0.1, 1.0, settings.top_p, 0.05)
            settings.num_ctx = st.select_slider(
                "طول زمینه (Context)", options=CONTEXT_WINDOWS, value=settings.num_ctx,
                help="هرچه بزرگ‌تر، حافظهٔ بیشتر ولی مصرف RAM بالاتر.",
            )
            settings.num_predict = st.slider(
                "حداکثر توکن خروجی", 512, 8192, settings.num_predict, 256
            )
            settings.timeout = st.slider("Timeout (ثانیه)", 120, 1800, settings.timeout, 60)

        st.divider()

        # ---------------------------------------------------- مدیریت پرونده
        st.markdown("### 🗂 مدیریت پرونده")

        if st.button("🆕 پروندهٔ جدید", use_container_width=True):
            reset_all()
            st.rerun()

        if st.button("💾 ذخیرهٔ پروندهٔ فعلی", use_container_width=True, type="primary"):
            case = collect_case()
            path = storage.save_case(case, st.session_state.chat_messages,
                                     st.session_state.outputs)
            st.success(f"ذخیره شد: {path.name}")

        saved = storage.list_cases()
        if saved:
            chosen = st.selectbox("پرونده‌های ذخیره‌شده", saved, key="cfg_saved_case")
            b1, b2 = st.columns(2)
            if b1.button("📂 بارگذاری", use_container_width=True):
                bundle = storage.load_case(chosen)
                push_case_to_widgets(bundle["case"])
                st.session_state.chat_messages = bundle["chat"]
                st.session_state.outputs.update(bundle["outputs"])
                st.session_state.loaded_case_name = chosen
                st.success("پرونده بارگذاری شد.")
                st.rerun()
            if b2.button("🗑 حذف", use_container_width=True):
                storage.delete_case(chosen)
                st.warning("پرونده حذف شد.")
                st.rerun()
        else:
            st.caption("هنوز پرونده‌ای ذخیره نشده است.")

        st.divider()
        st.caption(
            f"نسخهٔ {APP_VERSION} • پردازش کاملاً محلی 🔒\n\n"
            "هیچ داده‌ای از این دستگاه خارج نمی‌شود."
        )

    return get_client(settings.host, settings.timeout), settings
