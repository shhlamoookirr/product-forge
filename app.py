import hmac
import time

import markdown
import streamlit as st
from fpdf import FPDF
from google import genai

PRODUCTS = {
    "كتيب عملي": "practical guide",
    "قائمة مهام": "checklist pack",
    "مخطط يومي": "daily planner",
    "مخطط أسبوعي": "weekly planner",
    "مخطط ميزانية": "budget planner",
    "متتبع عادات": "habit tracker",
    "خطة محتوى": "30-day content calendar",
    "أوامر ذكاء اصطناعي": "AI prompt pack",
    "قوالب بريد": "email template pack",
    "نصوص فيديو": "short video script pack",
    "خطة عمل": "business plan template",
    "خطة تسويق": "marketing plan template",
    "قالب سيرة ذاتية": "resume template",
    "قالب عرض خدمات": "service proposal template",
    "دليل دراسة": "study guide",
    "أوراق عمل": "educational worksheets",
    "كتاب وصفات": "recipe book",
    "دورة مصغرة": "mini course lessons",
    "يوميات موجهة": "guided journal",
    "دليل إجراءات": "standard operating procedures manual",
}


def make_pdf(text):
    replacements = {"’": "'", "‘": "'", "“": '"', "”": '"',
                    "–": "-", "—": "-", "•": "-", "☐": "[ ]"}
    for old, new in replacements.items():
        text = text.replace(old, new)
    # Built-in PDF fonts support Latin characters only
    text = text.encode("latin-1", "ignore").decode("latin-1")
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.write_html(markdown.markdown(text))
    return bytes(pdf.output())


def generate(prompt):
    try:
        client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
        response = client.models.generate_content(
            model=st.secrets["GEMINI_MODEL"], contents=prompt)
        if not response.text:
            st.error("لم يُرجع النموذج نصاً، جرّب موضوعاً آخر")
        return response.text
    except Exception as e:
        st.error(f"تعذر الإنشاء: {type(e).__name__}")
        return None


password = st.text_input("كلمة المرور", type="password")
if not hmac.compare_digest(password.encode(),
                           st.secrets["APP_PASSWORD"].encode()):
    if password:
        time.sleep(3)
        st.error("كلمة مرور خاطئة")
    st.stop()

st.title("صانع المنتجات الرقمية")
kind = st.selectbox("نوع المنتج", list(PRODUCTS))
topic = st.text_input("موضوع المنتج", max_chars=200)
audience = st.text_input("لمن هو؟", "small cafe owners", max_chars=200)

if st.button("أنشئ المنتج") and topic:
    result = generate(
        f"Create a ready-to-use {PRODUCTS[kind]} in English about {topic} "
        f"for {audience}. Use the structure that suits this product type. "
        "Use headings and lists, no tables. "
        "Do not invent statistics or testimonials."
    )
    if result:
        st.session_state.draft = result
        st.session_state.pop("marketing", None)

if "draft" in st.session_state:
    text = st.text_area("راجع وعدّل", st.session_state.draft, height=400)
    try:
        st.download_button("تنزيل PDF", make_pdf(text), "product.pdf")
    except Exception:
        st.warning("تعذر تنسيق PDF، نزّل النص بدلاً منه")
    st.download_button("تنزيل النص", text, "product.md")

    if st.button("جهّز نصوص التسويق"):
        result = generate(
            "Based only on this product, write: a listing title, a "
            "160-character SEO description, a 100-word description and "
            "5 search keywords. No fake claims.\n\n" + text
        )
        if result:
            st.session_state.marketing = result

    if "marketing" in st.session_state:
        st.code(st.session_state.marketing, language=None, wrap_lines=True)
