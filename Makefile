.PHONY: help install dev-install setup format lint type-check test test-cov run clean

help:
	@echo "Available commands:"
	@echo "  make install      - Install production dependencies"
	@echo "  make dev-install  - Install development dependencies"
	@echo "  make setup        - Setup pre-commit hooks"
	@echo "  make format       - Format code with black and isort"
	@echo "  make lint         - Run linting checks"
	@echo "  make type-check   - Run type checking with Pyright and MyPy"
	@echo "  make test         - Run tests without coverage"
	@echo "  make test-cov     - Run tests with coverage"
	@echo "  make run          - Run the development server"
	@echo "  make clean        - Clean up generated files"

install:
	pip install -r requirements.txt

dev-install:
	pip install -r requirements.txt
	pip install -e ".[dev]"

setup:
	python scripts/setup-hooks.py

format:
	isort app tests
	black app tests

lint:
	flake8 app tests

type-check:
	pyright
	mypy app

test:
	pytest -v

test-cov:
	pytest -v --cov=app --cov-report=term-missing --cov-report=html

run:
	python run.py

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf htmlcov
	rm -rf dist
	rm -rf build
