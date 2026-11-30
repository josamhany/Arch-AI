from django.apps import AppConfig


class InstructorConfig(AppConfig):
    """Configure instructor assignments and reporting."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.instructor"
