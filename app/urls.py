"""URL routes for the app."""
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("health/", views.health, name="health"),
    path("api/status/", views.api_status, name="api_status"),
]
