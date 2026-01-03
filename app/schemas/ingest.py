from __future__ import annotations

from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class IngestRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Raw text to ingest into the vector store.")

    doc_id: Optional[str] = Field(
        default=None,
        description="Optional document ID. If omitted, the API will generate one.",
    )

    metadata: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Optional metadata to attach to each chunk (e.g., source, title).",
    )

    chunk_size: Optional[int] = Field(
        default=None,
        ge=50,
        le=4000,
        description="Optional chunk size override (defaults to settings).",
    )

    chunk_overlap: Optional[int] = Field(
        default=None,
        ge=0,
        le=2000,
        description="Optional chunk overlap override (defaults to settings).",
    )


class IngestResponse(BaseModel):
    doc_id: str
    chunks_added: int
    characters: int
    metadata: Dict[str, Any]
