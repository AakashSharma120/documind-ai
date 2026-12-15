
import ollama
import chromadb

DB_FOLDER = "chroma_db"
LLM_MODEL = "llama3.2"
EMBED_MODEL = "nomic-embed-text"

client = chromadb.PersistentClient(path=DB_FOLDER)

collection = client.get_or_create_collection(
    name="railway_documents"
)


def retrieve_documents(question, top_k=4):

    question_embedding = ollama.embed(
        model=EMBED_MODEL,
        input=question
    )["embeddings"][0]

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    retrieved_docs = []

    for document, metadata, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        retrieved_docs.append({
            "text": document,
            "source": metadata["source"],
            "page": metadata["page"],
            "distance": distance
        })

    return retrieved_docs


def generate_answer(question):

    documents = retrieve_documents(question)

    if not documents:
        return {
            "answer": "No relevant documents were found.",
            "sources": []
        }

    context = ""

    for i, doc in enumerate(documents, start=1):
        context += (
            f"\nDocument {i}:\n"
            f"Source: {doc['source']}\n"
            f"Page: {doc['page']}\n"
            f"Content: {doc['text']}\n"
        )

    prompt = f"""
You are a helpful Railway and IRCTC information assistant.

Answer the user's question using ONLY the provided context.

Instructions:
1. Give clear and simple answers.
2. Do not invent railway rules or information.
3. If the context does not contain the answer, clearly say:
   "I could not find this information in the provided documents."
4. Do not use outside knowledge.
5. Mention important conditions and exceptions when available.

CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

    response = ollama.generate(
        model=LLM_MODEL,
        prompt=prompt,
        options={"temperature": 0.2}
    )

    sources = []

    for doc in documents:
        source = {
            "file": doc["source"],
            "page": doc["page"]
        }

        if source not in sources:
            sources.append(source)

    return {
        "answer": response["response"],
        "sources": sources
    }


if __name__ == "__main__":

    print("Railway RAG Assistant")
    print("Type 'exit' to quit.\n")

    while True:
        question = input("You: ")

        if question.lower() == "exit":
            break

        try:
            result = generate_answer(question)

            print("\nAssistant:", result["answer"])

            print("\nSources:")

            for source in result["sources"]:
                print(
                    f"- {source['file']} "
                    f"(Page {source['page']})"
                )

            print("\n" + "-" * 50)

        except Exception as e:
            print("Error:", e)
