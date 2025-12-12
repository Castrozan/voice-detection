"""Ollama adapter for LLM service."""

import logging
from typing import Optional, List, Dict, Any
import requests

from src.ports.llm import ILLM
from src.config.settings import LLMConfig

logger = logging.getLogger(__name__)


class OllamaAdapter(ILLM):
    """Ollama implementation of LLM interface."""

    def __init__(self, config: LLMConfig):
        """
        Initialize Ollama adapter.

        Args:
            config: LLM configuration
        """
        self.config = config
        self.base_url = config.base_url.rstrip('/')
        self.model = config.model
        self.conversation_history: List[Dict[str, str]] = []

    def _build_messages(
        self, prompt: str, context: Optional[List[Dict[str, str]]] = None
    ) -> List[Dict[str, str]]:
        """
        Build message list for API request.

        Args:
            prompt: User's input prompt
            context: Optional conversation history

        Returns:
            List of message dictionaries
        """
        messages = []

        # Add system prompt if configured
        if self.config.system_prompt:
            messages.append({
                "role": "system",
                "content": self.config.system_prompt
            })

        # Add conversation history
        if context:
            messages.extend(context)
        elif self.conversation_history:
            messages.extend(self.conversation_history)

        # Add current user prompt
        messages.append({
            "role": "user",
            "content": prompt
        })

        return messages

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
        try:
            messages = self._build_messages(prompt, context)

            # Prepare request payload
            payload = {
                "model": self.model,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": kwargs.get("temperature", self.config.temperature),
                }
            }

            if self.config.max_tokens:
                payload["options"]["num_predict"] = self.config.max_tokens

            # Merge any additional options from kwargs
            if "options" in kwargs:
                payload["options"].update(kwargs["options"])

            # Make API request
            url = f"{self.base_url}/api/chat"
            logger.debug(f"Sending request to Ollama: {url}")
            response = requests.post(url, json=payload, timeout=60)

            response.raise_for_status()
            result = response.json()

            # Extract response text
            response_text = result.get("message", {}).get("content", "").strip()

            # Update conversation history
            if context is None:  # Only update if using internal history
                self.conversation_history.append({"role": "user", "content": prompt})
                self.conversation_history.append({"role": "assistant", "content": response_text})

            logger.debug(f"Ollama response: {response_text[:100]}...")
            return response_text

        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama API request failed: {e}")
            raise RuntimeError(f"Failed to get LLM response: {e}")
        except Exception as e:
            logger.error(f"Unexpected error in Ollama adapter: {e}")
            raise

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
        try:
            messages = self._build_messages(prompt, context)

            payload = {
                "model": self.model,
                "messages": messages,
                "stream": True,
                "options": {
                    "temperature": kwargs.get("temperature", self.config.temperature),
                }
            }

            if self.config.max_tokens:
                payload["options"]["num_predict"] = self.config.max_tokens

            if "options" in kwargs:
                payload["options"].update(kwargs["options"])

            url = f"{self.base_url}/api/chat"
            response = requests.post(url, json=payload, stream=True, timeout=60)

            response.raise_for_status()

            full_response = ""
            for line in response.iter_lines():
                if line:
                    try:
                        import json
                        chunk_data = json.loads(line)
                        content = chunk_data.get("message", {}).get("content", "")
                        if content:
                            full_response += content
                            yield content
                    except json.JSONDecodeError:
                        continue

            # Update conversation history
            if context is None:
                self.conversation_history.append({"role": "user", "content": prompt})
                self.conversation_history.append({"role": "assistant", "content": full_response})

        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama streaming request failed: {e}")
            raise RuntimeError(f"Failed to stream LLM response: {e}")
        except Exception as e:
            logger.error(f"Unexpected error in Ollama streaming: {e}")
            raise

    def clear_history(self) -> None:
        """Clear conversation history."""
        self.conversation_history.clear()
        logger.debug("Conversation history cleared")

    def get_history(self) -> List[Dict[str, str]]:
        """
        Get current conversation history.

        Returns:
            List of conversation messages
        """
        return self.conversation_history.copy()

