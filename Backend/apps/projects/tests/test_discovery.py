"""Discovery gateway and brief tests."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.projects.models import Project, ProjectMember

pytestmark = pytest.mark.django_db


def test_discovery_uses_mock_questions_then_stores_mock_brief():
    user = get_user_model().objects.create_user(
        "discovery@example.test",
        "ArchAI-Secure-Password-42!",
    )
    project = Project.objects.create(owner=user, title="Discovery project")
    ProjectMember.objects.create(project=project, user=user, role="owner")
    client = APIClient()
    client.force_authenticate(user)
    payload = {"idea_text": "A support bot for independent shop owners"}

    questions = client.post(
        f"/api/v1/projects/{project.pk}/discovery/start",
        payload,
        format="json",
    )
    brief = client.post(
        f"/api/v1/projects/{project.pk}/discovery/start",
        payload,
        format="json",
    )

    assert questions.status_code == 200
    assert questions.data["status"] == "questions"
    assert len(questions.data["questions"]) == 3
    assert brief.data["status"] == "brief_ready"
    assert brief.data["brief"]["problem"] == payload["idea_text"]
    project.refresh_from_db()
    assert project.status == "discovery"


def test_brief_confirmation_activates_project_and_rejects_repeat():
    user = get_user_model().objects.create_user(
        "brief@example.test",
        "ArchAI-Secure-Password-42!",
    )
    project = Project.objects.create(
        owner=user,
        title="Brief project",
        brief={"problem": "A problem", "scope": ["A first feature"]},
    )
    ProjectMember.objects.create(project=project, user=user, role="owner")
    client = APIClient()
    client.force_authenticate(user)

    confirmed = client.post(f"/api/v1/projects/{project.pk}/brief/confirm")
    repeated = client.post(f"/api/v1/projects/{project.pk}/brief/confirm")

    assert confirmed.status_code == 200
    project.refresh_from_db()
    assert project.status == "active"
    assert project.brief_confirmed is True
    assert repeated.status_code == 409
