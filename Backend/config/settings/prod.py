"""Production settings."""

from .base import *  # noqa: F403

DEBUG = False
if SECRET_KEY == "change-me":  # noqa: F405
    from django.core.exceptions import ImproperlyConfigured

    raise ImproperlyConfigured("Set a non-placeholder SECRET_KEY for production.")
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
