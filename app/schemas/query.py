from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class SourceChunk(BaseModel):
    chunk_id: str
    text: str
    score: float = Field(..., ge=0.0, le=1.0)
    metadata: Dict[str, Any]


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, description="User query / question.")
    doc_id: Optional[str] = Field(default=None, description="Optional doc_id filter to restrict retrieval.")
    top_k: Optional[int] = Field(default=None, ge=1, le=50, description="Number of chunks to retrieve.")
    min_score: Optional[float] = Field(default=None, ge=0.0, le=1.0, description="Minimum similarity score (0–1) for a source chunk to be included.")
    return_sources: bool = Field(default=True, description="Whether to include source chunks in response.")


class UsageInfo(BaseModel):
    retrieved: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0


class QueryResponse(BaseModel):
    answer: str
    doc_id: Optional[str] = None
    sources: List[SourceChunk] = Field(default_factory=list)
    usage: UsageInfo = Field(default_factory=UsageInfo)
