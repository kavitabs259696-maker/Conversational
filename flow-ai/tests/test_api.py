"""
tests/test_api.py — Flow AI Backend Tests

Run with:  python -m pytest tests/ -v
Gemini API calls are mocked so no API credits are consumed.
"""

import json
import pytest
from unittest.mock import patch

import sys
import os

# Add the project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from extensions import db as _db


# --------------------------------------------------------------------------- #
# Fixtures
# --------------------------------------------------------------------------- #

@pytest.fixture(scope="session")
def app():
    """Create application with in-memory SQLite for testing."""
    flask_app = create_app("testing")
    yield flask_app


@pytest.fixture(scope="session")
def client(app):
    """Test client."""
    return app.test_client()


@pytest.fixture(autouse=True)
def clean_db(app):
    """Wipe tables before each test to ensure isolation."""
    with app.app_context():
        _db.drop_all()
        _db.create_all()
    yield


# --------------------------------------------------------------------------- #
# 1. Health endpoint
# --------------------------------------------------------------------------- #

def test_health(client):
    res = client.get("/api/health")
    data = res.get_json()
    assert res.status_code == 200
    assert data["status"] == "ok"
    assert "Flow AI" in data["service"]


def test_frontend_is_served(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"Flow AI" in res.data


def test_default_database_path_is_rooted_at_app_directory():
    flask_app = create_app("development")
    with flask_app.app_context():
        database_path = flask_app.extensions["sqlalchemy"].engines[None].url.database
    expected_path = os.path.abspath(os.path.join(flask_app.root_path, "database", "flow_ai.db"))
    assert os.path.normcase(database_path) == os.path.normcase(expected_path.replace(os.sep, "/"))


def test_chat_health_is_not_a_duplicate_endpoint(client):
    res = client.get("/api/chats/health")
    assert res.status_code == 404


# --------------------------------------------------------------------------- #
# 2. Create chat
# --------------------------------------------------------------------------- #

def test_create_chat(client):
    res = client.post("/api/chats")
    data = res.get_json()
    assert res.status_code == 201
    assert data["success"] is True
    assert "id" in data["chat"]
    assert data["chat"]["title"] == "New Conversation"


# --------------------------------------------------------------------------- #
# 3. List chats
# --------------------------------------------------------------------------- #

def test_list_chats_empty(client):
    res = client.get("/api/chats")
    data = res.get_json()
    assert res.status_code == 200
    assert data["success"] is True
    assert data["chats"] == []


def test_list_chats_with_data(client):
    client.post("/api/chats")
    client.post("/api/chats")
    res  = client.get("/api/chats")
    data = res.get_json()
    assert data["success"] is True
    assert len(data["chats"]) == 2


# --------------------------------------------------------------------------- #
# 4. Load a chat
# --------------------------------------------------------------------------- #

def test_load_chat(client):
    create_res = client.post("/api/chats")
    chat_id    = create_res.get_json()["chat"]["id"]

    res  = client.get(f"/api/chats/{chat_id}")
    data = res.get_json()
    assert res.status_code == 200
    assert data["success"] is True
    assert data["chat"]["id"] == chat_id
    assert data["chat"]["messages"] == []


def test_load_nonexistent_chat(client):
    res  = client.get("/api/chats/99999")
    data = res.get_json()
    assert res.status_code == 404
    assert data["success"] is False


# --------------------------------------------------------------------------- #
# 5. Rename chat
# --------------------------------------------------------------------------- #

def test_rename_chat(client):
    create_res = client.post("/api/chats")
    chat_id    = create_res.get_json()["chat"]["id"]

    res  = client.put(
        f"/api/chats/{chat_id}",
        data=json.dumps({"title": "My Python Chat"}),
        content_type="application/json",
    )
    data = res.get_json()
    assert res.status_code == 200
    assert data["success"] is True
    assert data["chat"]["title"] == "My Python Chat"


def test_rename_chat_empty_title(client):
    create_res = client.post("/api/chats")
    chat_id    = create_res.get_json()["chat"]["id"]

    res  = client.put(
        f"/api/chats/{chat_id}",
        data=json.dumps({"title": ""}),
        content_type="application/json",
    )
    assert res.status_code == 400


# --------------------------------------------------------------------------- #
# 6. Delete chat
# --------------------------------------------------------------------------- #

def test_delete_chat(client):
    create_res = client.post("/api/chats")
    chat_id    = create_res.get_json()["chat"]["id"]

    del_res  = client.delete(f"/api/chats/{chat_id}")
    del_data = del_res.get_json()
    assert del_res.status_code == 200
    assert del_data["success"] is True

    # Verify it's gone
    get_res = client.get(f"/api/chats/{chat_id}")
    assert get_res.status_code == 404


def test_delete_nonexistent_chat(client):
    res = client.delete("/api/chats/99999")
    assert res.status_code == 404


# --------------------------------------------------------------------------- #
# 7. Empty message validation
# --------------------------------------------------------------------------- #

def test_send_empty_message(client):
    create_res = client.post("/api/chats")
    chat_id    = create_res.get_json()["chat"]["id"]

    res  = client.post(
        f"/api/chats/{chat_id}/messages",
        data=json.dumps({"message": ""}),
        content_type="application/json",
    )
    data = res.get_json()
    assert res.status_code == 400
    assert data["success"] is False


def test_send_whitespace_message(client):
    create_res = client.post("/api/chats")
    chat_id    = create_res.get_json()["chat"]["id"]

    res  = client.post(
        f"/api/chats/{chat_id}/messages",
        data=json.dumps({"message": "   "}),
        content_type="application/json",
    )
    assert res.status_code == 400


# --------------------------------------------------------------------------- #
# 8. Invalid chat ID
# --------------------------------------------------------------------------- #

def test_send_message_invalid_chat(client):
    res  = client.post(
        "/api/chats/99999/messages",
        data=json.dumps({"message": "Hello"}),
        content_type="application/json",
    )
    data = res.get_json()
    assert res.status_code == 404
    assert data["success"] is False


# --------------------------------------------------------------------------- #
# 9. Gemini API error handling (mocked)
# --------------------------------------------------------------------------- #

def test_gemini_api_error_handled(client):
    """Simulate Gemini raising an error — API should return 503, not 500."""
    create_res = client.post("/api/chats")
    chat_id    = create_res.get_json()["chat"]["id"]

    with patch(
        "services.gemini_service.generate_response",
        side_effect=RuntimeError("Simulated Gemini failure"),
    ):
        res  = client.post(
            f"/api/chats/{chat_id}/messages",
            data=json.dumps({"message": "Hello"}),
            content_type="application/json",
        )
        data = res.get_json()
        assert res.status_code == 503
        assert data["success"] is False
        # Error message should be user-friendly, not expose internals
        assert "Simulated Gemini failure" not in data["error"]


# --------------------------------------------------------------------------- #
# 10. Full send message (mocked Gemini)
# --------------------------------------------------------------------------- #

def test_send_message_success(client):
    """Happy path — Gemini mocked to return a predictable response."""
    create_res = client.post("/api/chats")
    chat_id    = create_res.get_json()["chat"]["id"]

    mock_response = "Hello! I am Flow AI. How can I help you today?"

    with patch("services.gemini_service.generate_response", return_value=mock_response), \
         patch("services.gemini_service.generate_title", return_value="Greeting Chat"):

        res  = client.post(
            f"/api/chats/{chat_id}/messages",
            data=json.dumps({"message": "Hi there!"}),
            content_type="application/json",
        )
        data = res.get_json()

        assert res.status_code == 200
        assert data["success"] is True
        assert data["assistant_message"]["content"] == mock_response
        assert data["user_message"]["role"] == "user"
        assert data["assistant_message"]["role"] == "assistant"
