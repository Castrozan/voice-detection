"""LLM service port interface."""

from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any


class ILLM(ABC):
    """Interface for LLM service adapters."""

    @abstractmethod
    def generate_response(
        self,
        prompt: str,
        context: Optional[List[Dict[str, str]]] = None,
        **kwargs: Any
    ) -> str:
        """
        Generate a response from the LLM.

        Args:
            prompt: User's input prompt
            context: Optional conversation history as list of dicts with 'role' and 'content'
            **kwargs: Additional provider-specific parameters

        Returns:
            LLM response text
        """
        pass

    @abstractmethod
    def stream_response(
        self,
        prompt: str,
        context: Optional[List[Dict[str, str]]] = None,
        **kwargs: Any
    ) -> Any:
        """
        Stream response from the LLM.

        Args:
            prompt: User's input prompt
            context: Optional conversation history
            **kwargs: Additional provider-specific parameters

        Yields:
            Response chunks
        """
        pass

