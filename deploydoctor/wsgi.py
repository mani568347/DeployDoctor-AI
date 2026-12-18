"""WSGI entry point. Loaded when the server starts, so the startup log lands
in both the terminal and application.log."""
import logging
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "deploydoctor.settings")

application = get_wsgi_application()

logging.getLogger("app").info("DeployDoctor Demo App started successfully")
