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
    CONVERSATION_ACTIVE = "conversation_active"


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
        self.last_interaction_time: Optional[float] = None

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
                elif self.state == DetectorState.CONVERSATION_ACTIVE:
                    self._handle_conversation_active_state(chunk, has_activity)
                elif self.state == DetectorState.PROCESSING:
                    # Processing happens asynchronously, just continue
                    time.sleep(0.01)
                    continue
                elif self.state == DetectorState.RESPONDING:
                    # Wait for TTS to finish
                    if not self.tts.is_speaking():
                        # Return to conversation active instead of IDLE
                        if self.last_interaction_time is not None:
                            self.state = DetectorState.CONVERSATION_ACTIVE
                        else:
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
                self.last_interaction_time = None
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

    def _handle_conversation_active_state(self, chunk: bytes, has_activity: bool) -> None:
        """Handle conversation active state - process all audio through LLM."""
        if has_activity:
            # If there's activity, buffer it and update last interaction time
            self.audio_buffer.add_chunk(chunk)
            # Update interaction time when we detect activity
            if self.last_interaction_time is None:
                self.last_interaction_time = time.time()
        else:
            # Check for timeout only when there's no activity
            if self.last_interaction_time is not None:
                time_since_last = time.time() - self.last_interaction_time
                if time_since_last > self.settings.conversation.timeout_seconds:
                    logger.info(f"Conversation timeout ({self.settings.conversation.timeout_seconds}s), returning to IDLE")
                    self.state = DetectorState.IDLE
                    self.keyword_detected = False
                    self.last_interaction_time = None
                    self.audio_buffer.clear()
                    return
            
            # Check if we've been silent long enough to process
            if not self.vad.is_currently_speaking():
                self._process_conversation_buffer()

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
                self.last_interaction_time = time.time()

                # Send full transcription (including keyword) to LLM
                if transcribed_text.strip():
                    # Process full transcription with LLM and enter conversation mode
                    self._process_command(transcribed_text.strip())
                    # After processing, enter conversation active state
                    self.state = DetectorState.CONVERSATION_ACTIVE
                else:
                    # Just keyword, no command - enter conversation mode
                    logger.info("Keyword detected, entering conversation mode...")
                    self.audio_buffer.clear()
                    self.keyword_detected = True
                    self.state = DetectorState.CONVERSATION_ACTIVE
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

            # Update last interaction time
            self.last_interaction_time = time.time()

            # Get LLM response
            response = self.llm.generate_response(command)

            if response and self._should_respond_to_llm(response):
                logger.info(f"LLM response: {response}")
                # Speak response
                self.state = DetectorState.RESPONDING
                self.tts.speak(response)
            else:
                # LLM decided not to respond (silent marker or empty)
                logger.debug(f"LLM chose not to respond (response: {response})")
                # Stay in conversation active state
                if self.state != DetectorState.CONVERSATION_ACTIVE:
                    self.state = DetectorState.CONVERSATION_ACTIVE

        except Exception as e:
            logger.error(f"Error processing command: {e}", exc_info=True)
            # On error, return to IDLE
            self.state = DetectorState.IDLE
            self.last_interaction_time = None
        finally:
            # Clear buffers
            self.audio_buffer.clear()

    def _should_respond_to_llm(self, response: str) -> bool:
        """
        Check if LLM wants to respond based on response content.
        
        Args:
            response: LLM response text
            
        Returns:
            True if should respond, False if should stay silent
        """
        if not response or not response.strip():
            return False
        
        # Check for silent marker
        silent_marker = self.settings.conversation.silent_marker
        response_trimmed = response.strip()
        
        # Check if response is exactly the silent marker
        if response_trimmed == silent_marker:
            return False
        
        # Check if response starts with silent marker followed by only whitespace/punctuation
        # This handles cases like "[SILENT]" or "[SILENT]."
        if response_trimmed.startswith(silent_marker):
            remaining = response_trimmed[len(silent_marker):].strip()
            # If nothing meaningful after the marker, it's a silent response
            if not remaining or remaining in [".", "!", "?", ",", ";", ":"]:
                return False
        
        return True

    def _process_conversation_buffer(self) -> None:
        """Process buffered audio in conversation active mode."""
        if len(self.audio_buffer.buffer) == 0:
            # No audio captured, stay in conversation mode
            return

        self.state = DetectorState.PROCESSING
        logger.debug("Processing conversation audio buffer")

        try:
            # Get buffered audio
            audio_data = self.audio_buffer.get_audio()
            if not audio_data:
                self.state = DetectorState.CONVERSATION_ACTIVE
                self.audio_buffer.clear()
                return

            # Transcribe
            logger.debug("Transcribing conversation audio...")
            transcribed_text = self.transcription.transcribe(
                audio_data,
                self.settings.audio.sample_rate,
                self.settings.audio.channels,
            )

            if transcribed_text and transcribed_text.strip():
                logger.info(f"Transcribed (conversation): {transcribed_text}")
                # Process through LLM (which will decide whether to respond)
                self._process_command(transcribed_text.strip())
            else:
                logger.debug("No conversation transcription result")
                self.state = DetectorState.CONVERSATION_ACTIVE
                self.audio_buffer.clear()

        except Exception as e:
            logger.error(f"Error processing conversation buffer: {e}", exc_info=True)
            self.state = DetectorState.CONVERSATION_ACTIVE
            self.audio_buffer.clear()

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

