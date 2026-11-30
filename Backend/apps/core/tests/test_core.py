"""Core utility, permission, error-envelope, and request-ID tests."""

import hashlib
from io import BytesIO
from types import SimpleNamespace

import pytest
from django.test import override_settings
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.core.middleware import current_request_id
from apps.core.models import BaseModel
from apps.core.pagination import StandardPagination
from apps.core.permissions import (
    IsAssignedInstructor,
    IsInstructor,
    IsLearner,
    IsProjectMember,
    IsProjectOwner,
    IsServiceCaller,
)
from apps.core.utils import sha256_file, truncate, utcnow

pytestmark = pytest.mark.django_db


def test_base_model_and_shared_utilities() -> None:
    content = b"archai"
    file_obj = BytesIO(content)
    file_obj.seek(2)

    assert BaseModel._meta.abstract is True
    assert sha256_file(file_obj) == hashlib.sha256(content[2:]).hexdigest()
    assert file_obj.tell() == 2
    assert truncate("abcdef", 3) == "abc"
    assert utcnow().utcoffset().total_seconds() == 0
    with pytest.raises(ValueError):
        truncate("text", -1)


def test_standard_pagination_configuration() -> None:
    assert StandardPagination.page_size == 20
    assert StandardPagination.page_size_query_param == "page_size"
    assert StandardPagination.max_page_size == 100


def test_role_and_project_permissions() -> None:
    learner = User.objects.create_user(
        "learner@example.test",
        "ArchAI-Secure-Password-42!",
        full_name="Learner",
    )
    instructor = User.objects.create_instructor(
        "instructor@example.test",
        "ArchAI-Secure-Password-42!",
        full_name="Instructor",
    )

    learner_request = SimpleNamespace(user=learner)
    instructor_request = SimpleNamespace(user=instructor)

    class Project:
        owner_id = learner.pk

        def is_member(self, user) -> bool:
            return user.pk == learner.pk

        def role_of(self, user) -> str | None:
            return "owner" if user.pk == learner.pk else None

    project = Project()
    assert IsLearner().has_permission(learner_request, None)
    assert not IsInstructor().has_permission(learner_request, None)
    assert IsInstructor().has_permission(instructor_request, None)
    assert IsProjectMember().has_object_permission(learner_request, None, project)
    assert IsProjectOwner().has_object_permission(learner_request, None, project)
    assert not IsProjectOwner().has_object_permission(
        instructor_request,
        None,
        project,
    )


def test_assigned_instructor_permission_fails_closed_without_assignment_model() -> None:
    instructor = User.objects.create_instructor(
        "instructor@example.test",
        "ArchAI-Secure-Password-42!",
        full_name="Instructor",
    )
    learner = User.objects.create_user(
        "learner@example.test",
        "ArchAI-Secure-Password-42!",
        full_name="Learner",
    )
    request = SimpleNamespace(user=instructor)
    project = SimpleNamespace(owner=learner)

    assert not IsAssignedInstructor().has_object_permission(request, None, project)


@override_settings(SERVICE_TOKEN="service-test-token")
def test_service_permission_uses_the_service_authorization_scheme() -> None:
    from django.test import RequestFactory

    factory = RequestFactory()
    permission = IsServiceCaller()
    valid_request = factory.get(
        "/api/v1/internal/events",
        HTTP_AUTHORIZATION="Service service-test-token",
    )
    invalid_request = factory.get(
        "/api/v1/internal/events",
        HTTP_AUTHORIZATION="Service wrong-token",
    )

    assert permission.has_permission(valid_request, None)
    assert not permission.has_permission(invalid_request, None)


def test_request_id_is_echoed_and_returned_in_standard_errors() -> None:
    explicit = APIClient().get(
        "/api/v1/auth/me",
        HTTP_X_REQUEST_ID="core-test-123",
    )
    generated = APIClient().get("/api/v1/auth/me")

    assert explicit.status_code == generated.status_code == 401
    assert explicit["X-Request-ID"] == "core-test-123"
    assert explicit.data["error"]["request_id"] == "core-test-123"
    assert generated["X-Request-ID"]
    assert generated.data["error"]["request_id"] == generated["X-Request-ID"]
    assert current_request_id() is None
