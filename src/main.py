"""Main entry point for voice detection application."""

import logging
import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config.settings import Settings
from src.adapters.audio.pyaudio_adapter import PyAudioAdapter
from src.adapters.transcription.whisper_adapter import WhisperAdapter
from src.adapters.llm.ollama_adapter import OllamaAdapter
from src.adapters.tts.tts_adapter import TTSAdapter
from src.adapters.tts.piper_adapter import PiperAdapter
from src.adapters.keyword.simple_keyword_adapter import SimpleKeywordAdapter
from src.domain.voice_detector import VoiceDetector


def setup_logging(log_level: str = "INFO") -> None:
    """Configure logging."""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


def main() -> None:
    """Main application entry point."""
    # Load settings
    try:
        settings = Settings.from_env()
    except Exception as e:
        logging.error(f"Failed to load settings: {e}")
        settings = Settings.default()

    # Setup logging
    setup_logging(settings.log_level)

    logger = logging.getLogger(__name__)
    logger.info("Starting Voice Detection System")
    logger.info(f"Keyword: {settings.keyword.keyword}")
    logger.info(f"LLM Provider: {settings.llm.provider} ({settings.llm.model})")
    logger.info(f"Transcription Provider: {settings.transcription.provider} ({settings.transcription.model})")

    # Initialize adapters
    try:
        audio_input = PyAudioAdapter(settings.audio)
        transcription = WhisperAdapter(settings.transcription)
        llm = OllamaAdapter(settings.llm)
        
        # Try Piper TTS first, fallback to pyttsx3
        tts = None
        if settings.tts.provider == "piper":
            try:
                tts = PiperAdapter(settings.tts)
                logger.info("TTS Provider: Piper (local model)")
            except Exception as e:
                logger.warning(f"Failed to initialize Piper TTS: {e}")
                logger.info("Falling back to pyttsx3")
                settings.tts.provider = "pyttsx3"
                tts = TTSAdapter(settings.tts)
                logger.info("TTS Provider: pyttsx3 (fallback)")
        else:
            tts = TTSAdapter(settings.tts)
            logger.info(f"TTS Provider: {settings.tts.provider}")
        
        keyword_detector = SimpleKeywordAdapter(settings.keyword)

        # Create voice detector
        detector = VoiceDetector(
            audio_input=audio_input,
            transcription=transcription,
            llm=llm,
            tts=tts,
            keyword_detector=keyword_detector,
            settings=settings,
        )

        # Start detection
        logger.info("Voice detector initialized. Say '{}' to activate.".format(settings.keyword.keyword))
        detector.start()

    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()

