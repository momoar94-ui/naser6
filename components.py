"""
ui.components
-------------
اجزای مشترک رابط کاربری و هِلپر اجرای امن مدل با نمایش جریانی.
"""

from __future__ import annotations

from typing import Dict, List, Optional

import streamlit as st

from core.config import LLMSettings
from core.llm_client import OllamaClient, OllamaError, strip_thinking


@st.cache_resource(show_spinner=False)
def get_client(host: str, timeout: int) -> OllamaClient:
    """کلاینت را برای هر (host, timeout) یک‌بار می‌سازد و بازاستفاده می‌کند."""
    return OllamaClient(host=host, timeout=timeout)


@st.cache_data(ttl=45, show_spinner=False)
def fetch_models(host: str) -> Dict[str, object]:
    """فهرست مدل‌های نصب‌شده + وضعیت اتصال (کش کوتاه‌مدت)."""
    client = OllamaClient(host=host)
    try:
        return {"ok": True, "models": client.list_models(), "error": ""}
    except OllamaError as exc:
        return {"ok": False, "models": [], "error": str(exc)}


def run_llm(
    client: OllamaClient,
    settings: LLMSettings,
    system_prompt: str,
    user_prompt: str,
    history: Optional[List[Dict[str, str]]] = None,
) -> str:
    """
    اجرای یک درخواست به مدل با نمایش جریانی و مدیریت خطا.
    خروجی: متن کامل تولیدشده (رشتهٔ خالی در صورت خطا).
    """
    messages: List[Dict[str, str]] = [{"role": "system", "content": system_prompt}]
    if history:
        messages.extend(history)
    messages.append({"role": "user", "content": user_prompt})

    try:
        stream = strip_thinking(client.chat_stream(messages, settings))
        result = st.write_stream(stream)
        return result if isinstance(result, str) else "".join(result)
    except OllamaError as exc:
        st.error(f"❌ {exc}")
    except Exception as exc:  # noqa: BLE001 — جلوگیری از کرش کل برنامه
        st.error(f"❌ خطای پیش‌بینی‌نشده در اجرای مدل: {exc}")
    return ""


def section_card(title: str, description: str = "") -> None:
    """کارت عنوان یک بخش."""
    desc = f"<div style='font-size:13px;color:#475569'>{description}</div>" if description else ""
    st.markdown(
        f"<div class='section-card'><div class='section-title'>{title}</div>{desc}</div>",
        unsafe_allow_html=True,
    )


def download_row(text: str, base_name: str, key_prefix: str) -> None:
    """دکمه‌های دانلود خروجی یک ماژول."""
    if not text.strip():
        return
    col1, col2 = st.columns(2)
    col1.download_button(
        "⬇️ دانلود Markdown", data=text.encode("utf-8"),
        file_name=f"{base_name}.md", mime="text/markdown",
        key=f"{key_prefix}_md", use_container_width=True,
    )
    col2.download_button(
        "⬇️ دانلود متن ساده", data=text.encode("utf-8"),
        file_name=f"{base_name}.txt", mime="text/plain",
        key=f"{key_prefix}_txt", use_container_width=True,
    )


def require_case(case) -> bool:
    """بررسی اینکه حداقل دادهٔ لازم برای تحلیل وارد شده است."""
    if case.is_empty:
        st.warning(
            "ابتدا در تب «📋 پروندهٔ بیمار» حداقل شکایت اصلی و شرح حال را وارد کنید."
        )
        return False
    return True
