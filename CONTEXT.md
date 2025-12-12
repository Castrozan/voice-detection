# Voice Detection System - Context

This document provides context for AI assistants working on this project.

## Project Overview

A voice detection system that:
1. Continuously listens for audio input
2. Uses Voice Activity Detection (VAD) to identify speech
3. Transcribes speech using Whisper
4. Detects a keyword phrase (default: "hello jarvis")
5. Processes commands after keyword detection with an LLM (Ollama)
6. Responds via text-to-speech

## Architecture

**Hexagonal Architecture (Ports & Adapters)**:
- **Domain Layer** (`src/domain/`): Core business logic, no external dependencies
- **Ports** (`src/ports/`): Interface definitions (ABC/protocols)
- **Adapters** (`src/adapters/`): Provider-specific implementations

### Key Components

1. **VoiceDetector** (`src/domain/voice_detector.py`): Main orchestrator
   - Manages state machine (IDLE, LISTENING, PROCESSING, RESPONDING)
   - Coordinates all adapters
   - Handles audio buffering and processing

2. **VoiceActivityDetector** (`src/domain/vad.py`): Energy-based VAD
   - Uses RMS (Root Mean Square) for audio energy detection
   - Configurable silence threshold and duration

3. **Adapters**:
    - Audio input adapter
    - Transcription adapter
    - LLM adapter
    - TTS adapter
    - Keyword detection adapter

## Configuration

Configuration is managed via `Settings` class (`src/config/settings.py`):
- Loads from environment variables
- Supports `.env` file (via python-dotenv)
- Provides sensible defaults

Key configuration areas:
- Audio: Sample rate, channels, chunk size
- VAD: Silence threshold, duration
- Keyword: Provider, phrase, confidence threshold
- Transcription: Provider, model selection
- LLM: Provider, model, temperature, system prompt
- TTS: Provider, voice rate, volume

## Workflow

1. **Idle State**: Continuously monitor audio for activity
2. **Listening State**: When activity detected, buffer audio chunks
3. **Processing State**: On silence, transcribe buffered audio
4. **Keyword Detection**: Check transcription for keyword
5. **Command Processing**: If keyword found, extract command and send to LLM
6. **Response**: Speak the LLM response via TTS
7. **Return to Idle**: Wait for next activation

## Dependencies

- `openai-whisper`: Speech-to-text
- `pyaudio`: Audio input
- `requests`: HTTP client for Ollama API
- `pyttsx3`: Text-to-speech (local)
- `python-dotenv`: Configuration management

## Design Decisions

1. **Lightweight Operation**: VAD minimizes processing when no speech detected
2. **Keyword Detection**: Simple text-based matching initially, can upgrade to dedicated models
3. **Modularity**: Each adapter independently testable and swappable
4. **Error Handling**: Graceful degradation - system continues on component failures
5. **State Management**: Clear state machine for predictable behavior

## Development Notes

- All adapters implement port interfaces for easy testing/mocking
- Domain layer has no external dependencies (pure Python)
- Configuration is centralized and type-safe (dataclasses)
- Logging is comprehensive for debugging
- Error handling is defensive with proper logging

