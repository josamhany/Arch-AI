import pytest
from django.core.exceptions import ImproperlyConfigured

from config.settings.base import parse_service_backends


def test_parse_service_backends_returns_configured_backends() -> None:
    parsed = parse_service_backends("mentor=mock,knowledge=real,engineering=http")

    assert parsed == {
        "mentor": "mock",
        "knowledge": "real",
        "engineering": "http",
    }


@pytest.mark.parametrize(
    "value",
    [
        "mentor=mock,knowledge=mock",
        "mentor=mock,knowledge=mock,engineering=unknown",
        "mentor=mock,mentor=real,knowledge=mock,engineering=mock",
    ],
)
def test_parse_service_backends_rejects_invalid_values(value: str) -> None:
    with pytest.raises(ImproperlyConfigured):
        parse_service_backends(value)
