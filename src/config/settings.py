"""
config/settings.py — Application settings loaded from environment variables.

Uses python-dotenv to load .env file. All settings have sensible defaults
so the app works out-of-the-box without any configuration.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root (two levels above this file)
_ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(_ROOT / ".env")


class Settings:
    """Central configuration object. Read once at startup."""

    # Run without any external APIs
    mock_mode: bool = os.getenv("MOCK_MODE", "true").lower() == "true"

    # Logging
    log_level: str = os.getenv("LOG_LEVEL", "INFO").upper()

    # UI
    app_title: str = os.getenv("APP_TITLE", "Travel Planner AI")

    # Agent retry logic
    max_retries: int = int(os.getenv("MAX_RETRIES", "3"))

    # Optional LLM keys (unused in mock mode)
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    google_api_key: str | None = os.getenv("GOOGLE_API_KEY")
    anthropic_api_key: str | None = os.getenv("ANTHROPIC_API_KEY")

    # Optional real travel API keys (unused in mock mode)
    amadeus_api_key: str | None = os.getenv("AMADEUS_API_KEY")
    amadeus_api_secret: str | None = os.getenv("AMADEUS_API_SECRET")
    hotels_api_key: str | None = os.getenv("HOTELS_API_KEY")


# Singleton — import this everywhere
settings = Settings()
