from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).resolve().parents[2] / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "BauVision AI"
    APP_VERSION: str = "1.0.0-mvp"
    DATABASE_URL: str = "sqlite:///./bauvision.db"
    JWT_SECRET: str = Field(..., min_length=32, description="JWT secret loaded from backend/.env")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60
    AI_PROVIDER_MODE: str = "mock"
    GROQ_API_KEY: str = ""
    GROQ_VISION_MODEL: str = "qwen/qwen3.8-27b"
    GROQ_MODEL: str = ""
    GROQ_STT_MODEL: str = "whisper-large-v3-turbo"
    UPLOAD_PATH: str = "./uploads"
    ALLOWED_ORIGINS: str = (
        "http://localhost:5173,http://localhost:5174,"
        "http://127.0.0.1:5173,http://127.0.0.1:5174,*"
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.ALLOWED_ORIGINS.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


# Direktimport-kompatible Singleton-Instanz für `from app.core.config import settings`.
settings = get_settings()
