from django.apps import AppConfig


class ProgressConfig(AppConfig):
    """Configure progress reporting."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.progress"
