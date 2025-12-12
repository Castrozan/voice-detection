"""Text-to-speech adapter."""

import logging
from typing import Optional, Any

from src.ports.tts import ITTS
from src.config.settings import TTSConfig

logger = logging.getLogger(__name__)


class TTSAdapter(ITTS):
    """Text-to-speech adapter using pyttsx3."""

    def __init__(self, config: TTSConfig):
        """
        Initialize TTS adapter.

        Args:
            config: TTS configuration
        """
        self.config = config
        self.engine: Optional[Any] = None
        self._initialize_engine()

    def _initialize_engine(self) -> None:
        """Initialize the TTS engine."""
        try:
            if self.config.provider == "pyttsx3":
                import pyttsx3
                self.engine = pyttsx3.init()
                self.engine.setProperty('rate', self.config.voice_rate)
                self.engine.setProperty('volume', self.config.voice_volume)
                logger.info("pyttsx3 engine initialized")
            elif self.config.provider == "gtts":
                # gTTS requires different handling (saves to file and plays)
                logger.info("gTTS provider selected (will use gTTS)")
            else:
                raise ValueError(f"Unsupported TTS provider: {self.config.provider}")
        except ImportError as e:
            logger.error(f"Failed to import TTS library: {e}")
            raise RuntimeError(f"TTS library not available: {e}")
        except Exception as e:
            logger.error(f"Failed to initialize TTS engine: {e}")
            raise

    def speak(self, text: str) -> None:
        """
        Convert text to speech and play it.

        Args:
            text: Text to speak
        """
        if not text:
            return

        try:
            if self.config.provider == "pyttsx3":
                if self.engine is None:
                    raise RuntimeError("TTS engine not initialized")
                self.engine.say(text)
                self.engine.runAndWait()
                logger.debug(f"Spoke: {text[:50]}...")
            elif self.config.provider == "gtts":
                self._speak_gtts(text)
            else:
                raise ValueError(f"Unsupported TTS provider: {self.config.provider}")
        except Exception as e:
            logger.error(f"Error speaking text: {e}")
            raise

    def _speak_gtts(self, text: str) -> None:
        """
        Speak using gTTS (Google Text-to-Speech).

        Args:
            text: Text to speak
        """
        try:
            from gtts import gTTS
            import tempfile
            import os
            import subprocess

            # Create temporary file
            temp_file = os.path.join(
                tempfile.gettempdir(),
                f"tts_output_{os.getpid()}.mp3"
            )

            # Generate speech
            tts = gTTS(text=text, lang='en', slow=False)
            tts.save(temp_file)

            # Play audio (try different players)
            try:
                subprocess.run(['mpg123', temp_file], check=True, capture_output=True)
            except (subprocess.CalledProcessError, FileNotFoundError):
                try:
                    subprocess.run(['mpv', temp_file], check=True, capture_output=True)
                except (subprocess.CalledProcessError, FileNotFoundError):
                    try:
                        subprocess.run(['ffplay', '-nodisp', '-autoexit', temp_file],
                                     check=True, capture_output=True)
                    except (subprocess.CalledProcessError, FileNotFoundError):
                        logger.warning("No audio player found for gTTS. Install mpg123, mpv, or ffplay.")
                        raise RuntimeError("No audio player available")

            # Clean up
            try:
                os.remove(temp_file)
            except Exception:
                pass

            logger.debug(f"Spoke using gTTS: {text[:50]}...")
        except ImportError:
            logger.error("gTTS not installed. Install with: pip install gtts")
            raise RuntimeError("gTTS library not available")

    def stop(self) -> None:
        """Stop any ongoing speech playback."""
        try:
            if self.config.provider == "pyttsx3" and self.engine is not None:
                self.engine.stop()
                logger.debug("TTS playback stopped")
        except Exception as e:
            logger.warning(f"Error stopping TTS: {e}")

    def is_speaking(self) -> bool:
        """
        Check if TTS is currently speaking.

        Returns:
            True if speaking, False otherwise
        """
        try:
            if self.config.provider == "pyttsx3" and self.engine is not None:
                # pyttsx3 doesn't have a direct way to check, but we can try
                # This is a limitation - we'll return False as a safe default
                return False
            return False
        except Exception:
            return False

