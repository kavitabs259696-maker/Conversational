"""
routes/chat_routes.py — REST API endpoints for chats and messages
"""

import logging
from flask import Blueprint, request, jsonify, current_app
from services import chat_service

logger = logging.getLogger(__name__)
chat_bp = Blueprint("chats", __name__, url_prefix="/api/chats")


# --------------------------------------------------------------------------- #
# Chat CRUD
# --------------------------------------------------------------------------- #

@chat_bp.route("", methods=["POST"])
def create_chat():
    """POST /api/chats — Create a new chat session."""
    try:
        chat = chat_service.create_chat()
        return jsonify({"success": True, "chat": chat.to_dict()}), 201
    except Exception as exc:
        logger.error("create_chat error: %s", exc, exc_info=True)
        return jsonify({"success": False, "error": "Failed to create chat."}), 500


@chat_bp.route("", methods=["GET"])
def get_chats():
    """GET /api/chats — Return all chats ordered by most recent."""
    try:
        chats = chat_service.get_all_chats()
        return jsonify({"success": True, "chats": [c.to_dict() for c in chats]})
    except Exception as exc:
        logger.error("get_chats error: %s", exc, exc_info=True)
        return jsonify({"success": False, "error": "Failed to load chat history."}), 500


@chat_bp.route("/<int:chat_id>", methods=["GET"])
def get_chat(chat_id):
    """GET /api/chats/<chat_id> — Return a chat with all its messages."""
    try:
        chat = chat_service.get_chat(chat_id)
        if not chat:
            return jsonify({"success": False, "error": "Chat not found."}), 404
        return jsonify({"success": True, "chat": chat.to_dict(include_messages=True)})
    except Exception as exc:
        logger.error("get_chat error: %s", exc, exc_info=True)
        return jsonify({"success": False, "error": "Failed to load chat."}), 500


@chat_bp.route("/<int:chat_id>", methods=["PUT"])
def rename_chat(chat_id):
    """PUT /api/chats/<chat_id> — Rename a chat."""
    data = request.get_json(silent=True) or {}
    new_title = data.get("title", "").strip()

    if not new_title:
        return jsonify({"success": False, "error": "Title cannot be empty."}), 400

    try:
        chat = chat_service.rename_chat(chat_id, new_title)
        if not chat:
            return jsonify({"success": False, "error": "Chat not found."}), 404
        return jsonify({"success": True, "chat": chat.to_dict()})
    except Exception as exc:
        logger.error("rename_chat error: %s", exc, exc_info=True)
        return jsonify({"success": False, "error": "Failed to rename chat."}), 500


@chat_bp.route("/<int:chat_id>", methods=["DELETE"])
def delete_chat(chat_id):
    """DELETE /api/chats/<chat_id> — Delete a chat and all its messages."""
    try:
        deleted = chat_service.delete_chat(chat_id)
        if not deleted:
            return jsonify({"success": False, "error": "Chat not found."}), 404
        return jsonify({"success": True, "message": "Chat deleted successfully."})
    except Exception as exc:
        logger.error("delete_chat error: %s", exc, exc_info=True)
        return jsonify({"success": False, "error": "Failed to delete chat."}), 500


# --------------------------------------------------------------------------- #
# Messages
# --------------------------------------------------------------------------- #

@chat_bp.route("/<int:chat_id>/messages", methods=["POST"])
def send_message(chat_id):
    """POST /api/chats/<chat_id>/messages — Send a message and get AI response."""
    data = request.get_json(silent=True) or {}
    raw_message = data.get("message", "")

    # Validate
    if not raw_message or not raw_message.strip():
        return jsonify({"success": False, "error": "Message cannot be empty."}), 400

    max_length = current_app.config.get("MAX_MESSAGE_LENGTH", 4000)
    if len(raw_message) > max_length:
        return jsonify({
            "success": False,
            "error": f"Message is too long. Maximum {max_length} characters allowed.",
        }), 400

    try:
        max_history = current_app.config.get("MAX_HISTORY_MESSAGES", 20)
        result = chat_service.send_message(chat_id, raw_message, max_history)
        return jsonify({"success": True, **result})

    except ValueError as exc:
        return jsonify({"success": False, "error": str(exc)}), 404

    except RuntimeError as exc:
        # Gemini API errors — safe message to user, full detail in server logs
        return jsonify({
            "success": False,
            "error": "Unable to generate a response right now. Please try again.",
        }), 503

    except Exception as exc:
        logger.error("send_message error: %s", exc, exc_info=True)
        return jsonify({"success": False, "error": "An unexpected error occurred."}), 500
