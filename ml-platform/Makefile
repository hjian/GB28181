.PHONY: help install dev-install test lint format clean docker-build docker-up docker-down docker-logs init-db

help:
	@echo "ML Platform - 训推一体化平台"
	@echo ""
	@echo "Available commands:"
	@echo "  make install        - Install production dependencies"
	@echo "  make dev-install    - Install development dependencies"
	@echo "  make test           - Run tests"
	@echo "  make lint           - Run linters"
	@echo "  make format         - Format code"
	@echo "  make clean          - Clean build artifacts"
	@echo "  make docker-build   - Build Docker images"
	@echo "  make docker-up      - Start all services"
	@echo "  make docker-down    - Stop all services"
	@echo "  make docker-logs    - View service logs"
	@echo "  make init-db        - Initialize database"

install:
	pip install -r requirements.txt

dev-install:
	pip install -r requirements.txt
	pip install -e ".[dev]"

test:
	pytest tests/ -v --cov=ml_platform --cov-report=html

lint:
	flake8 ml_platform/
	mypy ml_platform/

format:
	black ml_platform/ tests/ examples/
	isort ml_platform/ tests/ examples/

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/ dist/ .pytest_cache/ .coverage htmlcov/

docker-build:
	docker-compose build

docker-up:
	docker-compose up -d
	@echo "Waiting for services to be ready..."
	@sleep 10
	@echo "Services started! Check status with: make docker-logs"
	@echo "API Gateway: http://localhost:8000"
	@echo "MLflow UI: http://localhost:5000"
	@echo "Grafana: http://localhost:3000"
	@echo "MinIO Console: http://localhost:9001"

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

docker-restart:
	docker-compose restart

docker-clean:
	docker-compose down -v
	docker system prune -f

init-db:
	python -c "from ml_platform.common.database import get_db_manager; \
	           from ml_platform.common.config import get_config; \
	           config = get_config(); \
	           db = get_db_manager(config.database.url); \
	           db.create_tables(); \
	           print('Database initialized successfully!')"

run-api:
	python -m ml_platform.api_gateway.main

example-train:
	python examples/train_example.py

example-inference:
	python examples/inference_example.py

example-model-mgmt:
	python examples/model_management_example.py
