"""
app.py – Clean chat interface for the AutoStream AI Agent.
Inspired by Ollama Web UI design.
Run with: streamlit run app.py
"""

from dotenv import load_dotenv
load_dotenv()

import streamlit as st
from agent import chat

# ──────────────────────────── Page Config ────────────────────────────────────

st.set_page_config(
    page_title="AutoStream AI",
    page_icon="A",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ──────────────────────────── CSS ────────────────────────────────────────────

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200');

    .stApp {
        font-family: 'Inter', -apple-system, sans-serif;
        background: #171717;
    }

    #MainMenu, footer { visibility: hidden; }
    header { background: transparent !important; }
    .stDeployButton { display: none; }

    /* Force dark on ALL containers */
    .stApp, .main, .block-container,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"],
    [data-testid="stBottomBlockContainer"],
    [data-testid="stChatInput"],
    .stChatInput,
    .stBottom,
    [class*="bottom"],
    [class*="Bottom"] {
        background: #171717 !important;
        background-color: #171717 !important;
    }

    ::-webkit-scrollbar { width: 5px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: #333; border-radius: 3px; }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background: #0c0c0c;
        border-right: none;
        padding-top: 0.8rem;
    }

    section[data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,0.06);
        margin: 0.8rem 0;
    }

    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown li {
        color: #999 !important;
        font-size: 0.84rem;
    }

    /* Sidebar nav items */
    .nav-item {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 10px 14px;
        border-radius: 10px;
        color: #ccc;
        font-size: 0.85rem;
        font-weight: 500;
        cursor: pointer;
        transition: background 0.15s ease;
        text-decoration: none;
        margin-bottom: 2px;
    }
    .nav-item:hover { background: rgba(255,255,255,0.05); }
    .nav-item .material-symbols-rounded {
        font-size: 1.15rem;
        color: #888;
    }

    /* Sidebar buttons */
    section[data-testid="stSidebar"] .stButton > button {
        background: transparent;
        border: 1px solid rgba(255,255,255,0.08);
        color: #888;
        font-weight: 500;
        font-size: 0.82rem;
        border-radius: 10px;
        padding: 0.55rem 1rem;
        transition: all 0.15s ease;
        font-family: 'Inter', sans-serif;
    }
    section[data-testid="stSidebar"] .stButton > button:hover {
        background: rgba(255,255,255,0.04);
        color: #bbb;
    }

    /* ── Main area ── */
    .main-center {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 3rem 1rem 1rem;
    }

    /* Robot icon */
    .bot-icon {
        width: 56px;
        height: 56px;
        margin-bottom: 1rem;
        opacity: 0.7;
    }

    .bot-icon svg {
        width: 56px;
        height: 56px;
        fill: none;
        stroke: #ccc;
        stroke-width: 1.5;
        stroke-linecap: round;
        stroke-linejoin: round;
    }

    .main-heading {
        font-size: 1.55rem;
        font-weight: 600;
        color: #eee;
        letter-spacing: -0.02em;
        margin-bottom: 1.8rem;
    }

    /* ── Suggestion cards ── */
    .cards-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 10px;
        width: 100%;
        max-width: 620px;
        margin: 0 auto;
    }

    .suggestion-card {
        background: transparent;
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 12px;
        padding: 14px 16px;
        text-align: left;
        cursor: pointer;
        transition: background 0.15s ease, border-color 0.15s ease;
    }
    .suggestion-card:hover {
        background: rgba(255,255,255,0.03);
        border-color: rgba(255,255,255,0.14);
    }

    .card-title {
        color: #ddd;
        font-size: 0.84rem;
        font-weight: 600;
        margin-bottom: 3px;
    }
    .card-desc {
        color: #666;
        font-size: 0.78rem;
        font-weight: 400;
        line-height: 1.4;
    }

    /* ── Chat Messages ── */
    .stChatMessage {
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
        max-width: 100%;
        display: flex !important;
        align-items: flex-start !important;
        margin-bottom: 24px;
        width: 100% !important;
    }

    /* Hide the avatar container completely */
    [data-testid="stChatMessage"] > div:first-child {
        display: none !important;
    }

    /* Target User Messages */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]),
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        flex-direction: row-reverse !important;
    }

    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) > div:nth-child(2),
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) > div:nth-child(2) {
        margin-left: 0 !important;
        margin-right: 0 !important;
        flex-grow: 0 !important; 
        max-width: 80%;
    }

    /* Ensure Markdown container aligns text */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) .stMarkdown,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) .stMarkdown {
        display: flex;
        justify-content: flex-end;
        text-align: right;
    }

    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) .stMarkdown p,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) .stMarkdown p {
        background: #333333 !important; /* Dark bubble */
        color: #eeeeee !important;
        font-size: 0.95rem !important;
        line-height: 1.5 !important;
        padding: 12px 18px !important;
        border-radius: 20px !important;
        display: inline-block !important;
        margin: 0 !important;
        text-align: left; /* Keep text itself left aligned inside the bubble if multi-line */
    }

    /* Target Assistant Messages */
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]),
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
        flex-direction: row !important;
    }

    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) > div:nth-child(2),
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) > div:nth-child(2) {
        margin-left: 0 !important;
        width: 100%;
        max-width: 90%;
    }

    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) .stMarkdown p,
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) .stMarkdown p {
        color: #e0e0e0 !important;
        font-size: 0.95rem !important;
        line-height: 1.7 !important;
        margin-bottom: 8px !important;
        background: transparent !important;
    }

    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) .stMarkdown ul,
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) .stMarkdown ol {
        color: #d9d9d9;
        font-size: 0.95rem;
        line-height: 1.7;
        padding-left: 1.2rem;
    }

    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) .stMarkdown li {
        margin-bottom: 6px;
    }

    [data-testid="stChatMessage"] .stMarkdown strong {
        color: #ffffff;
        font-weight: 600;
    }

    /* Inline code */
    [data-testid="stChatMessage"] .stMarkdown code {
        background: rgba(255,255,255,0.06) !important;
        color: #ddd !important;
        padding: 2px 6px !important;
        border-radius: 4px !important;
        font-size: 0.85rem !important;
        font-family: 'Inter', sans-serif !important;
    }

    /* Code blocks */
    [data-testid="stChatMessage"] .stMarkdown pre {
        background: #0d0d0d !important;
        border: 1px solid rgba(255,255,255,0.06) !important;
        border-radius: 8px !important;
        padding: 12px !important;
        margin-top: 12px;
    }

    [data-testid="stChatMessage"] .stMarkdown pre code {
        background: transparent !important;
        padding: 0 !important;
        font-family: 'Consolas', 'Monaco', monospace !important;
        font-size: 0.85rem !important;
        color: #ccc !important;
    }

    /* ── Chat Input ── */
    .stChatInput {
        border-top: none !important;
    }

    .stChatInput > div {
        background: #1e1e1e !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        border-radius: 14px !important;
        transition: border-color 0.2s ease;
    }

    .stChatInput > div:focus-within {
        border-color: rgba(255,255,255,0.15) !important;
    }

    .stChatInput textarea {
        color: #ddd !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 0.9rem !important;
    }

    .stChatInput textarea::placeholder {
        color: #555 !important;
    }

    .stChatInput button {
        background: #333 !important;
        border: none !important;
        border-radius: 10px !important;
        transition: background 0.15s ease !important;
    }
    .stChatInput button:hover {
        background: #444 !important;
    }

    /* ── Footer text ── */
    .footer-note {
        text-align: center;
        color: #444;
        font-size: 0.7rem;
        padding: 6px 0 2px;
        letter-spacing: 0.01em;
    }

    /* ── Error ── */
    .stAlert {
        background: rgba(220, 60, 60, 0.08) !important;
        border: 1px solid rgba(220, 60, 60, 0.15) !important;
        border-radius: 10px !important;
        color: #e88 !important;
    }
</style>
""", unsafe_allow_html=True)

# ──────────────────────────── Sidebar ────────────────────────────────────────

with st.sidebar:
    if st.button("New Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.thread_id = str(hash(str(st.session_state.get("clear_count", 0))))
        st.session_state.clear_count = st.session_state.get("clear_count", 0) + 1
        st.rerun()

    st.markdown("---")

    st.markdown("""
    <div class="nav-item">
        <span class="material-symbols-rounded">smart_toy</span>
        Agent
    </div>
    <div class="nav-item">
        <span class="material-symbols-rounded">description</span>
        Knowledge Base
    </div>
    <div class="nav-item">
        <span class="material-symbols-rounded">person_add</span>
        Lead Capture
    </div>
    <div class="nav-item">
        <span class="material-symbols-rounded">search</span>
        Search
    </div>
    """, unsafe_allow_html=True)



# ──────────────────────────── Session State ──────────────────────────────────

if "messages" not in st.session_state:
    st.session_state.messages = []

if "thread_id" not in st.session_state:
    st.session_state.thread_id = "streamlit-session"

# ──────────────────────────── Main Content ───────────────────────────────────

if not st.session_state.messages:
    # Show landing page when no messages
    st.markdown("""
    <div class="main-center">
        <div class="bot-icon">
            <svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
                <rect x="12" y="20" width="40" height="30" rx="8" />
                <circle cx="26" cy="35" r="3.5" fill="#ccc" stroke="none"/>
                <circle cx="38" cy="35" r="3.5" fill="#ccc" stroke="none"/>
                <path d="M27 43 c0 3 10 3 10 0" />
                <line x1="32" y1="10" x2="32" y2="20" />
                <circle cx="32" cy="8" r="3" />
                <line x1="6" y1="32" x2="12" y2="32" />
                <line x1="52" y1="32" x2="58" y2="32" />
            </svg>
        </div>
        <div class="main-heading">How can I help you today?</div>
    </div>
    """, unsafe_allow_html=True)

    # Suggestion cards using Streamlit columns for click handling
    col1, col2 = st.columns(2)

    with col1:
        if st.button("**Tell me about pricing**\n\nAutoStream plans and features", use_container_width=True, key="s1"):
            st.session_state.pending_prompt = "Tell me about your pricing plans and features."
            st.rerun()

        if st.button("**What's the refund policy?**\n\nCompany policies and support", use_container_width=True, key="s3"):
            st.session_state.pending_prompt = "What is AutoStream's refund policy?"
            st.rerun()

    with col2:
        if st.button("**Compare Basic vs Pro**\n\nSide-by-side plan comparison", use_container_width=True, key="s2"):
            st.session_state.pending_prompt = "Can you compare the Basic and Pro plans side by side?"
            st.rerun()

        if st.button("**I want to sign up**\n\nGet started with AutoStream", use_container_width=True, key="s4"):
            st.session_state.pending_prompt = "I want to sign up for the Pro plan for my YouTube channel."
            st.rerun()

    # Style the suggestion buttons to look like cards
    st.markdown("""
    <style>
        /* Style suggestion buttons as cards */
        .stMainBlockContainer [data-testid="stHorizontalBlock"] .stButton > button {
            background: transparent !important;
            border: 1px solid rgba(255,255,255,0.08) !important;
            border-radius: 12px !important;
            padding: 16px !important;
            text-align: left !important;
            color: #ddd !important;
            font-size: 0.82rem !important;
            font-family: 'Inter', sans-serif !important;
            line-height: 1.5 !important;
            height: auto !important;
            min-height: 76px !important;
            white-space: pre-wrap !important;
            transition: background 0.15s ease, border-color 0.15s ease !important;
        }
        .stMainBlockContainer [data-testid="stHorizontalBlock"] .stButton > button:hover {
            background: rgba(255,255,255,0.03) !important;
            border-color: rgba(255,255,255,0.14) !important;
        }
        .stMainBlockContainer [data-testid="stHorizontalBlock"] .stButton > button p {
            margin: 0 !important;
        }
        .stMainBlockContainer [data-testid="stHorizontalBlock"] .stButton > button strong {
            color: #ddd !important;
            font-weight: 600 !important;
        }
    </style>
    """, unsafe_allow_html=True)

    st.markdown('<div class="footer-note">AutoStream AI Agent. Powered by LangGraph + Groq.</div>', unsafe_allow_html=True)

else:
    # Show chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

# ──────────────────────────── Handle pending prompt ──────────────────────────

if "pending_prompt" in st.session_state:
    prompt = st.session_state.pending_prompt
    del st.session_state.pending_prompt
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        try:
            with st.spinner(""):
                response = chat(prompt, thread_id=st.session_state.thread_id)
            st.markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg or "quota" in error_msg.lower() or "rate" in error_msg.lower():
                st.error("Rate limit reached. Please wait a moment and try again.")
            else:
                st.error(f"Something went wrong: {error_msg}")
            st.session_state.messages.pop()

# ──────────────────────────── Chat Input ─────────────────────────────────────

if prompt := st.chat_input("Send a message"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            with st.spinner(""):
                response = chat(prompt, thread_id=st.session_state.thread_id)
            st.markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg or "quota" in error_msg.lower() or "rate" in error_msg.lower():
                st.error("Rate limit reached. Please wait a moment and try again.")
            else:
                st.error(f"Something went wrong: {error_msg}")
            st.session_state.messages.pop()
