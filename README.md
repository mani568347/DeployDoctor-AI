# DeployDoctor Demo App

A minimal Django application used to generate deployment logs for an AI-based
deployment failure analysis project. No database, no auth, no frontend
frameworks. Deploys to [Render](https://render.com) with Gunicorn.

## Pages

| Route            | What it does                                            |
|------------------|---------------------------------------------------------|
| `/`              | Home page with the heading "Welcome to DeployDoctor Demo App" |
| `/health/`       | Returns the plain text "Application is running successfully" |
| `/api/status/`   | Returns `{"status": "success", "message": "Application is running"}` |

**Health-check URL (use for Render health checks / monitoring):** `/health/`

## Prerequisites

- Python 3.10 or newer

## Installation

```bash
python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
```

## Running locally

```bash
python manage.py runserver
```

Then open:

- http://127.0.0.1:8000/
- http://127.0.0.1:8000/health/
- http://127.0.0.1:8000/api/status/

## Environment variables

All of these are optional locally (safe dev defaults apply) and are set by
Render in production:

| Variable               | Purpose                                              | Local default |
|------------------------|------------------------------------------------------|---------------|
| `SECRET_KEY`           | Django secret key. **Must be set in production.**    | insecure dev key |
| `DEBUG`                | Debug mode (`true`/`false`)                          | `true` |
| `ALLOWED_HOSTS`        | Comma-separated allowed hostnames                    | `*` |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated trusted origins for CSRF cookies     | none |
| `LOG_TO_FILE`          | Also write logs to `application.log` (`true`/`false`)| `true` |

Local example (optional — defaults work without it):

```bash
set DEBUG=true            # Windows PowerShell/cmd
# export DEBUG=true       # macOS / Linux
```

## Deploying to Render

The project includes a [`render.yaml`](render.yaml) blueprint.

1. Push this project to a GitHub repository.
2. In Render, choose **New → Blueprint** and select the repository
   (or paste the `render.yaml` contents). Render creates the web service
   with:
   - build command: `pip install -r requirements.txt`
   - start command: `gunicorn deploydoctor.wsgi:application`
   - health check: `/health/`
3. In the Render dashboard, set these env vars on the service:
   - `SECRET_KEY` — a long random string (Render can generate one)
   - `ALLOWED_HOSTS` — your service domain, e.g. `deploydoctor-demo.onrender.com`
   - `CSRF_TRUSTED_ORIGINS` — `https://deploydoctor-demo.onrender.com`
   - `DEBUG=false`, `LOG_TO_FILE=false` (already in the blueprint; adjust
     `ALLOWED_HOSTS`/`CSRF_TRUSTED_ORIGINS` in the blueprint to your real
     service name before deploying)
4. Deploy. The app logs startup, requests, warnings and full exception
   tracebacks to **stdout**, which Render captures and shows in its
   **Logs** tab.

## Logging

All log lines carry a timestamp, level and logger name:

```
[2026-12-18 18:30:01] INFO app.requests - GET /health/ -> 200 (3.1 ms)
[2026-12-18 18:30:05] ERROR django.request - Internal Server Error: /x/
Traceback (most recent call last): ...
```

- **Application startup** — "DeployDoctor Demo App started successfully"
- **Homepage / health / API requests** — method, path, status code, duration
- **Errors and exceptions** — full stack traces via Django's `django.request`
  logger (404s are logged as warnings by `django.server`)

Locally, logs go to **both the terminal and `application.log`**. On Render,
logs go to **stdout only** (`LOG_TO_FILE=false`) because Render's filesystem
is ephemeral — do not rely on `application.log` for permanent storage.

## Database note

This demo uses **no database** (`DATABASES = {}`). It is safe to keep SQLite
if you later add models, but know that **SQLite data does not persist across
Render redeploys or instance replacement** — use Render's PostgreSQL if you
need durable data.
