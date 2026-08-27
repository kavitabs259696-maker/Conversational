"""
app/__init__.py — ConversaAI application factory
"""

import os
import logging
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s: %(message)s",
)


def create_app() -> Flask:
    app = Flask(
        __name__,
        static_folder="../frontend",
        static_url_path="",
    )

    # ── Config ─────────────────────────────────────────────────────────────
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "conversa-ai-dev-secret")
    app.config["GEMINI_API_KEY"] = os.getenv("GEMINI_API_KEY", "")
    app.config["MAX_MESSAGE_LENGTH"] = int(os.getenv("MAX_MESSAGE_LENGTH", 8000))
    app.config["MAX_HISTORY_TURNS"] = int(os.getenv("MAX_HISTORY_TURNS", 20))
    app.config["FLASK_ENV"] = os.getenv("FLASK_ENV", "development")

    if not app.config["GEMINI_API_KEY"]:
        logging.warning(
            "⚠  GEMINI_API_KEY is not set. Chat will not work until you set it in .env"
        )

    # ── CORS ───────────────────────────────────────────────────────────────
    CORS(
        app,
        resources={r"/api/*": {"origins": "*"}},
        supports_credentials=True,
    )

    # ── Blueprints ──────────────────────────────────────────────────────────
    from app.routes.chat import chat_bp
    from app.routes.health import health_bp

    app.register_blueprint(chat_bp)
    app.register_blueprint(health_bp)

    # ── Serve frontend ──────────────────────────────────────────────────────
    @app.route("/")
    def index():
        return app.send_static_file("index.html")

    # ── Global error handlers ───────────────────────────────────────────────
    from flask import jsonify

    @app.errorhandler(404)
    def not_found(_):
        return jsonify({"error": "Not found"}), 404

    @app.errorhandler(405)
    def method_not_allowed(_):
        return jsonify({"error": "Method not allowed"}), 405

    @app.errorhandler(500)
    def internal_error(e):
        logging.error("Internal server error: %s", e)
        return jsonify({"error": "Internal server error"}), 500

    return app
