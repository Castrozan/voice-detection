# Voice Detection System

A lightweight voice detection system with keyword spotting, continuous listening, and LLM integration. Built with hexagonal architecture for modularity and easy provider switching.

## Features

- **Keyword Detection**: Wake word detection
- **Continuous Listening**: Voice Activity Detection (VAD) for efficient audio processing
- **Speech-to-Text**: Integration for transcription
- **LLM Integration**: LLM responses
- **Text-to-Speech**: Audio responses
- **Hexagonal Architecture**: Clean separation of ports and adapters for easy provider switching

## Architecture

The system follows **Hexagonal Architecture (Ports & Adapters)** pattern:

- **Domain Layer**: Core business logic (VAD, voice detection orchestrator)
- **Ports**: Interface definitions for all external services
- **Adapters**: Implementations for specific providers

This design allows easy swapping of:
- Voice recognition providers
- Multiple LLM providers
- Audio input/output adapters
- Keyword detection engines

## Requirements

- Python 3.8+
- LLM running locally (default: http://localhost:11434)
- Audio input device (microphone)
- Audio output device (speakers)

## Installation

1. Clone the repository:
```bash
cd /home/lucas.zanoni/repo/voice-detection
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install the LLM you want to use (if not already installed):
```bash
# Follow instructions at the LLM provider's website
# Then pull the model you want to use:
<llm_provider_name> pull <model_name>
```

4. Configure environment variables (optional):
```bash
# Copy .env.example to .env and modify as needed
# Or set environment variables directly
export KEYWORD="hello jarvis"
export LLM_MODEL="llama3.2"
export LLM_BASE_URL="http://localhost:11434"
```

## Usage

Run the voice detection system:

```bash
python -m src.main
```

The system will:
1. Start listening for audio input
2. Detect voice activity
3. Transcribe speech when silence is detected
4. Check for the keyword ("hello jarvis" by default)
5. Process commands after keyword detection
6. Respond via text-to-speech

Press `Ctrl+C` to stop.

## Configuration

Configuration is managed through environment variables. Key settings:

- `KEYWORD`: Wake word phrase (default: "hello jarvis")
- `VAD_SILENCE_THRESHOLD`: Audio energy threshold for VAD (default: 500)
- `VAD_SILENCE_DURATION`: Seconds of silence before processing (default: 1.0)
- `TRANSCRIPTION_MODEL`: Whisper model size (base, small, medium, large)
- `LLM_MODEL`: Ollama model name (default: llama3.2)
- `LLM_BASE_URL`: Ollama API URL (default: http://localhost:11434)
- `TTS_PROVIDER`: TTS provider (pyttsx3 or gtts)

See `.env.example` for all available configuration options.

## Development

The system is designed for easy extension:

- **Add new LLM provider**: Implement `ILLM` interface in `adapters/llm/`
- **Add new TTS provider**: Implement `ITTS` interface in `adapters/tts/`
- **Add new transcription provider**: Implement `ITranscription` interface in `adapters/transcription/`
- **Improve keyword detection**: Replace `SimpleKeywordAdapter` with a more sophisticated implementation
