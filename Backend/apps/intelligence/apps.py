"""Django application configuration for M3 intelligence services."""

from django.apps import AppConfig


class IntelligenceConfig(AppConfig):
    """Register M3-owned knowledge models and services."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.intelligence"
