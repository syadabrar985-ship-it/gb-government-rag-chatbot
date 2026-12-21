"""GB Government AI Assistant — professional premium Streamlit layout.

Clean modern AI-product design (Linear / ChatGPT / Perplexity inspired):
off-white background, deep navy text, one restrained emerald accent,
thin borders, generous whitespace, no emojis, no bright gradients.

Functionality is identical to the original app.py: GROQ_API_KEY is read
from Streamlit Secrets, the RAG pipeline is cached, and answers come
from RAGPipeline.ask(). Only the presentation layer is redesigned.
"""

import os

import streamlit as st


# ---------------------------------------------------------------- page setup
st.set_page_config(
    page_title="GB Government AI Assistant",
    page_icon=":material/landscape:",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------- custom styling
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Newsreader:opsz,wght@6..72,500;6..72,600&display=swap');

    :root {
        --ink: #0f1e33;          /* deep navy text */
        --ink-soft: #475569;     /* secondary text */
        --ink-faint: #94a3b8;    /* tertiary text */
        --line: #e6e9ee;         /* thin borders */
        --surface: #ffffff;
        --bg: #fafaf8;           /* warm off-white */
        --accent: #0e7a5f;       /* restrained emerald */
        --accent-soft: #eef6f2;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, 'Segoe UI', sans-serif;
        color: var(--ink);
    }
    .stApp { background: var(--bg); }

    .block-container {
        max-width: 820px;
        padding-top: 1.25rem;
        padding-bottom: 6rem;
    }

    /* hide default Streamlit chrome */
    #MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; }
    div[data-testid="stToolbar"] { display: none; }

    /* ---------- slim top bar ---------- */
    .topbar {
        display: flex; align-items: center; justify-content: space-between;
        padding: .65rem 0 1rem;
        border-bottom: 1px solid var(--line);
        margin-bottom: 2.6rem;
    }
    .brand { display: flex; align-items: center; gap: .65rem; }
    .brand .mark {
        width: 34px; height: 34px; border-radius: 9px;
        background: var(--ink);
        display: flex; align-items: center; justify-content: center;
        flex: none;
    }
    .brand .name {
        font-size: .98rem; font-weight: 600; letter-spacing: -.01em;
        color: var(--ink); line-height: 1.2;
    }
    .brand .sub {
        font-size: .74rem; font-weight: 500; letter-spacing: .06em;
        text-transform: uppercase; color: var(--ink-faint); line-height: 1.3;
    }
    .live-badge {
        display: inline-flex; align-items: center; gap: .45rem;
        font-size: .76rem; font-weight: 600; color: var(--accent);
        background: var(--accent-soft);
        border: 1px solid #d7e9df; border-radius: 999px;
        padding: .3rem .75rem;
    }
    .live-badge .dot {
        width: 7px; height: 7px; border-radius: 50%;
        background: var(--accent);
    }

    /* ---------- hero ---------- */
    .hero { text-align: center; padding: .4rem 1rem 0; }
    .hero .eyebrow {
        font-size: .74rem; font-weight: 600; letter-spacing: .18em;
        text-transform: uppercase; color: var(--accent);
        margin-bottom: 1rem;
    }
    .hero h1 {
        font-family: 'Newsreader', Georgia, serif;
        font-size: 2.9rem; font-weight: 600; line-height: 1.12;
        letter-spacing: -.015em; color: var(--ink);
        margin: 0 0 1rem;
    }
    .hero p {
        font-size: 1.02rem; line-height: 1.65; color: var(--ink-soft);
        max-width: 34rem; margin: 0 auto;
    }

    /* ---------- suggested question pills ---------- */
    .suggest-label {
        text-align: center;
        font-size: .74rem; font-weight: 600; letter-spacing: .14em;
        text-transform: uppercase; color: var(--ink-faint);
        margin: 2.2rem 0 .9rem;
    }
    div[data-testid="stButton"] > button {
        width: 100%;
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 999px;
        padding: .55rem 1rem;
        font-size: .88rem; font-weight: 500;
        color: var(--ink);
        box-shadow: 0 1px 2px rgba(15, 30, 51, .04);
        transition: border-color .15s ease, box-shadow .15s ease,
                    transform .15s ease;
    }
    div[data-testid="stButton"] > button:hover {
        border-color: #c9d4e2;
        color: var(--ink);
        box-shadow: 0 4px 14px rgba(15, 30, 51, .08);
        transform: translateY(-1px);
    }
    div[data-testid="stButton"] > button:active,
    div[data-testid="stButton"] > button:focus:not(:active) {
        border-color: var(--accent); color: var(--accent);
        box-shadow: none;
    }

    /* ---------- feature row: minimal text columns ---------- */
    .features {
        display: grid; grid-template-columns: repeat(3, 1fr);
        gap: 2rem;
        margin: 3rem 0 .5rem;
        padding-top: 2rem;
        border-top: 1px solid var(--line);
    }
    .feature .icon { color: var(--accent); margin-bottom: .7rem; }
    .feature h4 {
        font-size: .92rem; font-weight: 600; color: var(--ink);
        margin: 0 0 .35rem; letter-spacing: -.005em;
    }
    .feature p {
        font-size: .86rem; line-height: 1.6; color: var(--ink-soft);
        margin: 0;
    }

    /* ---------- chat: forced high-contrast (theme-proof) ---------- */
    :root { color-scheme: light; }
    .stApp,
    div[data-testid="stAppViewContainer"],
    div[data-testid="stMain"],
    section[data-testid="stMain"] {
        background: var(--bg) !important;
        color: #0f1e33 !important;
    }

    /* Assistant bubble is the default: white surface, navy text.
       Force every descendant (Streamlit markdown p/span/li/strong/a/code)
       so a dark Streamlit theme can never leave light text on white. */
    div[data-testid="stChatMessage"] {
        border-radius: 16px;
        padding: .95rem 1.15rem;
        margin-bottom: .8rem;
        border: 1px solid var(--line) !important;
        background: #ffffff !important;
        color: #0f1e33 !important;
        box-shadow: 0 1px 3px rgba(15, 30, 51, .04);
        line-height: 1.65;
    }
    div[data-testid="stChatMessage"]
        :is(p, span, li, strong, em, a, code, div[data-testid="stMarkdownContainer"]) {
        color: #0f1e33 !important;
    }
    div[data-testid="stChatMessage"] a {
        color: #0e7a5f !important;
        text-decoration: underline;
    }

    /* User bubble: navy surface, white text on every descendant.
       Multiple avatar selectors cover Streamlit version differences. */
    div[data-testid="stChatMessage"]:has(
        div[data-testid="stChatMessageAvatarUser"]),
    div[data-testid="stChatMessage"]:has(
        [data-testid*="AvatarUser"]),
    div[data-testid="stChatMessage"]:has(img[alt="user avatar"]) {
        background: #0f1e33 !important;
        border-color: #0f1e33 !important;
        color: #ffffff !important;
    }
    div[data-testid="stChatMessage"]:has(
            div[data-testid="stChatMessageAvatarUser"])
        :is(p, span, li, strong, em, a, code, div[data-testid="stMarkdownContainer"]),
    div[data-testid="stChatMessage"]:has([data-testid*="AvatarUser"])
        :is(p, span, li, strong, em, a, code, div[data-testid="stMarkdownContainer"]),
    div[data-testid="stChatMessage"]:has(img[alt="user avatar"])
        :is(p, span, li, strong, em, a, code, div[data-testid="stMarkdownContainer"]) {
        color: #ffffff !important;
    }

    div[data-testid="stChatMessageAvatarAssistant"],
    div[data-testid="stChatMessage"]:has(
        div[data-testid="stChatMessageAvatarAssistant"])
        div[data-testid="stChatMessageAvatarAssistant"] {
        background: var(--accent-soft) !important;
        color: var(--accent) !important;
    }
    div[data-testid="stChatMessageAvatarUser"] {
        background: rgba(255, 255, 255, .18) !important;
        color: #ffffff !important;
    }
    div[data-testid="stChatMessageAvatarAssistant"] :is(svg, span),
    div[data-testid="stChatMessageAvatarUser"] :is(svg, span) {
        color: inherit !important;
        fill: currentColor !important;
    }

    /* Spinner / status text stays navy on the off-white background */
    div[data-testid="stSpinner"] :is(p, span, div) {
        color: #0f1e33 !important;
    }

    /* ---------- chat input: light band, navy text, visible send ---------- */
    div[data-testid="stBottom"],
    div[data-testid="stBottom"] > div,
    div[data-testid="stBottomBlockContainer"],
    div[data-testid="stBottomBlockContainer"] > div {
        background: #fafaf8 !important;
        color: #0f1e33 !important;
    }
    div[data-testid="stChatInput"] {
        border: 1px solid #d8dee8 !important;
        border-radius: 18px !important;
        background: #ffffff !important;
        color: #0f1e33 !important;
        box-shadow: 0 8px 28px rgba(15, 30, 51, .10) !important;
        padding: .35rem .5rem;
    }
    div[data-testid="stChatInput"] > div,
    div[data-testid="stChatInput"] div[data-baseweb="textarea"],
    div[data-testid="stChatInput"] div[data-baseweb="base-input"] {
        background: #ffffff !important;
        color: #0f1e33 !important;
    }
    div[data-testid="stChatInput"] textarea {
        background: #ffffff !important;
        font-size: .98rem !important;
        color: #0f1e33 !important;
        caret-color: #0e7a5f !important;
    }
    div[data-testid="stChatInput"] textarea::placeholder {
        color: #64748b !important;
        opacity: 1 !important;
    }
    /* Send button: solid navy disc, white arrow, visible even disabled */
    div[data-testid="stChatInput"] button,
    button[data-testid="stChatInputSubmitButton"],
    div[data-testid="stChatInput"] button[aria-label="Submit"],
    div[data-testid="stChatInput"] button[kind="primary"] {
        background: #0f1e33 !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 999px !important;
        opacity: 1 !important;
    }
    div[data-testid="stChatInput"] button:hover:not(:disabled) {
        background: #0e7a5f !important;
    }
    div[data-testid="stChatInput"] button:disabled {
        background: #94a3b8 !important;
        color: #ffffff !important;
        opacity: .75 !important;
    }
    div[data-testid="stChatInput"] button :is(svg, span) {
        color: #ffffff !important;
        fill: #ffffff !important;
    }

    /* ---------- sidebar: minimal, light ---------- */
    section[data-testid="stSidebar"] {
        background: #f4f4f1;
        border-right: 1px solid var(--line);
    }
    section[data-testid="stSidebar"] .block-container { padding-top: 1.6rem; }
    section[data-testid="stSidebar"] h2 {
        font-size: .78rem; font-weight: 600; letter-spacing: .14em;
        text-transform: uppercase; color: var(--ink-faint);
        margin: 0 0 .7rem;
    }
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] li {
        font-size: .9rem; line-height: 1.65; color: var(--ink-soft);
    }
    section[data-testid="stSidebar"] a {
        color: var(--ink); font-weight: 500;
        text-decoration: none; border-bottom: 1px solid #cbd5e1;
    }
    section[data-testid="stSidebar"] a:hover {
        color: var(--accent); border-bottom-color: var(--accent);
    }
    section[data-testid="stSidebar"] hr {
        border-color: var(--line); margin: 1.4rem 0;
    }
    .tech-list { list-style: none; padding: 0; margin: 0; }
    .tech-list li {
        display: flex; justify-content: space-between;
        padding: .42rem 0; border-bottom: 1px solid var(--line);
        font-size: .88rem;
    }
    .tech-list li:last-child { border-bottom: none; }
    .tech-list .k { color: var(--ink); font-weight: 500; }
    .tech-list .v { color: var(--ink-faint); }

    /* ---------- footer ---------- */
    .app-footer {
        text-align: center;
        margin-top: 3rem; padding-top: 1.4rem;
        border-top: 1px solid var(--line);
        font-size: .84rem; color: var(--ink-faint); line-height: 1.7;
    }
    .app-footer .credit { color: var(--ink-soft); font-weight: 500; }

    /* ---------- responsive ---------- */
    @media (max-width: 640px) {
        .hero h1 { font-size: 2.05rem; }
        .features { grid-template-columns: 1fr; gap: 1.4rem; }
        .brand .sub { display: none; }
        .block-container { padding-left: 1rem; padding-right: 1rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------- secrets (unchanged logic)
if "GROQ_API_KEY" in st.secrets:
    os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]

from rag_pipeline import RAGPipeline  # noqa: E402


@st.cache_resource
def load_pipeline():
    return RAGPipeline()


# ------------------------------------------------------------------- sidebar
with st.sidebar:
    st.markdown("## About")
    st.markdown(
        "The **GB Government AI Assistant** answers questions about the "
        "Government of Gilgit-Baltistan — departments, services, jobs, "
        "laws and more — grounded in official government information."
    )
    st.markdown("---")
    st.markdown("## Technology")
    st.markdown(
        """
        <ul class="tech-list">
            <li><span class="k">Language</span><span class="v">Python</span></li>
            <li><span class="k">Retrieval</span><span class="v">RAG · FAISS</span></li>
            <li><span class="k">Embeddings</span><span class="v">BGE-M3</span></li>
            <li><span class="k">Generation</span><span class="v">Groq LLM</span></li>
            <li><span class="k">Interface</span><span class="v">Streamlit</span></li>
        </ul>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.markdown("## Links")
    st.markdown(
        "[Official GB Government website](https://www.gilgitbaltistan.gov.pk/)  \n"
        "[GitHub repository](https://github.com/syadabrar985-ship-it/gb-government-rag-chatbot)  \n"
        "[Developer on LinkedIn](https://www.linkedin.com/in/syed-abrar-hussain-shah-335345417/)"
    )
    st.markdown("---")
    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()

# ------------------------------------------------------------------- top bar
st.markdown(
    """
    <div class="topbar">
        <div class="brand">
            <div class="mark">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none"
                     xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
                    <path d="M3 19 L9.5 7 L13 13 L15.5 9.5 L21 19 Z"
                          fill="#ffffff"/>
                    <path d="M9.5 7 L11.2 10.2 L9.5 11.4 L7.9 10.1 Z"
                          fill="#0e7a5f"/>
                </svg>
            </div>
            <div>
                <div class="name">GB Government AI Assistant</div>
                <div class="sub">Gilgit-Baltistan · Pakistan</div>
            </div>
        </div>
        <span class="live-badge"><span class="dot"></span>Live</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------- hero
st.markdown(
    """
    <div class="hero">
        <div class="eyebrow">Official information, instantly</div>
        <h1>Ask anything about<br>Gilgit-Baltistan</h1>
        <p>Departments, public services, jobs, laws and official
        information — answered in seconds from trusted government
        sources, not guesswork.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------- load pipeline
try:
    pipeline = load_pipeline()
except Exception as error:
    st.error("The RAG pipeline could not be loaded.")
    st.exception(error)
    st.stop()

# -------------------------------------------------------------- chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    avatar = "user" if message["role"] == "user" else "assistant"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

# -------------------------------------------------------- suggested questions
suggested_question = None
if not st.session_state.messages:
    st.markdown(
        '<div class="suggest-label">Try asking</div>',
        unsafe_allow_html=True,
    )
    suggestions = [
        "Who is the Chief Minister of Gilgit-Baltistan?",
        "How can I get a domicile certificate?",
        "What are the latest government jobs?",
        "How do I contact the GB Government?",
    ]
    columns = st.columns(2)
    for index, suggestion in enumerate(suggestions):
        with columns[index % 2]:
            if st.button(suggestion, key=f"suggestion_{index}"):
                suggested_question = suggestion

    # ---------------------------------------------------------- feature row
    st.markdown(
        """
        <div class="features">
            <div class="feature">
                <div class="icon">
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none"
                         stroke="currentColor" stroke-width="1.7"
                         stroke-linecap="round" stroke-linejoin="round">
                        <path d="M3 21h18"/><path d="M5 21V10"/>
                        <path d="M19 21V10"/><path d="M9 21v-6"/>
                        <path d="M15 21v-6"/>
                        <path d="M2.5 10 12 3l9.5 7z"/>
                    </svg>
                </div>
                <h4>Departments &amp; Services</h4>
                <p>Government departments, offices and the citizen
                services they provide.</p>
            </div>
            <div class="feature">
                <div class="icon">
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none"
                         stroke="currentColor" stroke-width="1.7"
                         stroke-linecap="round" stroke-linejoin="round">
                        <rect x="3" y="7.5" width="18" height="12.5" rx="2"/>
                        <path d="M9 7.5V6a3 3 0 0 1 3-3v0a3 3 0 0 1 3 3v1.5"/>
                        <path d="M3 13h18"/>
                    </svg>
                </div>
                <h4>Jobs &amp; News</h4>
                <p>The latest government vacancies, announcements and
                official updates.</p>
            </div>
            <div class="feature">
                <div class="icon">
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none"
                         stroke="currentColor" stroke-width="1.7"
                         stroke-linecap="round" stroke-linejoin="round">
                        <path d="M12 3v18"/><path d="M5 21h14"/>
                        <path d="M12 6 6 6l-2.5 6a3.5 3.5 0 0 0 7 0L8 6"/>
                        <path d="M12 6l6 0 2.5 6a3.5 3.5 0 0 1-7 0L16 6"/>
                    </svg>
                </div>
                <h4>Laws &amp; Acts</h4>
                <p>Rules, acts and governance information, explained
                clearly.</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ------------------------------------------------------------------- ask flow
question = st.chat_input("Ask a question about Gilgit-Baltistan...")
question = question or suggested_question

if question:
    with st.chat_message("user", avatar="user"):
        st.markdown(question)
    st.session_state.messages.append({"role": "user", "content": question})

    with st.chat_message("assistant", avatar="assistant"):
        with st.spinner("Searching official information..."):
            try:
                answer = pipeline.ask(question)
                st.markdown(answer)
                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )
            except Exception as error:
                st.error("An error occurred while generating the answer.")
                st.exception(error)

# --------------------------------------------------------------------- footer
st.markdown(
    """
    <div class="app-footer">
        <span class="credit">Built by Syed Abrar Hussain Shah — Aspiring AI Engineer</span><br>
        Answers are generated from official Government of Gilgit-Baltistan
        information. Please verify important details on the official website.
    </div>
    """,
    unsafe_allow_html=True,
)
