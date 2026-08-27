"""
services/nlp_service.py — Lightweight NLP preprocessing for Flow AI

Gemini handles the heavy intelligence. This layer simply cleans and
categorises incoming messages before they reach Gemini.
"""

import re
import logging

logger = logging.getLogger(__name__)

# --------------------------------------------------------------------------- #
# Intent keyword maps
# --------------------------------------------------------------------------- #
INTENT_PATTERNS: dict[str, list[str]] = {
    "greeting": [
        r"\bhello\b", r"\bhi\b", r"\bhey\b", r"\bgreetings\b",
        r"\bgood (morning|afternoon|evening|day)\b", r"\bwassup\b", r"\bwhat'?s up\b",
    ],
    "goodbye": [
        r"\bbye\b", r"\bgoodbye\b", r"\bsee you\b", r"\btake care\b",
        r"\bsee ya\b", r"\blater\b",
    ],
    "coding": [
        r"\bcode\b", r"\bprogram(ming)?\b", r"\bpython\b", r"\bjavascript\b",
        r"\bflask\b", r"\breact\b", r"\bapi\b", r"\bfunction\b",
        r"\bclass\b", r"\bdebugg?\b", r"\berror\b", r"\bexception\b",
        r"\bsql\b", r"\bdatabase\b", r"\bhtml\b", r"\bcss\b",
    ],
    "question": [
        r"\bwhat\b", r"\bhow\b", r"\bwhy\b", r"\bwhen\b",
        r"\bwhere\b", r"\bwho\b", r"\bwhich\b", r"\bcan you\b",
        r"\bcould you\b", r"\bdo you\b", r"\bwould you\b",
    ],
    "explanation": [
        r"\bexplain\b", r"\bdescribe\b", r"\btell me about\b",
        r"\bdefine\b", r"\bmeaning of\b", r"\bwhat is\b", r"\bwhat are\b",
    ],
    "summarization": [
        r"\bsummar(ize|y|ise)\b", r"\bshorten\b", r"\btldr\b",
        r"\bin brief\b", r"\bbriefly\b",
    ],
    "translation": [
        r"\btranslat(e|ion)\b", r"\bin (french|spanish|german|hindi|japanese|chinese|arabic)\b",
        r"\bconvert to\b",
    ],
}

# Simple stopwords list for keyword extraction
STOPWORDS = {
    "a", "an", "the", "is", "it", "in", "on", "at", "to", "for",
    "of", "and", "or", "but", "not", "with", "this", "that", "was",
    "are", "be", "been", "have", "has", "do", "does", "did", "can",
    "could", "would", "should", "will", "my", "your", "me", "we",
    "you", "i", "he", "she", "they", "what", "how", "why", "when",
    "where", "who", "which", "about", "also", "so", "if", "then",
}


def process_message(message: str) -> dict:
    """
    Clean and analyse a raw user message.

    Returns:
        {
            "cleaned_text": str,
            "intent": str,
            "keywords": list[str],
            "is_empty": bool,
        }
    """
    # 1. Basic cleaning
    cleaned = _clean_text(message)

    # 2. Empty check
    if not cleaned:
        return {
            "cleaned_text": "",
            "intent": "unknown",
            "keywords": [],
            "is_empty": True,
        }

    # 3. Intent detection
    intent = _detect_intent(cleaned)

    # 4. Keyword extraction
    keywords = _extract_keywords(cleaned)

    return {
        "cleaned_text": cleaned,
        "intent": intent,
        "keywords": keywords,
        "is_empty": False,
    }


# --------------------------------------------------------------------------- #
# Private helpers
# --------------------------------------------------------------------------- #

def _clean_text(text: str) -> str:
    """Normalise whitespace and strip the message."""
    text = text.strip()
    text = re.sub(r"\s+", " ", text)   # collapse multiple spaces/newlines
    return text


def _detect_intent(text: str) -> str:
    """Return the first matching intent category, or 'general'."""
    lower = text.lower()
    for intent, patterns in INTENT_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, lower):
                return intent
    return "general"


def _extract_keywords(text: str) -> list[str]:
    """Extract meaningful words, removing stopwords."""
    words = re.findall(r"\b[a-zA-Z]{3,}\b", text.lower())
    keywords = [w for w in words if w not in STOPWORDS]
    # Deduplicate while preserving order
    seen: set[str] = set()
    unique: list[str] = []
    for w in keywords:
        if w not in seen:
            seen.add(w)
            unique.append(w)
    return unique[:10]   # return top 10 keywords
