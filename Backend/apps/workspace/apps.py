from django.apps import AppConfig


class WorkspaceConfig(AppConfig):
    """Configure workspace gateways and mocks."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.workspace"
