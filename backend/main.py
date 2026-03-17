"""
main.py – FastAPI application for the NIST AI Helpdesk.

Endpoints:
  POST /api/chat          – main chatbot
  POST /api/feedback      – submit rating
  GET  /api/health        – health check
  POST /api/admin/scrape  – trigger web scrape + index
  DELETE /api/admin/kb    – clear knowledge base
  GET  /api/admin/stats   – usage statistics
  GET  /api/admin/queries – query logs
  GET  /api/admin/kb      – list indexed documents
"""

import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import get_settings
from models import (
    ChatRequest, ChatResponse,
    FeedbackRequest, FeedbackResponse,
    ScrapeRequest, ScrapeResponse,
    StatsResponse, KBListResponse,
)
from rag_pipeline import run_rag
from logger_store import log_query, save_feedback, get_queries, get_feedback, compute_stats
from vector_store import add_documents, delete_all, collection_count, list_documents

# ─── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s – %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)
settings = get_settings()


# ─── Startup / shutdown ───────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 NIST Helpdesk API starting…")
    # Pre-warm embedding model so first query is fast
    try:
        from vector_store import get_embedding_model
        get_embedding_model()
        doc_count = collection_count()
        logger.info(f"✅ Vector store ready – {doc_count} chunks indexed")
        if doc_count == 0:
            logger.warning(
                "⚠️  No documents indexed yet. "
                "Call POST /api/admin/scrape to populate the knowledge base."
            )
    except Exception as exc:
        logger.error(f"Startup error: {exc}")
    yield
    logger.info("NIST Helpdesk API shutting down.")


# ─── App ──────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="NIST AI Helpdesk API",
    description="Multilingual AI-powered university helpdesk with RAG",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Auth helper ─────────────────────────────────────────────────────────────

def verify_admin(x_admin_key: str = Header(...)):
    if x_admin_key != settings.admin_secret_key:
        raise HTTPException(status_code=403, detail="Invalid admin key")
    return True


# ─── Health ───────────────────────────────────────────────────────────────────

@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "service": "NIST AI Helpdesk",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat(),
        "kb_docs": collection_count(),
    }


# ─── Chat ─────────────────────────────────────────────────────────────────────

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, background_tasks: BackgroundTasks):
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    response = await run_rag(request)

    # Log asynchronously so it doesn't block the response
    background_tasks.add_task(
        log_query,
        session_id=response.session_id,
        raw_query=request.message,
        detected_language=response.detected_language,
        english_query=response.translated_query or request.message,
        answer_preview=response.answer,
        sources_count=len(response.sources),
    )

    return response


# ─── Feedback ─────────────────────────────────────────────────────────────────

@app.post("/api/feedback", response_model=FeedbackResponse)
async def feedback(req: FeedbackRequest):
    if not 1 <= req.rating <= 5:
        raise HTTPException(status_code=400, detail="Rating must be 1–5")
    save_feedback(
        session_id=req.session_id,
        message_index=req.message_index,
        rating=req.rating,
        comment=req.comment,
    )
    return FeedbackResponse(success=True, message="Thank you for your feedback!")


# ─── Admin – Scrape & Index ───────────────────────────────────────────────────

def _do_scrape_and_index(req: ScrapeRequest):
    """Runs in the background."""
    from scraper import NISTScraper, SEED_DATA, ScrapedPage
    from datetime import datetime as dt

    logger.info("[admin] Starting scrape & index…")

    pages = []

    # Try live scraping first
    if req.urls:
        scraper = NISTScraper()
        for url in req.urls:
            page = scraper.scrape_url(url, section="custom")
            if page:
                pages.append(page)
    else:
        try:
            scraper = NISTScraper()
            pages = scraper.scrape_all()
        except Exception as exc:
            logger.warning(f"[admin] Live scrape failed ({exc}), using seed data.")
            pages = []

    # If live scrape returned nothing, fall back to seed data
    if not pages:
        logger.info("[admin] Using built-in seed data.")
        from scraper import ScrapedPage as SP
        import re

        def _simple_chunk(text: str, max_chars=800) -> list:
            paragraphs = re.split(r"\n{2,}", text)
            chunks, cur = [], ""
            for p in paragraphs:
                if len(cur) + len(p) < max_chars:
                    cur += ("\n" if cur else "") + p
                else:
                    if cur:
                        chunks.append(cur)
                    cur = p
            if cur:
                chunks.append(cur)
            return chunks or [text]

        for item in SEED_DATA:
            sp = SP(
                url=item["url"],
                title=item["title"],
                content=item["content"],
                section=item["section"],
                chunks=_simple_chunk(item["content"]),
            )
            pages.append(sp)

    if req.force_refresh:
        deleted = delete_all()
        logger.info(f"[admin] Cleared {deleted} old chunks.")

    now = dt.utcnow().isoformat()
    total_chunks = 0

    for page in pages:
        if not page.chunks:
            continue
        metas = [
            {
                "title": page.title,
                "url": page.url,
                "section": page.section,
                "indexed_at": now,
            }
            for _ in page.chunks
        ]
        added = add_documents(page.chunks, metas)
        total_chunks += added

    logger.info(
        f"[admin] Indexed {len(pages)} pages / {total_chunks} chunks."
    )
    return len(pages), total_chunks


@app.post("/api/admin/scrape", response_model=ScrapeResponse)
async def admin_scrape(
    req: ScrapeRequest,
    background_tasks: BackgroundTasks,
    _auth=Depends(verify_admin),
):
    # Run synchronously so caller gets the result count
    try:
        pages, chunks = _do_scrape_and_index(req)
        return ScrapeResponse(
            success=True,
            pages_scraped=pages,
            chunks_indexed=chunks,
            message=f"Successfully indexed {pages} pages ({chunks} chunks).",
        )
    except Exception as exc:
        logger.error(f"[admin] scrape failed: {exc}")
        raise HTTPException(status_code=500, detail=str(exc))


# ─── Admin – Knowledge Base ───────────────────────────────────────────────────

@app.delete("/api/admin/kb")
async def admin_clear_kb(_auth=Depends(verify_admin)):
    deleted = delete_all()
    return {"success": True, "deleted": deleted}


@app.get("/api/admin/kb", response_model=KBListResponse)
async def admin_list_kb(_auth=Depends(verify_admin)):
    docs = list_documents(limit=200)
    from models import KBDocument
    from datetime import datetime as dt
    kb_docs = []
    for d in docs:
        kb_docs.append(KBDocument(
            id=d["id"],
            title=d["title"],
            url=d["url"],
            content_preview=d["content_preview"],
            indexed_at=dt.fromisoformat(d["indexed_at"]) if d.get("indexed_at") else dt.utcnow(),
        ))
    return KBListResponse(documents=kb_docs, total=len(kb_docs))


# ─── Admin – Stats & Logs ─────────────────────────────────────────────────────

@app.get("/api/admin/stats", response_model=StatsResponse)
async def admin_stats(_auth=Depends(verify_admin)):
    stats = compute_stats(collection_count())
    return StatsResponse(**stats)


@app.get("/api/admin/queries")
async def admin_queries(limit: int = 100, _auth=Depends(verify_admin)):
    return {"queries": get_queries(limit=limit)}


@app.get("/api/admin/feedback")
async def admin_feedback_list(limit: int = 100, _auth=Depends(verify_admin)):
    return {"feedback": get_feedback(limit=limit)}


# ─── Entry point ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=False,
        log_level="info",
    )
