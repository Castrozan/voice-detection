"""Simple keyword detection adapter using pattern matching."""

import logging
import re
from typing import Tuple

from src.ports.keyword_detection import IKeywordDetector
from src.config.settings import KeywordConfig

logger = logging.getLogger(__name__)


class SimpleKeywordAdapter(IKeywordDetector):
    """Simple text-based keyword detection using pattern matching."""

    def __init__(self, config: KeywordConfig):
        """
        Initialize keyword detector.

        Args:
            config: Keyword configuration
        """
        self.config = config
        self._compile_pattern()

    def _compile_pattern(self) -> None:
        """Compile the keyword pattern for matching."""
        keyword = self.config.keyword
        if not self.config.case_sensitive:
            keyword = keyword.lower()

        # Escape special regex characters and create pattern
        escaped_keyword = re.escape(keyword)
        # Allow for slight variations (optional spaces, word boundaries)
        pattern = rf"\b{escaped_keyword}\b"
        flags = 0 if self.config.case_sensitive else re.IGNORECASE
        self.pattern = re.compile(pattern, flags)

    def detect(self, text: str) -> Tuple[bool, float]:
        """
        Detect if keyword is present in text.

        Args:
            text: Text to analyze

        Returns:
            Tuple of (detected: bool, confidence: float)
        """
        if not text:
            return False, 0.0

        # Normalize text if case insensitive
        search_text = text if self.config.case_sensitive else text.lower()

        # Find all matches
        matches = self.pattern.findall(search_text)
        if matches:
            # Calculate confidence based on number of matches and text length
            # More matches = higher confidence, but normalize by text length
            match_count = len(matches)
            confidence = min(1.0, match_count * 0.5 + 0.5)  # At least 0.5, up to 1.0
            logger.debug(f"Keyword '{self.config.keyword}' detected with confidence {confidence}")
            return True, confidence

        return False, 0.0

    def get_keyword(self) -> str:
        """
        Get the configured keyword.

        Returns:
            The keyword phrase
        """
        return self.config.keyword

