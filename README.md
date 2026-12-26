# Task Manager (Python)

[![hexlet-check](https://github.com/iKogep23/python-project-52/actions/workflows/hexlet-check.yml/badge.svg)](https://github.com/iKogep23/python-project-52/actions)
[![CI](https://github.com/iKogep23/python-project-52/actions/workflows/ci.yml/badge.svg)](https://github.com/iKogep23/python-project-52/actions/workflows/ci.yml)

A training project — a task manager built with Django. It lets you manage tasks, assign assignees, set statuses and labels, and filter the task list.

## Demo

[![Live Demo](https://img.shields.io/badge/Live-Demo-red?style=for-the-badge&logo=google-chrome)](https://python-task-manager-to8b.onrender.com/)

> The free Render instance sleeps after 15 minutes of inactivity — the first request may take up to a minute.

## Features

- User registration, login and logout
- User CRUD (you can edit or delete only yourself)
- Task status CRUD
- Label CRUD (many-to-many relation with tasks)
- Task CRUD: name, description, status, author, assignee, labels
- Only the author can delete a task
- Task filtering by status, assignee, label and "only my tasks"
- Deletion protection: a user, status or label cannot be deleted if it is linked to any task
- Flash messages for operation results

## Stack

![Python](https://img.shields.io/badge/python-%233670A0.svg?style=for-the-badge&logo=python&logoColor=ffdd54)
![uv](https://img.shields.io/badge/uv-package_manager-DE5FE9)
![Django](https://img.shields.io/badge/django-%23092E20.svg?style=for-the-badge&logo=django&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16+-blue)
![SQLite](https://img.shields.io/badge/sqlite-%2307405e.svg?style=for-the-badge&logo=sqlite&logoColor=white)
![TailwindCSS](https://img.shields.io/badge/tailwindcss-%2338B2AC.svg?style=for-the-badge&logo=tailwind-css&logoColor=white)
![Gunicorn](https://img.shields.io/badge/gunicorn-%23499848.svg?style=for-the-badge&logo=gunicorn&logoColor=white)
![Sentry](https://img.shields.io/badge/sentry-%23362D59.svg?style=for-the-badge&logo=sentry&logoColor=white)
![Ruff](https://img.shields.io/badge/lint%20%26%20format-Ruff-D7FF64?logo=ruff)
![GitHub Actions](https://img.shields.io/badge/github%20actions-%232671E5.svg?style=for-the-badge&logo=githubactions&logoColor=white)
![Render](https://img.shields.io/badge/Render-000000?style=for-the-badge&logo=render&logoColor=white)

- **Python 3.12**, package manager [uv](https://docs.astral.sh/uv/)
- **Django** — ORM, DjangoTemplates, forms, authentication and authorization
- **PostgreSQL** in production, **SQLite** as a fallback for local development
- **django-filter** — task list filtering
- **Tailwind CSS** via `django-tailwind-cli`, static files served by `whitenoise`
- **gunicorn** — WSGI server for production
- **Sentry SDK** — production error tracking
- **python-dotenv** — configuration via environment variables
- **Ruff** — linter and formatter
- **GitHub Actions** — CI (lint + tests)
- **Render.com** — PaaS for deployment

## Local setup

### Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- PostgreSQL (local) — or SQLite as a fallback

### Steps

1. Clone the repository and enter the directory:
   ```bash
   https://github.com/iKogep23/python-project-52.git
   cd python-project-52
   ```

2. Install dependencies:
   ```bash
   make install
   ```

3. Database (PostgreSQL or SQLite):

There are two database options supported in this project: **PostgreSQL** and **SQLite**.

- **SQLite** is used by default for local development if `DATABASE_URL` is not set — no extra installation is required.
- **PostgreSQL** is used as the primary database for production (and optionally locally). To use it, install PostgreSQL from the [official website](https://www.postgresql.org/download/ "PostgreSQL Downloads") and provide the `DATABASE_URL` variable in your `.env` file.

4. Create a '.env' file in the project root (or copy '.env.example'):
   ```env
   DEBUG=True
   SECRET_KEY=your-secret-key
   ALLOWED_HOSTS=127.0.0.1,localhost
   # Optional: PostgreSQL (uses SQLite by default if omitted)
   # DATABASE_URL=postgres://user:password@localhost:5432/dbname
   ```
   You can generate a `SECRET_KEY` with:
   ```bash
   uv run python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```

6. Build styles, collect static and apply database migrations:
   ```bash
   make build
   ```

7. Run server:
   ```bash
   make run
   ```
   By default, the server will be available at http://127.0.0.1:8000/

<details>
<summary><h2>Useful commands</h2></summary>

| Command | Description |
| :--- | :--- |
| `make install` | Install dependencies (`uv sync --locked`) |
| `make build-css` | Build Tailwind CSS |
| `make collectstatic` | Collect static files into `staticfiles/` |
| `make migrate` | Apply migrations |
| `make build` | `install` + `build-css` + `collectstatic` + `migrate` |
| `make run` | Run the local development server |
| `make test` | Run all tests |
| `make lint` | Run Ruff check and format check |
| `make render-start` | Start Gunicorn server (used in production) |
</details>

<details>
<summary><h2>Environment Variables</h2></summary>

| Variable | Required | Description |
| :--- | :--- | :--- |
| `SECRET_KEY` | yes | Django secret key |
| `DATABASE_URL` | yes (in production) | Database connection string. Falls back to SQLite if not set |
| `DEBUG` | no | `True` / `False`. Default is `False` |
| `ALLOWED_HOSTS` | yes (in production) | Comma-separated list of allowed hosts |
| `SENTRY_DSN` | no | DSN for Sentry error tracking. Disabled if not set |
| `SENTRY_ENVIRONMENT` | no | Sentry environment (e.g. `production`). Default is `development` |
</details>

## Deployment

The project is deployed on **Render** as a Web Service with managed **PostgreSQL**:

- **Build Command:** `./build.sh` *(installs `uv`, builds Tailwind CSS, collects static files, and applies migrations)*
- **Start Command:** `make render-start`
- **Secrets:** `SECRET_KEY`, `DATABASE_URL`, and `SENTRY_DSN` are configured via Render Environment Variables and are not stored in the repository.

## Testing and Linting

```bash
make test
make lint
```

**Covered functionality:**
- User CRUD, login/logout, access rights (users can only edit/delete their own profile)
- Status CRUD, deletion protection for statuses linked to tasks
- Label CRUD, deletion protection for labels linked to tasks
- Task CRUD, deletion only by the author, automatic author assignment
- Task filtering: by status, assignee, label, and "only my tasks"

## Continuous Integration

The repository uses [GitHub Actions](https://github.com/features/actions) to run linting and tests automatically.

Workflow file: [`.github/workflows/ci.yml`](.github/workflows/ci.yml)

On every push to `main` and on every pull request, the workflow:

1. Installs dependencies with `uv sync --locked`
2. Runs `make lint` (Ruff check + format check)
3. Runs `make test` (Django test suite)

The CI status is shown by the badge at the top of this README. A red badge means the latest run failed — check the **Actions** tab on GitHub for details.

<details>
<summary><h2>Project Structure</h2></summary>

```text
.
├── manage.py
├── task_manager/          # Django project: settings, urls, wsgi/asgi
├── users/                 # Users: custom User model, registration, login
├── statuses/              # Task statuses
├── labels/                # Task labels
├── tasks/                 # Tasks and filtering
├── templates/             # Shared templates (base.html, index.html)
├── assets/css/            # Tailwind CSS source and compiled stylesheet
├── Makefile
├── build.sh               # Build script for Render
├── pyproject.toml
└── uv.lock
```
</details>

<details>
<summary><h2>Automatic Hexlet tests</h2></summary>

Tests run on every commit. They are triggered by `.github/workflows/hexlet-check.yml` — do not delete or rename this file or the repository.

</details>

## About project
This is the fourth training project of the ["Python Developer"](https://ru.hexlet.io/programs/python) course on [Hexlet.io](https://hexlet.io) - programming school

:octocat: GitHub: [iKogep23](https://github.com/iKogep23)
