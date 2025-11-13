from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Database
    database_url: str
    
    # API Keys
    openai_api_key: str | None = None
    google_api_key: str | None = None
    
    # App Settings
    app_name: str = "PolicyGuard 2.0"
    app_version: str = "1.0.0"
    debug: bool = True
    
    # Embedding Settings
    embedding_model: str = "text-embedding-3-small"
    embedding_dimension: int = 1536
    
    # RAG Settings
    chunk_size: int = 512
    chunk_overlap: int = 50
    retrieval_top_k: int = 10
    rerank_top_k: int = 5
    
    # LLM Settings
    default_llm_model: str = "gemini-2.0-flash-exp"
    max_tokens: int = 2048
    temperature: float = 0.1
    
    # CORS
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:5000", "*"]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()
