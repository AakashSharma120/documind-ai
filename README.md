# DocuMind AI 📄

### AI-Powered PDF Question Answering and Summarization

DocuMind AI is an AI-powered document assistant that helps users understand PDF documents through natural language questions and automatic summarization.

Upload a PDF, ask questions about its contents, and receive clear answers based on the information retrieved from the document.

🔗 **Live Application:** https://railway-rag-hqwexxfrzwgvtgjrstmcgj.streamlit.app/

🔗 **GitHub Repository:** https://github.com/AakashSharma120/documind-ai

---

## ✨ Features

- **PDF Upload:** Upload your own PDF documents.
- **AI Question Answering:** Ask questions in natural language and get document-based answers.
- **Document Summarization:** Generate organized summaries of lengthy PDFs.
- **Context-Based Retrieval:** Retrieve relevant document sections using semantic similarity.
- **Source References:** View the source PDF and page numbers used to generate answers.
- **Interactive Interface:** Clean, dark-themed interface built with Streamlit.
- **Built-in Documents:** Ask questions about the railway reference documents included with the project.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application interface |
| Groq API | AI response generation |
| ChromaDB | Vector database and document retrieval |
| PyPDF | PDF text extraction |
| Embeddings | Convert text into vectors for semantic search |

## 🧠 How It Works

![DocuMind AI Architecture](images/architecture.png)
DocuMind AI uses a Retrieval-Augmented Generation (RAG) approach.

Instead of asking an AI model to answer using only its general knowledge, the application first retrieves relevant information from the available PDF documents and then uses that information to generate an answer.

### RAG Workflow

```mermaid
flowchart TD
    A[Upload PDF] --> B[Extract Text using PyPDF]
    B --> C[Split Text into Chunks]
    C --> D[Generate Embeddings]
    D --> E[Store in ChromaDB]

    F[User Question] --> G[Generate Query Embedding]
    G --> H[Retrieve Relevant Chunks]
    E --> H

    H --> I[Build Context]
    I --> J[Groq LLM]
    J --> K[Generate Answer]
    K --> L[Display Answer and Sources]
```

### Processing Steps

1. **PDF Extraction:** Text is extracted from PDF pages using PyPDF.
2. **Text Chunking:** Extracted text is divided into smaller overlapping sections.
3. **Embedding Generation:** Text chunks are converted into numerical vector representations.
4. **Vector Storage:** Chunks and their source information are stored in ChromaDB.
5. **Similarity Search:** When a user asks a question, relevant chunks are retrieved from the vector database.
6. **Answer Generation:** Retrieved information is passed to the Groq-hosted language model.
7. **Response Display:** The application displays the generated answer and available source references.

## 📂 Project Structure

```text
railway-rag/
│
├── app.py              # Streamlit application and user interface
├── rag.py              # Retrieval, question answering and summarization
├── ingest.py           # Processing and indexing built-in PDF documents
├── requirements.txt    # Python dependencies
├── data/               # Built-in PDF documents
├── .gitignore          # Files excluded from Git
└── README.md           # Project documentation
```

## ⚙️ Installation and Setup

Follow these steps to run DocuMind AI locally.

### 1. Clone the Repository

```bash
git clone https://github.com/AakashSharma120/railway-rag.git
```

### 2. Open the Project Folder

```bash
cd railway-rag
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the Groq API Key

Create a folder named `.streamlit` in the project directory.

Inside it, create a file named `secrets.toml`.

Add your API key:

```toml
GROQ_API_KEY = "your_groq_api_key"
```

Get an API key from [Groq Console](https://console.groq.com/).

**Important:** Never upload your API key or `secrets.toml` file to GitHub.

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## 📌 Limitations

- The application extracts selectable text from PDFs. Scanned or image-only PDFs may not be readable without OCR.
- Answer quality depends on the content and relevance of the retrieved document sections.
- Uploaded documents are associated with the current application session and are not intended as permanent cloud storage.
- AI-generated answers may occasionally be incomplete or inaccurate, so important information should be verified against the original document.
- Groq API usage is subject to its current rate limits and availability.

## 🚀 Deployment

The application is deployed using **Streamlit Community Cloud**.

The deployed version uses the Groq API key configured through Streamlit Cloud Secrets.

## 🎯 Project Objective

The objective of DocuMind AI is to demonstrate how Retrieval-Augmented Generation can make lengthy documents easier to explore and understand.

This project combines document processing, vector databases, semantic search, and large language models into a practical AI-powered application.

---

**Developed as an AI/ML portfolio project.**