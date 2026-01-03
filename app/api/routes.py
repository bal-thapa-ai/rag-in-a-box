from __future__ import annotations

import json
import logging
from typing import Any, Dict, List

import fitz  # PyMuPDF
from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.core.config import settings
from app.schemas.common import ApiHealthResponse, HealthDependency
from app.schemas.ingest import IngestRequest, IngestResponse
from app.schemas.query import QueryRequest, QueryResponse
from app.services.rag import RAGService

logger = logging.getLogger("app")
router = APIRouter()

# ✅ Create once, reuse across all requests (faster + production-friendly)
rag = RAGService()


def _dep_status(ok: bool, details: dict | None = None) -> HealthDependency:
    return HealthDependency(status="ok" if ok else "degraded", details=details)


@router.get("/health", response_model=ApiHealthResponse)
def health() -> ApiHealthResponse:
    # Vectorstore always available if local FS is writable; treat it as OK in MVP
    vectorstore = _dep_status(True)

    # OpenAI deps depend on API key
    openai_ok = bool(settings.openai_api_key)
    embeddings = _dep_status(openai_ok, None if openai_ok else {"reason": "OPENAI_API_KEY not set"})
    llm = _dep_status(openai_ok, None if openai_ok else {"reason": "OPENAI_API_KEY not set"})

    overall = "ok" if openai_ok else "degraded"
    return ApiHealthResponse(
        status=overall,
        service=settings.app_name,
        version=settings.app_version,
        vectorstore=vectorstore,
        embeddings=embeddings,
        llm=llm,
    )


@router.post("/ingest", response_model=IngestResponse)
def ingest(payload: IngestRequest) -> IngestResponse:
    chunk_size = payload.chunk_size if payload.chunk_size is not None else settings.default_chunk_size
    chunk_overlap = payload.chunk_overlap if payload.chunk_overlap is not None else settings.default_chunk_overlap

    result = rag.ingest(
        text=payload.text,
        doc_id=payload.doc_id,
        metadata=payload.metadata,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    return IngestResponse(**result)


@router.post("/upload", response_model=IngestResponse)
async def upload(
    file: UploadFile = File(..., description="PDF or TXT file"),
    doc_id: str | None = Form(default=None),
    metadata: str | None = Form(default=None, description="Optional JSON string metadata"),
    chunk_size: int | None = Form(default=None),
    chunk_overlap: int | None = Form(default=None),
) -> IngestResponse:
    """
    Upload a PDF/TXT file, extract text, and ingest into the vector store.

    Notes:
    - Only PDF and TXT are supported in v1.
    - Max file size enforced by settings.upload_max_bytes.
    - metadata should be a JSON object string (e.g., {"source":"manual-test"}).
    """
    # Read bytes and enforce size limit
    raw = await file.read()
    max_bytes = settings.upload_max_bytes

    if len(raw) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail={
                "error": {
                    "code": "FILE_TOO_LARGE",
                    "message": "File too large.",
                    "details": {"max_bytes": max_bytes, "received_bytes": len(raw)},
                }
            },
        )

    filename = (file.filename or "").lower()
    content_type = (file.content_type or "").lower()

    # Parse metadata JSON string (optional)
    user_meta: Dict[str, Any] = {}
    meta_str = (metadata or "").strip()

    if meta_str:
        try:
            parsed = json.loads(meta_str)
            if not isinstance(parsed, dict):
                raise ValueError("metadata must be a JSON object")
            user_meta = parsed
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail={
                    "error": {
                        "code": "INVALID_METADATA",
                        "message": "Invalid metadata JSON. Provide a JSON object string.",
                        "details": {"error": str(e)},
                    }
                },
            )

    # Extract text
    extracted_text: str
    auto_meta: Dict[str, Any]

    try:
        if filename.endswith(".pdf") or content_type == "application/pdf":
            # PDF → text (PyMuPDF)
            doc = fitz.open(stream=raw, filetype="pdf")
            parts: List[str] = []
            for page in doc:
                parts.append(page.get_text("text"))  # type: ignore[attr-defined]
            doc.close()

            extracted_text = "\n".join(parts).strip()
            auto_meta = {"filename": file.filename, "file_type": "pdf"}

        elif filename.endswith(".txt") or content_type.startswith("text/"):
            # TXT → text
            extracted_text = raw.decode("utf-8", errors="replace").strip()
            auto_meta = {"filename": file.filename, "file_type": "txt"}

        else:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail={
                    "error": {
                        "code": "UNSUPPORTED_FILE_TYPE",
                        "message": "Unsupported file type. Only PDF and TXT are supported in v1.",
                        "details": {"filename": file.filename, "content_type": file.content_type},
                    }
                },
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "error": {
                    "code": "EXTRACTION_FAILED",
                    "message": "Failed to extract text from file.",
                    "details": {"error": str(e)},
                }
            },
        )

    if not extracted_text:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "error": {
                    "code": "NO_TEXT_EXTRACTED",
                    "message": "No extractable text found (PDF may be scanned/image-based or file is empty).",
                    "details": {"filename": file.filename, "content_type": file.content_type},
                }
            },
        )

    # Merge metadata: user metadata is additive; system-generated fields take precedence
    merged_meta: Dict[str, Any] = {**user_meta, **auto_meta}

    # Respect overrides safely (allow 0 overlap)
    cs = chunk_size if chunk_size is not None else settings.default_chunk_size
    co = chunk_overlap if chunk_overlap is not None else settings.default_chunk_overlap

    result = rag.ingest(
        text=extracted_text,
        doc_id=doc_id,
        metadata=merged_meta,
        chunk_size=cs,
        chunk_overlap=co,
    )

    return IngestResponse(**result)


@router.post("/query", response_model=QueryResponse)
def query(payload: QueryRequest) -> QueryResponse:
    # QueryRequest already validates:
    # - top_k in [1, 50] if provided
    # - min_score in [0.0, 1.0] if provided
    top_k = payload.top_k if payload.top_k is not None else settings.default_top_k
    min_score = payload.min_score if payload.min_score is not None else settings.default_min_score

    result = rag.query(
        query=payload.query,
        doc_id=payload.doc_id,
        top_k=top_k,
        min_score=min_score,
        return_sources=payload.return_sources,
    )
    return QueryResponse(**result)
