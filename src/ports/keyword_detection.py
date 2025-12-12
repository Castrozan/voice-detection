"""Keyword detection port interface."""

from abc import ABC, abstractmethod
from typing import Tuple


class IKeywordDetector(ABC):
    """Interface for keyword detection adapters."""

    @abstractmethod
    def detect(self, text: str) -> Tuple[bool, float]:
        """
        Detect if keyword is present in text.

        Args:
            text: Text to analyze

        Returns:
            Tuple of (detected: bool, confidence: float)
        """
        pass

    @abstractmethod
    def get_keyword(self) -> str:
        """
        Get the configured keyword.

        Returns:
            The keyword phrase
        """
        pass

