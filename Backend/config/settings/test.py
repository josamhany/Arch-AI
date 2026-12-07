"""Test settings, using pytest-django's isolated test database."""

from .base import *  # noqa: E402,F403

DEBUG = False
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
SERVICE_BACKENDS = {"mentor": "mock", "knowledge": "mock", "engineering": "mock"}
