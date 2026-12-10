"""Tests for graceful degradation when member ports raise PortUnavailable."""

from datetime import UTC, datetime

import pytest
from django.contrib.auth import get_user_model

# pyrefly: ignore[missing-import]
from rest_framework.test import APIClient

from apps.contracts.dtos import StageDTO
from apps.contracts.enums import StageKey, StageStatus
from apps.contracts.ports import PortUnavailable
from apps.contracts.registry import registry
from apps.engineering.services import EngineeringService
from apps.projects.models import Project, ProjectMember

pytestmark = pytest.mark.django_db


def test_workspace_and_progress_degrade_gracefully_on_port_unavailable(monkeypatch):
    user = get_user_model().objects.create_user(
        "degraded@example.test",
        "ArchAI-Secure-Password-42!",
    )
    project = Project.objects.create(
        owner=user,
        title="Degraded check",
        status="active",
        brief_confirmed=True,
    )
    ProjectMember.objects.create(project=project, user=user, role="owner")

    class BrokenArtifactProvider:
        def generate_artifact(self, request):
            raise PortUnavailable("Engineering offline")

    class BrokenMentor:
        def get_mode(self, project_id):
            raise PortUnavailable("Mentor offline")

        def get_stage_map(self, project_id):
            raise PortUnavailable("Mentor offline")

        def list_decisions(self, project_id, stage_key=None):
            return []

        def get_blockers(self, project_id):
            raise PortUnavailable("Blockers offline")

    engineering = EngineeringService(
        stage_provider=lambda _project_id: [
            StageDTO(
                key=StageKey.REQUIREMENTS,
                title="Requirements",
                order=1,
                status=StageStatus.COMPLETED,
                description="",
                entry_conditions=[],
                exit_conditions=[],
                completed_at=datetime.now(UTC),
            )
        ],
        artifact_provider=BrokenArtifactProvider(),
    )
    monkeypatch.setattr(registry, "engineering", lambda: engineering)
    monkeypatch.setattr(registry, "mentor", lambda: BrokenMentor())

    client = APIClient()
    client.force_authenticate(user)

    ws = client.get(f"/api/v1/projects/{project.pk}/workspace")
    assert ws.status_code == 200
    assert set(ws.data["degraded"]) == {
        "stages",
        "blockers",
        "artifacts",
        "mode",
    }
    assert ws.data["stages"] == []
    assert ws.data["mode"] == "learn"
    assert ws.data["artifact_count"] == 0

    prog = client.get(f"/api/v1/projects/{project.pk}/progress")
    assert prog.status_code == 200
    assert set(prog.data["degraded"]) == {"stages", "blockers"}
    assert prog.data["percent_complete"] == 0
