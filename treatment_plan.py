"""
modules.treatment_plan
----------------------
تب ۳: طراحی طرح درمان و مداخلات مبتنی بر شواهد.
"""

from __future__ import annotations

import streamlit as st

from core.prompts import (SYSTEM_TREATMENT, build_context_message,
                          build_treatment_task)
from core.state import collect_case, get_output, set_output
from ui.components import download_row, require_case, run_llm, section_card
from ui.styles import clinical_note

MODALITIES = [
    "CBT (شناختی-رفتاری)", "طرحواره‌درمانی", "ACT (پذیرش و تعهد)",
    "DBT (رفتاردرمانی دیالکتیکی)", "EMDR / درمان تروما-محور",
    "روان‌پویشی کوتاه‌مدت (STPP)", "فعال‌سازی رفتاری", "مواجهه و جلوگیری از پاسخ (ERP)",
    "مصاحبهٔ انگیزشی", "خانواده‌درمانی / زوج‌درمانی", "درمان یکپارچه‌نگر (Integrative)",
]

SETTINGS = ["انفرادی حضوری", "انفرادی آنلاین", "گروهی", "زوجی/خانوادگی", "ترکیبی"]


def render(client, settings) -> None:
    """رندر تب طرح درمان."""
    section_card(
        "🗺 طرح درمان و مداخلات",
        "تولید نقشهٔ راه درمانی فازبندی‌شده، جلسه‌به‌جلسه، با تکالیف خانگی، "
        "شاخص‌های سنجش و مدیریت موانع.",
    )

    case = collect_case()
    if not require_case(case):
        return

    if not get_output("formulation"):
        clinical_note(
            "پیشنهاد می‌شود ابتدا در تب «فرمول‌بندی» تحلیل کیس را تولید کنید تا "
            "طرح درمان بر پایهٔ مدل تبیینی ساخته شود."
        )

    c1, c2, c3 = st.columns(3)
    modality = c1.selectbox("رویکرد اصلی درمان", MODALITIES)
    sessions = c2.number_input("تعداد جلسات", min_value=4, max_value=100, value=16, step=2)
    setting = c3.selectbox("قالب درمان", SETTINGS)

    notes = st.text_area(
        "ملاحظات، محدودیت‌ها و ترجیحات (اختیاری)",
        height=90,
        placeholder="مثال: مراجع محدودیت مالی دارد؛ تجربهٔ شکست در درمان قبلی؛ "
                    "مقاومت نسبت به تکالیف نوشتاری؛ ملاحظات فرهنگی خاص…",
    )

    include_formulation = st.checkbox(
        "استفاده از فرمول‌بندی تولیدشده به‌عنوان مبنای طرح درمان",
        value=bool(get_output("formulation")),
    )

    if st.button("🧭 تولید طرح درمان", type="primary", use_container_width=True):
        blocks = [build_context_message(case)]
        if include_formulation and get_output("formulation"):
            blocks.append("## فرمول‌بندی بالینی تأییدشده\n" + get_output("formulation"))
        if get_output("diagnosis"):
            blocks.append("## جمع‌بندی تشخیصی\n" + get_output("diagnosis"))
        blocks.append(build_treatment_task(modality, int(sessions), setting, notes))

        st.markdown("### 🧭 طرح درمان پیشنهادی")
        with st.spinner("در حال طراحی پروتکل درمانی…"):
            output = run_llm(client, settings, SYSTEM_TREATMENT, "\n\n---\n\n".join(blocks))
        if output:
            set_output("treatment", output)
            st.success("طرح درمان تولید و در گزارش نهایی ثبت شد.")

    existing = get_output("treatment")
    if existing:
        with st.expander("📄 آخرین طرح درمان ذخیره‌شده"):
            st.markdown(existing)
            download_row(existing, "treatment_plan", "tx")
