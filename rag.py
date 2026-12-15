
import os
import io
import hashlib
import chromadb
import streamlit as st
from pypdf import PdfReader
from groq import Groq

DB_FOLDER = "chroma_db"
LLM_MODEL = "openai/gpt-oss-20b"

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

client = chromadb.PersistentClient(path=DB_FOLDER)

railway_collection = client.get_or_create_collection(
    name="railway_documents"
)


def get_groq_client():
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        try:
            api_key = st.secrets["GROQ_API_KEY"]
        except Exception:
            api_key = None

    if not api_key:
        raise ValueError("Groq API key is missing.")

    return Groq(api_key=api_key)


def generate_response(prompt, max_tokens=1500):
    groq_client = get_groq_client()

    response = groq_client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a helpful railway PDF assistant. "
                    "Give accurate, clear and easy-to-understand answers. "
                    "Never invent information."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        max_completion_tokens=max_tokens
    )

    return response.choices[0].message.content


def split_text(text):
    chunks = []
    start = 0

    while start < len(text):
        end = start + CHUNK_SIZE
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


def get_user_collection(session_id):
    collection_name = "user_" + session_id[:32]

    return client.get_or_create_collection(
        name=collection_name
    )


def add_uploaded_pdf(uploaded_file, session_id):
    pdf_bytes = uploaded_file.getvalue()
    reader = PdfReader(io.BytesIO(pdf_bytes))

    filename = uploaded_file.name
    file_hash = hashlib.sha256(pdf_bytes).hexdigest()

    documents = []
    ids = []
    metadatas = []
    full_text = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if not text.strip():
            continue

        full_text.append(text)

        chunks = split_text(text)

        for chunk_number, chunk in enumerate(chunks):
            unique_id = hashlib.sha256(
                f"{file_hash}_{page_number}_{chunk_number}".encode()
            ).hexdigest()

            documents.append(chunk)
            ids.append(unique_id)

            metadatas.append({
                "source": filename,
                "page": page_number
            })

    if not documents:
        raise ValueError(
            "No readable text found in this PDF. "
            "It may be a scanned document."
        )

    collection = get_user_collection(session_id)

    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas
    )

    return {
        "filename": filename,
        "text": "\n\n".join(full_text),
        "pages": len(reader.pages),
        "chunks": len(documents)
    }


def retrieve_documents(question, session_id=None, top_k=4):
    all_results = []

    collections = [railway_collection]

    if session_id:
        user_collection = get_user_collection(session_id)

        if user_collection.count() > 0:
            collections.append(user_collection)

    for collection in collections:
        count = collection.count()

        if count == 0:
            continue

        results = collection.query(
            query_texts=[question],
            n_results=min(top_k, count)
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        for document, metadata, distance in zip(
            documents, metadatas, distances
        ):
            all_results.append({
                "text": document,
                "source": metadata.get("source", "Unknown"),
                "page": metadata.get("page", "Unknown"),
                "distance": distance
            })

    all_results.sort(key=lambda item: item["distance"])

    return all_results[:top_k]


def generate_answer(question, session_id=None):
    sources = retrieve_documents(question, session_id)

    if not sources:
        return {
            "answer": (
                "I couldn't find any relevant information. "
                "Please upload a PDF or check the available railway documents."
            ),
            "sources": []
        }

    context = ""

    for item in sources:
        context += (
            f"\nSource: {item['source']}, "
            f"Page: {item['page']}\n"
            f"{item['text']}\n"
        )

    prompt = f"""
Answer the question using only the document context below.

If the answer is not available, clearly say so.
Do not invent facts or use outside information.

DOCUMENT CONTEXT:
{context}

QUESTION:
{question}

Give a clear and simple answer.
"""

    answer = generate_response(prompt)

    source_list = [
        {
            "file": item["source"],
            "page": item["page"]
        }
        for item in sources
    ]

    return {
        "answer": answer,
        "sources": source_list
    }


def summarize_pdf(text, filename="Uploaded PDF"):
    if not text.strip():
        return "No readable text was found in this PDF."

    chunk_size = 12000

    chunks = [
        text[i:i + chunk_size]
        for i in range(0, len(text), chunk_size)
    ]

    summaries = []

    for number, chunk in enumerate(chunks, start=1):
        prompt = f"""
Summarize part {number} of the PDF named {filename}.

Include important facts, dates, rules, figures and key points.
Do not invent information.

DOCUMENT:
{chunk}
"""

        summary = generate_response(prompt, max_tokens=1200)
        summaries.append(summary)

    if len(summaries) == 1:
        return summaries[0]

    final_prompt = f"""
Combine these summaries into one organized summary of {filename}.

Remove repetition and preserve all important information.

SUMMARIES:
{chr(10).join(summaries)}
"""

    return generate_response(final_prompt, max_tokens=2000)


def clear_uploaded_documents(session_id):
    collection_name = "user_" + session_id[:32]

    try:
        client.delete_collection(name=collection_name)
    except Exception:
        pass
