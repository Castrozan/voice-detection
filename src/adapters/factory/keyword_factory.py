"""Factory for creating keyword detector adapters."""

import logging

from src.ports.keyword_detection import IKeywordDetector
from src.config.settings import Settings

logger = logging.getLogger(__name__)


def create_keyword_detector(settings: Settings) -> IKeywordDetector:
    """
    Create a keyword detector adapter based on settings.

    Args:
        settings: Application settings

    Returns:
        Keyword detector adapter implementing IKeywordDetector

    Raises:
        ValueError: If the provider is not supported
        RuntimeError: If adapter initialization fails
    """
    # Currently only SimpleKeywordAdapter is supported
    # In the future, this could check settings.keyword.provider
    try:
        from src.adapters.keyword.simple_keyword_adapter import SimpleKeywordAdapter
        adapter = SimpleKeywordAdapter(settings.keyword)
        logger.info(f"Keyword Detector: Simple (keyword: '{settings.keyword.keyword}')")
        return adapter
    except ImportError as e:
        logger.error(f"Failed to import keyword detector adapter: {e}")
        raise RuntimeError(f"Keyword detector adapter not available: {e}")
    except Exception as e:
        logger.error(f"Failed to initialize keyword detector adapter: {e}")
        raise

