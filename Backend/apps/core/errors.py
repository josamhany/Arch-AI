"""Translate application and REST framework exceptions to the shared API shape."""

import logging
from collections.abc import Mapping
from uuid import uuid4

from django.http import HttpRequest, HttpResponse, JsonResponse
from django.views.csrf import csrf_failure as django_csrf_failure
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from .exceptions import DomainError

logger = logging.getLogger(__name__)


def _request_id(request) -> str:
    return getattr(request, "request_id", None) or str(uuid4())


def _details(value) -> dict | list | str:
    if isinstance(value, Mapping):
        return {str(key): _details(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [
            _details(item) if isinstance(item, (Mapping, list, tuple)) else str(item)
            for item in value
        ]
    return str(value)


def _error_body(
    request,
    code: str,
    message: str,
    details: dict | list | str | None = None,
) -> dict:
    return {
        "error": {
            "code": code,
            "message": message,
            "details": details if details is not None else {},
            "request_id": _request_id(request),
        }
    }


def api_exception_handler(exc, context) -> Response:
    """Return all API failures in the Section 12.2 error envelope."""
    request = context.get("request")
    if isinstance(exc, DomainError):
        if exc.status_code >= 500:
            logger.error(
                "Domain exception returned server error type=%s",
                type(exc).__name__,
            )
        return Response(
            _error_body(request, exc.code, exc.message, exc.details),
            status=exc.status_code,
        )

    response = drf_exception_handler(exc, context)
    if response is None:
        logger.error("Unhandled API exception type=%s", type(exc).__name__)
        return Response(
            _error_body(
                request,
                "server_error",
                "An unexpected error occurred.",
            ),
            status=500,
        )

    status_code = response.status_code
    codes = {
        400: "validation_failed",
        401: "not_authenticated",
        403: "permission_denied",
        404: "not_found",
        405: "method_not_allowed",
        429: "throttled",
    }
    code = codes.get(status_code, getattr(exc, "default_code", "server_error"))
    message = (
        str(response.data.get("detail", exc))
        if isinstance(response.data, Mapping)
        else str(exc)
    )
    details = (
        _details(response.data)
        if isinstance(response.data, Mapping) and "detail" not in response.data
        else {}
    )
    if status_code >= 500:
        code = "server_error"
        message = "An unexpected error occurred."
        details = {}
    response.data = _error_body(request, code, message, details)
    return response


def csrf_failure(request: HttpRequest, reason: str = "") -> HttpResponse:
    """Return the standard JSON response for Django CSRF rejections."""
    if not request.path.startswith("/api/v1/"):
        return django_csrf_failure(request, reason)
    request_id = _request_id(request)
    response = JsonResponse(
        _error_body(
            request,
            "csrf_failed",
            "CSRF verification failed.",
        ),
        status=403,
    )
    response["X-Request-ID"] = request_id
    return response
