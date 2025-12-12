"""Transcription service port interface."""

from abc import ABC, abstractmethod
from typing import Optional


class ITranscription(ABC):
    """Interface for transcription service adapters."""

    @abstractmethod
    def transcribe(self, audio_data: bytes, sample_rate: int, channels: int) -> str:
        """
        Transcribe audio data to text.

        Args:
            audio_data: Raw audio bytes
            sample_rate: Sample rate of the audio
            channels: Number of audio channels

        Returns:
            Transcribed text
        """
        pass

    @abstractmethod
    def transcribe_file(self, file_path: str) -> str:
        """
        Transcribe audio from a file.

        Args:
            file_path: Path to audio file

        Returns:
            Transcribed text
        """
        pass

