"""Parameterized coverage for the endpoint permission matrix."""

from uuid import uuid4

import pytest
from django.contrib.auth import get_user_model
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from apps.instructor.models import InstructorAssignment
from apps.projects.models import Project, ProjectMember

SERVICE_TOKEN = "test-service-token"
ROLES = ("anonymous", "learner", "instructor", "member", "owner", "assigned", "service")
GROUPS = (
    ("E-01 to E-03", "get", "/api/v1/auth/csrf", None, ROLES),
    ("E-04 to E-09", "get", "/api/v1/profile", None, ROLES[1:-1]),
    (
        "E-10 to E-12",
        "get",
        "/api/v1/onboarding/questions",
        None,
        ROLES[1:2] + ROLES[3:5],
    ),
    (
        "E-13 and E-14",
        "post",
        "/api/v1/projects",
        {"title": "Matrix project"},
        ("learner", "member", "owner"),
    ),
    (
        "E-15 E-18 E-21 E-24 E-26",
        "get",
        "/api/v1/projects/{project_id}",
        None,
        ("member", "owner"),
    ),
    (
        "E-16 E-17 E-19 E-20 E-25 E-27 E-28 E-39 E-40",
        "patch",
        "/api/v1/projects/{project_id}",
        {"title": "Updated project"},
        ("owner",),
    ),
    (
        "E-22 and E-23",
        "get",
        "/api/v1/projects/{project_id}/files",
        None,
        ("member", "owner"),
    ),
    (
        "E-29 to E-38 and E-41",
        "get",
        "/api/v1/projects/{project_id}/workspace",
        None,
        ("member", "owner"),
    ),
    (
        "E-42",
        "get",
        "/api/v1/projects/{project_id}/progress",
        None,
        ("member", "owner", "assigned"),
    ),
    ("E-43 to E-46", "get", "/api/v1/me/xp", None, ROLES[1:-1]),
    (
        "E-47",
        "post",
        "/api/v1/internal/events",
        "service_event",
        ("service",),
    ),
    (
        "E-48 to E-50",
        "get",
        "/api/v1/instructor/learners",
        None,
        ("instructor", "assigned"),
    ),
    ("E-51", "get", "/api/v1/health", None, ROLES),
)
PERMISSION_CASES = [(group[0], role, group) for group in GROUPS for role in ROLES]


@pytest.mark.django_db
@pytest.mark.parametrize(("group_name", "caller_role", "group"), PERMISSION_CASES)
@override_settings(SERVICE_TOKEN=SERVICE_TOKEN)
def test_permission_matrix(group_name, caller_role, group):
    method, path, body, allowed_roles = group[1:]
    user_model = get_user_model()
    suffix = uuid4().hex
    owner = user_model.objects.create_user(
        f"owner-{suffix}@example.test",
        "ArchAI-Secure-Password-42!",
    )
    owner.profile.onboarding_completed = True
    owner.profile.save(update_fields=["onboarding_completed"])
    member = user_model.objects.create_user(
        f"member-{suffix}@example.test",
        "ArchAI-Secure-Password-42!",
    )
    member.profile.onboarding_completed = True
    member.profile.save(update_fields=["onboarding_completed"])
    learner = user_model.objects.create_user(
        f"learner-{suffix}@example.test",
        "ArchAI-Secure-Password-42!",
    )
    learner.profile.onboarding_completed = True
    learner.profile.save(update_fields=["onboarding_completed"])
    instructor = user_model.objects.create_instructor(
        f"instructor-{suffix}@example.test",
        "ArchAI-Secure-Password-42!",
        full_name="Instructor",
    )
    assigned = user_model.objects.create_instructor(
        f"assigned-{suffix}@example.test",
        "ArchAI-Secure-Password-42!",
        full_name="Assigned Instructor",
    )
    project = Project.objects.create(
        owner=owner,
        title="Permission matrix project",
        status="active",
        brief={"problem": "A project problem", "scope": ["A first feature"]},
        brief_confirmed=True,
    )
    ProjectMember.objects.create(project=project, user=owner, role="owner")
    ProjectMember.objects.create(project=project, user=member, role="collaborator")
    InstructorAssignment.objects.create(instructor=assigned, learner=owner)
    callers = {
        "learner": learner,
        "instructor": instructor,
        "member": member,
        "owner": owner,
        "assigned": assigned,
    }
    client = APIClient()
    if caller_role in callers:
        client.force_authenticate(callers[caller_role])
    if caller_role == "service" and group_name == "E-47":
        body = {
            "event_id": str(uuid4()),
            "type": "project.created",
            "occurred_at": timezone.now().isoformat(),
            "user_id": str(owner.pk),
            "project_id": str(project.pk),
            "stage_key": None,
            "payload": {},
        }
        client.credentials(HTTP_AUTHORIZATION=f"Service {SERVICE_TOKEN}")
    path = path.format(project_id=project.pk)
    response = (
        getattr(client, method)(path, body, format="json")
        if body
        else getattr(client, method)(path)
    )

    if caller_role in allowed_roles:
        assert 200 <= response.status_code < 300, (
            group_name,
            caller_role,
            response.status_code,
            getattr(response, "data", None),
        )
    else:
        assert response.status_code in {401, 403, 404}, (
            group_name,
            caller_role,
            response.status_code,
        )
