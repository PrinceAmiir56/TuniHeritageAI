from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Database
    database_url: str = "postgresql+asyncpg://heritage:heritage_dev_2026@localhost:5432/heritage_tourism"
    database_url_sync: str = "postgresql://heritage:heritage_dev_2026@localhost:5432/heritage_tourism"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # LLM
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    # Embeddings
    embedding_model: str = "local"  # "local" = e5-small, "openai" = text-embedding-3-small
    embedding_dim: int = 384

    # App
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    debug: bool = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()
