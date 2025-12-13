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

### System Dependencies

On Linux, you may need to install audio development libraries:

```bash
# Ubuntu/Debian
sudo apt-get install portaudio19-dev python3-dev

# Fedora
sudo dnf install portaudio-devel python3-devel

# Arch Linux
sudo pacman -S portaudio python
```

## Installation

### Using devenv (Recommended for Nix users)

If you have `devenv` installed, this is the easiest way:

```bash
cd /home/lucas.zanoni/repo/voice-detection
devenv shell
devenv install
devenv run
```

The `devenv.nix` file automatically handles:
- System dependencies (portaudio, Python, etc.)
- Python virtual environment setup
- All required packages

### Using uv (Recommended)

1. Install [uv](https://github.com/astral-sh/uv) if you haven't already:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

2. Clone the repository and navigate to it:
```bash
cd /home/lucas.zanoni/repo/voice-detection
```

3. Create a virtual environment and install dependencies:
```bash
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -e .
```

4. Install the LLM you want to use (if not already installed):
```bash
# Follow instructions at the LLM provider's website
# Then pull the model you want to use:
<llm_provider_name> pull <model_name>
```

### Using pip (Alternative)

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

### Configuration

Configure environment variables (optional):
```bash
# Copy .env.example to .env and modify as needed
# Or set environment variables directly
export KEYWORD="hello jarvis"
export LLM_MODEL="llama3.2"
export LLM_BASE_URL="http://localhost:11434"
```

## Usage

### Using Nix (Recommended for Nix users)

Run directly with Nix (no installation needed):

```bash
nix run github:your-username/voice-detection
```

Or if you have the repository cloned:

```bash
nix run ./
```

**Note**: The first build will take 30+ minutes as it builds PyTorch dependencies from source. See `FLAKE.md` for tips on speeding up builds with binary caches.

### Using uv or pip

```bash
# With uv
uv run python -m src.main

# Or with activated virtual environment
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

## Development

### Setup Development Environment

Using uv:
```bash
# Create virtual environment (if not already created)
uv venv

# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install with dev dependencies
uv pip install -e ".[dev]"

# Or sync dependencies (creates venv and installs everything)
uv sync
```

Or use the Makefile:
```bash
make install-dev  # Install with dev dependencies
make sync        # Sync all dependencies
```

### Development Tools

- **pytest**: Testing framework
- **black**: Code formatting
- **ruff**: Fast linting
- **mypy**: Type checking

Run tools:
```bash
# Format code
black src tests

# Lint code
ruff check src tests

# Type check
mypy src

# Run tests
pytest
```

### Extending the System

The system is designed for easy extension:

- **Add new LLM provider**: Implement `ILLM` interface in `adapters/llm/`
- **Add new TTS provider**: Implement `ITTS` interface in `adapters/tts/`
- **Add new transcription provider**: Implement `ITranscription` interface in `adapters/transcription/`
- **Improve keyword detection**: Replace `SimpleKeywordAdapter` with a more sophisticated implementation
