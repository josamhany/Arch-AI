"""Fail when the selected service ports would use local mocks."""

import os

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.contracts.registry import SERVICE_BACKENDS, ServiceRegistry


class Command(BaseCommand):
    help = "Require configured real service implementations for a deployed run."

    def handle(self, *args, **options) -> None:
        mock_ports = [
            name
            for name in SERVICE_BACKENDS
            if settings.SERVICE_BACKENDS.get(name) == "mock"
        ]
        if mock_ports:
            raise CommandError(
                "Mock backends are not allowed for this check: "
                + ", ".join(sorted(mock_ports))
            )
        if (
            settings.SERVICE_BACKENDS.get("mentor") == "real"
            and not os.environ.get("GEMINI_API_KEY", "").strip()
        ):
            raise CommandError("GEMINI_API_KEY is required when mentor=real.")
        registry = ServiceRegistry()
        for name in SERVICE_BACKENDS:
            service = registry._resolve(name)
            self.stdout.write(
                f"{name}: {type(service).__module__}.{type(service).__name__}"
            )
        self.stdout.write(self.style.SUCCESS("Backend configuration is ready."))
