"""
modules.chat_dsm
----------------
تب ۱: چت تعاملی تشخیصی مبتنی بر DSM-5-TR.
"""

from __future__ import annotations

import streamlit as st

from core.llm_client import OllamaError, strip_thinking
from core.prompts import (SYSTEM_DSM_CHAT, TASK_DIAGNOSTIC_SUMMARY,
                          build_context_message)
from core.state import collect_case, set_output
from ui.components import download_row, section_card
from ui.styles import clinical_note

# پرسش‌های آماده برای شروع سریع گفتگو
QUICK_PROMPTS = {
    "🔍 غربال تشخیصی اولیه": "بر اساس پروندهٔ فعلی، محتمل‌ترین حوزه‌های تشخیصی را غربال کن "
                              "و بگو برای تفکیک آن‌ها چه اطلاعاتی کم است.",
    "❓ پرسش‌های معیارمحور": "پنج پرسش بالینی دقیق و معیارمحور بپرس که بیشترین توان "
                             "تفکیک تشخیصی را برای این کیس دارند.",
    "⚖️ تشخیص افتراقی": "تشخیص‌های افتراقی این کیس را با دلیل تأیید/رد هرکدام فهرست کن.",
    "🩺 رد علل طبی": "چه علل طبی، دارویی یا ناشی از مواد باید پیش از تشخیص روان‌پزشکی "
                    "رد شوند و با چه بررسی‌هایی؟",
    "🚨 ارزیابی خطر": "ارزیابی ساختاریافتهٔ خطر خودکشی/آسیب را برای این کیس انجام بده و "
                     "عناصر یک برنامهٔ ایمنی را پیشنهاد کن.",
}


def _system_prompt() -> str:
    """پرامپت سیستمی همراه با زمینهٔ پرونده."""
    case = collect_case()
    return f"{SYSTEM_DSM_CHAT}\n\n# زمینهٔ پروندهٔ جاری\n{build_context_message(case)}"


def _send(client, settings, user_text: str) -> None:
    """افزودن پیام کاربر، دریافت پاسخ مدل و ثبت در تاریخچه."""
    history = st.session_state.chat_messages
    history.append({"role": "user", "content": user_text})

    with st.chat_message("user", avatar="🧑‍⚕️"):
        st.markdown(user_text)

    messages = [{"role": "system", "content": _system_prompt()}] + history
    with st.chat_message("assistant", avatar="🧠"):
        try:
            answer = st.write_stream(strip_thinking(client.chat_stream(messages, settings)))
            answer = answer if isinstance(answer, str) else "".join(answer)
        except OllamaError as exc:
            st.error(f"❌ {exc}")
            history.pop()
            return

    history.append({"role": "assistant", "content": answer})


def render(client, settings) -> None:
    """رندر تب چت تشخیصی."""
    section_card(
        "💬 مشاورهٔ تشخیصی تعاملی — DSM-5-TR",
        "گفتگوی معیارمحور برای پالایش فرضیه‌های تشخیصی. مدل، نشانه‌ها را به معیارهای "
        "DSM-5-TR نگاشت می‌کند و اطلاعات مفقود را می‌پرسد.",
    )
    clinical_note(
        "خروجی مدل «فرضیه» است نه تشخیص قطعی؛ شماره و کد معیارها را با متن اصلی "
        "DSM-5-TR راستی‌آزمایی کنید."
    )

    # --- دکمه‌های شروع سریع ---
    cols = st.columns(len(QUICK_PROMPTS))
    for col, (label, prompt) in zip(cols, QUICK_PROMPTS.items()):
        if col.button(label, use_container_width=True, key=f"qp_{label}"):
            st.session_state["_pending_prompt"] = prompt

    # --- تاریخچهٔ گفتگو ---
    box = st.container(height=520, border=True)
    with box:
        if not st.session_state.chat_messages:
            st.info("گفتگو را با یکی از دکمه‌های بالا یا نوشتن پرسش خود آغاز کنید.")
        for msg in st.session_state.chat_messages:
            avatar = "🧑‍⚕️" if msg["role"] == "user" else "🧠"
            with st.chat_message(msg["role"], avatar=avatar):
                st.markdown(msg["content"])

        pending = st.session_state.pop("_pending_prompt", None)
        if pending:
            _send(client, settings, pending)

        user_input = st.chat_input("پرسش بالینی خود را بنویسید…", key="dsm_chat_input")
        if user_input:
            _send(client, settings, user_input)

    # --- ابزارهای پایین چت ---
    st.divider()
    c1, c2 = st.columns([2, 1])

    if c1.button("📑 تولید جمع‌بندی تشخیصی ساختاریافته", type="primary",
                 use_container_width=True):
        with st.spinner("در حال تدوین جمع‌بندی تشخیصی…"):
            messages = ([{"role": "system", "content": _system_prompt()}]
                        + st.session_state.chat_messages
                        + [{"role": "user", "content": TASK_DIAGNOSTIC_SUMMARY}])
            try:
                st.markdown("### 📑 جمع‌بندی تشخیصی")
                out = st.write_stream(strip_thinking(client.chat_stream(messages, settings)))
                out = out if isinstance(out, str) else "".join(out)
                set_output("diagnosis", out)
                st.success("جمع‌بندی تشخیصی در بخش گزارش ثبت شد.")
            except OllamaError as exc:
                st.error(f"❌ {exc}")

    if c2.button("🧹 پاک‌کردن گفتگو", use_container_width=True):
        st.session_state.chat_messages = []
        st.rerun()

    saved = st.session_state.outputs.get("diagnosis", "")
    if saved:
        with st.expander("📄 آخرین جمع‌بندی تشخیصی ذخیره‌شده"):
            st.markdown(saved)
            download_row(saved, "diagnostic_summary", "diag")
