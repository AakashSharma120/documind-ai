
import os
import hashlib
import ollama
import chromadb
from pypdf import PdfReader

DATA_FOLDER = "data"
DB_FOLDER = "chroma_db"

EMBED_MODEL = "nomic-embed-text"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
BATCH_SIZE = 32

client = chromadb.PersistentClient(path=DB_FOLDER)

collection = client.get_or_create_collection(
    name="railway_documents"
)


def extract_text(pdf_path):
    reader = PdfReader(pdf_path)
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if text.strip():
            pages.append({
                "text": text,
                "page": page_number
            })

    return pages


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


def ingest_documents():
    if not os.path.exists(DATA_FOLDER):
        print("Data folder not found.")
        return

    pdf_files = [
        file for file in os.listdir(DATA_FOLDER)
        if file.lower().endswith(".pdf")
    ]

    if not pdf_files:
        print("No PDF documents found in the data folder.")
        return

    documents = []
    metadatas = []
    ids = []

    for pdf_file in pdf_files:
        pdf_path = os.path.join(DATA_FOLDER, pdf_file)
        print(f"Processing: {pdf_file}")

        pages = extract_text(pdf_path)

        for page_data in pages:
            chunks = split_text(page_data["text"])

            for chunk_number, chunk in enumerate(chunks):
                unique_id = hashlib.sha256(
                    f"{pdf_file}_{page_data['page']}_{chunk_number}".encode()
                ).hexdigest()

                documents.append(chunk)
                ids.append(unique_id)

                metadatas.append({
                    "source": pdf_file,
                    "page": page_data["page"]
                })

    if not documents:
        print("No readable text found in the PDFs.")
        return

    print(f"Generating embeddings for {len(documents)} chunks...")

    for start in range(0, len(documents), BATCH_SIZE):
        end = start + BATCH_SIZE

        batch_documents = documents[start:end]
        batch_embeddings = ollama.embed(
            model=EMBED_MODEL,
            input=batch_documents
        )["embeddings"]

        collection.upsert(
            ids=ids[start:end],
            documents=batch_documents,
            embeddings=batch_embeddings,
            metadatas=metadatas[start:end]
        )

        print(f"Stored {min(end, len(documents))}/{len(documents)} chunks")

    print("\nPDF ingestion completed successfully!")
    print("Total chunks stored:", collection.count())


if __name__ == "__main__":
    ingest_documents()
