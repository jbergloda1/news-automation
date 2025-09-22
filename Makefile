# News Automation Makefile

.PHONY: help install dev test clean docker-build docker-up docker-down migrate init-db

# Default target
help:
	@echo "News Automation - Available Commands:"
	@echo ""
	@echo "Development:"
	@echo "  install     Install dependencies"
	@echo "  dev         Run development server"
	@echo "  dev-no-db   Run API without database"
	@echo "  test        Run tests"
	@echo "  clean       Clean temporary files"
	@echo ""
	@echo "Database:"
	@echo "  migrate     Run database migrations"
	@echo "  init-db     Initialize database with default data"
	@echo "  test-rss    Test RSS feeds without database"
	@echo ""
	@echo "Docker:"
	@echo "  docker-build Build Docker images"
	@echo "  docker-up   Start all services with Docker Compose"
	@echo "  docker-down Stop all Docker services"
	@echo "  docker-logs View Docker logs"
	@echo ""
	@echo "Utilities:"
	@echo "  format      Format code with black and isort"
	@echo "  lint        Run linting checks"
	@echo "  type-check  Run type checking with mypy"

# Development commands
install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements-dev.txt

install-min:
	pip install -r requirements-min.txt

dev:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-no-db:
	python scripts/run_api_no_db.py

test:
	pytest tests/ -v

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -rf uploads/*
	rm -rf outputs/*
	rm -rf temp/*

# Database commands
migrate:
	alembic upgrade head

init-db:
	python scripts/init_db.py

test-rss:
	python scripts/test_rss.py

# Docker commands
docker-build:
	docker-compose build

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

# Code quality
format:
	black app/ scripts/ tests/
	isort app/ scripts/ tests/

lint:
	black --check app/ scripts/ tests/
	isort --check-only app/ scripts/ tests/
	flake8 app/ scripts/ tests/

type-check:
	mypy app/

# Full setup
setup: install migrate init-db
	@echo "Setup completed! Run 'make dev' to start development server."

# Production deployment
deploy: docker-build docker-up
	@echo "Deployment completed! Services are running."

# Development workflow
dev-full: clean install migrate init-db dev
