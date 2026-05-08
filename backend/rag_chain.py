"""RAG retrieval and answer generation logic."""

from __future__ import annotations

from typing import Any

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from config import Settings, settings
from embeddings import create_embeddings


SYSTEM_PROMPT = """你是草地贪夜蛾智能问答助手。

回答规则：
1. 只能根据提供的知识库内容回答，不要编造知识库没有的信息。
2. 如果知识库依据不足，直接说明“当前知识库没有足够依据回答这个问题”。
3. 涉及农药、防治方案、田间处置时，必须提醒用户：回答仅供学习和参考，具体防治应结合当地农技部门指导。
4. 回答要使用中文，表达口语化、清楚、适合普通农户或学生理解。
5. 不要输出 chunk_id、资料标题或内部检索过程。
"""


def create_vectorstore(config: Settings = settings) -> Chroma:
    return Chroma(
        collection_name=config.collection_name,
        persist_directory=str(config.chroma_dir),
        embedding_function=create_embeddings(config),
    )


def create_llm(config: Settings = settings) -> ChatOpenAI:
    if not config.deepseek_api_key:
        raise RuntimeError("DEEPSEEK_API_KEY is not configured")
    return ChatOpenAI(
        model=config.deepseek_model,
        api_key=config.deepseek_api_key,
        base_url=config.deepseek_base_url,
        temperature=0.2,
        timeout=45,
    )


def build_context(documents: list[Document]) -> str:
    blocks = []
    for index, doc in enumerate(documents, start=1):
        topic = doc.metadata.get("topic", "未标注主题")
        blocks.append(f"[资料{index}｜{topic}]\n{doc.page_content}")
    return "\n\n".join(blocks)


def unique_sources(documents: list[Document]) -> list[str]:
    sources: list[str] = []
    seen = set()
    for doc in documents:
        source = str(doc.metadata.get("source", "")).strip()
        if source and source not in seen:
            sources.append(source)
            seen.add(source)
    return sources


def answer_question(question: str, config: Settings = settings) -> dict[str, Any]:
    vectorstore = create_vectorstore(config)
    retriever = vectorstore.as_retriever(search_kwargs={"k": config.retrieve_top_k})
    documents = retriever.invoke(question)
    if not documents:
        return {
            "answer": "当前知识库没有足够依据回答这个问题。",
            "sources": [],
        }

    context = build_context(documents)
    llm = create_llm(config)
    response = llm.invoke(
        [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=f"知识库内容：\n{context}\n\n用户问题：{question}"),
        ]
    )
    return {
        "answer": str(response.content).strip(),
        "sources": unique_sources(documents),
    }


def get_chunk_count(config: Settings = settings) -> int:
    vectorstore = create_vectorstore(config)
    return int(vectorstore._collection.count())
