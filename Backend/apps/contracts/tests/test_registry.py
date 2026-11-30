"""Service registry backend selection and failure behavior."""

import pytest
from django.core.exceptions import ImproperlyConfigured

from apps.contracts.mocks.mentor import MockMentor


def test_registry_resolves_and_caches_configured_mock(service_registry) -> None:
    assert isinstance(service_registry.mentor(), MockMentor)
    assert service_registry.mentor() is service_registry.mentor()


def test_registry_reports_missing_real_service_clearly() -> None:
    from apps.contracts.registry import ServiceRegistry

    registry = ServiceRegistry(
        backend_overrides={
            "mentor": "real",
            "knowledge": "mock",
            "engineering": "mock",
        }
    )
    with pytest.raises(ImproperlyConfigured, match="apps.orchestration.services"):
        registry.mentor()


def test_registry_reports_http_backends_as_unconfigured() -> None:
    from apps.contracts.registry import ServiceRegistry

    registry = ServiceRegistry(
        backend_overrides={
            "mentor": "http",
            "knowledge": "mock",
            "engineering": "mock",
        }
    )
    with pytest.raises(ImproperlyConfigured, match="HTTP clients"):
        registry.mentor()
