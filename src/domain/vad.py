"""Voice Activity Detection domain logic."""

import audioop
import time
import logging
from typing import Iterator, Optional
from collections import deque

from src.ports.audio_input import IAudioInput
from src.config.settings import VADConfig

logger = logging.getLogger(__name__)


class VoiceActivityDetector:
    """Voice Activity Detection using energy-based VAD."""

    def __init__(self, config: VADConfig):
        """
        Initialize VAD.

        Args:
            config: VAD configuration
        """
        self.config = config
        self.last_sound_time: Optional[float] = None
        self.is_speaking = False

    def detect_activity(self, audio_chunk: bytes) -> bool:
        """
        Detect if audio chunk contains voice activity.

        Args:
            audio_chunk: Raw audio bytes

        Returns:
            True if voice activity detected, False otherwise
        """
        try:
            # Calculate RMS (Root Mean Square) for energy detection
            rms = audioop.rms(audio_chunk, 2)
            has_activity = rms > self.config.silence_threshold

            if has_activity:
                self.last_sound_time = time.time()
                if not self.is_speaking:
                    self.is_speaking = True
                    logger.debug("Voice activity started")
            else:
                # Check if we've been silent long enough
                if self.last_sound_time is not None:
                    silence_duration = time.time() - self.last_sound_time
                    if silence_duration > self.config.silence_duration:
                        if self.is_speaking:
                            self.is_speaking = False
                            logger.debug("Voice activity ended")

            return has_activity
        except Exception as e:
            logger.error(f"Error in VAD detection: {e}")
            return False

    def reset(self) -> None:
        """Reset VAD state."""
        self.last_sound_time = None
        self.is_speaking = False

    def is_currently_speaking(self) -> bool:
        """
        Check if currently detecting speech.

        Returns:
            True if speech is currently active
        """
        if self.last_sound_time is None:
            return False

        # Check if we're still within the silence duration
        if self.is_speaking:
            silence_duration = time.time() - self.last_sound_time
            if silence_duration > self.config.silence_duration:
                self.is_speaking = False
                return False
            return True

        return False


class AudioBuffer:
    """Lightweight audio buffer for managing audio chunks."""

    def __init__(self, max_duration_seconds: float = 30.0, sample_rate: int = 44100, channels: int = 1):
        """
        Initialize audio buffer.

        Args:
            max_duration_seconds: Maximum buffer duration in seconds
            sample_rate: Audio sample rate
            channels: Number of audio channels
        """
        self.max_duration_seconds = max_duration_seconds
        self.sample_rate = sample_rate
        self.channels = channels
        self.buffer: deque = deque()
        self.max_frames = int(max_duration_seconds * sample_rate)

    def add_chunk(self, chunk: bytes) -> None:
        """
        Add audio chunk to buffer.

        Args:
            chunk: Audio data bytes
        """
        self.buffer.append(chunk)
        # Remove old chunks if buffer exceeds max size
        while len(self.buffer) > self.max_frames:
            self.buffer.popleft()

    def get_audio(self) -> bytes:
        """
        Get all buffered audio as single bytes.

        Returns:
            Concatenated audio bytes
        """
        return b''.join(self.buffer)

    def clear(self) -> None:
        """Clear the buffer."""
        self.buffer.clear()

    def get_duration_seconds(self) -> float:
        """
        Get current buffer duration in seconds.

        Returns:
            Duration in seconds
        """
        if not self.buffer:
            return 0.0
        # Approximate: each chunk is typically chunk_size frames
        # This is a rough estimate
        total_bytes = sum(len(chunk) for chunk in self.buffer)
        bytes_per_second = self.sample_rate * self.channels * 2  # 2 bytes per sample (int16)
        return total_bytes / bytes_per_second

