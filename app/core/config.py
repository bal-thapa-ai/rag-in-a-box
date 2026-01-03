from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # App
    app_name: str = Field(default="rag-api-starter", validation_alias="APP_NAME")
    app_env: str = Field(default="dev", validation_alias="APP_ENV")
    app_version: str = Field(default="0.1.0", validation_alias="APP_VERSION")
    log_level: str = Field(default="INFO", validation_alias="LOG_LEVEL")

    # Server
    host: str = Field(default="0.0.0.0", validation_alias="HOST")
    port: int = Field(default=8000, validation_alias="PORT")

    # Chroma
    chroma_persist_dir: str = Field(default="./.chroma", validation_alias="CHROMA_PERSIST_DIR")
    chroma_collection: str = Field(default="rag_chunks", validation_alias="CHROMA_COLLECTION")

    # RAG defaults
    default_chunk_size: int = Field(default=800, validation_alias="DEFAULT_CHUNK_SIZE")
    default_chunk_overlap: int = Field(default=120, validation_alias="DEFAULT_CHUNK_OVERLAP")
    default_top_k: int = Field(default=5, validation_alias="DEFAULT_TOP_K")
    default_min_score: float = Field(default=0.2, validation_alias="DEFAULT_MIN_SCORE")

    # OpenAI (optional)
    #openai_api_key: str = Field(default=, validation_alias="OPENAI_API_KEY")
    openai_api_key: str | None = Field(default=None, validation_alias="OPENAI_API_KEY")

    openai_embedding_model: str = Field(default="text-embedding-3-small", validation_alias="OPENAI_EMBEDDING_MODEL")
    openai_chat_model: str = Field(default="gpt-4o-mini", validation_alias="OPENAI_CHAT_MODEL")
    openai_timeout_seconds: int = Field(default=30, validation_alias="OPENAI_TIMEOUT_SECONDS")

    # Upload
    upload_max_bytes: int = Field(default=7 * 1024 * 1024, validation_alias="UPLOAD_MAX_BYTES")


settings = Settings()
