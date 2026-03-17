"""
models.py – Pydantic request / response schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import uuid


# ─── Chat ──────────────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: Optional[str] = None
    language: Optional[str] = None          # override auto-detect
    response_in_original_language: bool = True


class Source(BaseModel):
    title: str
    url: str
    snippet: str


class ChatResponse(BaseModel):
    answer: str
    detected_language: str
    translated_query: Optional[str] = None   # query translated to English (if translation happened)
    sources: List[Source] = []
    session_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# ─── Feedback ─────────────────────────────────────────────────────────────────

class FeedbackRequest(BaseModel):
    session_id: str
    message_index: int
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None


class FeedbackResponse(BaseModel):
    success: bool
    message: str


# ─── Admin ────────────────────────────────────────────────────────────────────

class ScrapeRequest(BaseModel):
    secret_key: str
    urls: Optional[List[str]] = None        # if None → scrape defaults
    force_refresh: bool = False


class ScrapeResponse(BaseModel):
    success: bool
    pages_scraped: int
    chunks_indexed: int
    message: str


class StatsResponse(BaseModel):
    total_documents: int
    total_queries: int
    total_feedback: int
    average_rating: float
    languages_used: dict


# ─── Knowledge Base ────────────────────────────────────────────────────────────

class KBDocument(BaseModel):
    id: str
    title: str
    url: str
    content_preview: str
    indexed_at: datetime


class KBListResponse(BaseModel):
    documents: List[KBDocument]
    total: int
