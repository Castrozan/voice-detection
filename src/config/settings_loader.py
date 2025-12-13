"""Settings loader for application configuration."""

import logging

from src.config.settings import Settings

logger = logging.getLogger(__name__)


def load_settings() -> Settings:
    """
    Load application settings from environment with fallback to defaults.

    Attempts to load settings from environment variables. If loading fails,
    falls back to default settings.

    Returns:
        Settings instance loaded from environment or defaults
    """
    try:
        return Settings.from_env()
    except Exception:
        return Settings.default()


def log_startup_info(settings: Settings) -> None:
    """
    Log application startup information based on settings.

    Args:
        settings: Application settings
    """
    logger.info("Starting Voice Detection System")
    logger.info(f"Keyword: {settings.keyword.keyword}")
    logger.info(f"LLM Provider: {settings.llm.provider} ({settings.llm.model})")
    logger.info(f"Transcription Provider: {settings.transcription.provider} ({settings.transcription.model})")

