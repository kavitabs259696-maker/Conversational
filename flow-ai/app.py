"""
app.py — Flow AI Flask Application Entry Point
"""

import os
import logging
from flask import Flask, jsonify

from config import config_map
from extensions import db, cors
from routes.chat_routes import chat_bp

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def create_app(env: str = None) -> Flask:
    """Application factory."""
    app = Flask(__name__, static_folder="frontend", static_url_path="")

    # Determine environment
    env = env or os.getenv("FLASK_ENV", "development")
    cfg = config_map.get(env, config_map["development"])
    app.config.from_object(cfg)

    # Validate Gemini API key early (warn, not crash — allows tests to skip)
    if not app.config.get("GEMINI_API_KEY") and not app.config.get("TESTING"):
        logger.warning(
            "GEMINI_API_KEY is not set. Chat functionality will not work. "
            "Set it in your .env file."
        )

    # Ensure database directory exists
    db_uri: str = app.config["SQLALCHEMY_DATABASE_URI"]
    if db_uri.startswith("sqlite:///") and db_uri != "sqlite:///:memory:":
        # Resolve relative paths from the project root, not Flask's instance path.
        db_path = db_uri[len("sqlite:///"):]
        if not os.path.isabs(db_path):
            db_path = os.path.join(app.root_path, db_path)
        db_path = os.path.abspath(db_path)
        db_dir = os.path.dirname(db_path)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)
        app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + db_path.replace(os.sep, "/")

    # Init extensions
    db.init_app(app)
    configured_origins = app.config.get("FRONTEND_ORIGINS", "*")
    origins = (
        "*"
        if configured_origins == "*"
        else [origin.strip() for origin in configured_origins.split(",") if origin.strip()]
    )
    cors.init_app(app, resources={r"/api/*": {"origins": origins}})

    # Register blueprints
    app.register_blueprint(chat_bp)

    # Health endpoint at top level
    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok", "service": "Flow AI Backend"})

    @app.route("/", methods=["GET"])
    def frontend():
        return app.send_static_file("index.html")

    # Global 404
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"success": False, "error": "Endpoint not found."}), 404

    # Global 405
    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"success": False, "error": "Method not allowed."}), 405

    # Global 500
    @app.errorhandler(500)
    def internal_error(e):
        logger.error("Internal server error: %s", e)
        return jsonify({"success": False, "error": "Internal server error."}), 500

    # Create database tables
    with app.app_context():
        db.create_all()
        logger.info("Database tables created/verified.")

    return app


# --------------------------------------------------------------------------- #
# Run directly
# --------------------------------------------------------------------------- #
if __name__ == "__main__":
    flask_app = create_app()
    port = int(os.getenv("PORT", 5000))
    logger.info("Starting Flow AI backend on http://127.0.0.1:%d", port)
    flask_app.run(host="0.0.0.0", port=port, debug=flask_app.config.get("DEBUG", True))
