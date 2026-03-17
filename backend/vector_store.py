"""
vector_store.py – ChromaDB wrapper for NIST Helpdesk.

Handles:
  • Initialising the persistent Chroma collection
  • Embedding documents with sentence-transformers
  • Similarity search (top-k)
  • Adding / deleting documents (admin)
"""

import logging
import uuid
from datetime import datetime
from typing import List, Dict, Optional, Any

import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer

from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


# ─── Singleton helpers ────────────────────────────────────────────────────────

_embedding_model: Optional[SentenceTransformer] = None
_chroma_client: Optional[chromadb.PersistentClient] = None
_collection = None


def get_embedding_model() -> SentenceTransformer:
    global _embedding_model
    if _embedding_model is None:
        logger.info(f"[vector_store] Loading embedding model: {settings.embedding_model}")
        _embedding_model = SentenceTransformer(settings.embedding_model)
    return _embedding_model


def get_chroma_client() -> chromadb.PersistentClient:
    global _chroma_client
    if _chroma_client is None:
        logger.info(f"[vector_store] Opening ChromaDB at {settings.chroma_db_path}")
        _chroma_client = chromadb.PersistentClient(
            path=settings.chroma_db_path,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
    return _chroma_client


def get_collection():
    global _collection
    if _collection is None:
        client = get_chroma_client()
        _collection = client.get_or_create_collection(
            name=settings.collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        logger.info(
            f"[vector_store] Collection '{settings.collection_name}' "
            f"– {_collection.count()} docs"
        )
    return _collection


# ─── Public API ───────────────────────────────────────────────────────────────

def embed_texts(texts: List[str]) -> List[List[float]]:
    model = get_embedding_model()
    return model.encode(texts, show_progress_bar=False).tolist()


def add_documents(
    texts: List[str],
    metadatas: List[Dict[str, Any]],
    ids: Optional[List[str]] = None,
) -> int:
    if not texts:
        return 0

    col = get_collection()
    if ids is None:
        ids = [str(uuid.uuid4()) for _ in texts]

    embeddings = embed_texts(texts)

    # Chroma requires all metadata values to be str / int / float / bool
    safe_meta = []
    for m in metadatas:
        safe_meta.append({k: str(v) for k, v in m.items()})

    col.add(
        documents=texts,
        embeddings=embeddings,
        metadatas=safe_meta,
        ids=ids,
    )
    logger.info(f"[vector_store] Added {len(texts)} chunks.")
    return len(texts)


def search(
    query: str,
    top_k: int = 5,
    where: Optional[Dict] = None,
) -> List[Dict[str, Any]]:
    col = get_collection()
    if col.count() == 0:
        return []

    q_embedding = embed_texts([query])[0]

    kwargs: Dict[str, Any] = {
        "query_embeddings": [q_embedding],
        "n_results": min(top_k, col.count()),
        "include": ["documents", "metadatas", "distances"],
    }
    if where:
        kwargs["where"] = where

    results = col.query(**kwargs)

    output = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        output.append({
            "content": doc,
            "metadata": meta,
            "score": round(1 - dist, 4),   # cosine similarity
        })
    return output


def delete_all() -> int:
    col = get_collection()
    count = col.count()
    if count > 0:
        # Chroma: delete by fetching all IDs first
        ids = col.get(include=[])["ids"]
        col.delete(ids=ids)
        logger.info(f"[vector_store] Deleted {count} documents.")
    return count


def collection_count() -> int:
    return get_collection().count()


def list_documents(limit: int = 100) -> List[Dict]:
    col = get_collection()
    results = col.get(
        include=["documents", "metadatas"],
        limit=limit,
    )
    docs = []
    for doc_id, doc, meta in zip(
        results["ids"],
        results["documents"],
        results["metadatas"],
    ):
        docs.append({
            "id": doc_id,
            "title": meta.get("title", "Untitled"),
            "url": meta.get("url", ""),
            "content_preview": doc[:200] + "…" if len(doc) > 200 else doc,
            "indexed_at": meta.get("indexed_at", ""),
        })
    return docs
