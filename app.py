"""GB Government AI Assistant — dark navy + gold premium Streamlit layout.

Rich dark navy panels, restrained gold accents, elegant serif headline,
thin gold borders, glass surfaces, no emojis.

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
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Newsreader:ital,opsz,wght@0,6..72,500;0,6..72,600;1,6..72,500;1,6..72,600&display=swap');

    :root {
        color-scheme: dark;
        --bg: #071426;
        --panel: #0a1d38;
        --panel-2: #0d2445;
        --sidebar: #050f1f;
        --gold: #c9a227;
        --gold-light: #e5c15c;
        --gold-soft: rgba(201, 162, 39, .14);
        --gold-line: rgba(201, 162, 39, .32);
        --text: #f7f3e8;
        --white: #ffffff;
        --muted: #aebbd0;
        --faint: #8494ad;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, 'Segoe UI', sans-serif;
        color: var(--text) !important;
    }

    .stApp,
    div[data-testid="stAppViewContainer"],
    div[data-testid="stMain"],
    section[data-testid="stMain"] {
        background:
            radial-gradient(900px 480px at 50% -120px, rgba(201,162,39,.16), rgba(7,20,38,0) 62%),
            radial-gradient(700px 520px at 105% 30%, rgba(24,58,107,.55), rgba(7,20,38,0) 65%),
            #071426 !important;
        color: var(--text) !important;
    }

    .block-container {
        max-width: 840px;
        padding-top: 1.25rem;
        padding-bottom: 6.5rem;
    }

    #MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; }
    div[data-testid="stToolbar"] { display: none; }

    /* ---------- slim top bar ---------- */
    .topbar {
        display: flex; align-items: center; justify-content: space-between;
        padding: .7rem 0 1.1rem;
        border-bottom: 1px solid var(--gold-line);
        margin-bottom: 3rem;
    }
    .brand { display: flex; align-items: center; gap: .75rem; }
    .brand .mark {
        width: 38px; height: 38px; border-radius: 10px;
        background: linear-gradient(145deg, #10294d, #081a33);
        border: 1px solid var(--gold-line);
        box-shadow: 0 0 0 1px rgba(0,0,0,.25), 0 8px 22px rgba(0,0,0,.35);
        display: flex; align-items: center; justify-content: center;
        flex: none;
    }
    .brand .name {
        font-size: 1rem; font-weight: 600; letter-spacing: -.01em;
        color: var(--white) !important; line-height: 1.2;
    }
    .brand .sub {
        font-size: .72rem; font-weight: 600; letter-spacing: .12em;
        text-transform: uppercase; color: var(--gold-light) !important;
        line-height: 1.35;
    }
    .live-badge {
        display: inline-flex; align-items: center; gap: .45rem;
        font-size: .76rem; font-weight: 600; letter-spacing: .04em;
        color: var(--gold-light) !important;
        background: rgba(201,162,39,.08);
        border: 1px solid var(--gold);
        border-radius: 999px;
        padding: .32rem .8rem;
    }
    .live-badge .dot {
        width: 7px; height: 7px; border-radius: 50%;
        background: var(--gold-light);
        box-shadow: 0 0 8px rgba(229,193,92,.9);
    }

    /* ---------- hero ---------- */
    .hero { text-align: center; padding: .4rem 1rem 0; }
    .hero .eyebrow {
        font-size: .74rem; font-weight: 700; letter-spacing: .22em;
        text-transform: uppercase; color: var(--gold-light) !important;
        margin-bottom: 1.1rem;
    }
    .hero .eyebrow::before, .hero .eyebrow::after {
        content: ""; display: inline-block; vertical-align: middle;
        width: 34px; height: 1px; background: var(--gold);
        opacity: .65; margin: 0 .8rem;
    }
    .hero h1 {
        font-family: 'Newsreader', Georgia, serif;
        font-size: 3.15rem; font-weight: 600; line-height: 1.1;
        letter-spacing: -.015em; color: var(--white) !important;
        margin: 0 0 1.1rem;
    }
    .hero h1 .gold {
        color: var(--gold-light) !important;
        font-style: italic;
    }
    .hero p {
        font-size: 1.02rem; line-height: 1.7; color: var(--muted) !important;
        max-width: 34rem; margin: 0 auto;
    }

    /* ---------- suggested chips / buttons ---------- */
    .suggest-label {
        text-align: center;
        font-size: .74rem; font-weight: 700; letter-spacing: .18em;
        text-transform: uppercase; color: var(--faint) !important;
        margin: 2.4rem 0 1rem;
    }
    div[data-testid="stButton"] > button {
        width: 100%;
        background: rgba(13, 36, 69, .72) !important;
        border: 1px solid var(--gold-line) !important;
        border-radius: 999px !important;
        padding: .6rem 1.05rem !important;
        font-size: .88rem !important; font-weight: 500 !important;
        color: var(--text) !important;
        box-shadow: 0 6px 20px rgba(0,0,0,.28), inset 0 1px 0 rgba(255,255,255,.05) !important;
        backdrop-filter: blur(8px);
        transition: background .18s ease, color .18s ease,
                    border-color .18s ease, transform .18s ease;
    }
    div[data-testid="stButton"] > button :is(p, span, div) {
        color: inherit !important;
    }
    div[data-testid="stButton"] > button:hover {
        background: var(--gold) !important;
        border-color: var(--gold-light) !important;
        color: #071426 !important;
        transform: translateY(-1px);
    }
    div[data-testid="stButton"] > button:active,
    div[data-testid="stButton"] > button:focus:not(:active) {
        background: var(--gold-light) !important;
        border-color: var(--gold-light) !important;
        color: #071426 !important;
        box-shadow: 0 0 0 3px rgba(201,162,39,.25) !important;
    }

    /* ---------- feature columns: dark glass panels ---------- */
    .features {
        display: grid; grid-template-columns: repeat(3, 1fr);
        gap: 1rem;
        margin: 3rem 0 .5rem;
        padding-top: 2rem;
        border-top: 1px solid var(--gold-line);
    }
    .feature {
        background: rgba(10, 29, 56, .66);
        border: 1px solid rgba(201,162,39,.22);
        border-radius: 16px;
        padding: 1.25rem 1.2rem;
        box-shadow: 0 14px 34px rgba(0,0,0,.28), inset 0 1px 0 rgba(255,255,255,.04);
        backdrop-filter: blur(10px);
    }
    .feature .icon { color: var(--gold-light) !important; margin-bottom: .8rem; }
    .feature h4 {
        font-size: .94rem; font-weight: 600; color: var(--white) !important;
        margin: 0 0 .4rem; letter-spacing: -.005em;
    }
    .feature p {
        font-size: .86rem; line-height: 1.65; color: var(--muted) !important;
        margin: 0;
    }

    /* ---------- chat: forced contrast, theme-proof ---------- */
    /* Assistant: dark panel, white text, gold left border */
    div[data-testid="stChatMessage"] {
        border-radius: 16px;
        padding: .95rem 1.15rem;
        margin-bottom: .85rem;
        border: 1px solid rgba(201,162,39,.24) !important;
        border-left: 3px solid var(--gold) !important;
        background: rgba(10, 29, 56, .88) !important;
        color: var(--white) !important;
        box-shadow: 0 12px 30px rgba(0,0,0,.30);
        line-height: 1.65;
    }
    div[data-testid="stChatMessage"]
        :is(p, span, li, strong, em, code, div[data-testid="stMarkdownContainer"]) {
        color: var(--white) !important;
    }
    div[data-testid="stChatMessage"] a {
        color: var(--gold-light) !important;
        text-decoration: underline;
    }

    /* User: solid gold, navy text on every descendant */
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]),
    div[data-testid="stChatMessage"]:has([data-testid*="AvatarUser"]),
    div[data-testid="stChatMessage"]:has(img[alt="user avatar"]) {
        background: var(--gold) !important;
        border: 1px solid var(--gold-light) !important;
        border-left: 3px solid var(--gold-light) !important;
        color: #071426 !important;
    }
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"])
        :is(p, span, li, strong, em, a, code, div[data-testid="stMarkdownContainer"]),
    div[data-testid="stChatMessage"]:has([data-testid*="AvatarUser"])
        :is(p, span, li, strong, em, a, code, div[data-testid="stMarkdownContainer"]),
    div[data-testid="stChatMessage"]:has(img[alt="user avatar"])
        :is(p, span, li, strong, em, a, code, div[data-testid="stMarkdownContainer"]) {
        color: #071426 !important;
    }

    div[data-testid="stChatMessageAvatarAssistant"] {
        background: var(--gold-soft) !important;
        border: 1px solid var(--gold-line) !important;
        color: var(--gold-light) !important;
    }
    div[data-testid="stChatMessageAvatarUser"] {
        background: #071426 !important;
        color: var(--gold-light) !important;
    }
    div[data-testid="stChatMessageAvatarAssistant"] :is(svg, span),
    div[data-testid="stChatMessageAvatarUser"] :is(svg, span) {
        color: inherit !important;
        fill: currentColor !important;
    }

    div[data-testid="stSpinner"] :is(p, span, div) {
        color: var(--gold-light) !important;
    }
    div[data-testid="stAlert"] {
        background: rgba(10,29,56,.92) !important;
        border: 1px solid var(--gold-line) !important;
        color: var(--white) !important;
    }
    div[data-testid="stAlert"] :is(p, span, div) { color: var(--white) !important; }

    /* ---------- chat input: dark navy band, gold border/send ---------- */
    div[data-testid="stBottom"],
    div[data-testid="stBottom"] > div,
    div[data-testid="stBottomBlockContainer"],
    div[data-testid="stBottomBlockContainer"] > div {
        background: #071426 !important;
        color: var(--white) !important;
    }
    div[data-testid="stChatInput"] {
        border: 1px solid var(--gold) !important;
        border-radius: 18px !important;
        background: #0a1d38 !important;
        color: var(--white) !important;
        box-shadow: 0 14px 38px rgba(0,0,0,.45), 0 0 0 3px rgba(201,162,39,.10) !important;
        padding: .35rem .5rem;
    }
    div[data-testid="stChatInput"] > div,
    div[data-testid="stChatInput"] div[data-baseweb="textarea"],
    div[data-testid="stChatInput"] div[data-baseweb="base-input"] {
        background: #0a1d38 !important;
        color: var(--white) !important;
    }
    div[data-testid="stChatInput"] textarea {
        background: #0a1d38 !important;
        font-size: .98rem !important;
        color: var(--white) !important;
        caret-color: var(--gold-light) !important;
    }
    div[data-testid="stChatInput"] textarea::placeholder {
        color: #8fa0b8 !important;
        opacity: 1 !important;
    }
    div[data-testid="stChatInput"] button,
    button[data-testid="stChatInputSubmitButton"],
    div[data-testid="stChatInput"] button[aria-label="Submit"],
    div[data-testid="stChatInput"] button[kind="primary"] {
        background: var(--gold) !important;
        color: #071426 !important;
        border: none !important;
        border-radius: 999px !important;
        opacity: 1 !important;
    }
    div[data-testid="stChatInput"] button:hover:not(:disabled) {
        background: var(--gold-light) !important;
    }
    div[data-testid="stChatInput"] button:disabled {
        background: rgba(201,162,39,.45) !important;
        color: #071426 !important;
        opacity: .8 !important;
    }
    div[data-testid="stChatInput"] button :is(svg, span) {
        color: #071426 !important;
        fill: #071426 !important;
    }

    /* ---------- sidebar: darker navy, gold headings ---------- */
    section[data-testid="stSidebar"] {
        background: #050f1f !important;
        border-right: 1px solid var(--gold-line) !important;
        color: var(--text) !important;
    }
    section[data-testid="stSidebar"] > div {
        background: #050f1f !important;
        color: var(--text) !important;
    }
    section[data-testid="stSidebar"] .block-container { padding-top: 1.6rem; }
    section[data-testid="stSidebar"] h2 {
        font-size: .78rem; font-weight: 700; letter-spacing: .16em;
        text-transform: uppercase; color: var(--gold-light) !important;
        margin: 0 0 .75rem;
    }
    section[data-testid="stSidebar"] :is(p, li, span, div[data-testid="stMarkdownContainer"]) {
        color: var(--muted) !important;
    }
    section[data-testid="stSidebar"] strong { color: var(--white) !important; }
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] li {
        font-size: .9rem; line-height: 1.65;
    }
    section[data-testid="stSidebar"] a {
        color: var(--gold-light) !important; font-weight: 500;
        text-decoration: none; border-bottom: 1px solid rgba(201,162,39,.45);
    }
    section[data-testid="stSidebar"] a:hover {
        color: var(--white) !important; border-bottom-color: var(--gold-light);
    }
    section[data-testid="stSidebar"] hr {
        border-color: var(--gold-line) !important; margin: 1.4rem 0;
    }
    .tech-list { list-style: none; padding: 0; margin: 0; }
    .tech-list li {
        display: flex; justify-content: space-between;
        padding: .45rem 0; border-bottom: 1px solid rgba(201,162,39,.18);
        font-size: .88rem;
    }
    .tech-list li:last-child { border-bottom: none; }
    .tech-list .k { color: var(--white) !important; font-weight: 500; }
    .tech-list .v { color: var(--gold-light) !important; }

    /* sidebar collapse / expand controls stay visible on dark */
    button[data-testid="stSidebarCollapseButton"],
    button[data-testid="stSidebarCollapsedControl"],
    div[data-testid="stSidebarCollapsedControl"] button {
        color: var(--gold-light) !important;
        background: rgba(10,29,56,.85) !important;
        border: 1px solid var(--gold-line) !important;
    }
    button[data-testid="stSidebarCollapseButton"] :is(svg, span),
    button[data-testid="stSidebarCollapsedControl"] :is(svg, span) {
        color: var(--gold-light) !important;
        fill: var(--gold-light) !important;
    }

    /* ---------- footer ---------- */
    .app-footer {
        text-align: center;
        margin-top: 3rem; padding-top: 1.4rem;
        border-top: 1px solid var(--gold-line);
        font-size: .84rem; color: var(--faint) !important; line-height: 1.7;
    }
    .app-footer .credit { color: var(--gold-light) !important; font-weight: 600; }

    ::-webkit-scrollbar { width: 10px; height: 10px; }
    ::-webkit-scrollbar-track { background: #071426; }
    ::-webkit-scrollbar-thumb {
        background: #1c355c; border-radius: 8px;
        border: 2px solid #071426;
    }
    ::-webkit-scrollbar-thumb:hover { background: var(--gold); }

    @media (max-width: 640px) {
        .hero h1 { font-size: 2.15rem; }
        .features { grid-template-columns: 1fr; gap: .8rem; }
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
                          fill="#c9a227"/>
                    <path d="M9.5 7 L11.2 10.2 L9.5 11.4 L7.9 10.1 Z"
                          fill="#f7f3e8"/>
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
        <h1>Ask anything about<br><span class="gold">Gilgit-Baltistan</span></h1>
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
