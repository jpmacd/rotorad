from django.apps import AppConfig
from django.db.backends.signals import connection_created
from os import getenv
import logging

logger = logging.getLogger("rotorad")


class PagesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "rotorad.pages"

    def ready(self):
        import rotorad.pages.signals
