"""
modules.report_view
-------------------
تب ۴: تولید، پیش‌نمایش و خروجی‌گیری گزارش جامع بالینی.
"""

from __future__ import annotations

from datetime import datetime

import streamlit as st

from core.prompts import (SYSTEM_DSM_CHAT, SYSTEM_FORMULATION, SYSTEM_REPORT,
                          SYSTEM_TREATMENT, TASK_DIAGNOSTIC_SUMMARY,
                          TASK_FINAL_REPORT, build_context_message,
                          build_formulation_task, build_treatment_task)
from core.report import build_report_markdown, markdown_to_html
from core.state import collect_case, get_output, set_output
from ui.components import require_case, run_llm, section_card
from ui.styles import clinical_note


def _auto_pipeline(client, settings, case) -> None:
    """اجرای زنجیره‌ای هر سه ماژول تحلیلی به‌صورت خودکار."""
    steps = [
        ("جمع‌بندی تشخیصی", "diagnosis", SYSTEM_DSM_CHAT,
         f"{build_context_message(case)}\n\n---\n{TASK_DIAGNOSTIC_SUMMARY}"),
        ("فرمول‌بندی بالینی", "formulation", SYSTEM_FORMULATION,
         f"{build_context_message(case)}\n\n---\n"
         + build_formulation_task(
             ["شناختی-رفتاری (CBT)", "طرحواره‌درمانی (Schema)",
              "زیستی-روانی-اجتماعی (Bio-Psycho-Social)"], "استاندارد بالینی")),
        ("طرح درمان", "treatment", SYSTEM_TREATMENT, ""),  # پرامپت پویا در حلقه ساخته می‌شود
    ]

    for title, key, system, prompt in steps:
        if key == "treatment":
            prompt = "\n\n---\n\n".join([
                build_context_message(case),
                "## فرمول‌بندی\n" + get_output("formulation"),
                "## جمع‌بندی تشخیصی\n" + get_output("diagnosis"),
                build_treatment_task("درمان یکپارچه‌نگر (Integrative)", 16,
                                     "انفرادی حضوری", ""),
            ])
        with st.status(f"در حال تولید: {title}…", expanded=True):
            output = run_llm(client, settings, system, prompt)
            if output:
                set_output(key, output)


def render(client, settings) -> None:
    """رندر تب گزارش جامع."""
    section_card(
        "📄 گزارش جامع بالینی",
        "مونتاژ خروجی همهٔ ماژول‌ها در یک سند رسمی، ساختاریافته و قابل چاپ.",
    )

    case = collect_case()
    if not require_case(case):
        return

    ready = {
        "جمع‌بندی تشخیصی": bool(get_output("diagnosis")),
        "فرمول‌بندی": bool(get_output("formulation")),
        "طرح درمان": bool(get_output("treatment")),
    }
    cols = st.columns(3)
    for col, (label, ok) in zip(cols, ready.items()):
        col.markdown(
            f"<span class='badge {'badge-ok' if ok else 'badge-warn'}'>"
            f"{'✅' if ok else '⏳'} {label}</span>",
            unsafe_allow_html=True,
        )

    st.write("")
    c1, c2 = st.columns(2)

    if c1.button("⚡ تولید خودکار همهٔ بخش‌ها", use_container_width=True):
        _auto_pipeline(client, settings, case)
        st.success("همهٔ بخش‌ها تولید شدند.")

    if c2.button("✍️ تدوین گزارش یکپارچهٔ نهایی", type="primary", use_container_width=True):
        material = "\n\n---\n\n".join(filter(None, [
            build_context_message(case),
            "## جمع‌بندی تشخیصی\n" + get_output("diagnosis"),
            "## فرمول‌بندی\n" + get_output("formulation"),
            "## طرح درمان\n" + get_output("treatment"),
        ]))
        st.markdown("### ✍️ گزارش یکپارچه")
        with st.spinner("در حال تدوین گزارش نهایی…"):
            output = run_llm(client, settings, SYSTEM_REPORT,
                             f"{material}\n\n---\n{TASK_FINAL_REPORT}")
        if output:
            set_output("report", output)

    st.divider()
    extra = st.text_area(
        "یادداشت‌های تکمیلی درمانگر (به گزارش افزوده می‌شود)", height=110, key="report_extra"
    )

    # ------------------------------------------------------------- خروجی
    md_report = build_report_markdown(case, st.session_state.outputs, extra)
    html_report = markdown_to_html(md_report, title=f"گزارش بالینی {case.case_code or ''}")
    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    base = f"clinical_report_{case.case_code or 'case'}_{stamp}"

    d1, d2, d3 = st.columns(3)
    d1.download_button("⬇️ خروجی HTML (قابل چاپ / PDF)", data=html_report.encode("utf-8"),
                       file_name=f"{base}.html", mime="text/html", use_container_width=True)
    d2.download_button("⬇️ خروجی Markdown", data=md_report.encode("utf-8"),
                       file_name=f"{base}.md", mime="text/markdown", use_container_width=True)
    d3.download_button("⬇️ دادهٔ خام پرونده (JSON)",
                       data=__import__("json").dumps(
                           {"case": case.to_dict(), "outputs": st.session_state.outputs},
                           ensure_ascii=False, indent=2).encode("utf-8"),
                       file_name=f"{base}.json", mime="application/json",
                       use_container_width=True)

    clinical_note(
        "برای تهیهٔ PDF: فایل HTML را در مرورگر باز کنید و با Ctrl+P گزینهٔ "
        "«Save as PDF» را انتخاب کنید (فونت فارسی و راست‌چین حفظ می‌شود)."
    )

    with st.expander("👁 پیش‌نمایش کامل گزارش", expanded=True):
        st.markdown(md_report)
