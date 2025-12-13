"""Factory for creating transcription adapters."""

import logging

from src.ports.transcription import ITranscription
from src.config.settings import Settings

logger = logging.getLogger(__name__)


def create_transcription(settings: Settings) -> ITranscription:
    """
    Create a transcription adapter based on settings.

    Args:
        settings: Application settings

    Returns:
        Transcription adapter implementing ITranscription

    Raises:
        ValueError: If the provider is not supported
        RuntimeError: If adapter initialization fails
    """
    provider = (settings.transcription.provider or "whisper").lower()

    if provider == "whisper":
        try:
            from src.adapters.transcription.whisper_adapter import WhisperAdapter
            adapter = WhisperAdapter(settings.transcription)
            logger.info(f"Transcription Provider: Whisper ({settings.transcription.model})")
            return adapter
        except ImportError as e:
            logger.error(f"Failed to import Whisper adapter: {e}")
            raise RuntimeError(f"Transcription adapter not available: {e}")
        except Exception as e:
            logger.error(f"Failed to initialize Whisper adapter: {e}")
            raise
    else:
        raise ValueError(f"Unsupported transcription provider: {provider}")

