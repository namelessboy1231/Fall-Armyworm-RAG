"""DashScope embeddings using the OpenAI-compatible API."""

from __future__ import annotations

from typing import Iterable

from langchain_core.embeddings import Embeddings
from openai import OpenAI

from config import Settings, settings


class DashScopeOpenAIEmbeddings(Embeddings):
    """LangChain embedding wrapper for DashScope text-embedding-v4."""

    def __init__(self, config: Settings = settings, batch_size: int = 10):
        if not config.dashscope_api_key:
            raise RuntimeError("DASHSCOPE_API_KEY is not configured")
        self.config = config
        self.batch_size = batch_size
        self.client = OpenAI(api_key=config.dashscope_api_key, base_url=config.dashscope_base_url)

    def _embed_batch(self, texts: list[str]) -> list[list[float]]:
        response = self.client.embeddings.create(
            model=self.config.dashscope_embedding_model,
            input=texts,
            dimensions=self.config.dashscope_embedding_dimensions,
            encoding_format="float",
        )
        return [item.embedding for item in sorted(response.data, key=lambda item: item.index)]

    def _batched(self, texts: Iterable[str]) -> Iterable[list[str]]:
        batch: list[str] = []
        for text in texts:
            batch.append(text)
            if len(batch) >= self.batch_size:
                yield batch
                batch = []
        if batch:
            yield batch

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for batch in self._batched(texts):
            vectors.extend(self._embed_batch(batch))
        return vectors

    def embed_query(self, text: str) -> list[float]:
        return self._embed_batch([text])[0]


def create_embeddings(config: Settings = settings) -> DashScopeOpenAIEmbeddings:
    return DashScopeOpenAIEmbeddings(config)
