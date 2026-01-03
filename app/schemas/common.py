from __future__ import annotations

from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class HealthDependency(BaseModel):
    status: str = Field(..., examples=["ok", "degraded", "down"])
    details: Optional[Dict[str, Any]] = None


class ApiHealthResponse(BaseModel):
    status: str = Field(..., examples=["ok", "degraded"])
    service: str
    version: str
    vectorstore: HealthDependency
    embeddings: HealthDependency
    llm: HealthDependency
