# 🧠 RAG-in-a-Box (FAST API)

A production-ready **Retrieval-Augmented Generation (RAG) framework** built with **FastAPI**, **ChromaDB**, and **OpenAI**, designed to demonstrate clean architecture, extensibility, and real-world RAG system design for enterprise and SaaS use cases.


## Supported Capabilities

- Text ingestion
- PDF upload ingestion
- Semantic search
- RAG-based Q&A
- Persistent vector storage
- Clear error handling
- Developer-friendly configuration

---

## 🚀 Features

- Text ingestion via API
- PDF upload ingestion (PyMuPDF)
- Persistent vector database (ChromaDB)
- OpenAI embeddings & LLM support
- Document-level filtering (`doc_id`)
- Automatic vector DB creation
- File size limits & validation
- Clean, extensible architecture
- Ready for SaaS, Gumroad, and MVP use cases

---

## 🎯 Why RAG-in-a-Box?

RAG-in-a-Box exists to provide a clear, production-oriented reference architecture for building Retrieval-Augmented Generation systems.

Rather than focusing on experimental demos, this project emphasizes:
- Clean API boundaries
- Configurable and pluggable components
- Deterministic behavior and error handling
- Patterns suitable for enterprise and SaaS environments

It is intended to help engineers move from traditional backend systems to AI-enabled architectures with confidence.


---

## 🏗 Architecture Overview

```
Client
  |
  |  POST /upload   (PDF / TXT)
  |  POST /ingest   (raw text)
  |  POST /query
  v
FastAPI
  ├─ RAGService
  │   ├─ Text Chunking
  │   ├─ Embeddings (OpenAI)
  │   ├─ VectorStore (ChromaDB)
  │   └─ LLM Answer Generation
  |
  v
ChromaDB (.chroma/)
```

## 🧩 Design Principles

```
- **API-first** – All functionality is exposed via clear, documented APIs
- **Pluggable components** – Vector stores and LLM providers can be swapped with minimal changes
- **Explicit configuration** – No hidden defaults or magic behavior
- **Production-minded** – Focus on reliability, validation, and debuggability
- **Extensible by design** – Intended as a foundation, not a black box

---

## 📂 Project Structure

```
rag-in-a-box/
├── app/
│   ├── api/
│   │   └── routes.py
│   ├── core/
│   │   ├── config.py
│   │   └── errors.py
│   ├── schemas/
│   │   ├── ingest.py
│   │   ├── query.py
│   │   └── common.py
│   ├── services/
│   │   ├── rag.py
│   │   ├── vectorstore.py
│   │   ├── embeddings.py
│   │   └── llm.py
│   ├── utils/
│   │   ├── text.py
│   │   └── ids.py
│   └── main.py
├── .chroma/              # Auto-created vector DB
├── .env.example
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

### 1. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate   # macOS/Linux
.venv\Scripts\activate      # Windows
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🔐 Environment Configuration

Copy the example environment file:

```bash
cp .env.example .env
```

### Example `.env`

```env
APP_NAME="rag-in-a-box"
APP_ENV="dev"
APP_VERSION="1.0.0"
LOG_LEVEL="INFO"

OPENAI_API_KEY="sk-xxxx"
OPENAI_EMBEDDING_MODEL="text-embedding-3-small"
OPENAI_CHAT_MODEL="gpt-4o-mini"
OPENAI_TIMEOUT_SECONDS=30

DEFAULT_CHUNK_SIZE=800
DEFAULT_CHUNK_OVERLAP=120
DEFAULT_TOP_K=5

# min_score is a SIMILARITY threshold (higher = better match)
DEFAULT_MIN_SCORE=0.5

UPLOAD_MAX_BYTES=7340032
ANONYMIZED_TELEMETRY=False
```

> **Important:** `UPLOAD_MAX_BYTES` must be numeric and **not quoted**.

---

## ⚙️ Configuration Rules

To avoid confusion and ensure consistent behavior, this project follows these rules:

- **String values** must be wrapped in quotes  
  Examples: `APP_NAME`, `APP_ENV`, `OPENAI_CHAT_MODEL`

- **Numeric values** must NOT be quoted  
  Examples: `DEFAULT_TOP_K`, `DEFAULT_MIN_SCORE`, `UPLOAD_MAX_BYTES`

- **Boolean values** must NOT be quoted  
  Example: `ANONYMIZED_TELEMETRY=False`

Incorrect quoting may lead to unexpected runtime behavior.

---

## ▶️ Running the API

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open Swagger UI:

```
http://localhost:8000/docs
```

---

## 🧪 API Endpoints

### Health Check

```http
GET /health
```

Returns service and dependency status.

---

### Upload Document (PDF / TXT)

```http
POST /upload
```

- Accepts PDF or TXT files
- Extracts text automatically
- Chunks and embeds content
- Stores vectors in ChromaDB

**Form Data**

| Field         | Type           |
|---------------|----------------|
| file          | UploadFile     |
| doc_id        | optional       |
| metadata      | optional JSON  |
| chunk_size    | optional       |
| chunk_overlap | optional       |

**Example response**

```json
{
  "doc_id": "90b65235-c9c5-4ec5-a0c7-350c19501cac",
  "chunks_added": 12,
  "characters": 8453,
  "metadata": {
    "filename": "manual.pdf",
    "file_type": "pdf",
    "doc_id": "90b65235-c9c5-4ec5-a0c7-350c19501cac"
  }
}
```

---

### Ingest Raw Text

```http
POST /ingest
```

```json
{
  "text": "Your content here",
  "doc_id": "optional-doc-id",
  "metadata": { "source": "manual-test" }
}
```

---

### Query (RAG)

```http
POST /query
```

```json
{
  "query": "What is LangChain?",
  "doc_id": "90b65235-c9c5-4ec5-a0c7-350c19501cac",
  "top_k": 5,
  "min_score": 0.5,
  "return_sources": true
}
```

#### Scoring Notes

- ChromaDB returns **distance** (lower is better)
- This API converts distance → similarity:

```
similarity = 1.0 - distance
```

- Similarity is clamped to `[0.0, 1.0]`
- `min_score` filters on similarity
- Returned `score` is the **actual similarity value**

**Recommended values**

- `0.30` → permissive (higher recall)
- `0.50` → balanced default
- `0.70` → strict / high precision

**Example response**

```json
{
  "answer": "...",
  "doc_id": "90b65235-c9c5-4ec5-a0c7-350c19501cac",
  "sources": [
    {
      "chunk_id": "...",
      "text": "...",
      "score": 0.82,
      "metadata": {}
    }
  ],
  "usage": {
    "retrieved": 3
  }
}
```

---

## 🗄 Vector Database Behavior

- Stored in `.chroma/`
- Created automatically
- Persistent across restarts
- Deleting `.chroma/` resets all vectors

**Reset (development only)**

```bash
rm -rf .chroma
```

---

## 🔒 Telemetry

Disable Chroma telemetry via `.env`:

```env
ANONYMIZED_TELEMETRY=False
```

This is picked up automatically by ChromaDB.

---

## 🚧 Limits & Defaults

| Item               | Value |
|--------------------|-------|
| Max upload size    | 7 MB  |
| Default chunk size | 800   |
| Default overlap    | 120   |
| Max `top_k`        | 50    |

---

## 👤 Who This Is For

- Developers building RAG-based APIs or SaaS products
- Teams needing a production-ready FastAPI RAG backend
- Founders validating AI products quickly
- Engineers who want full control over their RAG stack

### Who This Is Not For

- Beginners learning Python from scratch
- Users expecting a hosted or no-code solution
- Projects requiring a frontend UI out of the box

---

## 📌 Roadmap (Ideas)

- API key authentication
- Streaming responses
- Multi-user / multi-tenant support
- Usage tracking & billing hooks
- Background ingestion jobs
- Admin vector explorer

---

## 📄 License

This project is released under the **MIT License**.

You are free to use, modify, and distribute this software in personal, educational, and commercial projects, subject to the terms of the license.

See the `LICENSE` file for full details.


## 🔐 Security & Responsible Use

This project is intended as a backend RAG framework and does not include authentication, authorization, or rate limiting by default.

When deploying to production environments, consider implementing:

- API authentication and access control
- Input validation and file scanning
- Secure handling of API keys and secrets
- Monitoring, logging, and abuse prevention
- Rate limiting and usage quotas

### AI Guardrails & Safety

For responsible AI usage, production deployments should also incorporate guardrails such as:

- Prompt validation and sanitization
- Output filtering and response constraints
- Content moderation and policy checks
- Context size and retrieval limits
- Human-in-the-loop review for sensitive workflows

AI-generated outputs should always be validated before being used in critical or automated decision-making systems.



