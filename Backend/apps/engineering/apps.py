"""Django application configuration for M4 engineering services."""

from django.apps import AppConfig


class EngineeringConfig(AppConfig):
    """Register M4-owned artifact and export models."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.engineering"
