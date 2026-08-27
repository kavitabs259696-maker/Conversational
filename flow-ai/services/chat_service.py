"""
services/chat_service.py — Business logic for creating, loading, and updating chats
"""

import logging
from datetime import datetime, timezone

from extensions import db
from models.chat import Chat
from models.message import Message
from services import gemini_service, nlp_service

logger = logging.getLogger(__name__)


# --------------------------------------------------------------------------- #
# Chat CRUD
# --------------------------------------------------------------------------- #

def create_chat() -> Chat:
    """Create a new empty chat and persist it."""
    chat = Chat(title="New Conversation")
    db.session.add(chat)
    db.session.commit()
    return chat


def get_all_chats() -> list[Chat]:
    """Return all chats ordered by latest activity (most recent first)."""
    return Chat.query.order_by(Chat.updated_at.desc()).all()


def get_chat(chat_id: int) -> Chat | None:
    """Return a single chat with all its messages, or None."""
    return Chat.query.get(chat_id)


def rename_chat(chat_id: int, new_title: str) -> Chat | None:
    """Update the title of a chat. Returns the chat or None if not found."""
    chat = Chat.query.get(chat_id)
    if not chat:
        return None
    chat.title = new_title.strip()[:200]
    chat.updated_at = datetime.now(timezone.utc)
    db.session.commit()
    return chat


def delete_chat(chat_id: int) -> bool:
    """Delete a chat and all associated messages. Returns True on success."""
    chat = Chat.query.get(chat_id)
    if not chat:
        return False
    db.session.delete(chat)
    db.session.commit()
    return True


# --------------------------------------------------------------------------- #
# Messaging
# --------------------------------------------------------------------------- #

def send_message(chat_id: int, raw_message: str, max_history: int = 20) -> dict:
    """
    Full message pipeline:
        raw input → NLP clean → load history → Gemini → save → return

    Args:
        chat_id:     ID of the chat session.
        raw_message: The unprocessed user message string.
        max_history: Maximum number of past messages sent to Gemini.

    Returns:
        dict with keys 'user_message' and 'assistant_message'.

    Raises:
        ValueError:  If the chat doesn't exist or message is empty.
        RuntimeError: On Gemini API failure.
    """
    # 1. Validate chat
    chat = Chat.query.get(chat_id)
    if not chat:
        raise ValueError(f"Chat {chat_id} not found.")

    # 2. NLP preprocessing
    nlp_result = nlp_service.process_message(raw_message)
    if nlp_result["is_empty"]:
        raise ValueError("Message cannot be empty.")

    cleaned_text = nlp_result["cleaned_text"]

    # 3. Load conversation history for context
    all_messages = (
        Message.query
        .filter_by(chat_id=chat_id)
        .order_by(Message.created_at.asc())
        .all()
    )

    # Limit to the last N messages to stay within context limits
    history_for_gemini = [
        {"role": m.role, "content": m.content}
        for m in all_messages[-max_history:]
    ]

    # 4. Call Gemini
    ai_response = gemini_service.generate_response(cleaned_text, history_for_gemini)

    # 5. Auto-generate title on first message
    is_first_message = len(all_messages) == 0
    if is_first_message:
        try:
            title = gemini_service.generate_title(cleaned_text)
            chat.title = title
        except Exception as exc:
            logger.warning("Title generation failed: %s", exc)
            # Fallback handled inside generate_title, but safety net here too
            chat.title = cleaned_text[:50]

    # 6. Persist user message
    user_msg = Message(chat_id=chat_id, role="user", content=cleaned_text)
    db.session.add(user_msg)

    # 7. Persist AI response
    ai_msg = Message(chat_id=chat_id, role="assistant", content=ai_response)
    db.session.add(ai_msg)

    # 8. Update chat timestamp
    chat.updated_at = datetime.now(timezone.utc)
    db.session.commit()

    return {
        "user_message": user_msg.to_dict(),
        "assistant_message": ai_msg.to_dict(),
    }
