
import streamlit as st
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
    page_title="Railway RAG Assistant",
    page_icon="🚆",
    layout="centered"
)


@st.cache_resource
def initialize_railway_documents():
    ingest_documents()
    return True


try:
    initialize_railway_documents()
except Exception as e:
    st.error(f"Could not load railway documents: {e}")
    st.stop()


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


st.title("🚆 Railway RAG Assistant")

st.markdown(
    "Ask railway-related questions, upload your own PDFs, "
    "and generate document summaries."
)

st.caption("Powered by Groq, ChromaDB and Streamlit")


with st.sidebar:

    st.header("About the Assistant")

    st.write(
        "Get answers from railway documents or your own "
        "uploaded PDF files."
    )

    st.info(
        "Answers are based on document content. "
        "Always verify important travel information "
        "with official railway sources."
    )

    st.divider()

    st.subheader("Upload Your PDF")

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"]
    )

    if uploaded_file:

        if st.button("Process PDF", use_container_width=True):

            try:
                file_hash = hashlib.sha256(
                    uploaded_file.getvalue()
                ).hexdigest()

                if file_hash == st.session_state.pdf_hash:

                    st.info("This PDF is already processed.")

                else:

                    with st.spinner("Reading and processing PDF..."):

                        result = add_uploaded_pdf(
                            uploaded_file,
                            st.session_state.session_id
                        )

                        st.session_state.pdf_text = result["text"]
                        st.session_state.pdf_name = result["filename"]
                        st.session_state.pdf_hash = file_hash

                    st.success(
                        f"Processed {result['filename']} "
                        f"({result['pages']} pages)."
                    )

            except Exception as e:
                st.error(f"PDF processing failed: {e}")

    if st.session_state.pdf_name:

        st.success(
            f"Active PDF: {st.session_state.pdf_name}"
        )

        if st.button("Summarize PDF", use_container_width=True):

            try:
                with st.spinner("Generating PDF summary..."):

                    summary = summarize_pdf(
                        st.session_state.pdf_text,
                        st.session_state.pdf_name
                    )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": "## PDF Summary\n\n" + summary,
                    "sources": []
                })

                st.rerun()

            except Exception as e:
                st.error(f"Summary failed: {e}")

        if st.button("Remove Uploaded PDF", use_container_width=True):

            clear_uploaded_documents(
                st.session_state.session_id
            )

            st.session_state.pdf_text = ""
            st.session_state.pdf_name = ""
            st.session_state.pdf_hash = ""

            st.success("Uploaded PDF removed.")
            st.rerun()

    st.divider()

    if st.button("Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


st.divider()


for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("sources"):

            with st.expander("View Sources"):

                for source in message["sources"]:

                    st.write(
                        f"📄 {source['file']} — "
                        f"Page {source['page']}"
                    )


question = st.chat_input(
    "Ask a railway-related question or about your PDF..."
)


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

                    with st.expander("View Sources"):

                        for source in sources:

                            st.write(
                                f"📄 {source['file']} — "
                                f"Page {source['page']}"
                            )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

            except Exception as e:

                st.error(f"Something went wrong: {e}")
