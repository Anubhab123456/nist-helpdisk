"""
config.py – Centralised settings loaded from .env
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # GROQ
    groq_api_key: str = ""

    # App
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    frontend_url: str = "http://localhost:5173"

    # Vector DB
    chroma_db_path: str = "./data/chroma_db"
    collection_name: str = "nist_helpdesk"

    # Embedding model (local, no API key required)
    embedding_model: str = "all-MiniLM-L6-v2"

    # LLM
    llm_model: str = "llama3-8b-8192"
    max_tokens: int = 1024
    top_k_results: int = 5

    # Scraping
    nist_base_url: str = "https://nist.edu"
    scrape_delay_seconds: float = 1.5

    # Admin
    admin_secret_key: str = "change_me"

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
