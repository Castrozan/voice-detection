# Setup Instructions

## System Dependencies Required

Before installing Python dependencies, you need to install system libraries:

### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install -y portaudio19-dev python3-dev
```

### Fedora
```bash
sudo dnf install portaudio-devel python3-devel
```

### Arch Linux
```bash
sudo pacman -S portaudio python
```

## After Installing System Dependencies

Then install Python dependencies:
```bash
cd /home/lucas.zanoni/repo/voice-detection
uv venv
uv pip install -e .
```

## Alternative: Use Pre-built Wheels

If you can't install system dependencies, you can try:
```bash
uv pip install --only-binary :all: pyaudio
```

However, this may not work if no pre-built wheels are available for your platform.

## Verify Installation

Check if pyaudio installed correctly:
```bash
uv run python -c "import pyaudio; print('PyAudio installed successfully')"
```

