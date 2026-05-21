"""
Makefile for common development tasks.
Usage: make <target>
"""

.PHONY: help install test lint format clean docs profile

help:
	@echo "HFT AI Lab — Development Tasks"
	@echo "==============================="
	@echo ""
	@echo "Setup & Installation:"
	@echo "  make install          Install dev dependencies (base + dev + extras)"
	@echo "  make install-base     Install only base/runtime dependencies"
	@echo "  make install-dev      Install base + dev/testing dependencies"
	@echo "  make install-all      Install everything (base + dev + profile + data)"
	@echo ""
	@echo "Testing & Quality:"
	@echo "  make test             Run all tests with coverage"
	@echo "  make test-fast        Run tests (no coverage)"
	@echo "  make lint             Run linting (flake8, pylint)"
	@echo "  make typecheck        Run type checking (mypy)"
	@echo "  make format           Format code (black)"
	@echo "  make format-check     Check formatting without changes"
	@echo ""
	@echo "Performance:"
	@echo "  make profile-cpu      CPU profile a module"
	@echo "  make profile-memory   Memory profile a module"
	@echo "  make benchmark        Run performance benchmarks"
	@echo ""
	@echo "Development:"
	@echo "  make clean            Remove build artifacts"
	@echo "  make docs             Generate documentation"
	@echo "  make backtest         Run sample backtest"
	@echo ""

install:
	pip install -e ".[dev,profile,data]"

install-dev:
	pip install -r requirements-dev.txt -e "."

install-base:
	pip install -r requirements-base.txt -e "."

install-all:
	pip install -r requirements.txt -e ".[dev,profile,data]"

test:
	pytest tests/ -v --cov=hft_ai_lab --cov-report=html --cov-report=term-missing
	@echo "Coverage report: htmlcov/index.html"

test-fast:
	pytest tests/ -v -x

lint:
	flake8 hft_ai_lab tests --max-line-length=100
	pylint hft_ai_lab --disable=all --enable=E,F --exit-zero

typecheck:
	mypy . --ignore-missing-imports --allow-incomplete-defs

format:
	black . --line-length=100

format-check:
	black . --line-length=100 --check

profile-cpu:
	@read -p "Enter module path: " module; \
	py-spy record -o profile.svg -- python $$module

profile-memory:
	@read -p "Enter script path: " script; \
	python -m memory_profiler $$script

benchmark:
	pytest tests/performance/ -v --benchmark-only

clean:
	find . -type f -name '*.pyc' -delete
	find . -type d -name '__pycache__' -delete
	find . -type d -name '.pytest_cache' -delete
	find . -type d -name '.mypy_cache' -delete
	find . -type d -name 'htmlcov' -exec rm -rf {} +
	find . -type f -name '.coverage' -delete
	rm -rf build/ dist/ *.egg-info/

backtest:
	python 04_backtesting/backtest_runner.py --config configs/strategy_config.yaml

docs:
	@echo "Building documentation..."
	@mkdir -p docs/_build
	@echo "Documentation building not yet implemented"

.DEFAULT_GOAL := help
