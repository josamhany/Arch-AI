from django.apps import AppConfig


class AccountsConfig(AppConfig):
    """Configure accounts and learner profiles."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.accounts"

    def ready(self) -> None:
        """Register account signals after app models are loaded."""
        from . import signals  # noqa: F401
