from __future__ import annotations

from typing import List
from openai import OpenAI

from app.core.config import settings
from app.core.errors import DependencyUnavailable


class EmbeddingsService:
    def __init__(self) -> None:
        if not settings.openai_api_key:
            raise DependencyUnavailable("OPENAI_API_KEY is not set. Embeddings service unavailable.")
        self.client = OpenAI(api_key=settings.openai_api_key, timeout=settings.openai_timeout_seconds)
        self.model = settings.openai_embedding_model

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        resp = self.client.embeddings.create(model=self.model, input=texts)
        # order preserved
        return [item.embedding for item in resp.data]
