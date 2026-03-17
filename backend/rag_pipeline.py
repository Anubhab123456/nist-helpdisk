"""
rag_pipeline.py – Retrieval-Augmented Generation pipeline.

Flow:
  raw_query
    → detect language / translate to English
    → vector search (ChromaDB)
    → build context prompt
    → Claude LLM answer
    → translate answer back to user language
    → return ChatResponse
"""

import logging
import uuid
from datetime import datetime
from typing import Optional

from groq import Groq


from config import get_settings
from models import ChatRequest, ChatResponse, Source
from translation import process_multilingual_query, translate_from_english
from vector_store import search, collection_count

logger = logging.getLogger(__name__)
settings = get_settings()

# Lazy groq client
_client: Optional[Groq] = None


def get_groq_client() -> Groq:
    global _client
    if _client is None:
        _client = Groq(api_key=settings.groq_api_key)
    return _client


# ─── System prompt ─────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are the official AI Helpdesk Assistant for NIST University (National Institute of Science & Technology), Berhampur, Odisha, India.

Your job is to answer student and parent queries accurately and helpfully using ONLY the context provided below from the NIST website.

Guidelines:
1. Be concise, friendly, and professional.
2. If the answer is found in the context, answer directly.
3. If the context does not contain enough information, say: "I don't have that specific information right now. Please contact the NIST admissions office at +91-680-2492010 or email info@nist.edu for accurate details."
4. Never make up facts, fees, or dates.
5. Format your answer clearly. Use bullet points or numbered lists when listing multiple items.
6. Always respond in the same language as the user's question.
"""


# ─── RAG pipeline ─────────────────────────────────────────────────────────────

async def run_rag(request: ChatRequest) -> ChatResponse:
    session_id = request.session_id or str(uuid.uuid4())

    # 1. Multilingual preprocessing
    english_query, detected_lang, translated_query = process_multilingual_query(
        request.message, forced_lang=request.language
    )

    logger.info(
        f"[rag] session={session_id} lang={detected_lang} "
        f"query={english_query[:80]!r}"
    )

    # 2. Vector search
    if collection_count() == 0:
        logger.warning("[rag] Vector store empty – answering without context.")
        search_results = []
    else:
        search_results = search(english_query, top_k=settings.top_k_results)

    # 3. Build context block
    context_parts = []
    sources = []
    seen_urls: set = set()

    for r in search_results:
        meta = r["metadata"]
        url = meta.get("url", "")
        title = meta.get("title", "NIST University")
        content = r["content"]
        score = r["score"]

        context_parts.append(
            f"[Source: {title} | {url}]\n{content}"
        )

        if url not in seen_urls and score > 0.3:
            seen_urls.add(url)
            sources.append(Source(
                title=title,
                url=url,
                snippet=content[:200] + "…" if len(content) > 200 else content,
            ))

    context_block = "\n\n---\n\n".join(context_parts) if context_parts else (
        "No specific context found. Answer based on general knowledge about NIST University."
    )

    # 4. Build messages
    user_message = (
        f"Context from NIST University website:\n\n"
        f"{context_block}\n\n"
        f"---\n\n"
        f"Student's Question (in English): {english_query}\n\n"
        f"Please answer the question based on the context above. "
        f"{'Respond in ' + detected_lang + ' language.' if detected_lang != 'en' and request.response_in_original_language else 'Respond in English.'}"
    )

    # 5. Call Claude
    try:
        client = get_groq_client()
        message = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=1000,
        messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message}
    ],
)
    
        answer_english = message.choices[0].message.content
        logger.info(f"[rag] LLM answered ({len(answer_english)} chars)")
    except Exception as exc:
        logger.error(f"[rag] LLM error: {exc}")
        answer_english = (
            "I'm sorry, I'm having trouble connecting to the AI service right now. "
            "Please contact NIST directly at info@nist.edu or +91-680-2492010."
        )

    # 6. The answer is already in the user's language (Claude handles it via prompt),
    #    but if Claude returns English anyway, translate as fallback.
    final_answer = answer_english
    if (
        detected_lang != "en"
        and request.response_in_original_language
        and _looks_english(answer_english)
    ):
        final_answer = translate_from_english(answer_english, detected_lang)

    return ChatResponse(
        answer=final_answer,
        detected_language=detected_lang,
        translated_query=translated_query,
        sources=sources[:3],
        session_id=session_id,
        timestamp=datetime.utcnow(),
    )


def _looks_english(text: str) -> bool:
    """Heuristic: if text is mostly ASCII it's probably English."""
    ascii_chars = sum(1 for c in text if ord(c) < 128)
    return (ascii_chars / max(len(text), 1)) > 0.85
