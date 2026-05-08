"""Configuration for the fall armyworm RAG assistant."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BACKEND_DIR.parent


@dataclass(frozen=True)
class Settings:
    deepseek_api_key: str = os.getenv("DEEPSEEK_API_KEY", "")
    deepseek_base_url: str = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    deepseek_model: str = os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash")
    dashscope_api_key: str = os.getenv("DASHSCOPE_API_KEY", "")
    dashscope_base_url: str = os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
    dashscope_embedding_model: str = os.getenv("DASHSCOPE_EMBEDDING_MODEL", "text-embedding-v4")
    dashscope_embedding_dimensions: int = int(os.getenv("DASHSCOPE_EMBEDDING_DIMENSIONS", "1024"))
    chroma_dir: Path = Path(os.getenv("CHROMA_DIR", str(BACKEND_DIR / "storage" / "chroma")))
    collection_name: str = os.getenv("CHROMA_COLLECTION", "fall_armyworm_chunks")
    knowledge_file: Path = Path(
        os.getenv("KNOWLEDGE_FILE", str(PROJECT_DIR / "knowledge_base" / "chunk_augmented.json"))
    )
    retrieve_top_k: int = int(os.getenv("RETRIEVE_TOP_K", "5"))
    rate_limit_per_minute: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "20"))

    @property
    def llm_configured(self) -> bool:
        return bool(self.deepseek_api_key)

    @property
    def embedding_configured(self) -> bool:
        return bool(self.dashscope_api_key)


settings = Settings()
