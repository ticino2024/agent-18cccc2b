from functools import lru_cache
from pathlib import Path
from typing import Literal, Optional

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration sourced from environment variables."""

    app_name: str = Field(default="E-Commerce AI Agent")
    environment: Literal["local", "test", "prod"] = Field(default="local")
    api_v1_prefix: str = Field(default="/api")

    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@db:5432/agent"
    )
    test_database_url: Optional[str] = None

    jwt_secret_key: str = Field(default="CHANGE_ME")
    jwt_algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=60)

    llm_provider: Literal["openai", "anthropic"] = Field(default="openai")
    llm_model: str = Field(default="gpt-4o-mini")
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    enable_fake_llm: bool = Field(
        default=False,
        description="Use lightweight fake LLM. Automatically true for tests.",
    )

    chroma_persist_dir: Path = Field(
        default=Path("./.chroma"), description="Directory for Chroma persistence."
    )
    knowledge_base_path: Path = Field(
        default=Path("./data/knowledge_base.md"),
        description="Source document for initial RAG ingestion.",
    )

    log_level: str = Field(default="INFO")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""
    settings = Settings()
    if settings.environment == "test":
        settings.enable_fake_llm = True
    return settings

