"""GB Government Chatbot — simple grey-white interface with voice.

Same approved interface as GB Tourism: white header, light sidebar
(About / Voice / Online), clean chat, suggestion chips, mic input.
No live weather, no road news. Answers: temperature 0.1, max 400
tokens, 120-150 words, bullet points, text form, language matching
(see answer_generator.py).
"""

import inspect
import os
import re
from datetime import datetime

import streamlit as st

st.set_page_config(
    page_title="GB Government Chatbot",
    page_icon=":material/account_balance:",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "GROQ_API_KEY" in st.secrets:
    os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]

from rag_pipeline import RAGPipeline  # noqa: E402


@st.cache_resource
def load_pipeline():
    return RAGPipeline()


# ============================================================
# UI — simple grey-white interface (like approved GB Tourism)
# Sidebar: brand, About, Voice toggle, Online only. No weather/road,
# no extra links, nothing extra.
# ============================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

    :root {
        --ink: #16283f; --muted: #6b7686; --line: #e3e6ea;
        --gold: #c9a227; --bg: #f4f5f7; --card: #ffffff;
    }
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, 'Segoe UI', sans-serif;
    }
    .stApp, div[data-testid="stAppViewContainer"],
    div[data-testid="stMain"], section[data-testid="stMain"] {
        background: var(--bg) !important; color: var(--ink) !important;
    }
    .block-container {
        max-width: 100%; padding: 0 3rem 7rem;
    }
    #MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; }
    div[data-testid="stToolbar"] { display: none; }
    div[data-testid="stMarkdownContainer"] p { color: var(--ink); }

    /* sidebar: light grey, brand + voice + online only */
    section[data-testid="stSidebar"] {
        background: #f7f8f9 !important;
        border-right: 1px solid var(--line) !important;
        color: var(--ink) !important;
        min-width: 318px !important; max-width: 318px !important;
    }
    section[data-testid="stSidebar"] > div {
        background: transparent !important; width: 318px !important;
    }
    section[data-testid="stSidebar"] .block-container {
        padding: 1.6rem 1.5rem 1.2rem;
    }
    section[data-testid="stSidebar"] :is(p, li, span, label) {
        color: var(--ink) !important;
    }
    section[data-testid="stSidebar"] a {
        color: var(--ink) !important; text-decoration: none;
    }
    section[data-testid="stSidebar"] a:hover { text-decoration: underline; }
    section[data-testid="stSidebar"] hr {
        border-color: var(--line) !important; margin: 1.35rem 0;
    }
    section[data-testid="stSidebar"] small { color: var(--muted) !important; }
    button[data-testid="stSidebarCollapseButton"],
    button[data-testid="stSidebarCollapsedControl"],
    div[data-testid="stSidebarCollapsedControl"] button {
        color: var(--ink) !important; background: #ffffff !important;
        border: 1px solid var(--line) !important;
    }

    .side-brand { display: flex; align-items: flex-start; gap: .8rem; }
    .side-brand svg { flex: none; margin-top: .15rem; }
    .side-brand .name {
        font-size: 1.28rem; font-weight: 700; color: var(--ink);
        line-height: 1.25;
    }
    .side-brand .sub {
        font-size: 1.02rem; font-weight: 500; color: var(--ink);
        line-height: 1.3;
    }
    .side-brand .rule, .side-head .rule {
        width: 30px; height: 2px; background: var(--gold);
        margin-top: .45rem; border-radius: 2px;
    }
    .side-head {
        font-size: 1.08rem; font-weight: 600; color: var(--ink);
        margin-bottom: .95rem;
    }
    .side-note { color: var(--muted) !important; font-size: .86rem; }
    .online { display: flex; align-items: center; gap: .55rem;
        font-size: 1rem; font-weight: 500; color: var(--ink); }
    .online .dot {
        width: 11px; height: 11px; border-radius: 50%;
        background: #22a35a; box-shadow: 0 0 0 4px rgba(34,163,90,.16);
    }
    .side-spacer { height: 5vh; }

    /* voice toggle: label left, gold switch right, as in the draft */
    section[data-testid="stSidebar"] div[data-testid="stCheckbox"],
    section[data-testid="stSidebar"] div[data-testid="stToggle"] {
        width: 100% !important;
    }
    section[data-testid="stSidebar"] label[data-baseweb="checkbox"],
    section[data-testid="stSidebar"] div[data-testid="stCheckbox"] label,
    section[data-testid="stSidebar"] div[data-testid="stToggle"] label {
        display: flex !important; flex-direction: row-reverse !important;
        justify-content: space-between !important; align-items: center !important;
        width: 100% !important; font-size: 1rem !important;
        font-weight: 500 !important;
    }
    section[data-testid="stSidebar"] label[data-baseweb="checkbox"]:has(input:checked) > div:first-of-type,
    section[data-testid="stSidebar"] div[data-testid="stCheckbox"] label:has(input:checked) > div:first-of-type,
    section[data-testid="stSidebar"] div[data-testid="stToggle"] label:has(input:checked) > div:first-of-type {
        background-color: var(--gold) !important;
        border-color: var(--gold) !important;
    }

    /* header: white band */
    .topbar {
        background: #ffffff; border-bottom: 1px solid var(--line);
        margin: 0 -3rem 1.6rem; padding: 1.5rem 3rem 1.25rem;
        display: flex; align-items: flex-start;
        justify-content: space-between; gap: 1.5rem;
    }
    .topbar h1 {
        margin: 0; color: var(--ink) !important;
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 2.85rem; font-weight: 700; line-height: 1.12;
        letter-spacing: .005em;
    }
    .topbar .rule {
        width: 42px; height: 2px; background: var(--gold);
        margin: .55rem 0 .6rem; border-radius: 2px;
    }
    .topbar p {
        margin: 0; color: #55606e !important; font-size: 1.12rem;
        font-weight: 400;
    }
    div[data-testid="stChatMessage"]
        :is(p, span, li, strong, em, code, div[data-testid="stMarkdownContainer"]) {
        color: var(--ink) !important;
    }
    div[data-testid="stChatMessage"] a { color: #24507e !important; }
    /* hide Streamlit avatars; assistant card carries its own header */
    div[data-testid="stChatMessageAvatarAssistant"],
    div[data-testid="stChatMessageAvatarUser"] { display: none !important; }
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]),
    div[data-testid="stChatMessage"]:has([data-testid*="AvatarUser"]) {
        background: #1d2f47 !important; border: none !important;
        color: #ffffff !important; max-width: 440px;
        margin-left: auto; border-radius: 18px;
        padding: .95rem 1.3rem;
    }
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"])
        :is(p, span, li, strong, em, a, code, div[data-testid="stMarkdownContainer"]),
    div[data-testid="stChatMessage"]:has([data-testid*="AvatarUser"])
        :is(p, span, li, strong, em, a, code, div[data-testid="stMarkdownContainer"]) {
        color: #ffffff !important; font-size: 1.05rem;
    }
    .assistant-head {
        display: flex; align-items: center; gap: .85rem;
        margin-bottom: .8rem;
    }
    .assistant-head .avatar {
        flex: none; width: 52px; height: 52px; border-radius: 50%;
        background: #16283f; display: flex; align-items: center;
        justify-content: center;
    }
    .assistant-head .name {
        font-size: 1.08rem; font-weight: 700; color: var(--ink);
        line-height: 1.3;
    }
    .assistant-head .when {
        font-size: .9rem; color: var(--muted); line-height: 1.3;
    }
    div[data-testid="stSpinner"] :is(p, span, div) {
        color: var(--ink) !important;
    }

    /* listen + suggestion chips: white pills */
    [class*="st-key-listen_"] button,
    [class*="st-key-suggestion_"] button {
        background: #ffffff !important; color: var(--ink) !important;
        border: 1px solid #d8dce1 !important; border-radius: 12px !important;
        font-size: .98rem !important; font-weight: 500 !important;
        padding: .55rem 1.05rem !important;
        box-shadow: 0 3px 10px rgba(22,40,63,.04) !important;
    }
    [class*="st-key-listen_"] button { border-radius: 10px !important; }
    [class*="st-key-listen_"] button:hover,
    [class*="st-key-suggestion_"] button:hover {
        border-color: var(--gold) !important; color: var(--ink) !important;
        background: #ffffff !important;
    }
    [class*="st-key-suggestion_"] button {
        width: 100%; height: 52px; border-radius: 14px !important;
    }
    [class*="st-key-listen_"] button :is(p, span, div),
    [class*="st-key-suggestion_"] button :is(p, span, div) {
        color: var(--ink) !important;
    }

    /* chat input: white pill, dark send button */
    div[data-testid="stBottom"], div[data-testid="stBottom"] > div,
    div[data-testid="stBottomBlockContainer"],
    div[data-testid="stBottomBlockContainer"] > div {
        background: var(--bg) !important;
    }
    div[data-testid="stChatInput"] {
        border: 1px solid #d8dce1 !important; border-radius: 999px !important;
        background: #ffffff !important; color: var(--ink) !important;
        box-shadow: 0 10px 28px rgba(22,40,63,.10) !important;
        padding: .4rem .55rem;
    }
    div[data-testid="stChatInput"] > div,
    div[data-testid="stChatInput"] div[data-baseweb="textarea"],
    div[data-testid="stChatInput"] div[data-baseweb="base-input"] {
        background: #ffffff !important; color: var(--ink) !important;
    }
    div[data-testid="stChatInput"] textarea {
        background: #ffffff !important; color: var(--ink) !important;
        font-size: 1.02rem !important; caret-color: var(--ink) !important;
    }
    div[data-testid="stChatInput"] textarea::placeholder {
        color: #8a93a1 !important; opacity: 1 !important;
    }
    div[data-testid="stChatInput"] button,
    button[data-testid="stChatInputSubmitButton"] {
        background: #16283f !important; color: #fff !important;
        border: none !important; border-radius: 999px !important;
        opacity: 1 !important;
    }
    div[data-testid="stChatInput"] button :is(svg, span) {
        color: #fff !important; fill: #fff !important;
    }
    div[data-testid="stExpander"] {
        background: #ffffff; border: 1px solid var(--line);
        border-radius: 14px; margin-top: .8rem;
    }
    div[data-testid="stExpander"] summary {
        color: var(--ink); font-weight: 600;
    }

    @media (max-width: 900px) {
        .block-container { padding-left: 1rem; padding-right: 1rem; }
        .topbar { margin: 0 -1rem 1.2rem; padding: 1.1rem 1rem 1rem; }
        .topbar h1 { font-size: 1.9rem; }
        .topbar p { font-size: .98rem; }
        </style>
    """,
    unsafe_allow_html=True,
)

import voice  # noqa: E402

LOGO_SVG = """
<svg width="52" height="42" viewBox="0 0 62 42" fill="none"
     xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <path d="M4 34 L22 10 L30 20 L38 6 L56 34" stroke="#16283f"
        stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M22 10 L26 16 L22 18 L18 15" stroke="#c9a227"
        stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M2 39 C14 33, 26 42, 38 37 C46 34, 54 36, 60 38"
        stroke="#16283f" stroke-width="2" stroke-linecap="round"/>
  <circle cx="47" cy="8" r="2.6" fill="#c9a227"/>
</svg>
"""

LOGO_SMALL_SVG = """
<svg width="34" height="24" viewBox="0 0 62 42" fill="none"
     xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <path d="M4 34 L22 10 L30 20 L38 6 L56 34" stroke="#ffffff"
        stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M2 39 C14 33, 26 42, 38 37 C46 34, 54 36, 60 38"
        stroke="#c9a227" stroke-width="2.6" stroke-linecap="round"/>
  <circle cx="47" cy="8" r="3" fill="#c9a227"/>
</svg>
"""

if "messages" not in st.session_state:
    st.session_state.messages = []


def queue(question: str) -> None:
    st.session_state.pending_question = question
    st.rerun()


# ------------------------------------------------------------------- sidebar
with st.sidebar:
    st.markdown(
        f'<div class="side-brand">{LOGO_SVG}<div>'
        '<div class="name">GB Government</div>'
        '<div class="sub">AI Assistant</div>'
        '<div class="rule"></div></div></div>',
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.markdown(
        '<div class="side-head">About<div class="rule"></div></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        "Departments, public services, jobs, laws and official "
        "information of the Government of Gilgit-Baltistan."
    )
    st.markdown("---")
    st.markdown(
        '<div class="side-head">Voice<div class="rule"></div></div>',
        unsafe_allow_html=True,
    )
    voice_answers = st.toggle("Speak answers aloud", value=True)
    st.markdown('<div class="side-spacer"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="online"><span class="dot"></span>Online</div>',
        unsafe_allow_html=True,
    )

# -------------------------------------------------------------------- header
st.markdown(
    """
    <div class="topbar">
        <div>
            <h1>GB Government Chatbot</h1>
            <div class="rule"></div>
            <p>Ask anything about Gilgit-Baltistan government services</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

try:
    pipeline = load_pipeline()
except Exception as exc:
    st.error("The chatbot could not be loaded. Please try again later.")
    print(f"Pipeline error: {type(exc).__name__}: {exc}")
    st.stop()


def clean_answer(text: str) -> str:
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"</?[a-zA-Z][^>]*>", "", text)
    return text.strip()


def listen_button(text: str, key: str) -> None:
    with st.container(key=key):
        if st.button("Listen", key=f"btn_{key}",
                     icon=":material/volume_up:"):
            try:
                with st.spinner("Preparing audio..."):
                    st.audio(voice.synthesize(text), format="audio/mp3")
            except Exception:
                st.info("Voice playback is unavailable right now.")


# ---------------------------------------------------------------------- chat
for _i, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        if message["role"] == "assistant":
            st.markdown(
                f"""
                <div class="assistant-head">
                    <div class="avatar">{LOGO_SMALL_SVG}</div>
                    <div>
                        <div class="name">GB Government Assistant</div>
                        <div class="when">{message.get('when', 'Just now')}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.markdown(message["content"])
        if message["role"] == "assistant":
            listen_button(message["content"], key=f"listen_{_i}")
if st.session_state.get("autoplay_audio"):
    st.audio(st.session_state.pop("autoplay_audio"),
             format="audio/mp3", autoplay=True)

# --------------------------------------------------------- suggestion chips
SUGGESTIONS = [
    (":material/badge:", "Domicile certificate",
     "How can I get a domicile certificate?"),
    (":material/work:", "Government jobs",
     "What are the latest government jobs?"),
    (":material/account_balance:", "Departments & services",
     "What departments and public services does the GB Government have?"),
]
chip_cols = st.columns([1.15, 1.0, 1.15, 1.1])
for _index, (_icon, _label, _chip_question) in enumerate(SUGGESTIONS):
    with chip_cols[_index]:
        with st.container(key=f"suggestion_{_index}"):
            if st.button(_label, key=f"btn_suggestion_{_index}", icon=_icon):
                queue(_chip_question)

# ------------------------------------------------------------- voice input
_chat_params = inspect.signature(st.chat_input).parameters
_supports_chat_audio = "accept_audio" in _chat_params

voice_question = None
if not _supports_chat_audio:
    with st.expander("Ask by voice (microphone)"):
        _audio = st.audio_input("Record your question",
                                label_visibility="collapsed")
        if _audio is not None:
            _audio_bytes = _audio.getvalue()
            _audio_id = hash(_audio_bytes)
            if st.session_state.get("last_audio_id") != _audio_id:
                st.session_state.last_audio_id = _audio_id
                try:
                    with st.spinner("Transcribing your voice..."):
                        voice_question = voice.transcribe(_audio_bytes)
                    if not voice_question:
                        st.info("Could not hear that clearly — "
                                "please try again.")
                except Exception:
                    st.info("Voice transcription is unavailable right "
                            "now. Please type your question instead.")

# ----------------------------------------------------------------- ask flow
_chat_kwargs = {"accept_audio": True} if _supports_chat_audio else {}
_chat_value = st.chat_input(
    "Ask anything about GB government services...", **_chat_kwargs)

typed_question = None
if isinstance(_chat_value, str):
    typed_question = _chat_value
elif _chat_value is not None:
    typed_question = getattr(_chat_value, "text", None) or None
    _chat_audio = getattr(_chat_value, "audio", None)
    if _chat_audio is not None and not typed_question:
        try:
            with st.spinner("Transcribing your voice..."):
                voice_question = voice.transcribe(_chat_audio.getvalue())
            if not voice_question:
                st.info("Could not hear that clearly — please try again.")
        except Exception:
            st.info("Voice transcription is unavailable right now. "
                    "Please type your question instead.")

question = (typed_question or voice_question
            or st.session_state.pop("pending_question", None))

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.spinner("Thinking..."):
        try:
            answer = clean_answer(pipeline.ask(question))
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "when": datetime.now().strftime("%I:%M %p"),
            })
            if voice_answers:
                try:
                    st.session_state.autoplay_audio = voice.synthesize(answer)
                except Exception:
                    pass
            st.rerun()
        except Exception as exc:
            st.error(
                "Something went wrong while generating the answer. Please try again."
            )
            print(f"Application error: {type(exc).__name__}: {exc}")
