# Running the Voice Detection System

## Quick Start

### Option A: Using devenv (Recommended for Nix users)

If you have `devenv` installed:

```bash
cd /home/lucas.zanoni/repo/voice-detection
devenv shell
# Then inside the shell:
devenv install    # Install Python dependencies
devenv run         # Run the application
```

Or use the convenient scripts:
```bash
devenv install-dev  # Install with dev dependencies
devenv test         # Run tests
devenv format       # Format code
devenv lint         # Lint code
```

### Option B: Manual Setup

### 1. Install System Dependencies (Required First!)

**You must install system libraries before Python dependencies:**

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y portaudio19-dev python3-dev

# Fedora
sudo dnf install portaudio-devel python3-devel

# Arch Linux
sudo pacman -S portaudio python
```

### 2. Install Python Dependencies

```bash
cd /home/lucas.zanoni/repo/voice-detection

# Create virtual environment and install dependencies
uv venv
uv pip install -e .
```

**Note**: The first installation may take several minutes as it downloads large dependencies like PyTorch (for Whisper).

### 3. Run the Application

```bash
# Option 1: Using uv run (recommended)
uv run python -m src.main

# Option 2: Activate venv and run
source .venv/bin/activate
python -m src.main

# Option 3: Using Makefile
make run
```

### 4. Stop the Application

Press `Ctrl+C` to stop the voice detection system.

## Prerequisites

Before running, make sure you have:

1. **Ollama running locally** (or your LLM provider):
   ```bash
   # Check if Ollama is running
   curl http://localhost:11434/api/tags
   
   # If not running, start Ollama and pull a model:
   ollama pull llama3.2
   ```

2. **Audio devices configured**:
   - Microphone for input
   - Speakers/headphones for output

3. **Environment variables** (optional):
   ```bash
   export KEYWORD="hello jarvis"
   export LLM_MODEL="llama3.2"
   export LLM_BASE_URL="http://localhost:11434"
   ```

## Troubleshooting

### Import Errors
If you get import errors, make sure you're running from the project root:
```bash
cd /home/lucas.zanoni/repo/voice-detection
uv run python -m src.main
```

### PyAudio Installation Errors
If you see errors about `portaudio.h` not found:
1. **Install system dependencies first** (see step 1 above)
2. Then retry: `uv pip install -e .`

### Audio Device Errors
- Check microphone permissions
- Verify audio devices are connected
- Ensure system audio libraries are installed (see step 1)

### Ollama Connection Errors
- Make sure Ollama is running: `ollama serve`
- Check the base URL matches your Ollama setup
- Verify the model is available: `ollama list`

### Whisper Model Download
The first time you run, Whisper will download the model. This happens automatically but may take a few minutes.

