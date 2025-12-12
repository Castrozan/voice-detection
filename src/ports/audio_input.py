"""Audio input port interface."""

from abc import ABC, abstractmethod
from typing import Iterator, Optional


class IAudioInput(ABC):
    """Interface for audio input adapters."""

    @abstractmethod
    def start_stream(self) -> None:
        """Start the audio input stream."""
        pass

    @abstractmethod
    def stop_stream(self) -> None:
        """Stop the audio input stream."""
        pass

    @abstractmethod
    def read_chunk(self, chunk_size: int) -> Optional[bytes]:
        """
        Read a chunk of audio data.

        Args:
            chunk_size: Number of frames to read

        Returns:
            Audio data bytes or None if stream is closed
        """
        pass

    @abstractmethod
    def stream_chunks(self, chunk_size: int) -> Iterator[bytes]:
        """
        Stream audio chunks continuously.

        Args:
            chunk_size: Number of frames per chunk

        Yields:
            Audio data chunks
        """
        pass

    @abstractmethod
    def get_sample_rate(self) -> int:
        """Get the sample rate of the audio stream."""
        pass

    @abstractmethod
    def get_channels(self) -> int:
        """Get the number of audio channels."""
        pass

