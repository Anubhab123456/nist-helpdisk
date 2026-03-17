"""
logger_store.py – Lightweight JSON-file based persistence for:
  • Query logs
  • Feedback entries

In production you'd swap this for PostgreSQL / MongoDB.
"""

import json
import logging
import threading
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

LOGS_DIR = Path("./data/logs")
LOGS_DIR.mkdir(parents=True, exist_ok=True)

QUERIES_FILE = LOGS_DIR / "queries.json"
FEEDBACK_FILE = LOGS_DIR / "feedback.json"

_lock = threading.Lock()


# ─── Internal helpers ─────────────────────────────────────────────────────────

def _read(file: Path) -> List[dict]:
    if not file.exists():
        return []
    try:
        with file.open("r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def _write(file: Path, data: List[dict]) -> None:
    with file.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)


# ─── Query logging ─────────────────────────────────────────────────────────────

def log_query(
    session_id: str,
    raw_query: str,
    detected_language: str,
    english_query: str,
    answer_preview: str,
    sources_count: int,
) -> None:
    entry = {
        "session_id": session_id,
        "raw_query": raw_query,
        "detected_language": detected_language,
        "english_query": english_query,
        "answer_preview": answer_preview[:200],
        "sources_count": sources_count,
        "timestamp": datetime.utcnow().isoformat(),
    }
    with _lock:
        data = _read(QUERIES_FILE)
        data.append(entry)
        _write(QUERIES_FILE, data)


def get_queries(limit: int = 200) -> List[dict]:
    with _lock:
        data = _read(QUERIES_FILE)
    return data[-limit:]


# ─── Feedback ─────────────────────────────────────────────────────────────────

def save_feedback(
    session_id: str,
    message_index: int,
    rating: int,
    comment: Optional[str],
) -> None:
    entry = {
        "session_id": session_id,
        "message_index": message_index,
        "rating": rating,
        "comment": comment,
        "timestamp": datetime.utcnow().isoformat(),
    }
    with _lock:
        data = _read(FEEDBACK_FILE)
        data.append(entry)
        _write(FEEDBACK_FILE, data)


def get_feedback(limit: int = 200) -> List[dict]:
    with _lock:
        return _read(FEEDBACK_FILE)[-limit:]


# ─── Stats ────────────────────────────────────────────────────────────────────

def compute_stats(total_docs: int) -> dict:
    queries = _read(QUERIES_FILE)
    feedbacks = _read(FEEDBACK_FILE)

    lang_count: Dict[str, int] = {}
    for q in queries:
        lang = q.get("detected_language", "en")
        lang_count[lang] = lang_count.get(lang, 0) + 1

    ratings = [f["rating"] for f in feedbacks if "rating" in f]
    avg_rating = round(sum(ratings) / len(ratings), 2) if ratings else 0.0

    return {
        "total_documents": total_docs,
        "total_queries": len(queries),
        "total_feedback": len(feedbacks),
        "average_rating": avg_rating,
        "languages_used": lang_count,
    }
