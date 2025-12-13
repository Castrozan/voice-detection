"""Factory for creating TTS adapters."""

import logging
from dataclasses import replace

from src.ports.tts import ITTS
from src.config.settings import Settings

logger = logging.getLogger(__name__)


def create_tts(settings: Settings) -> ITTS:
    """
    Create a TTS adapter based on settings with fallback logic.

    Args:
        settings: Application settings

    Returns:
        TTS adapter implementing ITTS

    Raises:
        RuntimeError: If no TTS adapter can be initialized
    """
    provider = (settings.tts.provider or "piper").lower()

    # Try Piper TTS first if requested
    if provider == "piper":
        try:
            from src.adapters.tts.piper_adapter import PiperAdapter
            adapter = PiperAdapter(settings.tts)
            logger.info("TTS Provider: Piper (local model)")
            return adapter
        except Exception as e:
            logger.error(f"Failed to initialize Piper TTS: {e}", exc_info=True)
            logger.warning("Falling back to pyttsx3")
            # Fallback to pyttsx3
            try:
                from src.adapters.tts.tts_adapter import TTSAdapter
                # Create a copy of settings with pyttsx3 provider
                fallback_config = replace(settings.tts, provider="pyttsx3")
                adapter = TTSAdapter(fallback_config)
                logger.info("TTS Provider: pyttsx3 (fallback)")
                return adapter
            except Exception as fallback_error:
                logger.error(f"Failed to initialize fallback TTS adapter: {fallback_error}", exc_info=True)
                raise RuntimeError(f"TTS adapter initialization failed: {fallback_error}")
    else:
        # Use TTSAdapter for other providers (pyttsx3, gtts, etc.)
        try:
            from src.adapters.tts.tts_adapter import TTSAdapter
            adapter = TTSAdapter(settings.tts)
            logger.info(f"TTS Provider: {settings.tts.provider}")
            return adapter
        except ImportError as e:
            logger.error(f"Failed to import TTS adapter: {e}")
            raise RuntimeError(f"TTS adapter not available: {e}")
        except Exception as e:
            logger.error(f"Failed to initialize TTS adapter: {e}")
            raise

