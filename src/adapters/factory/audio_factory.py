"""Factory for creating audio input adapters."""

import logging

from src.ports.audio_input import IAudioInput
from src.config.settings import Settings

logger = logging.getLogger(__name__)


def create_audio_input(settings: Settings) -> IAudioInput:
    """
    Create an audio input adapter based on settings.

    Args:
        settings: Application settings

    Returns:
        Audio input adapter implementing IAudioInput

    Raises:
        ValueError: If the provider is not supported
        RuntimeError: If adapter initialization fails
    """
    # Currently only PyAudio is supported
    # In the future, this could check settings.audio.provider
    try:
        from src.adapters.audio.pyaudio_adapter import PyAudioAdapter
        adapter = PyAudioAdapter(settings.audio)
        logger.info("Audio Input Provider: PyAudio")
        return adapter
    except ImportError as e:
        logger.error(f"Failed to import PyAudio adapter: {e}")
        raise RuntimeError(f"Audio input adapter not available: {e}")
    except Exception as e:
        logger.error(f"Failed to initialize audio input adapter: {e}")
        raise

