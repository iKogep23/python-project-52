PORT ?= 8000

.PHONY: install collectstatic migrate build-css build setup test lint run start render-start

install:
	uv sync --locked

collectstatic:
	uv run python manage.py collectstatic --noinput

migrate:
	uv run python manage.py migrate

build-css:
	uv run python manage.py tailwind build --force

build: install build-css collectstatic migrate

setup: install build-css collectstatic migrate
	@echo "setup complete."

test:
	uv run python manage.py test

lint:
	uv run ruff check .

run:
	uv run python manage.py runserver

start:
	uv run gunicorn task_manager.wsgi:application --bind 0.0.0.0:$(PORT)

render-start:
	uv run gunicorn task_manager.wsgi:application --bind 0.0.0.0:$(PORT)
