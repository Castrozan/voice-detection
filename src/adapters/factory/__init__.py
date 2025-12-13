"""Adapter factory module.

This module provides factory functions for creating adapter instances.
Each adapter type has its own factory module for better separation of concerns.
"""

from src.adapters.factory.audio_factory import create_audio_input
from src.adapters.factory.transcription_factory import create_transcription
from src.adapters.factory.llm_factory import create_llm
from src.adapters.factory.tts_factory import create_tts
from src.adapters.factory.keyword_factory import create_keyword_detector

__all__ = [
    "create_audio_input",
    "create_transcription",
    "create_llm",
    "create_tts",
    "create_keyword_detector",
]

