"""Request ID middleware and logging context."""

import logging
import re
from contextvars import ContextVar
from uuid import uuid4

from django.http import HttpRequest, HttpResponse, HttpResponseRedirect

request_id_context: ContextVar[str | None] = ContextVar("request_id", default=None)
_REQUEST_ID_PATTERN = re.compile(r"[A-Za-z0-9._:-]{1,128}\Z")


def current_request_id() -> str | None:
    """Return the request ID active in this execution context."""
    return request_id_context.get()


class RequestIDLogFilter(logging.Filter):
    """Attach the active request ID to log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = current_request_id() or "-"
        return True


class RequestIDMiddleware:
    """Read or create a request ID and return it in the response header."""

    def __init__(self, get_response) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        supplied = request.headers.get("X-Request-ID", "")
        request_id = (
            supplied if _REQUEST_ID_PATTERN.fullmatch(supplied) else str(uuid4())
        )
        request.request_id = request_id
        token = request_id_context.set(request_id)
        try:
            response = self.get_response(request)
        finally:
            request_id_context.reset(token)
        response["X-Request-ID"] = request_id
        return response


class OnboardingGateMiddleware:
    """Redirect incomplete learners away from learner project pages."""

    protected_prefixes = ("/projects/",)
    exemptions = (
        "/onboarding/",
        "/login/",
        "/register/",
        "/api/",
        "/admin/",
        "/static/",
        "/media/",
    )

    def __init__(self, get_response) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        path = request.path
        if (
            path.startswith(self.protected_prefixes)
            and not path.startswith(self.exemptions)
            and request.user.is_authenticated
            and getattr(request.user, "role", None) == "learner"
            and not request.user.profile.onboarding_completed
        ):
            return HttpResponseRedirect("/onboarding/")
        return self.get_response(request)
