"""Build the Chroma index from chunk_augmented.json."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document

sys.path.append(str(Path(__file__).resolve().parents[1]))

from config import settings
from embeddings import create_embeddings


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--knowledge-file", type=Path, default=settings.knowledge_file)
    parser.add_argument("--chroma-dir", type=Path, default=settings.chroma_dir)
    parser.add_argument("--reset", action="store_true", help="Delete the old Chroma directory before indexing.")
    return parser.parse_args()


def load_documents(path: Path) -> list[Document]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    documents = []
    for item in payload:
        metadata = dict(item.get("metadata") or {})
        metadata["chunk_id"] = item["chunk_id"]
        documents.append(Document(page_content=item["text"], metadata=metadata))
    return documents


def main() -> None:
    args = parse_args()
    if args.reset and args.chroma_dir.exists():
        shutil.rmtree(args.chroma_dir)
    args.chroma_dir.mkdir(parents=True, exist_ok=True)

    documents = load_documents(args.knowledge_file)
    vectorstore = Chroma.from_documents(
        documents=documents,
        embedding=create_embeddings(),
        collection_name=settings.collection_name,
        persist_directory=str(args.chroma_dir),
        ids=[doc.metadata["chunk_id"] for doc in documents],
    )
    count = vectorstore._collection.count()
    print(f"Indexed {count} chunks into {args.chroma_dir}")


if __name__ == "__main__":
    main()
