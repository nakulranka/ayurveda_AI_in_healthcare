from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import List
import os

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    DATABASE_URL: str = "sqlite:///./ayurvidya.db"
    GROQ_API_KEY: str = ""
    LLM_MODEL: str = "llama-3.1-8b-instant"
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    FAISS_INDEX_PATH: str = "backend/data/indexes"
    DATA_DIR: str = "backend/data"
    LOG_LEVEL: str = "INFO"
    CORS_ORIGINS: List[str] = ["http://localhost:8080", "http://127.0.0.1:8080", "http://localhost:3000"]
    MAX_RESULTS: int = 20
    RATE_LIMIT_PER_MINUTE: int = 30
    ADMIN_TOKEN: str = "changeme-admin-token"
    APP_VERSION: str = "1.0.0"
    EMBEDDING_DIM: int = 384
    EMBEDDING_BATCH_SIZE: int = 32

settings = Settings()
