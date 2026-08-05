"""
modules.case_intake
-------------------
تب ۰: تشکیل پرونده، شرح حال و ورود داده‌های بالینی.
"""

from __future__ import annotations

import streamlit as st

from core.case_model import (GENDER_OPTIONS, MARITAL_OPTIONS, RISK_LEVELS,
                             SYMPTOM_CHECKLIST)
from core.state import FIELD_PREFIX as P
from core.state import collect_case
from ui.components import section_card
from ui.styles import clinical_note


def render() -> None:
    """رندر فرم پروندهٔ بالینی."""
    section_card(
        "📋 پروندهٔ بالینی مراجع",
        "داده‌های این فرم، زمینهٔ (Context) تمام ماژول‌های تحلیلی را می‌سازد. "
        "هرچه دقیق‌تر تکمیل شود، خروجی بالینی معتبرتر خواهد بود.",
    )
    clinical_note(
        "برای رعایت محرمانگی، به‌جای نام واقعی مراجع از «کد پرونده» استفاده کنید."
    )

    # ---------------------------------------------------------- مشخصات
    with st.expander("🧾 مشخصات پایه", expanded=True):
        c1, c2, c3 = st.columns(3)
        c1.text_input("کد پرونده", key=P + "case_code", placeholder="مثال: PT-1043")
        c2.text_input("تاریخ جلسه", key=P + "session_date")
        c3.text_input("سن", key=P + "age", placeholder="مثال: ۳۲")

        c4, c5, c6 = st.columns(3)
        c4.selectbox("جنسیت", GENDER_OPTIONS, key=P + "gender")
        c5.selectbox("وضعیت تأهل", MARITAL_OPTIONS, key=P + "marital_status")
        c6.text_input("تحصیلات", key=P + "education")

        c7, c8 = st.columns(2)
        c7.text_input("شغل / وضعیت اشتغال", key=P + "occupation")
        c8.text_input("منبع ارجاع", key=P + "referral_source",
                      placeholder="خودارجاع / پزشک / خانواده / سازمان")

    # ---------------------------------------------------------- شکایت
    with st.expander("💬 شکایت اصلی و شرح حال", expanded=True):
        st.text_area("شکایت اصلی (به بیان خود مراجع)", key=P + "chief_complaint", height=80)
        st.text_area("شرح حال بیماری فعلی (History of Present Illness)",
                     key=P + "present_illness", height=170,
                     placeholder="شروع، شدت، عوامل تشدیدکننده/تسکین‌دهنده، سیر تغییرات...")
        st.text_area("شروع، مدت و سیر علائم", key=P + "onset_course", height=80)
        st.multiselect("چک‌لیست نشانه‌ها (غربال سریع)", SYMPTOM_CHECKLIST, key=P + "symptoms")
        st.text_area("توضیح تکمیلی نشانه‌ها", key=P + "symptom_details", height=110)
        st.text_area("تخریب عملکرد (شغلی/تحصیلی/اجتماعی/خانوادگی)",
                     key=P + "functional_impact", height=90)

    # ---------------------------------------------------------- سوابق
    with st.expander("📚 سوابق و تاریخچه"):
        c1, c2 = st.columns(2)
        with c1:
            st.text_area("سابقهٔ روان‌پزشکی و درمان‌های قبلی",
                         key=P + "past_psychiatric_history", height=110)
            st.text_area("داروهای فعلی", key=P + "medications", height=90)
            st.text_area("سابقهٔ خانوادگی اختلالات روانی",
                         key=P + "family_history", height=90)
            st.text_area("تاریخچهٔ تروما و رویدادهای تنش‌زا",
                         key=P + "trauma_history", height=110)
        with c2:
            st.text_area("سابقهٔ پزشکی و نورولوژیک", key=P + "medical_history", height=110)
            st.text_area("الگوی مصرف مواد/الکل/نیکوتین", key=P + "substance_use", height=90)
            st.text_area("تاریخچهٔ رشدی و دلبستگی",
                         key=P + "developmental_history", height=90)
            st.text_area("حمایت اجتماعی و کیفیت روابط", key=P + "social_support", height=110)
        st.text_area("زمینهٔ فرهنگی، مذهبی و اقتصادی", key=P + "cultural_context", height=80)

    # ---------------------------------------------------------- مشاهدات
    with st.expander("🔬 مشاهدات بالینی، سنجش و ارزیابی خطر", expanded=True):
        st.text_area(
            "وضعیت روانی (MSE)", key=P + "mse", height=130,
            placeholder="ظاهر، رفتار، گفتار، خلق و عاطفه، فرآیند و محتوای فکر، "
                        "ادراک، شناخت، بینش و قضاوت...",
        )
        st.text_area("نتایج آزمون‌ها و پرسشنامه‌ها", key=P + "test_results", height=100,
                     placeholder="مثال: BDI-II = 28 (شدید)، GAD-7 = 15، MMPI-2 ...")
        c1, c2 = st.columns([1, 2])
        c1.selectbox("سطح خطر", RISK_LEVELS, key=P + "risk_level")
        c2.text_area("یادداشت ارزیابی خطر (ایده‌پردازی، طرح، وسیله، سابقهٔ اقدام، عوامل بازدارنده)",
                     key=P + "risk_notes", height=90)
        st.text_area("نقاط قوت و منابع مراجع", key=P + "strengths", height=80)
        st.text_area("مشاهدات و برداشت اولیهٔ درمانگر",
                     key=P + "therapist_observations", height=100)
        st.text_area("اهداف اعلام‌شدهٔ مراجع از درمان", key=P + "therapy_goals", height=80)

    # همگام‌سازی پرونده با وضعیت برنامه
    case = collect_case()

    st.divider()
    c1, c2, c3 = st.columns(3)
    c1.metric("نشانه‌های علامت‌گذاری‌شده", len(case.symptoms))
    c2.metric("سطح خطر", case.risk_level)
    c3.metric("وضعیت پرونده", "ناقص" if case.is_empty else "آمادهٔ تحلیل")

    with st.expander("👁 پیش‌نمایش زمینه‌ای که به مدل ارسال می‌شود"):
        st.code(case.to_context(), language="markdown")
