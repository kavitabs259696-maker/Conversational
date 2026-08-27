"""
config.py — Flow AI Flask Configuration
"""

import os
from dotenv import load_dotenv

# Load variables from .env file
load_dotenv()


class Config:
    """Base configuration."""

    # Flask
    SECRET_KEY = os.getenv("SECRET_KEY", "flow-ai-default-secret-key-change-in-production")
    DEBUG = False
    TESTING = False

    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", "sqlite:///database/flow_ai.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Gemini
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")

    # Frontend/CORS
    FRONTEND_ORIGINS = os.getenv("FRONTEND_ORIGINS", "*")

    # Limits
    MAX_MESSAGE_LENGTH = 4000       # Max chars per user message
    MAX_HISTORY_MESSAGES = 20       # Max messages sent to Gemini for context
    TITLE_MAX_FALLBACK_CHARS = 50   # Chars used when title generation fails


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    GEMINI_API_KEY = "test-api-key"
    FRONTEND_ORIGINS = "*"


config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
