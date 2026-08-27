"""
app/services/nlp_service.py — NLP preprocessing layer for ConversaAI

Gemini handles intelligence. This layer cleans, classifies, and enriches
messages before they reach Gemini, and exposes metadata to the UI.
"""

import re
import logging

logger = logging.getLogger(__name__)


# --------------------------------------------------------------------------- #
# Intent patterns
# --------------------------------------------------------------------------- #

INTENT_PATTERNS: dict[str, list[str]] = {
    "greeting": [
        r"\b(hello|hi|hey|greetings|howdy|good\s(morning|afternoon|evening|day))\b",
        r"\bwhat'?s\s*up\b",
    ],
    "farewell": [
        r"\b(bye|goodbye|see\s*you|take\s*care|later|cya|cheers)\b",
        r"\b(thanks?|thank\s*you)\s*(so\s*much|a\s*lot|very\s*much)?\s*$",
    ],
    "coding_question": [
        r"\b(code|implement|function|class|method|bug|debug|error|exception|syntax)\b",
        r"\b(python|javascript|typescript|java|cpp|rust|go|sql|bash|shell)\b",
        r"\b(how\s+do\s+I|how\s+to|write\s+a|create\s+a|build\s+a).{0,30}(code|script|function|class|api)\b",
    ],
    "technical_question": [
        r"\b(api|rest|flask|fastapi|django|docker|kubernetes|aws|gcp|azure)\b",
        r"\b(nlp|llm|rag|embedding|vector|transformer|bert|gpt|gemini)\b",
        r"\b(database|sql|nosql|redis|postgres|mongodb|orm|migration)\b",
        r"\b(architecture|design\s*pattern|microservice|scalab|deploy)\b",
        r"\b(explain|how\s+does|what\s+is|what\s+are|difference\s+between)\b",
    ],
    "question": [
        r"\b(what|how|why|when|where|who|which|can\s+you|could\s+you|would\s+you|is\s+there)\b",
    ],
    "general_information": [
        r"\b(tell\s+me|give\s+me|show\s+me|list|describe|summarize|overview)\b",
    ],
}

INTENT_PRIORITY = [
    "greeting", "farewell", "coding_question",
    "technical_question", "question", "general_information",
]


# --------------------------------------------------------------------------- #
# Topic keyword map
# --------------------------------------------------------------------------- #

TOPIC_MAP: dict[str, list[str]] = {
    "Python":           [r"\bpython\b", r"\bpip\b", r"\bpyenv\b"],
    "Flask":            [r"\bflask\b", r"\bblueprint\b", r"\bwsgi\b"],
    "NLP":              [r"\bnlp\b", r"\bnatural\s*language\b", r"\btokeniz\b", r"\blemmatiz\b", r"\bpos\s*tag\b"],
    "Machine Learning": [r"\bmachine\s*learning\b", r"\bml\b", r"\bscikit\b", r"\bxgboost\b"],
    "LLM":              [r"\bllm\b", r"\blarge\s*language\b", r"\bgpt\b", r"\bclaude\b", r"\bgemini\b"],
    "RAG":              [r"\brag\b", r"\bretrieval[\s-]augment\b", r"\bvector\s*store\b"],
    "Data Engineering": [r"\bspark\b", r"\bairflow\b", r"\betl\b", r"\bdata\s*pipeline\b", r"\bkafka\b"],
    "SQL":              [r"\bsql\b", r"\bpostgres\b", r"\bmysql\b", r"\bsqlite\b", r"\bjoin\b"],
    "AWS":              [r"\baws\b", r"\bs3\b", r"\bec2\b", r"\blambda\b", r"\bdynamodb\b"],
    "Docker":           [r"\bdocker\b", r"\bcontainer\b", r"\bkubernetes\b", r"\bk8s\b"],
    "API":              [r"\brest\s*api\b", r"\bgraphql\b", r"\bwebhook\b", r"\bendpoint\b"],
    "AI":               [r"\bartificial\s*intelligence\b", r"\bdeep\s*learning\b", r"\bneural\s*net\b"],
    "FastAPI":          [r"\bfastapi\b"],
    "Embeddings":       [r"\bembedding\b", r"\bvector\b", r"\bsemantic\s*search\b"],
}

# Common stopwords for keyword deduplication
STOPWORDS = {
    "a", "an", "the", "is", "it", "in", "on", "at", "to", "for", "of",
    "and", "or", "but", "not", "with", "this", "that", "was", "are",
    "be", "been", "have", "has", "do", "does", "did", "can", "could",
    "would", "should", "will", "my", "your", "me", "we", "you", "i",
    "he", "she", "they", "what", "how", "why", "when", "where", "who",
    "which", "about", "also", "so", "if", "then", "just", "very",
    "really", "some", "any", "make", "like", "use", "get", "give",
    "know", "see", "help", "want", "need", "its", "our", "their",
}


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #

def process_message(message: str) -> dict:
    """
    Full NLP pipeline for a user message.

    Returns:
        {
            "cleaned_text": str,
            "intent": str,
            "topics": list[str],
            "is_empty": bool,
        }
    """
    cleaned = _normalize(message)

    if not cleaned:
        return {"cleaned_text": "", "intent": "unknown", "topics": [], "is_empty": True}

    intent = _detect_intent(cleaned)
    topics = _extract_topics(cleaned)

    logger.info("NLP → intent=%s  topics=%s", intent, topics)

    return {
        "cleaned_text": cleaned,
        "intent": intent,
        "topics": topics,
        "is_empty": False,
    }


# --------------------------------------------------------------------------- #
# Private helpers
# --------------------------------------------------------------------------- #

def _normalize(text: str) -> str:
    """Strip and collapse whitespace."""
    text = text.strip()
    text = re.sub(r"[ \t]+", " ", text)          # collapse spaces/tabs
    text = re.sub(r"\n{3,}", "\n\n", text)        # max 2 consecutive newlines
    return text


def _detect_intent(text: str) -> str:
    lower = text.lower()
    for intent in INTENT_PRIORITY:
        for pattern in INTENT_PATTERNS.get(intent, []):
            if re.search(pattern, lower, re.IGNORECASE):
                return intent
    return "unknown"


def _extract_topics(text: str) -> list[str]:
    lower = text.lower()
    found: list[str] = []
    for topic, patterns in TOPIC_MAP.items():
        for pattern in patterns:
            if re.search(pattern, lower, re.IGNORECASE):
                found.append(topic)
                break  # one match per topic is enough
    return found
