"""Root URL configuration. All routes live under / and are delegated to the app."""
from django.urls import include, path

urlpatterns = [
    path("", include("app.urls")),
]
