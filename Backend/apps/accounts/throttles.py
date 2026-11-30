"""IP and email throttles for public authentication endpoints."""

import hashlib

from rest_framework.throttling import AnonRateThrottle


class LoginRateThrottle(AnonRateThrottle):
    """Limit login attempts per source IP."""

    scope = "login"


class LoginEmailRateThrottle(AnonRateThrottle):
    """Limit login attempts per normalized email without caching the address."""

    scope = "login"

    def get_cache_key(self, request, view) -> str | None:
        email = request.data.get("email")
        if not isinstance(email, str) or not email.strip():
            return None
        email_hash = hashlib.sha256(email.strip().lower().encode("utf-8")).hexdigest()
        return self.cache_format % {"scope": self.scope, "ident": email_hash}


class RegisterRateThrottle(AnonRateThrottle):
    """Limit registrations per source IP."""

    scope = "register"
