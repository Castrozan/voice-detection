"""Text-to-speech port interface."""

from abc import ABC, abstractmethod


class ITTS(ABC):
    """Interface for text-to-speech adapters."""

    @abstractmethod
    def speak(self, text: str) -> None:
        """
        Convert text to speech and play it.

        Args:
            text: Text to speak
        """
        pass

    @abstractmethod
    def stop(self) -> None:
        """Stop any ongoing speech playback."""
        pass

    @abstractmethod
    def is_speaking(self) -> bool:
        """
        Check if TTS is currently speaking.

        Returns:
            True if speaking, False otherwise
        """
        pass

