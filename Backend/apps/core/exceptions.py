"""Domain exceptions shared by application services and ports."""

from typing import Any


class DomainError(Exception):
    """Base exception carrying an API-ready domain error description."""

    code = "domain_error"
    status_code = 500

    def __init__(
        self,
        message: str,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}


class NotFound(DomainError):
    """A requested object does not exist or is intentionally hidden."""

    code = "not_found"
    status_code = 404


class PermissionDenied(DomainError):
    """The caller is not allowed to perform an operation."""

    code = "permission_denied"
    status_code = 403


class ValidationFailed(DomainError):
    """Input does not satisfy the application contract."""

    code = "validation_failed"
    status_code = 400


class Conflict(DomainError):
    """The requested operation conflicts with current state."""

    code = "conflict"
    status_code = 409


class UpstreamUnavailable(DomainError):
    """A required port implementation is unavailable."""

    code = "upstream_unavailable"
    status_code = 503


class InvalidCredentials(DomainError):
    """The supplied login identifier or password is invalid."""

    code = "invalid_credentials"
    status_code = 401


class AccountDisabled(DomainError):
    """The account exists but is inactive."""

    code = "account_disabled"
    status_code = 403
