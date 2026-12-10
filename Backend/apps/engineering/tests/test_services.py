"""Persistence, approval, and export behavior for the M4 engineering service."""

from datetime import UTC, datetime
from io import BytesIO
from zipfile import ZipFile

import pytest
from django.contrib.auth import get_user_model
from django.test import override_settings
from rest_framework.test import APIClient

from apps.contracts.dtos import StageDTO
from apps.contracts.enums import (
    ArtifactFormat,
    ArtifactStatus,
    ArtifactType,
    DecisionStatus,
    EventType,
    ExportKind,
    StageKey,
    StageStatus,
)
from apps.contracts.mocks.events import MockEventSink
from apps.contracts.ports import EngineeringPort, PortUnavailable
from apps.contracts.registry import ServiceRegistry
from apps.core.exceptions import Conflict, PermissionDenied
from apps.engineering.models import ArtifactRecord, ExportRecord
from apps.engineering.providers import ArtifactGenerationRequest, GeneratedArtifact
from apps.engineering.services import EngineeringService
from apps.orchestration.models import Decision, DecisionOption, ProjectStage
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
        artifact_provider=SpyArtifactProvider(),
    )


class SpyArtifactProvider:
    def __init__(self, content_factory=None):
        self.content_factory = content_factory or (
            lambda request: (
                f"Generated for {request.project_title}: "
                f"{request.brief['problem']} [{request.stage_key}]"
            )
        )
        self.requests = []
        self.outputs = []

    def generate_artifact(self, request: ArtifactGenerationRequest):
        self.requests.append(request)
        content = self.content_factory(request)
        self.outputs.append(content)
        return GeneratedArtifact(content=content)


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
    assert first[0].content == (
        "Generated for Support Chatbot: Shop owners need faster order support. "
        "[requirements]"
    )
    assert second[0].id == first[0].id
    assert ArtifactRecord.objects.filter(project=project).count() == 1
    assert ArtifactRecord.objects.get(pk=first[0].id).generation_provider.endswith(
        ".SpyArtifactProvider"
    )


def _approved_requirements_decision(project, owner, question, option_key):
    now = datetime.now(UTC)
    stage = ProjectStage.objects.create(
        project=project,
        key=StageKey.REQUIREMENTS.value,
        position=2,
        status=StageStatus.COMPLETED.value,
        started_at=now,
        completed_at=now,
    )
    decision = Decision.objects.create(
        stage=stage,
        card_key="mvp_scope",
        question=question,
        status=DecisionStatus.APPROVED.value,
        selected_option_key=option_key,
        justification="We choose this because it fits the confirmed project scope.",
        submitted_by=owner,
        decided_at=now,
    )
    DecisionOption.objects.bulk_create(
        [
            DecisionOption(
                decision=decision,
                key=option_key,
                position=1,
                label=f"Choose {option_key}",
                pros=["Supports the stated users"],
                cons=["Requires implementation effort"],
            ),
            DecisionOption(
                decision=decision,
                key="alternative",
                position=2,
                label="Choose the alternative",
                pros=["Provides another approach"],
                cons=["Does not match the main priority"],
            ),
        ]
    )
    return decision


def test_artifacts_use_each_project_decisions_and_exact_provider_output():
    owner = _user("engineering-model-context@example.test")
    first_project = _project(owner)
    first_project.idea_text = "Track neighborhood bakery inventory."
    first_project.brief = {
        **first_project.brief,
        "problem": "Bakery owners lose track of unsold batches.",
    }
    first_project.save(update_fields=["idea_text", "brief"])
    first_decision = _approved_requirements_decision(
        first_project, owner, "Which bakery workflow comes first?", "batch_tracking"
    )

    second_project = _project(owner)
    second_project.title = "Clinic Scheduler"
    second_project.idea_text = "Help clinics coordinate appointments."
    second_project.brief = {
        **second_project.brief,
        "problem": "Patients wait too long for appointments.",
    }
    second_project.save(update_fields=["title", "idea_text", "brief"])
    second_decision = _approved_requirements_decision(
        second_project,
        owner,
        "Which patient workflow comes first?",
        "appointment_booking",
    )

    provider = SpyArtifactProvider(
        lambda request: (
            f"{request.project_title}|{request.idea_text}|"
            f"{request.approved_decisions[0].question}|"
            f"{request.approved_decisions[0].selected_option_key}"
        )
    )
    service = EngineeringService(
        stage_provider=lambda _project_id: [
            _stage(StageKey.REQUIREMENTS, StageStatus.COMPLETED)
        ],
        artifact_provider=provider,
    )

    first_artifact = service.list_artifacts(first_project.pk, None)[0]
    second_artifact = service.list_artifacts(second_project.pk, None)[0]

    assert first_artifact.content == provider.outputs[0]
    assert second_artifact.content == provider.outputs[1]
    assert first_artifact.content != second_artifact.content
    assert provider.requests[0].approved_decisions[0].decision_id == str(
        first_decision.pk
    )
    assert provider.requests[1].approved_decisions[0].decision_id == str(
        second_decision.pk
    )
    assert provider.requests[0].stage_guidance["exit_condition"]


def test_list_artifacts_does_not_persist_when_provider_fails():
    owner = _user("engineering-provider-failure@example.test")
    project = _project(owner)

    class FailedProvider:
        def generate_artifact(self, request):
            raise PortUnavailable("provider unavailable")

    service = EngineeringService(
        stage_provider=lambda _project_id: [
            _stage(StageKey.REQUIREMENTS, StageStatus.COMPLETED)
        ],
        artifact_provider=FailedProvider(),
    )

    with pytest.raises(PortUnavailable, match="provider unavailable"):
        service.list_artifacts(project.pk, None)

    assert not ArtifactRecord.objects.filter(project=project).exists()


def test_list_artifacts_replaces_legacy_static_template():
    owner = _user("engineering-legacy-template@example.test")
    project = _project(owner)
    previous = ArtifactRecord.objects.create(
        project=project,
        artifact_type=ArtifactType.ARCHITECTURE_DIAGRAM.value,
        title="Architecture",
        version=1,
        status=ArtifactStatus.DRAFT.value,
        format=ArtifactFormat.MERMAID.value,
        content=(
            "flowchart LR\n"
            "  users[Project users] --> client[Client application]\n"
            "  client --> api[Backend API]\n"
            "  api --> data[(Project data)]\n"
        ),
        stage_key=StageKey.ARCHITECTURE.value,
    )
    provider = SpyArtifactProvider()
    service = EngineeringService(
        stage_provider=lambda _project_id: [
            _stage(StageKey.ARCHITECTURE, StageStatus.COMPLETED)
        ],
        artifact_provider=provider,
    )

    artifacts = service.list_artifacts(project.pk, None)

    previous.refresh_from_db()
    latest = ArtifactRecord.objects.get(
        project=project,
        artifact_type=ArtifactType.ARCHITECTURE_DIAGRAM.value,
        version=2,
    )
    assert previous.status == ArtifactStatus.SUPERSEDED.value
    assert latest.content == provider.outputs[0]
    assert latest.content != previous.content
    assert any(item.id == latest.pk for item in artifacts)
    assert all(item.id != previous.pk for item in artifacts)


def test_list_artifacts_does_not_return_legacy_template_when_provider_fails():
    owner = _user("engineering-legacy-failure@example.test")
    project = _project(owner)
    previous = ArtifactRecord.objects.create(
        project=project,
        artifact_type=ArtifactType.ARCHITECTURE_DIAGRAM.value,
        title="Architecture",
        version=1,
        status=ArtifactStatus.DRAFT.value,
        format=ArtifactFormat.MERMAID.value,
        content=(
            "flowchart LR\n"
            "  users[Project users] --> client[Client application]\n"
            "  client --> api[Backend API]\n"
            "  api --> data[(Project data)]\n"
        ),
        stage_key=StageKey.ARCHITECTURE.value,
    )

    class FailedProvider:
        def generate_artifact(self, request):
            raise PortUnavailable("provider unavailable")

    service = EngineeringService(
        stage_provider=lambda _project_id: [
            _stage(StageKey.ARCHITECTURE, StageStatus.COMPLETED)
        ],
        artifact_provider=FailedProvider(),
    )

    with pytest.raises(PortUnavailable, match="provider unavailable"):
        service.list_artifacts(project.pk, None)

    previous.refresh_from_db()
    assert previous.status == ArtifactStatus.DRAFT.value
    assert ArtifactRecord.objects.filter(project=project).count() == 1


def test_regeneration_increments_version_and_supersedes_previous():
    owner = _user("engineering-regenerate@example.test")
    project = _project(owner)
    provider = SpyArtifactProvider()
    service = EngineeringService(
        stage_provider=lambda _project_id: [
            _stage(StageKey.REQUIREMENTS, StageStatus.COMPLETED)
        ],
        artifact_provider=provider,
    )

    version_one = service.list_artifacts(project.pk, None)[0]
    service.approve_artifact(owner.pk, project.pk, version_one.id)
    version_two = service.regenerate_artifact(project.pk, StageKey.REQUIREMENTS)
    stored_version_one = ArtifactRecord.objects.get(pk=version_one.id)

    assert version_two.version == 2
    assert version_two.status == ArtifactStatus.DRAFT
    assert stored_version_one.status == ArtifactStatus.SUPERSEDED.value


def test_zip_export_uses_only_latest_approved_version(tmp_path):
    owner = _user("engineering-latest-export@example.test")
    project = _project(owner)
    first = ArtifactRecord.objects.create(
        project=project,
        artifact_type=ArtifactType.REQUIREMENTS_DOC.value,
        title="Requirements v1",
        version=1,
        status=ArtifactStatus.APPROVED.value,
        format=ArtifactFormat.MARKDOWN.value,
        content="Older approved requirements.",
        stage_key=StageKey.REQUIREMENTS.value,
    )
    latest = ArtifactRecord.objects.create(
        project=project,
        artifact_type=ArtifactType.REQUIREMENTS_DOC.value,
        title="Requirements v2",
        version=2,
        status=ArtifactStatus.APPROVED.value,
        format=ArtifactFormat.MARKDOWN.value,
        content="Latest approved requirements.",
        stage_key=StageKey.REQUIREMENTS.value,
    )

    with override_settings(MEDIA_ROOT=tmp_path):
        export = EngineeringService().request_export(
            owner.pk, project.pk, ExportKind.ZIP
        )
        record = ExportRecord.objects.get(pk=export.id)
        with record.file.open("rb") as stream:
            archive = ZipFile(BytesIO(stream.read()))
            names = archive.namelist()
            content = archive.read(f"artifacts/requirements_doc-v{latest.version}.md")

    assert f"artifacts/requirements_doc-v{first.version}.md" not in names
    assert content == b"Latest approved requirements."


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
