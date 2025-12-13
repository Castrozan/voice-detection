"""Whisper adapter for transcription."""

import whisper
import wave
import tempfile
import os
import logging
import warnings
from typing import Optional

from src.ports.transcription import ITranscription
from src.config.settings import TranscriptionConfig

logger = logging.getLogger(__name__)

# Suppress Whisper warnings about FP16 on CPU (it automatically uses FP32)
warnings.filterwarnings("ignore", message="FP16 is not supported on CPU; using FP32 instead")


class WhisperAdapter(ITranscription):
    """Whisper implementation of transcription interface."""

    def __init__(self, config: TranscriptionConfig):
        """
        Initialize Whisper adapter.

        Args:
            config: Transcription configuration
        """
        self.config = config
        self.model = None
        self._load_model()

    def _load_model(self) -> None:
        """Load the Whisper model."""
        try:
            logger.info(f"Loading Whisper model: {self.config.model}")
            self.model = whisper.load_model(self.config.model)
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise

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
        if self.model is None:
            raise RuntimeError("Whisper model not loaded")

        # Save audio data to temporary file
        temp_file = None
        try:
            temp_file = self._save_audio_to_temp_file(audio_data, sample_rate, channels)
            return self.transcribe_file(temp_file)
        finally:
            if temp_file and os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except Exception as e:
                    logger.warning(f"Failed to remove temp file {temp_file}: {e}")

    def transcribe_file(self, file_path: str) -> str:
        """
        Transcribe audio from a file.

        Args:
            file_path: Path to audio file

        Returns:
            Transcribed text
        """
        if self.model is None:
            raise RuntimeError("Whisper model not loaded")

        try:
            logger.debug(f"Transcribing file: {file_path}")
            kwargs = {}
            if self.config.language:
                kwargs["language"] = self.config.language
            if self.config.initial_prompt:
                kwargs["initial_prompt"] = self.config.initial_prompt

            result = self.model.transcribe(file_path, **kwargs)
            text = result["text"].strip()
            logger.debug(f"Transcription result: {text}")
            return text
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            raise

    def _save_audio_to_temp_file(
        self, audio_data: bytes, sample_rate: int, channels: int
    ) -> str:
        """
        Save audio bytes to temporary WAV file.

        Args:
            audio_data: Raw audio bytes
            sample_rate: Sample rate
            channels: Number of channels

        Returns:
            Path to temporary file
        """
        temp_dir = tempfile.gettempdir()
        temp_file = os.path.join(temp_dir, f"whisper_transcribe_{os.getpid()}.wav")

        try:
            with wave.open(temp_file, 'wb') as wf:
                wf.setnchannels(channels)
                wf.setsampwidth(2)  # 2 bytes for int16
                wf.setframerate(sample_rate)
                wf.writeframes(audio_data)
            return temp_file
        except Exception as e:
            logger.error(f"Failed to save audio to temp file: {e}")
            raise

