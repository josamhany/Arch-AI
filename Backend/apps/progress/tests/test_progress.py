"""Progress and database-only dashboard tests."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.projects.models import Project, ProjectMember

pytestmark = pytest.mark.django_db


def test_dashboard_uses_cached_project_fields_without_port_calls(monkeypatch):
    user = get_user_model().objects.create_user(
        "dashboard@example.test",
        "ArchAI-Secure-Password-42!",
    )
    project = Project.objects.create(
        owner=user,
        title="Cached project",
        status="active",
        cached_stage_key="database",
        cached_progress_pct=40,
    )
    ProjectMember.objects.create(project=project, user=user, role="owner")

    def fail_if_called():
        raise AssertionError("The dashboard must not call member ports.")

    monkeypatch.setattr("apps.contracts.registry.registry.mentor", fail_if_called)
    client = APIClient()
    client.force_authenticate(user)

    response = client.get("/api/v1/me/dashboard")

    assert response.status_code == 200
    assert response.data["projects"][0]["cached_stage_key"] == "database"
    assert response.data["projects"][0]["cached_progress_pct"] == 40
