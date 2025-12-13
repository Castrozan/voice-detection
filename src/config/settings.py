"""Configuration management for voice detection system."""

import os
from dataclasses import dataclass
from typing import Optional
from pathlib import Path

# Load .env file
try:
    from dotenv import load_dotenv
    from pathlib import Path
    # Load .env from project root
    project_root = Path(__file__).parent.parent.parent
    env_file = project_root / ".env"
    if env_file.exists():
        load_dotenv(env_file)
    else:
        load_dotenv()  # Try default locations
except ImportError:
    # Fallback: manually parse .env file if python-dotenv not available
    try:
        from pathlib import Path
        project_root = Path(__file__).parent.parent.parent
        env_file = project_root / ".env"
        if env_file.exists():
            with open(env_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        os.environ[key] = value
    except Exception:
        pass


@dataclass
class AudioConfig:
    """Audio input configuration."""

    sample_rate: int = 44100
    channels: int = 1
    chunk_size: int = 1024
    format: str = "int16"


@dataclass
class VADConfig:
    """Voice Activity Detection configuration."""

    silence_threshold: int = 500
    silence_duration: float = 1.0  # seconds
    frame_duration_ms: int = 30  # milliseconds per frame


@dataclass
class KeywordConfig:
    """Keyword detection configuration."""

    keyword: str = "jarvis"
    confidence_threshold: float = 0.7
    case_sensitive: bool = False


@dataclass
class TranscriptionConfig:
    """Transcription service configuration."""

    provider: str = "whisper"
    model: str = "base"
    language: Optional[str] = None
    initial_prompt: Optional[str] = "English Portuguese"


@dataclass
class LLMConfig:
    """LLM service configuration."""

    provider: str = "ollama"
    model: str = "llama3.2"
    base_url: str = "http://localhost:11434"
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    system_prompt: str = "You are a helpful voice assistant named Jarvis. Be concise and friendly in your responses."


@dataclass
class TTSConfig:
    """Text-to-speech configuration."""

    provider: str = "pyttsx3"
    voice_rate: int = 150
    voice_volume: float = 0.9
    voice_model_path: Optional[str] = None  # Path to Piper TTS .onnx model file


@dataclass
class Settings:
    """Main settings container."""

    audio: AudioConfig
    vad: VADConfig
    keyword: KeywordConfig
    transcription: TranscriptionConfig
    llm: LLMConfig
    tts: TTSConfig
    log_level: str = "INFO"

    @classmethod
    def from_env(cls) -> "Settings":
        """Load settings from environment variables."""
        return cls(
            audio=AudioConfig(
                sample_rate=int(os.getenv("AUDIO_SAMPLE_RATE", "44100")),
                channels=int(os.getenv("AUDIO_CHANNELS", "1")),
                chunk_size=int(os.getenv("AUDIO_CHUNK_SIZE", "1024")),
                format=os.getenv("AUDIO_FORMAT", "int16"),
            ),
            vad=VADConfig(
                silence_threshold=int(os.getenv("VAD_SILENCE_THRESHOLD", "500")),
                silence_duration=float(os.getenv("VAD_SILENCE_DURATION", "1.0")),
                frame_duration_ms=int(os.getenv("VAD_FRAME_DURATION_MS", "30")),
            ),
            keyword=KeywordConfig(
                keyword=os.getenv("KEYWORD", "jarvis"),
                confidence_threshold=float(os.getenv("KEYWORD_CONFIDENCE", "0.7")),
                case_sensitive=os.getenv("KEYWORD_CASE_SENSITIVE", "false").lower() == "true",
            ),
            transcription=TranscriptionConfig(
                provider=os.getenv("TRANSCRIPTION_PROVIDER", "whisper"),
                model=os.getenv("TRANSCRIPTION_MODEL", "base"),
                language=os.getenv("TRANSCRIPTION_LANGUAGE") or None,
                initial_prompt=os.getenv("TRANSCRIPTION_INITIAL_PROMPT") or "English Portuguese",
            ),
            llm=LLMConfig(
                provider=os.getenv("LLM_PROVIDER", "ollama"),
                model=os.getenv("LLM_MODEL", "llama3.2"),
                base_url=os.getenv("LLM_BASE_URL", "http://localhost:11434"),
                temperature=float(os.getenv("LLM_TEMPERATURE", "0.7")),
                max_tokens=int(os.getenv("LLM_MAX_TOKENS")) if os.getenv("LLM_MAX_TOKENS") else None,
                system_prompt=os.getenv("LLM_SYSTEM_PROMPT") or cls._build_system_prompt(os.getenv("KEYWORD", "jarvis")),
            ),
            tts=TTSConfig(
                provider=os.getenv("TTS_PROVIDER", "pyttsx3"),
                voice_rate=int(os.getenv("TTS_VOICE_RATE", "150")),
                voice_volume=float(os.getenv("TTS_VOICE_VOLUME", "0.9")),
                voice_model_path=os.getenv("TTS_VOICE_MODEL_PATH") or None,
            ),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
        )

    @staticmethod
    def _build_system_prompt(keyword: str) -> str:
        """
        Build system prompt with assistant name and purpose instructions.
        
        Args:
            keyword: The assistant's name (keyword)
            
        Returns:
            System prompt string
        """
        keyword_capitalized = keyword.capitalize()
        return (
            f"You are {keyword_capitalized}, a helpful voice assistant. "
            f"Your name is {keyword_capitalized}. "
            f"You respond to voice commands and questions. "
            f"Be concise, friendly, and helpful in your responses. "
            f"When the user addresses you by name ({keyword}), respond naturally to their requests."
        )

    @classmethod
    def default(cls) -> "Settings":
        """Get default settings."""
        return cls(
            audio=AudioConfig(),
            vad=VADConfig(),
            keyword=KeywordConfig(),
            transcription=TranscriptionConfig(),
            llm=LLMConfig(),
            tts=TTSConfig(),
        )

