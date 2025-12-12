"""PyAudio adapter for audio input."""

import pyaudio
import struct
from typing import Iterator, Optional
import logging

from src.ports.audio_input import IAudioInput
from src.config.settings import AudioConfig

logger = logging.getLogger(__name__)


class PyAudioAdapter(IAudioInput):
    """PyAudio implementation of audio input interface."""

    def __init__(self, config: AudioConfig):
        """
        Initialize PyAudio adapter.

        Args:
            config: Audio configuration
        """
        self.config = config
        self.audio = None
        self.stream = None
        self._is_streaming = False

    def start_stream(self) -> None:
        """Start the audio input stream."""
        if self.stream is not None:
            logger.warning("Stream already started")
            return

        try:
            self.audio = pyaudio.PyAudio()
            self.stream = self.audio.open(
                format=pyaudio.paInt16,
                channels=self.config.channels,
                rate=self.config.sample_rate,
                input=True,
                frames_per_buffer=self.config.chunk_size,
            )
            self._is_streaming = True
            logger.info("Audio stream started")
        except Exception as e:
            logger.error(f"Failed to start audio stream: {e}")
            raise

    def stop_stream(self) -> None:
        """Stop the audio input stream."""
        if self.stream is None:
            return

        try:
            self._is_streaming = False
            if self.stream.is_active():
                self.stream.stop_stream()
            self.stream.close()
            self.stream = None

            if self.audio is not None:
                self.audio.terminate()
                self.audio = None

            logger.info("Audio stream stopped")
        except Exception as e:
            logger.error(f"Error stopping audio stream: {e}")

    def read_chunk(self, chunk_size: Optional[int] = None) -> Optional[bytes]:
        """
        Read a chunk of audio data.

        Args:
            chunk_size: Number of frames to read (uses config default if None)

        Returns:
            Audio data bytes or None if stream is closed
        """
        if self.stream is None or not self._is_streaming:
            return None

        try:
            size = chunk_size or self.config.chunk_size
            data = self.stream.read(size, exception_on_overflow=False)
            return data
        except Exception as e:
            logger.error(f"Error reading audio chunk: {e}")
            return None

    def stream_chunks(self, chunk_size: Optional[int] = None) -> Iterator[bytes]:
        """
        Stream audio chunks continuously.

        Args:
            chunk_size: Number of frames per chunk (uses config default if None)

        Yields:
            Audio data chunks
        """
        if self.stream is None:
            raise RuntimeError("Stream not started. Call start_stream() first.")

        size = chunk_size or self.config.chunk_size
        while self._is_streaming:
            chunk = self.read_chunk(size)
            if chunk is None:
                break
            yield chunk

    def get_sample_rate(self) -> int:
        """Get the sample rate of the audio stream."""
        return self.config.sample_rate

    def get_channels(self) -> int:
        """Get the number of audio channels."""
        return self.config.channels

    def __enter__(self):
        """Context manager entry."""
        self.start_stream()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop_stream()

