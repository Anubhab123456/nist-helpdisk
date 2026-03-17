#!/usr/bin/env python3
"""
seed_kb.py
──────────
Populates the ChromaDB vector store from the built-in SEED_DATA
(no network access required).  Run this after setting up the backend
if you want to pre-populate the knowledge base before starting the server.

Usage:
  cd backend
  source .venv/bin/activate
  python seed_kb.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import re
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO, format="%(levelname)s – %(message)s")
log = logging.getLogger(__name__)

from scraper import SEED_DATA
from vector_store import add_documents, delete_all, collection_count


def simple_chunk(text: str, max_chars: int = 800, overlap: int = 80) -> list:
    paragraphs = re.split(r"\n{2,}", text)
    chunks, cur = [], ""
    for p in paragraphs:
        if len(cur) + len(p) < max_chars:
            cur += ("\n" if cur else "") + p
        else:
            if cur:
                chunks.append(cur)
                cur = cur[-overlap:] + "\n" + p if overlap else p
            else:
                chunks.append(p[:max_chars])
                cur = ""
    if cur:
        chunks.append(cur)
    return [c for c in chunks if len(c.strip()) > 30]


def main():
    log.info(f"Current KB size: {collection_count()} chunks")

    now = datetime.utcnow().isoformat()
    total = 0

    for item in SEED_DATA:
        chunks = simple_chunk(item["content"])
        metas = [
            {
                "title": item["title"],
                "url":   item["url"],
                "section": item["section"],
                "indexed_at": now,
            }
            for _ in chunks
        ]
        n = add_documents(chunks, metas)
        total += n
        log.info(f"  ✓ {item['section']:12s}  ({n} chunks)")

    log.info(f"\n✅ Done – {total} chunks indexed in ChromaDB.")
    log.info(f"   Total in DB: {collection_count()}")


if __name__ == "__main__":
    main()
