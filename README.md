🧠 RAG API Starter (FastAPI)

A production-ready Retrieval-Augmented Generation (RAG) API starter built with FastAPI, ChromaDB, and OpenAI — designed for developers who want a clean, extensible, and monetizable RAG backend.

Supports:
● Text ingestion
● PDF upload ingestion
● Semantic search
● RAG-based Q&A
● Persistent vector storage
● Clear error handling
● Developer-friendly configuration

🚀 Features

✅ Text ingestion via API
✅ PDF upload ingestion (PyMuPDF)
✅ Persistent vector database (ChromaDB)
✅ OpenAI embeddings & LLM support
✅ Document-level filtering (doc_id)
✅ Automatic DB recreation
✅ File size limits & validation
✅ Clean, extensible architecture
✅ Ready for SaaS / Gumroad / MVPs

🏗 Architecture Overview
Client
|
| POST /upload (PDF / TXT)
| POST /ingest (raw text)
| POST /query
v
FastAPI
├─ RAGService
│ ├─ Text Chunking
│ ├─ Embeddings (OpenAI)
│ ├─ VectorStore (ChromaDB)
│ └─ LLM Answer Generation
|
v
ChromaDB (.chroma/)

📂 Project Structure
rag-api-starter/
├── app/
│ ├── api/
│ │ └── routes.py
│ ├── core/
│ │ ├── config.py
│ │ └── errors.py
│ ├── schemas/
│ │ ├── ingest.py
│ │ ├── query.py
│ │ └── common.py
│ ├── services/
│ │ ├── rag.py
│ │ ├── vectorstore.py
│ │ ├── embeddings.py
│ │ └── llm.py
│ ├── utils/
│ │ ├── text.py
│ │ └── ids.py
│ └── main.py
├── .chroma/ # Auto-created vector DB
├── .env.example
├── requirements.txt
└── README.md

⚙️ Installation
1️⃣ Create virtual environment

python -m venv .venv  
source .venv/bin/activate   # macOS/Linux  
.venv\Scripts\activate      # Windows  


2️⃣ Install dependencies

pip install -r requirements.txt  


Required packages include:
● fastapi
● uvicorn
● chromadb
● openai
● pymupdf
● python-multipart
● pydantic-settings

🔐 Environment Configuration

Copy example env file
cp .env.example .env

Example .env
APP_NAME="rag-api-starter"
APP_ENV="dev"
APP_VERSION="1.0.0"
LOG_LEVEL="INFO"

OPENAI_API_KEY="sk..."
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


⚠️ UPLOAD_MAX_BYTES must be numeric, not quoted.

⚙️ Configuration Rules

    To avoid confusion and ensure consistent behavior, this project follows these rules for environment variables:

    ● String values must be wrapped in quotes
    Examples: APP_NAME, APP_ENV, OPENAI_CHAT_MODEL

    ● Numeric values must NOT be quoted
    Examples: DEFAULT_TOP_K, DEFAULT_MIN_SCORE, UPLOAD_MAX_BYTES

    ● Boolean values must NOT be quoted
    Examples: ANONYMIZED_TELEMETRY=False

    Incorrect quoting may lead to unexpected behavior when parsing configuration values.


▶️ Running the API
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

Open Swagger UI:
http://localhost:8000/docs

🧪 API Endpoints

✅ Health Check

GET /health

● Returns service & dependency status.


📄 Upload Document (PDF / TXT)

POST /upload

● Accepts PDF or text files  
● Extracts text  
● Chunks & embeds automatically  
● Stores in vector DB  

Form Data  
=========  
Field            Type  
------------------------------  
file             UploadFile  
doc_id           optional  
metadata         optional JSON  
chunk_size       optional  
chunk_overlap    optional  

Example (Swagger)  
=================  
Upload a PDF → receive:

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


📝 Ingest Raw Text

POST /ingest

{
    "text": "Your content here",
    "doc_id": "optional-doc-id",
    "metadata": { "source": "manual-test" }
}


🔍 Query (RAG)

POST /query

{
    "query": "What is LangChain?",
    "doc_id": "90b65235-c9c5-4ec5-a0c7-350c19501cac",
    "top_k": 5,
    "min_score": 0.5,
    "return_sources": true
}

Important notes about scoring:
● ChromaDB returns distances (lower is better)
● This API converts distance → similarity using:

    similarity = 1.0 - distance

● similarity is clamped to [0.0, 1.0]
● min_score filters on similarity (higher = stronger match)
● score returned in sources is the actual similarity score (0.0 to 1.0)

Recommended values:
● 0.30 → permissive (better recall)
● 0.50 → balanced default
● 0.70 → strict / high precision

Response
--------
{
    "answer": "...",
    "doc_id": "90b65235-c9c5-4ec5-a0c7-350c19501cac",
    "sources": [
        {
            "chunk_id": "...",
            "text": "...",
            "score": 0.82,
            "metadata": { ... }
        }
    ],
    "usage": {
        "retrieved": 3
    }
}


🗄 Vector Database Behavior
● Stored in .chroma/
● Created automatically
● Persistent across restarts
● Deleting .chroma/ resets all vectors

Reset DB (Dev only)

rm -rf .chroma

🔒 Telemetry
● Disable Chroma telemetry via .env:

ANONYMIZED_TELEMETRY=False  


● Automatically picked up by ChromaDB.

🚧 Limits & Defaults
Item                Value
-------------------------
Max upload size     7 MB
Default chunk size  800
Default overlap     120
Max top_k           50

🧠 Why this starter?
✔ Real RAG (not toy examples)
✔ Upload-first (PDF-centric)
✔ Clean separation of concerns
✔ SaaS-ready foundation
✔ Gumroad / monetization friendly

📌 Roadmap (Pro Ideas)
▹ API Key Authentication
▹ Streaming Responses
▹ Multi-User / Multi-Tenant Support
▹ Usage Tracking & Billing Hooks
▹ Background Ingestion Jobs
▹ Admin Vector Explorer


📄 License & Usage

This project is provided under a commercial license.

Purchasing a license grants you the right to use, modify, and deploy the
software in your own projects and production environments.

❌ Redistribution, resale, sublicensing, or public sharing of the source
code (in part or in whole) is **not permitted**.

See the LICENSE file for full terms.