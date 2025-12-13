"""Factory for creating LLM adapters."""

import logging

from src.ports.llm import ILLM
from src.config.settings import Settings

logger = logging.getLogger(__name__)


def create_llm(settings: Settings) -> ILLM:
    """
    Create an LLM adapter based on settings.

    Args:
        settings: Application settings

    Returns:
        LLM adapter implementing ILLM

    Raises:
        ValueError: If the provider is not supported
        RuntimeError: If adapter initialization fails
    """
    provider = (settings.llm.provider or "ollama").lower()

    if provider == "ollama":
        try:
            from src.adapters.llm.ollama_adapter import OllamaAdapter
            adapter = OllamaAdapter(settings.llm)
            logger.info(f"LLM Provider: Ollama ({settings.llm.model})")
            return adapter
        except ImportError as e:
            logger.error(f"Failed to import Ollama adapter: {e}")
            raise RuntimeError(f"LLM adapter not available: {e}")
        except Exception as e:
            logger.error(f"Failed to initialize Ollama adapter: {e}")
            raise
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")

