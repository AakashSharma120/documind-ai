
import streamlit as st
from rag import generate_answer

st.set_page_config(
    page_title="Railway RAG Assistant",
    page_icon="🚆",
    layout="centered"
)

st.title("Railway RAG Assistant")
st.success("Streamlit app is running!")

st.title("🚆 Railway RAG Assistant")

st.markdown(
    "Ask questions about railway bookings, "
    "ticket cancellations, refunds and IRCTC policies."
)

st.caption("Powered by Ollama, ChromaDB and Streamlit")

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("About the Assistant")

    st.write(
        "This chatbot uses your uploaded railway PDF "
        "documents to answer questions."
    )

    st.info(
        "Answers are generated using retrieved document "
        "content. Always verify important travel information "
        "against official railway sources."
    )

    if st.button("Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

st.divider()

# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message["role"] == "assistant" and message.get("sources"):
            with st.expander("View Sources"):
                for source in message["sources"]:
                    st.write(
                        f"📄 {source['file']} — "
                        f"Page {source['page']}"
                    )

# Accept user question
question = st.chat_input("Ask a railway-related question...")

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
                result = generate_answer(question)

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
