"""Main voice detection orchestrator."""

import logging
import time
from enum import Enum
from typing import Optional

from src.ports.audio_input import IAudioInput
from src.ports.transcription import ITranscription
from src.ports.llm import ILLM
from src.ports.tts import ITTS
from src.ports.keyword_detection import IKeywordDetector
from src.domain.vad import VoiceActivityDetector, AudioBuffer
from src.config.settings import Settings

logger = logging.getLogger(__name__)


class DetectorState(Enum):
    """Voice detector state."""

    IDLE = "idle"
    LISTENING = "listening"
    PROCESSING = "processing"
    RESPONDING = "responding"


class VoiceDetector:
    """Main voice detection orchestrator."""

    def __init__(
        self,
        audio_input: IAudioInput,
        transcription: ITranscription,
        llm: ILLM,
        tts: ITTS,
        keyword_detector: IKeywordDetector,
        settings: Settings,
    ):
        """
        Initialize voice detector.

        Args:
            audio_input: Audio input adapter
            transcription: Transcription service adapter
            llm: LLM service adapter
            tts: TTS adapter
            keyword_detector: Keyword detection adapter
            settings: Application settings
        """
        self.audio_input = audio_input
        self.transcription = transcription
        self.llm = llm
        self.tts = tts
        self.keyword_detector = keyword_detector
        self.settings = settings

        self.vad = VoiceActivityDetector(settings.vad)
        self.audio_buffer = AudioBuffer(
            max_duration_seconds=30.0,
            sample_rate=settings.audio.sample_rate,
            channels=settings.audio.channels,
        )

        self.state = DetectorState.IDLE
        self.running = False
        self.keyword_detected = False

    def start(self) -> None:
        """Start the voice detection loop."""
        if self.running:
            logger.warning("Voice detector already running")
            return

        self.running = True
        self.state = DetectorState.IDLE
        logger.info("Voice detector started")

        try:
            self.audio_input.start_stream()
            self._main_loop()
        except KeyboardInterrupt:
            logger.info("Received interrupt signal")
        except Exception as e:
            logger.error(f"Error in voice detector: {e}", exc_info=True)
        finally:
            self.stop()

    def stop(self) -> None:
        """Stop the voice detection loop."""
        if not self.running:
            return

        self.running = False
        self.audio_input.stop_stream()
        self.vad.reset()
        self.audio_buffer.clear()
        self.keyword_detected = False
        logger.info("Voice detector stopped")

    def _main_loop(self) -> None:
        """Main detection loop."""
        logger.info("Entering main detection loop")

        while self.running:
            try:
                # Read audio chunk
                chunk = self.audio_input.read_chunk()
                if chunk is None:
                    logger.warning("No audio chunk received, continuing...")
                    time.sleep(0.01)
                    continue

                # Update VAD
                has_activity = self.vad.detect_activity(chunk)

                if self.state == DetectorState.IDLE:
                    self._handle_idle_state(chunk, has_activity)
                elif self.state == DetectorState.LISTENING:
                    self._handle_listening_state(chunk, has_activity)
                elif self.state == DetectorState.PROCESSING:
                    # Processing happens asynchronously, just continue
                    time.sleep(0.01)
                    continue
                elif self.state == DetectorState.RESPONDING:
                    # Wait for TTS to finish
                    if not self.tts.is_speaking():
                        self.state = DetectorState.IDLE
                        self.keyword_detected = False
                        self.audio_buffer.clear()
                    time.sleep(0.1)

            except Exception as e:
                logger.error(f"Error in main loop: {e}", exc_info=True)
                # Reset to idle state on error
                self.state = DetectorState.IDLE
                self.audio_buffer.clear()
                self.keyword_detected = False
                time.sleep(0.1)

    def _handle_idle_state(self, chunk: bytes, has_activity: bool) -> None:
        """Handle idle state - looking for keyword."""
        if has_activity:
            # Start buffering audio
            self.audio_buffer.add_chunk(chunk)
            self.state = DetectorState.LISTENING
            logger.debug("Switched to LISTENING state")
        else:
            # Clear buffer periodically in idle
            if len(self.audio_buffer.buffer) > 0:
                self.audio_buffer.clear()

    def _handle_listening_state(self, chunk: bytes, has_activity: bool) -> None:
        """Handle listening state - collecting audio and checking for keyword."""
        if has_activity:
            self.audio_buffer.add_chunk(chunk)
        else:
            # Check if we've been silent long enough
            if not self.vad.is_currently_speaking():
                # If keyword was already detected, process as command
                if self.keyword_detected:
                    self._process_command_buffer()
                else:
                    # Process the buffered audio for keyword detection
                    self._process_audio_buffer()

    def _process_audio_buffer(self) -> None:
        """Process buffered audio for keyword detection."""
        if len(self.audio_buffer.buffer) == 0:
            self.state = DetectorState.IDLE
            return

        self.state = DetectorState.PROCESSING
        logger.debug("Processing audio buffer for keyword detection")

        try:
            # Get buffered audio
            audio_data = self.audio_buffer.get_audio()
            if not audio_data:
                self.state = DetectorState.IDLE
                self.audio_buffer.clear()
                return

            # Transcribe
            logger.debug("Transcribing audio...")
            transcribed_text = self.transcription.transcribe(
                audio_data,
                self.settings.audio.sample_rate,
                self.settings.audio.channels,
            )

            if not transcribed_text:
                logger.debug("No transcription result")
                self.state = DetectorState.IDLE
                self.audio_buffer.clear()
                return

            logger.info(f"Transcribed: {transcribed_text}")

            # Check for keyword
            detected, confidence = self.keyword_detector.detect(transcribed_text)

            if detected and confidence >= self.settings.keyword.confidence_threshold:
                logger.info(f"Keyword detected with confidence {confidence}")
                self.keyword_detected = True

                # Extract command (text after keyword)
                keyword = self.keyword_detector.get_keyword()
                if keyword.lower() in transcribed_text.lower():
                    # Get text after keyword
                    keyword_index = transcribed_text.lower().find(keyword.lower())
                    command = transcribed_text[keyword_index + len(keyword):].strip()
                else:
                    command = transcribed_text

                if command:
                    # Process command with LLM
                    self._process_command(command)
                else:
                    # Just keyword, no command - wait for more input
                    logger.info("Keyword detected but no command, continuing to listen for command...")
                    # Clear buffer and wait for command
                    self.audio_buffer.clear()
                    self.keyword_detected = True
                    self.state = DetectorState.LISTENING
            else:
                # No keyword detected, clear and return to idle
                logger.debug("No keyword detected in transcription")
                self.state = DetectorState.IDLE
                self.audio_buffer.clear()

        except Exception as e:
            logger.error(f"Error processing audio buffer: {e}", exc_info=True)
            self.state = DetectorState.IDLE
            self.audio_buffer.clear()

    def _process_command(self, command: str) -> None:
        """Process user command with LLM and respond."""
        try:
            logger.info(f"Processing command: {command}")

            # Get LLM response
            response = self.llm.generate_response(command)

            if response:
                logger.info(f"LLM response: {response}")
                # Speak response
                self.state = DetectorState.RESPONDING
                self.tts.speak(response)
            else:
                logger.warning("Empty LLM response")
                self.state = DetectorState.IDLE

        except Exception as e:
            logger.error(f"Error processing command: {e}", exc_info=True)
            self.state = DetectorState.IDLE
        finally:
            # Clear buffers
            self.audio_buffer.clear()
            self.keyword_detected = False

    def _process_command_buffer(self) -> None:
        """Process buffered audio as a command (after keyword was detected)."""
        if len(self.audio_buffer.buffer) == 0:
            # No audio captured, return to idle
            logger.debug("No command audio captured")
            self.state = DetectorState.IDLE
            self.keyword_detected = False
            return

        self.state = DetectorState.PROCESSING
        logger.debug("Processing command audio buffer")

        try:
            # Get buffered audio
            audio_data = self.audio_buffer.get_audio()
            if not audio_data:
                self.state = DetectorState.IDLE
                self.keyword_detected = False
                self.audio_buffer.clear()
                return

            # Transcribe command
            logger.debug("Transcribing command...")
            command = self.transcription.transcribe(
                audio_data,
                self.settings.audio.sample_rate,
                self.settings.audio.channels,
            )

            if command and command.strip():
                logger.info(f"Command transcribed: {command}")
                self._process_command(command.strip())
            else:
                logger.debug("No command transcription result")
                self.state = DetectorState.IDLE
                self.keyword_detected = False
                self.audio_buffer.clear()

        except Exception as e:
            logger.error(f"Error processing command buffer: {e}", exc_info=True)
            self.state = DetectorState.IDLE
            self.keyword_detected = False
            self.audio_buffer.clear()

