"""Register the mock-only workspace state model with Django."""

from .mocks.models import MockMentorState

__all__ = ["MockMentorState"]
