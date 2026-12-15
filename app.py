import streamlit as st
import streamlit.components.v1 as components
import uuid
import hashlib

from rag import (
    generate_answer,
    add_uploaded_pdf,
    summarize_pdf,
    clear_uploaded_documents
)

from ingest import ingest_documents


st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📄",
    layout="wide"
)


@st.cache_resource
def initialize_documents():
    ingest_documents()
    return True


try:
    initialize_documents()
except Exception as e:
    st.error(f"Could not load documents: {e}")
    st.stop()


# Session state
if "session_id" not in st.session_state:
    st.session_state.session_id = uuid.uuid4().hex

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pdf_text" not in st.session_state:
    st.session_state.pdf_text = ""

if "pdf_name" not in st.session_state:
    st.session_state.pdf_name = ""

if "pdf_hash" not in st.session_state:
    st.session_state.pdf_hash = ""

if "scroll_to_bottom" not in st.session_state:
    st.session_state.scroll_to_bottom = False


# Custom CSS
st.markdown("""
<style>

/* Main application */
.stApp {
    background: #11131d;
    color: #e5e7eb;
}

[data-testid="stHeader"] {
    background: #11131d;
}

.block-container {
    max-width: 1100px;
    padding-top: 2rem;
    padding-bottom: 8rem;
}

/* General text */
.stApp h1,
.stApp h2,
.stApp h3,
.stApp p,
.stApp label,
.stApp li {
    color: #e5e7eb;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #191c2b;
    border-right: 1px solid #303348;
}

section[data-testid="stSidebar"] * {
    color: #e5e7eb;
}

/* Sidebar buttons */
section[data-testid="stSidebar"] .stButton > button {
    background: #7954d6 !important;
    color: #ffffff !important;
    border: 1px solid #7954d6 !important;
    border-radius: 10px;
    min-height: 43px;
    font-weight: 600;
}

section[data-testid="stSidebar"] .stButton > button:hover {
    background: #916cf0 !important;
    border-color: #916cf0 !important;
    color: white !important;
}

/* PDF uploader */
section[data-testid="stSidebar"] [data-testid="stFileUploader"] {
    background: #202437 !important;
    border: 1px dashed #7954d6 !important;
    border-radius: 12px !important;
    padding: 10px !important;
}

section[data-testid="stSidebar"] [data-testid="stFileUploader"] section {
    background: #202437 !important;
    border: none !important;
}

section[data-testid="stSidebar"] [data-testid="stFileUploader"] div {
    color: #e5e7eb !important;
}

section[data-testid="stSidebar"] [data-testid="stFileUploader"] button {
    background: #343951 !important;
    color: white !important;
    border: 1px solid #626985 !important;
}

/* Brand */
.brand {
    font-size: 28px;
    font-weight: 800;
    letter-spacing: -1px;
    color: white;
}

.brand span {
    color: #a78bfa;
}

.sidebar-caption {
    color: #a3a9c0;
    font-size: 13px;
}

/* Welcome section */
.hero {
    text-align: center;
    padding-top: 55px;
    padding-bottom: 35px;
}

.hero-tag {
    display: inline-block;
    background: #29213e;
    color: #c4a7ff;
    border: 1px solid #554080;
    border-radius: 30px;
    padding: 8px 17px;
    font-size: 12px;
    font-weight: 700;
    margin-bottom: 22px;
}

.hero h1 {
    color: #f5f3ff;
    font-size: 48px;
    font-weight: 800;
    letter-spacing: -2px;
    line-height: 1.15;
    margin-bottom: 16px;
}

.hero p {
    color: #a4a8bc;
    font-size: 16px;
}

/* Feature cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #1d2131;
    border: 1px solid #34394f;
    border-radius: 16px;
}

.feature-icon {
    font-size: 28px;
    margin-bottom: 14px;
}

.feature-title {
    font-size: 16px;
    font-weight: 700;
    color: #f0edff;
}

.feature-desc {
    font-size: 13px;
    color: #a3a8bd;
    line-height: 1.6;
}

/* Main buttons */
.stMain .stButton > button {
    background: #202437;
    color: #e7e5f5;
    border: 1px solid #3b4059;
    border-radius: 11px;
    min-height: 48px;
    font-weight: 500;
    transition: 0.2s;
}

.stMain .stButton > button:hover {
    background: #302746;
    color: #d8c6ff;
    border-color: #9473e8;
}

/* Chat messages */
div[data-testid="stChatMessage"] {
    background: #1d2131;
    border: 1px solid #34394f;
    border-radius: 15px;
    padding: 18px;
    margin-bottom: 15px;
}

div[data-testid="stChatMessage"] p,
div[data-testid="stChatMessage"] li {
    color: #e5e7eb;
}

/* Bottom area behind chat input */
[data-testid="stBottom"] {
    background: #11131d !important;
    border-top: none !important;
}

[data-testid="stBottom"] > div {
    background: #11131d !important;
}

[data-testid="stBottomBlockContainer"] {
    background: #11131d !important;
    padding-top: 18px !important;
    padding-bottom: 28px !important;
}

/* Chat input box */
div[data-testid="stChatInput"] {
    background: #202437 !important;
    border: 1px solid #555c7a !important;
    border-radius: 15px !important;
    box-shadow: none !important;
}

div[data-testid="stChatInput"] > div {
    background: #202437 !important;
    border-radius: 15px !important;
}

div[data-testid="stChatInput"] textarea {
    background: #202437 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #c4a7ff !important;
}

div[data-testid="stChatInput"] textarea::placeholder {
    color: #a5abc1 !important;
    -webkit-text-fill-color: #a5abc1 !important;
    opacity: 1 !important;
}

div[data-testid="stChatInput"] textarea:focus {
    background: #202437 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    outline: none !important;
}

div[data-testid="stChatInput"] button {
    background: #7954d6 !important;
    color: white !important;
    border-radius: 9px !important;
}

div[data-testid="stChatInput"] button:hover {
    background: #916cf0 !important;
}

/* Active document */
.doc-status {
    background: #252a40;
    border: 1px solid #464d6c;
    padding: 14px;
    border-radius: 12px;
    margin-top: 12px;
    font-size: 13px;
    overflow-wrap: anywhere;
    color: white;
}

/* Expander */
div[data-testid="stExpander"] {
    background: #202437;
    border: 1px solid #3b4059;
    border-radius: 12px;
}

/* Footer */
.footer {
    text-align: center;
    color: #858ba3;
    font-size: 12px;
    margin-top: 45px;
}

hr {
    border-color: #34394f !important;
}

</style>
""", unsafe_allow_html=True)


# Sidebar
with st.sidebar:

    st.markdown(
        '<div class="brand">DocuMind<span> AI.</span></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-caption">Your intelligent document workspace</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("### 📂 Your Documents")

    uploaded_file = st.file_uploader(
        "Upload a PDF",
        type=["pdf"],
        help="Upload a PDF to ask questions and generate summaries."
    )

    if uploaded_file:

        if st.button("＋ Process Document", use_container_width=True):

            try:
                file_hash = hashlib.sha256(
                    uploaded_file.getvalue()
                ).hexdigest()

                if file_hash == st.session_state.pdf_hash:
                    st.info("This document is already processed.")

                else:
                    with st.spinner("Processing document..."):

                        result = add_uploaded_pdf(
                            uploaded_file,
                            st.session_state.session_id
                        )

                        st.session_state.pdf_text = result["text"]
                        st.session_state.pdf_name = result["filename"]
                        st.session_state.pdf_hash = file_hash

                    st.success("Document processed successfully!")

            except Exception as e:
                st.error(f"Processing failed: {e}")

    if st.session_state.pdf_name:

        st.markdown(
            f'<div class="doc-status">📄 <b>Active document</b><br><br>'
            f'{st.session_state.pdf_name}</div>',
            unsafe_allow_html=True
        )

        st.caption("Your document is ready for questions.")

        if st.button("✨ Generate Summary", use_container_width=True):

            try:
                with st.spinner("Generating summary..."):

                    summary = summarize_pdf(
                        st.session_state.pdf_text,
                        st.session_state.pdf_name
                    )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": "## Document Summary\n\n" + summary,
                    "sources": []
                })

                st.session_state.scroll_to_bottom = True
                st.rerun()

            except Exception as e:
                st.error(f"Summary failed: {e}")

        if st.button("Remove Document", use_container_width=True):

            clear_uploaded_documents(
                st.session_state.session_id
            )

            st.session_state.pdf_text = ""
            st.session_state.pdf_name = ""
            st.session_state.pdf_hash = ""

            st.rerun()

    st.divider()

    if st.button("＋ New Conversation", use_container_width=True):

        st.session_state.messages = []
        st.rerun()

    st.markdown(
        '<div class="sidebar-caption">Powered by Groq · ChromaDB · Streamlit</div>',
        unsafe_allow_html=True
    )


# Welcome section
st.markdown("""
<div class="hero">
    <div class="hero-tag">✦ YOUR AI DOCUMENT ASSISTANT</div>
    <h1>Understand documents.<br>Find answers faster.</h1>
    <p>Upload a PDF, explore its contents, and get clear answers in seconds.</p>
</div>
""", unsafe_allow_html=True)


# Feature cards
st.markdown("### What would you like to do?")

col1, col2, col3 = st.columns(3)

with col1:
    with st.container(border=True):

        st.markdown("""
        <div class="feature-icon">📄</div>
        <div class="feature-title">Analyze Documents</div>
        <div class="feature-desc">
        Explore lengthy documents and find the information that matters.
        </div>
        """, unsafe_allow_html=True)

with col2:
    with st.container(border=True):

        st.markdown("""
        <div class="feature-icon">💬</div>
        <div class="feature-title">Ask Anything</div>
        <div class="feature-desc">
        Ask questions and receive answers grounded in document content.
        </div>
        """, unsafe_allow_html=True)

with col3:
    with st.container(border=True):

        st.markdown("""
        <div class="feature-icon">✨</div>
        <div class="feature-title">Create Summaries</div>
        <div class="feature-desc">
        Turn lengthy PDFs into clear and easy-to-read summaries.
        </div>
        """, unsafe_allow_html=True)


# Suggested prompts
st.markdown("### Try one of these prompts")

suggested_question = None

col1, col2 = st.columns(2)

with col1:

    if st.button("📝 Summarize the document", use_container_width=True):
        suggested_question = "Summarize the document."

    if st.button("🔍 Find important points", use_container_width=True):
        suggested_question = (
            "What are the most important points in the document?"
        )

with col2:

    if st.button("💡 Explain in simple words", use_container_width=True):
        suggested_question = "Explain the document in simple words."

    if st.button("📊 Find important facts and figures", use_container_width=True):
        suggested_question = (
            "List all important facts, statistics, figures, "
            "dates and numerical information in the document."
        )


st.divider()

# Conversation
st.markdown("### Conversation")


for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("sources"):

            with st.expander("📚 View Sources"):

                for source in message["sources"]:

                    st.write(
                        f"📄 {source['file']} — Page {source['page']}"
                    )


# Chat input
question = st.chat_input(
    "Ask a question about your documents..."
)

if suggested_question:
    question = suggested_question


# Generate answer
if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("Searching documents and generating answer..."):

            try:

                result = generate_answer(
                    question,
                    st.session_state.session_id
                )

                answer = result["answer"]
                sources = result["sources"]

                st.markdown(answer)

                if sources:

                    with st.expander("📚 View Sources"):

                        for source in sources:

                            st.write(
                                f"📄 {source['file']} — Page {source['page']}"
                            )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

                st.session_state.scroll_to_bottom = True

            except Exception as e:
                st.error(f"Something went wrong: {e}")


# Scroll to latest answer
if st.session_state.scroll_to_bottom:

    st.markdown(
        '<div id="latest-answer"></div>',
        unsafe_allow_html=True
    )

    components.html("""
    <script>
    function scrollToAnswer() {

        const parentDocument = window.parent.document;

        const answer = parentDocument.getElementById(
            "latest-answer"
        );

        if (answer) {

            answer.scrollIntoView({
                behavior: "smooth",
                block: "end"
            });

        } else {

            const mainArea = parentDocument.querySelector(
                '[data-testid="stAppViewContainer"]'
            );

            if (mainArea) {
                mainArea.scrollTo({
                    top: mainArea.scrollHeight,
                    behavior: "smooth"
                });
            }
        }
    }

    setTimeout(scrollToAnswer, 300);
    setTimeout(scrollToAnswer, 700);
    setTimeout(scrollToAnswer, 1200);

    </script>
    """, height=1)

    st.session_state.scroll_to_bottom = False


# Footer
st.markdown(
    '<div class="footer">DocuMind AI · Your documents, understood better.</div>',
    unsafe_allow_html=True
)