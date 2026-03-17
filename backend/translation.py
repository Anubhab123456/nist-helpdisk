"""
translation.py – Language detection and translation utilities.

Uses:
  • langdetect  – fast local language detection
  • deep-translator (GoogleTranslator) – free, no API key required
"""

import logging
from functools import lru_cache
from typing import Tuple

from langdetect import detect, DetectorFactory
from langdetect.lang_detect_exception import LangDetectException
from deep_translator import GoogleTranslator

# Make detection deterministic
DetectorFactory.seed = 0

logger = logging.getLogger(__name__)

# ─── Language metadata ────────────────────────────────────────────────────────

LANGUAGE_NAMES: dict = {
    "en": "English",
    "hi": "Hindi",
    "kn": "Kannada",
    "te": "Telugu",
    "ta": "Tamil",
    "ml": "Malayalam",
    "bn": "Bengali",
    "mr": "Marathi",
    "gu": "Gujarati",
    "pa": "Punjabi",
    "ur": "Urdu",
    "or": "Odia",
    "fr": "French",
    "de": "German",
    "es": "Spanish",
    "zh-cn": "Chinese (Simplified)",
    "ja": "Japanese",
    "ko": "Korean",
    "ar": "Arabic",
}

SUPPORTED_LANGUAGES = set(LANGUAGE_NAMES.keys())


def detect_language(text: str) -> str:
    """Return BCP-47 language code, defaulting to 'en' on failure."""
    try:
        lang = detect(text)
        return lang
    except LangDetectException:
        logger.warning("[translation] langdetect failed, defaulting to 'en'")
        return "en"


def language_name(code: str) -> str:
    return LANGUAGE_NAMES.get(code, code.upper())


def translate_to_english(text: str, source_lang: str) -> str:
    """Translate *text* from *source_lang* → English. Returns original if source is English."""
    if source_lang == "en":
        return text
    try:
        translator = GoogleTranslator(source=source_lang, target="en")
        translated = translator.translate(text)
        logger.info(f"[translation] {source_lang}→en: {text[:60]!r} → {translated[:60]!r}")
        return translated or text
    except Exception as exc:
        logger.warning(f"[translation] translate_to_english failed: {exc}")
        return text


def translate_from_english(text: str, target_lang: str) -> str:
    """Translate *text* from English → *target_lang*. Returns original if target is English."""
    if target_lang == "en":
        return text
    try:
        translator = GoogleTranslator(source="en", target=target_lang)
        translated = translator.translate(text)
        logger.info(f"[translation] en→{target_lang}: {text[:60]!r} → {(translated or '')[:60]!r}")
        return translated or text
    except Exception as exc:
        logger.warning(f"[translation] translate_from_english failed: {exc}")
        return text


def process_multilingual_query(
    raw_query: str,
    forced_lang: str | None = None,
) -> Tuple[str, str, str | None]:
    """
    Detect language, translate query to English if needed.

    Returns:
        (english_query, detected_lang, translated_query_or_None)
    """
    detected = forced_lang or detect_language(raw_query)
    if detected == "en":
        return raw_query, "en", None

    english_query = translate_to_english(raw_query, detected)
    return english_query, detected, english_query
