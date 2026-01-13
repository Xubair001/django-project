.PHONY: help install dev migrate migrate-make shell format lint test clean docker-build docker-up docker-down

help:
	@echo "Available commands:"
	@echo "  make install          - Install dependencies"
	@echo "  make dev              - Run development server"
	@echo "  make migrate          - Run database migrations"
	@echo "  make migrate-make     - Create new migrations"
	@echo "  make createsuperuser  - Create admin user"
	@echo "  make shell            - Django shell"
	@echo "  make format           - Format code with Black"
	@echo "  make lint             - Lint code with Ruff"
	@echo "  make test             - Run tests"
	@echo "  make clean            - Clean cache and temp files"
	@echo "  make docker-build     - Build Docker image"
	@echo "  make docker-up        - Start Docker containers"
	@echo "  make docker-down      - Stop Docker containers"
	@echo "  make docker-logs      - View Docker logs"

install:
	python -m venv venv
	. venv/bin/activate && pip install -r requirements.txt

dev:
	python manage.py runserver

migrate:
	python manage.py migrate

migrate-make:
	python manage.py makemigrations

createsuperuser:
	python manage.py createsuperuser

shell:
	python manage.py shell

format:
	black .

lint:
	ruff check . --fix

test:
	python manage.py test

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov

docker-build:
	docker-compose build

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f web

docker-migrate:
	docker-compose exec web python manage.py migrate

docker-createsuperuser:
	docker-compose exec web python manage.py createsuperuser

docker-shell:
	docker-compose exec web python manage.py shell
