"""Piper TTS adapter for local text-to-speech synthesis."""

import logging
import tempfile
import os
from pathlib import Path
from typing import Optional, Any
import threading

from src.ports.tts import ITTS
from src.config.settings import TTSConfig

logger = logging.getLogger(__name__)


class PiperAdapter(ITTS):
    """Text-to-speech adapter using Piper TTS (local model)."""

    def __init__(self, config: TTSConfig):
        """
        Initialize Piper TTS adapter.

        Args:
            config: TTS configuration with voice_model_path set
        """
        self.config = config
        self.voice: Optional[Any] = None
        self._is_speaking = False
        self._speaking_lock = threading.Lock()
        self._initialize_engine()

    def _initialize_engine(self) -> None:
        """Initialize the Piper TTS engine."""
        try:
            from piper import PiperVoice

            # Get voice model path from config
            voice_model_path = self.config.voice_model_path
            if not voice_model_path:
                raise ValueError(
                    "voice_model_path not configured. Set TTS_VOICE_MODEL_PATH environment variable."
                )

            model_path = Path(voice_model_path)
            if not model_path.exists():
                raise FileNotFoundError(
                    f"Piper voice model not found at: {model_path}"
                )

            # Config path is model_path + '.json' (e.g., model.onnx -> model.onnx.json)
            config_path = Path(str(model_path) + '.json')
            if not config_path.exists():
                raise FileNotFoundError(
                    f"Piper voice config not found at: {config_path}"
                )

            # Load the voice model
            self.voice = PiperVoice.load(str(model_path), config_path=str(config_path))
            logger.info(f"Piper TTS engine initialized with model: {model_path.name}")

        except ImportError as e:
            logger.error(f"Failed to import piper library: {e}")
            raise RuntimeError(
                "piper-tts library not available. Install with: pip install piper-tts"
            )
        except Exception as e:
            logger.error(f"Failed to initialize Piper TTS engine: {e}")
            raise

    def speak(self, text: str) -> None:
        """
        Convert text to speech and play it.

        Args:
            text: Text to speak
        """
        if not text:
            return

        if self.voice is None:
            raise RuntimeError("Piper TTS engine not initialized")

        try:
            with self._speaking_lock:
                self._is_speaking = True

            # Synthesize speech to WAV audio bytes
            audio_bytes = self.voice.synthesize(text)

            # Play audio using pyaudio
            self._play_audio(audio_bytes)

            with self._speaking_lock:
                self._is_speaking = False

            logger.debug(f"Spoke using Piper TTS: {text[:50]}...")

        except Exception as e:
            with self._speaking_lock:
                self._is_speaking = False
            logger.error(f"Error speaking text with Piper TTS: {e}")
            raise

    def _play_audio(self, audio_bytes: bytes) -> None:
        """
        Play audio bytes using pyaudio.

        Args:
            audio_bytes: WAV audio data as bytes
        """
        try:
            import wave
            import pyaudio

            # Write audio to temporary file
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                temp_file.write(audio_bytes)
                temp_path = temp_file.name

            try:
                # Open WAV file and play it
                with wave.open(temp_path, 'rb') as wav_file:
                    # Initialize PyAudio
                    p = pyaudio.PyAudio()

                    try:
                        # Open audio stream
                        stream = p.open(
                            format=p.get_format_from_width(wav_file.getsampwidth()),
                            channels=wav_file.getnchannels(),
                            rate=wav_file.getframerate(),
                            output=True,
                        )

                        # Read and play audio data
                        data = wav_file.readframes(1024)
                        while data:
                            stream.write(data)
                            data = wav_file.readframes(1024)

                        # Clean up stream
                        stream.stop_stream()
                        stream.close()

                    finally:
                        p.terminate()

            finally:
                # Clean up temp file
                try:
                    os.unlink(temp_path)
                except Exception:
                    pass

        except ImportError as e:
            logger.error(f"Failed to import audio libraries: {e}")
            raise RuntimeError("pyaudio or wave not available for audio playback")
        except Exception as e:
            logger.error(f"Error playing audio: {e}")
            raise

    def stop(self) -> None:
        """Stop any ongoing speech playback."""
        # Piper TTS doesn't support interruption during synthesis,
        # but we can mark as not speaking
        with self._speaking_lock:
            self._is_speaking = False
        logger.debug("Piper TTS playback stop requested")

    def is_speaking(self) -> bool:
        """
        Check if TTS is currently speaking.

        Returns:
            True if speaking, False otherwise
        """
        with self._speaking_lock:
            return self._is_speaking

