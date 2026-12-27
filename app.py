import base64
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


CSS = """<style>
.stApp {background:linear-gradient(160deg,#3a0ca3,#f72585,#ff9e00);}
h1, p, label, input {text-align:center !important;}
label p {color:white !important; font-size:20px !important; font-weight:bold !important; text-shadow:0 2px 6px #000a;}
[data-testid="stWidgetLabel"] {justify-content:center;}
input {font-size:18px !important; background:white !important; color:#14002e !important;}
.stButton, .stDownloadButton {display:flex; justify-content:center;}
.stButton button {background:linear-gradient(90deg,#ffd60a,#ff6d00); border-radius:30px; padding:12px 40px; animation:pulse 1s infinite alternate;}
.stButton button p {color:#14002e !important; text-shadow:none;}
.ad {text-align:center; border:4px solid #ffd60a; border-radius:24px; padding:14px; background:#14002e; box-shadow:0 0 25px #ffd60a;}
.ad b {display:block; font-size:32px; color:#ffd60a; text-shadow:0 0 12px #ff2e88;}
.ad span {color:white; font-size:18px;}
.fox {text-align:center; overflow:hidden; padding:8px 0;}
.fox img {width:160px; filter:drop-shadow(0 12px 10px #0009);}
.bubble {display:inline-block; background:white; color:#14213d; border-radius:20px; padding:8px 16px; font-weight:bold;}
.hello {animation:walk 10s ease-in-out infinite;}
.point img {animation:hop 1s ease-in-out infinite;}
.happy img {animation:laugh 1.2s ease-in-out infinite;}
.sad img {animation:cry 3s ease-in-out infinite;}
@keyframes pulse {to {transform:scale(1.07);}}
@keyframes walk {0% {transform:translateX(-110vw);} 15%,80% {transform:translateX(0);} 95%,100% {transform:translateX(110vw);}}
@keyframes hop {50% {transform:translateY(12px);}}
@keyframes laugh {0%,100% {transform:rotate(-12deg);} 50% {transform:rotate(12deg) scale(1.1);}}
@keyframes cry {50% {transform:translateY(10px) rotate(-8deg);}}
</style>
<div class="ad"><b>✨ صانع المنتجات ✨</b><span>فكرتك تصير مسودة منتج!</span></div>"""


def fox_svg(mood):
    eye = ('<ellipse cx="{x}" cy="128" rx="17" ry="20" fill="url(#i)"/>'
           '<circle cx="{x}" cy="130" r="10" fill="#1a0b05"/>'
           '<circle cx="{a}" cy="120" r="6" fill="#fff"/>'
           '<circle cx="{b}" cy="137" r="3" fill="#fff"/>')
    eyes = eye.format(x=85, a=91, b=80) + eye.format(x=155, a=161, b=150)
    mouth = '<path d="M103 177Q112 187 120 174Q128 187 137 177" fill="none" stroke="#3b1c10" stroke-width="4" stroke-linecap="round"/>'
    if mood == "happy":
        eyes = '<path d="M68 132Q85 106 102 132M138 132Q155 106 172 132" fill="none" stroke="#3b1c10" stroke-width="7" stroke-linecap="round"/>'
        mouth = '<path d="M100 174Q120 180 140 174Q136 206 120 206Q104 206 100 174Z" fill="#7a1535"/><ellipse cx="120" cy="196" rx="11" ry="8" fill="#ff6b8b"/>'
    if mood == "sad":
        mouth = ('<path d="M104 188Q120 172 136 188" fill="none" stroke="#3b1c10" stroke-width="4" stroke-linecap="round"/>'
                 '<path d="M72 148Q60 168 72 174Q84 168 72 148Z" fill="#4cc9f0"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240">'
        '<defs><radialGradient id="f" cx="50%" cy="35%" r="75%"><stop offset="0" stop-color="#ffd978"/>'
        '<stop offset=".6" stop-color="#ff9f2e"/><stop offset="1" stop-color="#e0560f"/></radialGradient>'
        '<linearGradient id="e" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff4f9a"/>'
        '<stop offset="1" stop-color="#ffd1b8"/></linearGradient>'
        '<radialGradient id="i" cx="50%" cy="75%" r="70%"><stop offset="0" stop-color="#ffb627"/>'
        '<stop offset="1" stop-color="#3b1c10"/></radialGradient></defs>'
        '<path d="M52 128C18 92 6 44 12 6C52 14 96 44 112 82Z" fill="url(#f)"/>'
        '<path d="M188 128C222 92 234 44 228 6C188 14 144 44 128 82Z" fill="url(#f)"/>'
        '<path d="M54 106C34 80 24 52 26 24C54 34 82 54 96 80Z" fill="url(#e)"/>'
        '<path d="M186 106C206 80 216 52 214 24C186 34 158 54 144 80Z" fill="url(#e)"/>'
        '<path d="M120 66C170 66 198 100 200 138L224 162L194 164L206 184L176 182C162 208 140 222 120 222'
        'C100 222 78 208 64 182L34 184L46 164L16 162L40 138C42 100 70 66 120 66Z" fill="url(#f)"/>'
        '<path d="M46 164C70 138 100 140 120 164C140 140 170 138 194 164L176 182C162 208 140 222 120 222'
        'C100 222 78 208 64 182Z" fill="#fff6e8"/>'
        '<ellipse cx="85" cy="104" rx="13" ry="7" fill="#fff2c4" transform="rotate(-18 85 104)"/>'
        '<ellipse cx="155" cy="104" rx="13" ry="7" fill="#fff2c4" transform="rotate(18 155 104)"/>'
        '<ellipse cx="62" cy="160" rx="13" ry="8" fill="#ff5d7a" opacity=".55"/>'
        '<ellipse cx="178" cy="160" rx="13" ry="8" fill="#ff5d7a" opacity=".55"/>'
        + eyes +
        '<path d="M106 156Q120 149 134 156Q130 170 120 172Q110 170 106 156Z" fill="#2a1208"/>'
        '<ellipse cx="115" cy="157" rx="5" ry="2.5" fill="#fff" opacity=".8"/>'
        + mouth + '</svg>')


def fox(slot, mood, message):
    data = base64.b64encode(fox_svg(mood).encode()).decode()
    slot.markdown(
        '<style>.stApp {background:linear-gradient(135deg,#3a0ca3,#f72585,#ff9e00,#4361ee) !important;'
        'background-size:300% 300% !important; animation:sky 9s ease infinite alternate;}'
        '@keyframes sky {to {background-position:100% 100%;}}'
        '.fox img {width:190px !important;}'
        '.point img, .hello img {animation:float 2s ease-in-out infinite alternate !important;}'
        '@keyframes float {from {transform:translateY(0) rotate(-6deg);} to {transform:translateY(-12px) rotate(6deg);}}</style>'
        f'<div class="fox {mood}"><div class="bubble">{message}</div><br>'
        f'<img src="data:image/svg+xml;base64,{data}"></div>',
        unsafe_allow_html=True)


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


def generate(prompt, slot):
    missing = [k for k in ("GEMINI_API_KEY", "GEMINI_MODEL") if k not in st.secrets]
    if missing:
        fox(slot, "sad", "ينقص في Secrets: " + ", ".join(missing))
        return None
    fox(slot, "point", "أنا أكتب الآن... انتظر")
    try:
        client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
        response = client.models.generate_content(
            model=st.secrets["GEMINI_MODEL"], contents=prompt)
        if response.text:
            fox(slot, "happy", "ههه نجحنا! راجع المنتج في الأسفل")
            return response.text
        fox(slot, "sad", "لم يصلني نص، جرّب موضوعاً آخر")
    except Exception as e:
        fox(slot, "sad", f"حدث خطأ: {type(e).__name__}")
    return None


st.markdown(CSS, unsafe_allow_html=True)
top = st.empty()
password = st.text_input("كلمة المرور", type="password")
if not hmac.compare_digest(password.encode(),
                           st.secrets["APP_PASSWORD"].encode()):
    if password:
        time.sleep(3)
        fox(top, "sad", "كلمة المرور خاطئة")
    else:
        fox(top, "hello", "مرحباً! اكتب كلمة المرور هنا 👇")
    st.stop()

kind = st.selectbox("نوع المنتج", list(PRODUCTS))
slot = st.empty()
topic = st.text_input("موضوع المنتج", max_chars=200)
audience = st.text_input("لمن هو؟", "small cafe owners", max_chars=200)
if topic:
    fox(slot, "happy", "رائع! اضغط أنشئ المنتج")
else:
    fox(slot, "point", "اكتب الموضوع هنا 👇")

if st.button("أنشئ المنتج") and topic:
    result = generate(
        f"Create a ready-to-use {PRODUCTS[kind]} in English about {topic} "
        f"for {audience}. Use the structure that suits this product type. "
        "Use headings and lists, no tables. "
        "Do not invent statistics or testimonials.", slot)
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
            "5 search keywords. No fake claims.\n\n" + text, slot)
        if result:
            st.session_state.marketing = result

    if "marketing" in st.session_state:
        st.code(st.session_state.marketing, language=None, wrap_lines=True)
