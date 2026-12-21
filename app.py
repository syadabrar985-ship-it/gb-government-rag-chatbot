"""GB Government AI Assistant — attractive Streamlit layout.

Functionality is identical to the original app.py: GROQ_API_KEY is read from
Streamlit Secrets, the RAG pipeline is cached, and answers come from
RAGPipeline.ask(). Only the presentation layer is upgraded.
"""

import os

import streamlit as st


# ---------------------------------------------------------------- page setup
st.set_page_config(
    page_title="GB Government AI Assistant",
    page_icon="🏔️",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------- custom styling
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .block-container {
        max-width: 880px;
        padding-top: 1.6rem;
        padding-bottom: 5rem;
    }

    /* hide default Streamlit chrome */
    #MainMenu, footer, header { visibility: hidden; }

    /* ---------- hero ---------- */
    .hero {
        background: linear-gradient(135deg, #062e4a 0%, #065f46 55%, #0ea371 100%);
        border-radius: 22px;
        padding: 2.1rem 2rem 1.7rem;
        color: #ffffff;
        box-shadow: 0 18px 40px rgba(6, 46, 74, .28);
        margin-bottom: 1.1rem;
        position: relative;
        overflow: hidden;
    }
    .hero::after {
        content: "🏔️";
        position: absolute;
        right: 1.2rem;
        top: 50%;
        transform: translateY(-50%);
        font-size: 5.2rem;
        opacity: .28;
    }
    .hero .kicker {
        font-size: .78rem;
        font-weight: 700;
        letter-spacing: .22em;
        text-transform: uppercase;
        color: #a7f3d0;
        margin-bottom: .45rem;
    }
    .hero h1 {
        font-size: 2.15rem;
        font-weight: 800;
        line-height: 1.15;
        margin: 0 0 .55rem;
        color: #ffffff;
    }
    .hero p {
        font-size: 1rem;
        line-height: 1.55;
        color: #e0f2fe;
        margin: 0;
        max-width: 34rem;
    }
    .hero .badges { margin-top: 1rem; }
    .hero .badge {
        display: inline-block;
        background: rgba(255,255,255,.16);
        border: 1px solid rgba(255,255,255,.35);
        border-radius: 999px;
        padding: .22rem .7rem;
        font-size: .78rem;
        font-weight: 600;
        margin-right: .4rem;
        color: #ffffff;
    }

    /* ---------- feature cards ---------- */
    .cards { display: flex; gap: .8rem; margin: .4rem 0 1.2rem; flex-wrap: wrap; }
    .card {
        flex: 1 1 200px;
        background: #f0fdf7;
        border: 1px solid #bbf7d0;
        border-radius: 16px;
        padding: .95rem 1.05rem;
    }
    .card .icon { font-size: 1.35rem; }
    .card h4 { margin: .35rem 0 .25rem; font-size: .95rem; color: #064e3b; }
    .card p  { margin: 0; font-size: .85rem; line-height: 1.45; color: #3f6212; }

    /* ---------- suggested questions ---------- */
    .suggest-label {
        font-size: .82rem; font-weight: 700; letter-spacing: .08em;
        text-transform: uppercase; color: #065f46; margin: .6rem 0 .45rem;
    }
    div[data-testid="stButton"] > button {
        width: 100%;
        text-align: left;
        background: #ffffff;
        border: 1px solid #a7f3d0;
        border-radius: 14px;
        padding: .7rem .95rem;
        font-size: .92rem;
        color: #064e3b;
        transition: all .15s ease;
    }
    div[data-testid="stButton"] > button:hover {
        border-color: #059669;
        background: #ecfdf5;
        color: #065f46;
        transform: translateY(-1px);
        box-shadow: 0 6px 16px rgba(5,150,105,.15);
    }

    /* ---------- chat bubbles ---------- */
    div[data-testid="stChatMessage"] {
        border-radius: 18px;
        padding: .9rem 1.05rem;
        margin-bottom: .7rem;
        border: 1px solid #e5e7eb;
        box-shadow: 0 3px 10px rgba(15,23,42,.05);
    }
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {
        background: #eff6ff;
        border-color: #bfdbfe;
    }
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) {
        background: #f0fdf7;
        border-color: #bbf7d0;
    }
    div[data-testid="stChatInput"] textarea {
        border-radius: 16px !important;
        border: 1.5px solid #6ee7b7 !important;
        font-size: 1rem !important;
    }

    /* ---------- sidebar ---------- */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #062e4a 0%, #064e3b 100%);
    }
    section[data-testid="stSidebar"] * { color: #e0f2fe !important; }
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 { color: #ffffff !important; }
    section[data-testid="stSidebar"] a { color: #6ee7b7 !important; }
    section[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.25); }
    .tech-badge {
        display: inline-block;
        background: rgba(255,255,255,.14);
        border: 1px solid rgba(255,255,255,.3);
        border-radius: 999px;
        padding: .18rem .65rem;
        font-size: .78rem;
        font-weight: 600;
        margin: 0 .3rem .45rem 0;
        color: #ffffff;
    }

    /* ---------- footer ---------- */
    .app-footer {
        text-align: center;
        margin-top: 2.2rem;
        padding-top: 1.1rem;
        border-top: 1px solid #d1fae5;
        font-size: .88rem;
        color: #4b5563;
        line-height: 1.6;
    }
    .app-footer strong { color: #065f46; }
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
    st.markdown("## 🏔️ About")
    st.markdown(
        "The **GB Government AI Assistant** answers questions about the "
        "Government of Gilgit-Baltistan — departments, services, jobs, "
        "laws and more — using official government information."
    )
    st.markdown("---")
    st.markdown("### 🛠️ Tech Stack")
    st.markdown(
        "".join(
            f'<span class="tech-badge">{tech}</span>'
            for tech in [
                "Python", "RAG", "FAISS", "Embeddings",
                "Groq LLM", "Streamlit", "Prompt Engineering",
            ]
        ),
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.markdown("### 🔗 Links")
    st.markdown(
        "- [Official GB Government website](https://www.gilgitbaltistan.gov.pk/)\n"
        "- [GitHub repository](https://github.com/syadabrar985-ship-it/gb-government-rag-chatbot)\n"
        "- [Developer on LinkedIn](https://www.linkedin.com/in/syed-abrar-hussain-shah-335345417/)"
    )
    st.markdown("---")
    if st.button("🗑️ Clear conversation"):
        st.session_state.messages = []
        st.rerun()

# ---------------------------------------------------------------------- hero
st.markdown(
    """
    <div class="hero">
        <div class="kicker">Gilgit-Baltistan · Pakistan</div>
        <h1>GB Government<br>AI Assistant</h1>
        <p>Ask anything about the Government of Gilgit-Baltistan —
        departments, public services, jobs, laws and official information,
        answered instantly from trusted sources.</p>
        <div class="badges">
            <span class="badge">⚡ Instant answers</span>
            <span class="badge">🏛️ Official data</span>
            <span class="badge">🤖 RAG + LLM</span>
        </div>
    </div>
    <div class="cards">
        <div class="card"><div class="icon">🏛️</div>
            <h4>Departments &amp; Services</h4>
            <p>Government departments, offices and citizen services.</p></div>
        <div class="card"><div class="icon">💼</div>
            <h4>Jobs &amp; News</h4>
            <p>Latest government jobs, announcements and updates.</p></div>
        <div class="card"><div class="icon">⚖️</div>
            <h4>Laws &amp; Acts</h4>
            <p>Rules, acts and governance information.</p></div>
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
    avatar = "🧑" if message["role"] == "user" else "🏔️"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

# -------------------------------------------------------- suggested questions
suggested_question = None
if not st.session_state.messages:
    st.markdown(
        '<div class="suggest-label">💡 Try asking</div>',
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

# ------------------------------------------------------------------- ask flow
question = st.chat_input("Ask a question about Gilgit-Baltistan...")
question = question or suggested_question

if question:
    with st.chat_message("user", avatar="🧑"):
        st.markdown(question)
    st.session_state.messages.append({"role": "user", "content": question})

    with st.chat_message("assistant", avatar="🏔️"):
        with st.spinner("🔎 Searching official information and generating an answer..."):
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
        Built by <strong>Syed Abrar Hussain Shah</strong>, an aspiring AI
        engineer from Skardu, Gilgit-Baltistan.<br>
        Answers are generated from official Government of Gilgit-Baltistan
        information. Please verify important details on the official website.
    </div>
    """,
    unsafe_allow_html=True,
)
