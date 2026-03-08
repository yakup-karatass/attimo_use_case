# AI Knowledge Assistant

This project is a RAG (Retrieval-Augmented Generation) application that answers user questions using uploaded documents. It is built with **Streamlit**, **ChromaDB**, and **io.net LLM API**.

## Features

- **Document Upload & Ingestion** — Upload PDF, TXT, or MD files through the UI
- **Intelligent Q&A** — Ask questions and receive grounded answers with source citations
- **Conversation Persistence** — Chats are saved and can be resumed anytime
- **File–Conversation Linking** — Uploaded documents are associated with their conversations
- **Modern UI** — Dark-themed, single-screen chat interface

---

## Setup & Installation

### 1. Clone the Repository

```bash
git clone <repo-url>
cd ai_knowledge_assistant
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Sign up to io.net and get an API key for free at https://io.net/

After getting the API key, create a `.env` file in the project root:

```
IO_NET_API_KEY=<your-io-net-api-key>
IO_NET_BASE_URL=https://api.intelligence.io.solutions/api/v1
LLM_MODEL_NAME=meta-llama/Llama-4-Maverick-17B-128E-Instruct-FP8
```

### 5. Run the Application

```bash
streamlit run app.py
```

---

## Project Structure

```
ai_knowledge_assistant/
├── app.py                  # Main Streamlit application
├── src/
│   ├── __init__.py
│   ├── database.py         # SQLite conversation persistence
│   ├── ingestion.py        # Document processing & ChromaDB storage
│   ├── retrieval.py        # Similarity search & context retrieval
│   ├── llm.py              # LLM integration with io.net API
│   └── utils.py            # Logging & CSS styling & error handling
├── data/
│   ├── chroma/             # Persistent vector database
│   └── conversations.db    # SQLite conversation database
├── requirements.txt
├── .env                    # Environment variables such as API keys
└── README.md
```

---

## How It Works

### Document Ingestion

1. User uploads a document (PDF/TXT/MD) through the sidebar
2. The file is parsed using **LangChain** document loaders (PyPDFLoader, TextLoader)
3. Text is split into chunks (1000 chars, 200 overlap) using `RecursiveCharacterTextSplitter`
4. Chunks are embedded using **HuggingFace** `paraphrase-multilingual-MiniLM-L12-v2` model
5. Embeddings are stored in a **ChromaDB** persistent collection (one per conversation)

### Retrieval

1. When a user asks a question, it's embedded using the same model (HuggingFace paraphrase-multilingual-MiniLM-L12-v2)
2. **ChromaDB** performs similarity search, returning the top 5 most relevant chunks (top_k=5)
3. Retrieved chunks are formatted with source metadata for the LLM

### LLM Answer Generation

1. Retrieved context + user question + recent chat history are sent to the **io.net API**
2. The LLM (`Llama-4-Maverick-17B-128E-Instruct-FP8`) generates a grounded answer
3. The model is instructed to only use provided context and respond with "I don't know" if the answer isn't in the documents (I don't know handling)
4. Source citations are displayed alongside the answer

### Prompt Approach

The system prompt instructs the LLM to:
- Answer **only** from the provided context (no hallucination)
- Detect the user's language and respond in the same language (multi-language support)
- Use chat history for conversational flow, but ground facts in retrieved chunks
- Output a specific message when the answer is not found in documents

---

## Performance Notes

| Strategy | Implementation |
|----------|---------------|
| **Limited retrieval** | Top 5 chunks only (`top_k=5`) |
| **Controlled context** | Chunk size = 1000 chars, overlap = 200 chars, not send entire documents |
| **Fast LLM** | `max_tokens=512`, `timeout=5` seconds |
| **Cached embeddings** | ChromaDB persists to disk; no re-embedding on reload |
| **Efficient model** | Lightweight `MiniLM-L12-v2` embeddings |

---

## Limitations & Future Improvements

### Current Limitations
- Single-file-per-conversation (latest upload replaces the active document for retrieval)
- No streaming responses (answer appears all at once)
- Embedding model is downloaded on first run (one-time delay)

### Future Improvements
- Multi-document conversations (query across multiple files)
- Streaming LLM responses for real-time display
- Document category filters
- Deployment to Streamlit Cloud or Vercel
- Better chunking with heading-aware splitting
