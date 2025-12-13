"""Main entry point for voice detection application."""

import logging
import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config.settings_loader import load_settings, log_startup_info
from src.config.logging_config import setup_logging
from src.adapters.factory import (
    create_audio_input,
    create_transcription,
    create_llm,
    create_tts,
    create_keyword_detector,
)
from src.domain.voice_detector import VoiceDetector


def main() -> None:
    """Main application entry point."""
    settings = load_settings()
    setup_logging(settings.log_level)
    log_startup_info(settings)

    logger = logging.getLogger(__name__)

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

