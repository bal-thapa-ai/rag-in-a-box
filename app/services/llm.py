from __future__ import annotations

from openai import OpenAI

from app.core.config import settings
from app.core.errors import DependencyUnavailable


class LLMService:
    def __init__(self) -> None:
        if not settings.openai_api_key:
            raise DependencyUnavailable("OPENAI_API_KEY is not set. LLM service unavailable.")
        self.client = OpenAI(api_key=settings.openai_api_key, timeout=settings.openai_timeout_seconds)
        self.model = settings.openai_chat_model

    def generate(self, prompt: str) -> str:
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a helpful assistant. Answer using the provided context only when possible."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        return resp.choices[0].message.content or ""
