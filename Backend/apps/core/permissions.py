"""Reusable role, project, assignment, and service-token permissions."""

import hmac

from django.apps import apps
from django.conf import settings
from rest_framework.permissions import BasePermission


class IsLearner(BasePermission):
    """Allow active learner accounts."""

    def has_permission(self, request, view) -> bool:
        user = request.user
        return bool(
            user and user.is_authenticated and user.is_active and user.role == "learner"
        )


class IsInstructor(BasePermission):
    """Allow active instructor accounts."""

    def has_permission(self, request, view) -> bool:
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and user.role == "instructor"
        )


class IsProjectMember(BasePermission):
    """Delegate membership checks to the project model's domain method."""

    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user
        is_member = getattr(obj, "is_member", None)
        return bool(
            user and user.is_authenticated and callable(is_member) and is_member(user)
        )


class IsProjectOwner(BasePermission):
    """Allow only the project owner."""

    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user
        if not user or not user.is_authenticated:
            return False
        role_of = getattr(obj, "role_of", None)
        if callable(role_of):
            return role_of(user) == "owner"
        return getattr(obj, "owner_id", None) == user.pk


class IsAssignedInstructor(BasePermission):
    """Allow an instructor assigned to the owner of the target project."""

    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user
        owner = getattr(obj, "owner", None)
        if (
            not user
            or not user.is_authenticated
            or not user.is_active
            or user.role != "instructor"
            or owner is None
        ):
            return False
        try:
            assignment_model = apps.get_model("instructor", "InstructorAssignment")
        except LookupError:
            return False
        return assignment_model.objects.filter(
            instructor=user,
            learner=owner,
            active=True,
        ).exists()


class IsServiceCaller(BasePermission):
    """Authenticate service-to-service requests with a constant-time compare."""

    def has_permission(self, request, view) -> bool:
        configured_token = settings.SERVICE_TOKEN
        authorization = request.headers.get("Authorization", "")
        scheme, separator, supplied_token = authorization.partition(" ")
        return bool(
            configured_token
            and separator
            and scheme == "Service"
            and hmac.compare_digest(
                supplied_token.encode("utf-8"),
                configured_token.encode("utf-8"),
            )
        )
