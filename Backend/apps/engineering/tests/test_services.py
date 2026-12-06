"""Persistence, approval, and export behavior for the M4 engineering service."""

from datetime import UTC, datetime
from io import BytesIO
from zipfile import ZipFile

import pytest
from django.contrib.auth import get_user_model
from django.test import override_settings
from rest_framework.test import APIClient

from apps.contracts.dtos import StageDTO
from apps.contracts.enums import EventType, ExportKind, StageKey, StageStatus
from apps.contracts.mocks.events import MockEventSink
from apps.contracts.ports import EngineeringPort, PortUnavailable
from apps.contracts.registry import ServiceRegistry
from apps.core.exceptions import Conflict, PermissionDenied
from apps.engineering.models import ArtifactRecord, ExportRecord
from apps.engineering.services import EngineeringService
from apps.projects.models import Project, ProjectMember

pytestmark = pytest.mark.django_db(transaction=True)


def _stage(key: StageKey, status: StageStatus) -> StageDTO:
    return StageDTO(
        key=key,
        title=key.value.replace("_", " ").title(),
        order=1,
        status=status,
        description="",
        entry_conditions=[],
        exit_conditions=[],
        completed_at=datetime.now(UTC) if status == StageStatus.COMPLETED else None,
    )


def _user(email: str):
    return get_user_model().objects.create_user(
        email,
        "ArchAI-Secure-Password-42!",
    )


def _project(owner):
    project = Project.objects.create(
        owner=owner,
        title="Support Chatbot",
        idea_text="Help small shops answer order questions.",
        brief={
            "problem": "Shop owners need faster order support.",
            "target_users": ["Shop owners"],
            "scope": ["Answer order questions"],
            "assumptions": [],
            "open_questions": [],
        },
        status="active",
        brief_confirmed=True,
    )
    ProjectMember.objects.create(project=project, user=owner, role="owner")
    return project


def _service(*stages, event_sink=None):
    return EngineeringService(
        stage_provider=lambda _project_id: list(stages),
        event_sink=event_sink,
    )


def test_registry_resolves_real_engineering_port():
    registry = ServiceRegistry(
        backend_overrides={
            "mentor": "mock",
            "knowledge": "mock",
            "engineering": "real",
        }
    )

    assert isinstance(registry.engineering(), EngineeringPort)


def test_completed_stages_create_project_specific_artifacts_once():
    owner = _user("engineering-artifacts@example.test")
    project = _project(owner)
    service = _service(
        _stage(StageKey.REQUIREMENTS, StageStatus.COMPLETED),
        _stage(StageKey.ARCHITECTURE, StageStatus.CURRENT),
    )

    first = service.list_artifacts(project.pk, None)
    second = service.list_artifacts(project.pk, None)

    assert len(first) == 1
    assert first[0].stage_key == StageKey.REQUIREMENTS
    assert "Shop owners need faster order support." in first[0].content
    assert second[0].id == first[0].id
    assert ArtifactRecord.objects.filter(project=project).count() == 1


def test_approval_is_owner_only_and_publishes_one_event():
    owner = _user("engineering-owner@example.test")
    collaborator = _user("engineering-collaborator@example.test")
    project = _project(owner)
    ProjectMember.objects.create(
        project=project,
        user=collaborator,
        role="collaborator",
    )
    event_sink = MockEventSink()
    service = _service(
        _stage(StageKey.REQUIREMENTS, StageStatus.COMPLETED),
        event_sink=event_sink,
    )
    artifact = service.list_artifacts(project.pk, None)[0]

    with pytest.raises(PermissionDenied):
        service.approve_artifact(collaborator.pk, project.pk, artifact.id)

    approved = service.approve_artifact(owner.pk, project.pk, artifact.id)

    assert approved.status.value == "approved"
    assert approved.approved_at is not None
    assert [event.type for event in event_sink.events] == [EventType.ARTIFACT_APPROVED]
    with pytest.raises(PermissionDenied):
        service.request_export(collaborator.pk, project.pk, ExportKind.ZIP)
    with pytest.raises(Conflict, match="already been approved"):
        service.approve_artifact(owner.pk, project.pk, artifact.id)
    assert len(event_sink.events) == 1


def test_zip_export_contains_only_approved_artifacts_and_download_is_private(tmp_path):
    owner = _user("engineering-export@example.test")
    collaborator = _user("engineering-export-collaborator@example.test")
    outsider = _user("engineering-outsider@example.test")
    project = _project(owner)
    ProjectMember.objects.create(
        project=project,
        user=collaborator,
        role="collaborator",
    )
    event_sink = MockEventSink()
    service = _service(
        _stage(StageKey.REQUIREMENTS, StageStatus.COMPLETED),
        _stage(StageKey.ARCHITECTURE, StageStatus.COMPLETED),
        event_sink=event_sink,
    )
    with override_settings(MEDIA_ROOT=tmp_path):
        artifacts = service.list_artifacts(project.pk, None)
        service.approve_artifact(owner.pk, project.pk, artifacts[0].id)
        export = service.request_export(owner.pk, project.pk, ExportKind.ZIP)
        export_record = ExportRecord.objects.get(pk=export.id)
        with export_record.file.open("rb") as stream:
            archive = ZipFile(BytesIO(stream.read()))
            names = archive.namelist()

        assert export.status.value == "ready"
        assert export.download_url.endswith(f"/exports/{export.id}/download")
        assert "README.md" in names
        assert len([name for name in names if name.startswith("artifacts/")]) == 1
        assert (
            sum(event.type == EventType.EXPORT_CREATED for event in event_sink.events)
            == 1
        )

        client = APIClient()
        client.force_authenticate(owner)
        downloaded = client.get(export.download_url)
        assert downloaded.status_code == 200
        assert downloaded["Content-Type"] == "application/zip"
        assert downloaded["Cache-Control"] == "private, no-store"
        response_bytes = b"".join(downloaded.streaming_content)
        assert ZipFile(BytesIO(response_bytes)).namelist() == names

        client.force_authenticate(collaborator)
        collaborator_download = client.get(export.download_url)
        assert collaborator_download.status_code == 200
        b"".join(collaborator_download.streaming_content)

        client.force_authenticate(outsider)
        hidden = client.get(export.download_url)
        assert hidden.status_code == 404


def test_zip_export_requires_approved_artifacts_and_github_is_blocked():
    owner = _user("engineering-export-guards@example.test")
    project = _project(owner)
    service = _service()

    with pytest.raises(Conflict, match="Approve at least one artifact"):
        service.request_export(owner.pk, project.pk, ExportKind.ZIP)
    with pytest.raises(PortUnavailable, match="GitHub authorization"):
        service.request_export(owner.pk, project.pk, ExportKind.GITHUB)
    assert ExportRecord.objects.filter(project=project).count() == 0
