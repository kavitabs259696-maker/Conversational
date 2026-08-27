"""
app/models/chat_models.py — Pydantic-style dataclasses for request/response validation
"""

from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime, timezone


# --------------------------------------------------------------------------- #
# Request
# --------------------------------------------------------------------------- #

@dataclass
class ChatRequest:
    message: str
    conversation_id: Optional[str] = None

    def validate(self, max_length: int = 8000) -> tuple[bool, str]:
        """Returns (is_valid, error_message)."""
        if not self.message or not self.message.strip():
            return False, "Message cannot be empty."
        if len(self.message) > max_length:
            return False, f"Message is too long. Maximum {max_length} characters."
        return True, ""


# --------------------------------------------------------------------------- #
# Stored message
# --------------------------------------------------------------------------- #

@dataclass
class Message:
    role: str          # "user" | "assistant"
    content: str
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    def to_dict(self) -> dict:
        return {
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp,
        }


# --------------------------------------------------------------------------- #
# Conversation container
# --------------------------------------------------------------------------- #

@dataclass
class Conversation:
    id: str
    title: str = "New Conversation"
    messages: list = field(default_factory=list)
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    updated_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    def add_message(self, role: str, content: str) -> Message:
        msg = Message(role=role, content=content)
        self.messages.append(msg)
        self.updated_at = datetime.now(timezone.utc).isoformat()
        return msg

    def get_history(self, max_turns: int = 20) -> list[dict]:
        """Return last N messages as dicts for Gemini context."""
        return [m.to_dict() for m in self.messages[-max_turns:]]

    def to_dict(self, include_messages: bool = True) -> dict:
        data: dict = {
            "id": self.id,
            "title": self.title,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
        if include_messages:
            data["messages"] = [m.to_dict() for m in self.messages]
        return data
