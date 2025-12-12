{ pkgs, ... }:
{
  packages = with pkgs; [
    git
    uv
    portaudio
    python3
    python3Packages.pip
  ];

  languages.python = {
    enable = true;
    package = pkgs.python311;
    venv.enable = true;
  };

  enterShell = ''
    export PYTHON_VERSION="3.11"
    export PROJECT_ROOT="$PWD"

    echo "Voice Detection System - Development Environment"
    echo "================================================"
    echo "Project Root: $PROJECT_ROOT"
    echo "Usage:"
    echo " install: Install dependencies"
    echo " install-dev: Install dependencies with dev dependencies"
    echo " run: Run the application"
    echo " test: Run tests"
    echo " format: Format code"
    echo " lint: Lint code"
    echo " type-check: Type check code"
    echo " clean: Clean build artifacts"

  '';

  scripts = {
    install.exec = "uv venv && uv pip install -e .";
    install-dev.exec = "uv venv && uv pip install -e '.[dev]'";
    run.exec = "uv run python -m src.main";
    test.exec = "uv run pytest";
    format.exec = "uv run black src tests";
    lint.exec = "uv run ruff check src tests";
    type-check.exec = "uv run mypy src";
    clean.exec = "rm -rf build dist *.egg-info .pytest_cache .mypy_cache .ruff_cache __pycache__ .venv";
  };

  cachix.enable = false;
}
