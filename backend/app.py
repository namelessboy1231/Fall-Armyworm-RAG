"""FastAPI app for the fall armyworm RAG assistant."""

from __future__ import annotations

import time
from collections import defaultdict, deque
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from config import PROJECT_DIR, settings
from rag_chain import answer_question, get_chunk_count


FRONTEND_DIR = PROJECT_DIR / "frontend"
request_times: dict[str, deque[float]] = defaultdict(deque)

app = FastAPI(title="Fall Armyworm RAG Assistant", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=500)


class ChatResponse(BaseModel):
    answer: str
    sources: list[str]


def check_rate_limit(request: Request) -> None:
    client_ip = request.client.host if request.client else "unknown"
    now = time.time()
    window_start = now - 60
    bucket = request_times[client_ip]
    while bucket and bucket[0] < window_start:
        bucket.popleft()
    if len(bucket) >= settings.rate_limit_per_minute:
        raise HTTPException(status_code=429, detail="请求过于频繁，请稍后再试。")
    bucket.append(now)


@app.get("/")
def index() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/health")
def health() -> dict[str, object]:
    chunk_count = 0
    vector_ready = False
    vector_error = ""
    try:
        chunk_count = get_chunk_count()
        vector_ready = chunk_count > 0
    except Exception as exc:
        vector_error = str(exc)

    return {
        "status": "ok",
        "llmConfigured": settings.llm_configured,
        "embeddingConfigured": settings.embedding_configured,
        "knowledgeFileExists": settings.knowledge_file.exists(),
        "chromaDir": str(settings.chroma_dir),
        "vectorReady": vector_ready,
        "chunkCount": chunk_count,
        "vectorError": vector_error,
    }


@app.post("/api/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, request: Request) -> ChatResponse:
    check_rate_limit(request)
    if not settings.llm_configured:
        raise HTTPException(status_code=503, detail="DEEPSEEK_API_KEY 未配置。")
    if not settings.embedding_configured:
        raise HTTPException(status_code=503, detail="DASHSCOPE_API_KEY 未配置。")

    try:
        result = answer_question(payload.question.strip())
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"问答服务暂时不可用：{exc}") from exc

    return ChatResponse(answer=result["answer"], sources=result["sources"])
