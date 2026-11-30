"""Authentication helpers used by session-authenticated APIs."""

from rest_framework.authentication import SessionAuthentication


class SessionAuthentication401(SessionAuthentication):
    """Make unauthenticated session-protected API calls return HTTP 401."""

    def authenticate_header(self, request) -> str:
        return "Session"
