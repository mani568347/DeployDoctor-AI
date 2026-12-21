"""Django settings for the DeployDoctor Demo App.

Keep this minimal and beginner-friendly. No database, no auth, no admin.
"""
import os
import urllib.parse
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Secrets come from the environment in production (Render sets these).
# The fallback is dev-only: never run a real deployment without SECRET_KEY.
SECRET_KEY = os.environ.get(
    "SECRET_KEY", "django-insecure-deploydoctor-demo-do-not-use-in-production"
)

# DEBUG defaults to True for local development; set DEBUG=false in Render.
DEBUG = os.environ.get("DEBUG", "true").lower() == "true"

# When to write logs to application.log. On by default for local dev; set
# false in production (Render) where the filesystem is ephemeral - there the
# console/stdout handler is what Render actually captures.
LOG_TO_FILE = os.environ.get("LOG_TO_FILE", "true").lower() == "true"

# Comma-separated allowed hosts from the environment; '*' for local dev.
# In production, set ALLOWED_HOSTS to your Render domain.
ALLOWED_HOSTS = [
    h.strip()
    for h in os.environ.get("ALLOWED_HOSTS", "*").split(",")
    if h.strip()
]

# Allow the Render domain to send cross-origin cookies (used by Django's
# CSRF protection on POST requests from the deployed URL).
CSRF_TRUSTED_ORIGINS = [
    o.strip()
    for o in os.environ.get("CSRF_TRUSTED_ORIGINS", "").split(",")
    if o.strip()
]

# Render terminates TLS and forwards the original scheme, so trust that header.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# HTTPS + secure cookies only when deployed (LOG_TO_FILE=false on Render,
# true locally). Render terminates TLS, so the proxy header above is trusted.
SECURE_SSL_REDIRECT = not LOG_TO_FILE
SECURE_HSTS_SECONDS = 60 * 60 * 24 * 7 if not LOG_TO_FILE else 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = not LOG_TO_FILE
SECURE_HSTS_PRELOAD = not LOG_TO_FILE
CSRF_COOKIE_SECURE = not LOG_TO_FILE

INSTALLED_APPS = [
    "app",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    # Logs every request path + status code + duration. This is the line that
    # shows up in application.log for the home/health/API requests.
    "app.middleware.RequestLoggerMiddleware",
]

ROOT_URLCONF = "deploydoctor.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {},
    },
]

WSGI_APPLICATION = "deploydoctor.wsgi.application"

# This demo uses no database on main.
# EXP-005 fault (lab-only): a Postgres backend driven by a single env var,
# EXP005_DATABASE_URL. Unset or malformed keeps DATABASES empty; when set it
# points /health/ at a real connection. No default — one variable.
DATABASES = {}
_exp005_db_url = os.environ.get("EXP005_DATABASE_URL", "").strip()
if _exp005_db_url:
    _exp005_parsed = urllib.parse.urlparse(_exp005_db_url)
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": _exp005_parsed.path.lstrip("/"),
            "USER": _exp005_parsed.username,
            "PASSWORD": _exp005_parsed.password,
            "HOST": _exp005_parsed.hostname,
            "PORT": str(_exp005_parsed.port) if _exp005_parsed.port else "5432",
        }
    }

# ---------------------------------------------------------------------------
# Logging: every line carries a timestamp, level and logger name.
# The console handler (stdout) is always on so Render captures logs.
# The file handler (application.log) is optional - on by default for local
# dev, disabled in production (set LOG_TO_FILE=false) because Render's
# filesystem is ephemeral and file logs are not retained.
# ---------------------------------------------------------------------------
_log_handlers = {
    "console": {"class": "logging.StreamHandler", "formatter": "detailed"},
}
if LOG_TO_FILE:
    _log_handlers["file"] = {
        "class": "logging.FileHandler",
        "filename": os.path.join(BASE_DIR, "application.log"),
        "formatter": "detailed",
    }
_log_handler_names = ["file", "console"] if LOG_TO_FILE else ["console"]

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "detailed": {
            "format": "[%(asctime)s] %(levelname)s %(name)s - %(message)s",
            "datefmt": "%Y-%m-%d %H:%M:%S",
        },
    },
    "handlers": _log_handlers,
    "loggers": {
        # Captures app startup and request errors / "Not Found" warnings.
        "django": {
            "handlers": _log_handler_names,
            "level": "INFO",
            "propagate": False,
        },
        # Keep this at WARNING so each request is logged exactly once, by
        # our middleware; avoid the duplicate per-request line.
        "django.server": {
            "handlers": _log_handler_names,
            "level": "WARNING",
            "propagate": False,
        },
        # Our middleware request logs + startup log.
        "app": {
            "handlers": _log_handler_names,
            "level": "INFO",
            "propagate": False,
        },
    },
    "root": {
        "handlers": _log_handler_names,
        "level": "WARNING",
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
