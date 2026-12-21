"""Views. Kept deliberately small: three views, no models, no database.
EXP-005 fault (lab-only): /health/ additionally runs a DB health query, so a
broken EXP005_DATABASE_URL surfaces as a 500 on that endpoint only.
"""
from django.conf import settings
from django.db import ProgrammingError
from django.http import HttpResponse, JsonResponse


def home(request):
    return HttpResponse(
        "<html><head><title>DeployDoctor Demo App</title></head>"
        "<body><h1>Welcome to DeployDoctor Demo App</h1></body></html>"
    )


def health(request):
    # EXP-005 fault (lab-only): prove the database is reachable before reporting
    # health. With DATABASES empty (no EXP005_DATABASE_URL) this is a no-op;
    # with a set value it succeeds or raises OperationalError -> 500.
    if settings.DATABASES:
        try:
            from django.db import connection
            with connection.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        except ProgrammingError:
            # No database configured (main behaviour).
            pass
    return HttpResponse("Application is running successfully")


def api_status(request):
    return JsonResponse({"status": "success", "message": "Application is running"})
