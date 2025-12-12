.PHONY: help install install-dev sync lock format lint type-check test clean run

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-15s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Install dependencies
	uv pip install -e .

install-dev: ## Install with dev dependencies
	uv pip install -e ".[dev]"

sync: ## Sync dependencies (uv sync)
	uv sync

lock: ## Lock dependencies
	uv lock

format: ## Format code with black
	black src tests

lint: ## Lint code with ruff
	ruff check src tests

type-check: ## Type check with mypy
	mypy src

test: ## Run tests
	pytest

clean: ## Clean build artifacts
	rm -rf build dist *.egg-info .pytest_cache .mypy_cache .ruff_cache
	find . -type d -name __pycache__ -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete

run: ## Run the application
	uv run python -m src.main

