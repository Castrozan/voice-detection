"""Main entry point for voice detection application."""

import logging
import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config.settings import Settings
from src.adapters.factory import (
    create_audio_input,
    create_transcription,
    create_llm,
    create_tts,
    create_keyword_detector,
)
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

    # Initialize adapters using factory
    try:
        audio_input = create_audio_input(settings)
        transcription = create_transcription(settings)
        llm = create_llm(settings)
        tts = create_tts(settings)
        keyword_detector = create_keyword_detector(settings)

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

