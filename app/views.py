"""Views. Kept deliberately small: three views, no models, no database."""
from django.http import HttpResponse, JsonResponse


def home(request):
    return HttpResponse(
        "<html><head><title>DeployDoctor Demo App</title></head>"
        "<body><h1>Welcome to DeployDoctor Demo App</h1></body></html>"
    )


def health(request):
    return HttpResponse("Application is running successfully")


def api_status(request):
    return JsonResponse({"status": "success", "message": "Application is running"})
