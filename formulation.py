"""
modules.formulation
-------------------
تب ۲: فرمول‌بندی و نظریه‌پردازی بالینی کیس.
"""

from __future__ import annotations

import streamlit as st

from core.prompts import (FORMULATION_TEMPLATES, SYSTEM_FORMULATION,
                          build_context_message, build_formulation_task)
from core.state import collect_case, get_output, set_output
from ui.components import download_row, require_case, run_llm, section_card

DEPTH_LEVELS = ["فشرده (خلاصهٔ کاربردی)", "استاندارد بالینی", "عمیق و آموزشی (سوپرویژن)"]


def render(client, settings) -> None:
    """رندر تب فرمول‌بندی بالینی."""
    section_card(
        "🧩 فرمول‌بندی و نظریه‌پردازی بالینی",
        "تبدیل داده‌های پرونده به یک مدل تبیینی منسجم: چرا این فرد، با این تاریخچه، "
        "اکنون این نشانه‌ها را دارد؟",
    )

    case = collect_case()
    if not require_case(case):
        return

    c1, c2 = st.columns([2, 1])
    approaches = c1.multiselect(
        "رویکردهای نظری موردنظر",
        options=list(FORMULATION_TEMPLATES.keys()),
        default=["شناختی-رفتاری (CBT)", "طرحواره‌درمانی (Schema)",
                 "زیستی-روانی-اجتماعی (Bio-Psycho-Social)"],
    )
    depth = c2.selectbox("عمق تحلیل", DEPTH_LEVELS, index=1)

    focus = st.text_input(
        "پرسش کانونی (اختیاری)",
        placeholder="مثال: نقش طرحوارهٔ رهاشدگی در الگوی روابط ناپایدار مراجع را تحلیل کن.",
    )

    if st.button("🚀 تولید فرمول‌بندی", type="primary", use_container_width=True):
        if not approaches:
            st.warning("حداقل یک رویکرد نظری انتخاب کنید.")
            return

        task = build_formulation_task(approaches, depth)
        if focus.strip():
            task += f"\n\n## تمرکز ویژهٔ درخواستی درمانگر\n{focus.strip()}"

        user_prompt = f"{build_context_message(case)}\n\n---\n{task}"

        st.markdown("### 🧠 خروجی فرمول‌بندی")
        with st.spinner("در حال تحلیل کیس… (بسته به مدل ۳۰ ثانیه تا چند دقیقه)"):
            output = run_llm(client, settings, SYSTEM_FORMULATION, user_prompt)
        if output:
            set_output("formulation", output)
            st.success("فرمول‌بندی تولید و در گزارش نهایی ثبت شد.")

    existing = get_output("formulation")
    if existing:
        with st.expander("📄 آخرین فرمول‌بندی ذخیره‌شده", expanded=False):
            st.markdown(existing)
            download_row(existing, "case_formulation", "form")
