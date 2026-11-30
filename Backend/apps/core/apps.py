from django.apps import AppConfig


class CoreConfig(AppConfig):
    """Configure shared platform primitives."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.core"
