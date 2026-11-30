"""Backend selection for shared contract tests."""

import pytest

from .mocks.events import MockEventSink
from .registry import ServiceRegistry


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register the backend selector used by every contract test."""
    parser.addoption(
        "--backend",
        action="store",
        choices=("mock", "real", "http"),
        default="mock",
        help="Select the member port backend for contract tests.",
    )


@pytest.fixture
def contract_backend(request: pytest.FixtureRequest) -> str:
    """Return the backend selected on the pytest command line."""
    return request.config.getoption("--backend")


@pytest.fixture
def service_registry(
    contract_backend: str,
    monkeypatch: pytest.MonkeyPatch,
) -> ServiceRegistry:
    """Create an isolated registry and spy-capable event sink per test."""
    event_sink = MockEventSink()
    registry = ServiceRegistry(
        backend_overrides={
            "mentor": contract_backend,
            "knowledge": contract_backend,
            "engineering": contract_backend,
        },
        event_sink=event_sink,
    )
    monkeypatch.setattr("apps.contracts.registry.registry", registry)
    return registry
