"""Persistent artifact generation, approval, and safe ZIP export services."""

import io
import logging
import re
import zipfile
from collections.abc import Callable
from datetime import UTC
from uuid import UUID, uuid4

from django.core.files.base import ContentFile
from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from apps.contracts.dtos import (
    ArtifactDTO,
    DecisionOptionDTO,
    DomainEvent,
    ExportDTO,
    ReleaseEvidenceDTO,
    StageDTO,
)
from apps.contracts.enums import (
    ArtifactFormat,
    ArtifactStatus,
    ArtifactType,
    DecisionStatus,
    EventType,
    ExportKind,
    ExportStatus,
    StageKey,
    StageStatus,
)
from apps.contracts.ports import EventSink, PortUnavailable
from apps.core.exceptions import Conflict, NotFound, PermissionDenied, ValidationFailed
from apps.orchestration.models import Decision, DecisionOption
from apps.orchestration.stages import GUIDANCE
from apps.projects.models import Project

from .models import ArtifactRecord, ExportRecord, ReleaseRecord
from .providers import (
    ApprovedDecision,
    ArtifactGenerationProvider,
    ArtifactGenerationRequest,
    GeneratedArtifact,
    configured,
    invoke,
)

logger = logging.getLogger(__name__)

MAX_ARTIFACT_BYTES = 1_048_576
MAX_EXPORT_BYTES = 25 * 1024 * 1024
ARTIFACT_SUFFIXES = {
    ArtifactFormat.MARKDOWN: "md",
    ArtifactFormat.MERMAID: "mmd",
    ArtifactFormat.JSON: "json",
    ArtifactFormat.SQL: "sql",
    ArtifactFormat.YAML: "yaml",
    ArtifactFormat.TEXT: "txt",
}
GENERATED_ARTIFACTS = {
    StageKey.REQUIREMENTS: (
        ArtifactType.REQUIREMENTS_DOC,
        "Requirements",
        ArtifactFormat.MARKDOWN,
    ),
    StageKey.ARCHITECTURE: (
        ArtifactType.ARCHITECTURE_DIAGRAM,
        "Architecture",
        ArtifactFormat.MERMAID,
    ),
    StageKey.DATABASE: (
        ArtifactType.DB_SCHEMA,
        "Database schema",
        ArtifactFormat.SQL,
    ),
}


def is_legacy_static_template(artifact: ArtifactRecord) -> bool:
    """Recognize deterministic M4 content that predates model generation."""
    content = artifact.content
    if artifact.artifact_type == ArtifactType.ARCHITECTURE_DIAGRAM.value:
        return content == (
            "flowchart LR\n"
            "  users[Project users] --> client[Client application]\n"
            "  client --> api[Backend API]\n"
            "  api --> data[(Project data)]\n"
        )
    if artifact.artifact_type == ArtifactType.DB_SCHEMA.value:
        return bool(
            re.fullmatch(
                r"CREATE TABLE project_records_[0-9a-f]{12} \(\n"
                r"    id UUID PRIMARY KEY,\n"
                r"    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW\(\),\n"
                r"    data JSONB NOT NULL DEFAULT '\{\}'::jsonb\n"
                r"\);\n",
                content,
            )
        )
    if artifact.artifact_type != ArtifactType.REQUIREMENTS_DOC.value:
        return False
    brief = artifact.project.brief
    if not isinstance(brief, dict):
        return False
    problem = brief.get("problem") or artifact.project.idea_text or "Not specified"
    expected = "\n".join(
        [
            f"# {artifact.project.title} — Requirements",
            "",
            "## Problem",
            str(problem),
            "",
            "## Target users",
            _legacy_markdown_list(brief.get("target_users")),
            "",
            "## Initial scope",
            _legacy_markdown_list(brief.get("scope")),
            "",
            "## Assumptions",
            _legacy_markdown_list(brief.get("assumptions")),
            "",
            "## Open questions",
            _legacy_markdown_list(brief.get("open_questions")),
            "",
        ]
    )
    return content == expected


def _legacy_markdown_list(value) -> str:
    if not isinstance(value, list) or not value:
        return "- Not specified"
    items = [item.strip() for item in value if isinstance(item, str) and item.strip()]
    return "\n".join(f"- {item}" for item in items) or "- Not specified"


class EngineeringService:
    """Implement EngineeringPort with project-scoped database records."""

    def __init__(
        self,
        stage_provider: Callable[[UUID], list[StageDTO]] | None = None,
        event_sink: EventSink | None = None,
        artifact_provider: ArtifactGenerationProvider | None = None,
    ) -> None:
        self._stage_provider = stage_provider or self._load_stages
        self._event_sink = event_sink
        self._artifact_provider = artifact_provider

    def list_artifacts(
        self,
        project_id: UUID,
        stage_key: StageKey | None,
    ) -> list[ArtifactDTO]:
        """Create missing or legacy artifacts for completed stages and list them."""
        project = self._project(project_id)
        stages = self._stage_provider(project_id)
        completed_stages = {
            stage.key for stage in stages if stage.status == StageStatus.COMPLETED
        }
        pending = []
        for key, (artifact_type, title, artifact_format) in GENERATED_ARTIFACTS.items():
            if key not in completed_stages:
                continue
            latest = (
                ArtifactRecord.objects.filter(
                    project=project,
                    artifact_type=artifact_type.value,
                )
                .order_by("-version")
                .first()
            )
            if latest is not None and not is_legacy_static_template(latest):
                continue
            pending.append((key, artifact_type, title, artifact_format, latest))

        if pending:
            provider = self._artifact_provider or configured("M4_ARTIFACT_PROVIDER")
            provider_name = f"{type(provider).__module__}.{type(provider).__qualname__}"
            generated = []
            for key, artifact_type, title, artifact_format, latest in pending:
                request = self._generation_request(
                    project,
                    stages,
                    key,
                    artifact_type,
                    title,
                    artifact_format,
                )
                result = invoke(
                    provider.generate_artifact,
                    GeneratedArtifact,
                    request,
                )
                self._validate_content(result.content)
                generated.append(
                    (
                        key,
                        artifact_type,
                        title,
                        artifact_format,
                        latest,
                        request,
                        result,
                        provider_name,
                    )
                )
            self._persist_generated(project_id, generated)

        records = ArtifactRecord.objects.filter(project=project)
        if completed_stages:
            records = records.filter(
                stage_key__in=[key.value for key in completed_stages]
            )
        else:
            records = records.none()
        if stage_key is not None:
            records = records.filter(stage_key=stage_key.value)
        return [
            self._artifact_dto(record)
            for record in records.order_by("created_at")
            if not is_legacy_static_template(record)
        ]

    def regenerate_artifact(
        self,
        project_id: UUID,
        stage_key: StageKey,
    ) -> ArtifactDTO:
        """Explicitly create a new draft version for one completed artifact stage."""
        project = self._project(project_id)
        try:
            artifact_type, title, artifact_format = GENERATED_ARTIFACTS[stage_key]
        except KeyError as exc:
            raise ValidationFailed("No artifact is configured for this stage.") from exc
        stages = self._stage_provider(project_id)
        if not any(
            stage.key == stage_key and stage.status == StageStatus.COMPLETED
            for stage in stages
        ):
            raise Conflict("Only completed stages can regenerate artifacts.")
        request = self._generation_request(
            project,
            stages,
            stage_key,
            artifact_type,
            title,
            artifact_format,
        )
        provider = self._artifact_provider or configured("M4_ARTIFACT_PROVIDER")
        result = invoke(provider.generate_artifact, GeneratedArtifact, request)
        self._validate_content(result.content)
        provider_name = f"{type(provider).__module__}.{type(provider).__qualname__}"
        generated = (
            stage_key,
            artifact_type,
            title,
            artifact_format,
            None,
            request,
            result,
            provider_name,
        )
        return self._persist_generated(project_id, [generated], force=True)[0]

    def get_artifact(self, project_id: UUID, artifact_id: UUID) -> ArtifactDTO:
        """Return one project-owned artifact including its content."""
        self._project(project_id)
        record = ArtifactRecord.objects.filter(
            project_id=project_id,
            pk=artifact_id,
        ).first()
        if record is None:
            raise NotFound("Artifact was not found.")
        return self._artifact_dto(record)

    @transaction.atomic
    def approve_artifact(
        self,
        user_id: UUID,
        project_id: UUID,
        artifact_id: UUID,
    ) -> ArtifactDTO:
        """Approve an artifact once, then publish its event after commit."""
        project = self._project(project_id)
        if project.owner_id != user_id:
            raise PermissionDenied("Only the project owner can approve artifacts.")
        record = (
            ArtifactRecord.objects.select_for_update()
            .filter(project=project, pk=artifact_id)
            .first()
        )
        if record is None:
            raise NotFound("Artifact was not found.")
        if record.status == ArtifactStatus.APPROVED.value:
            raise Conflict("The artifact has already been approved.")
        if record.status != ArtifactStatus.DRAFT.value and (
            record.status != ArtifactStatus.PENDING_APPROVAL.value
        ):
            raise Conflict("Only draft artifacts can be approved.")

        record.status = ArtifactStatus.APPROVED.value
        record.approved_at = timezone.now()
        record.save(update_fields=["status", "approved_at", "updated_at"])
        self._publish_after_commit(
            DomainEvent(
                event_id=uuid4(),
                type=EventType.ARTIFACT_APPROVED,
                occurred_at=timezone.now(),
                user_id=user_id,
                project_id=project_id,
                stage_key=StageKey(record.stage_key) if record.stage_key else None,
                payload={
                    "artifact_id": str(record.pk),
                    "type": record.artifact_type,
                },
            )
        )
        return self._artifact_dto(record)

    @transaction.atomic
    def request_export(
        self,
        user_id: UUID,
        project_id: UUID,
        kind: ExportKind,
    ) -> ExportDTO:
        """Build a bounded ZIP of approved text artifacts without executing code."""
        project = self._project(project_id)
        if project.owner_id != user_id:
            raise PermissionDenied("Only the project owner can request exports.")
        if kind == ExportKind.GITHUB:
            raise PortUnavailable(
                "GitHub exports are unavailable until GitHub authorization "
                "is configured."
            )
        if kind != ExportKind.ZIP:
            raise ValidationFailed("Unsupported export kind.")

        artifacts = list(
            ArtifactRecord.objects.filter(
                project=project,
                status=ArtifactStatus.APPROVED.value,
            ).order_by("artifact_type", "-version")
        )
        latest_by_type = {}
        for artifact in artifacts:
            latest_by_type.setdefault(artifact.artifact_type, artifact)
        artifacts = list(latest_by_type.values())
        if not artifacts:
            raise Conflict("Approve at least one artifact before exporting.")
        archive_bytes = self._build_zip(project, artifacts)
        if len(archive_bytes) > MAX_EXPORT_BYTES:
            raise ValidationFailed("The generated ZIP exceeds the export size limit.")

        export = ExportRecord.objects.create(
            project=project,
            requested_by_id=user_id,
            kind=kind.value,
            status=ExportStatus.PENDING.value,
        )
        file_saved = False
        try:
            export.file.save(
                f"{export.pk.hex}.zip",
                ContentFile(archive_bytes),
                save=False,
            )
            export.status = ExportStatus.READY.value
            export.save(update_fields=["file", "status", "updated_at"])
            file_saved = True
        finally:
            if not file_saved and export.file.name:
                try:
                    export.file.delete(save=False)
                except OSError:
                    logger.exception(
                        "Could not remove incomplete export file export_id=%s",
                        export.pk,
                    )

        self._publish_after_commit(
            DomainEvent(
                event_id=uuid4(),
                type=EventType.EXPORT_CREATED,
                occurred_at=timezone.now(),
                user_id=user_id,
                project_id=project_id,
                stage_key=None,
                payload={
                    "export_id": str(export.pk),
                    "kind": kind.value,
                },
            )
        )
        return self._export_dto(export)

    def get_export(self, project_id: UUID, export_id: UUID) -> ExportDTO:
        """Return export status and a member-authenticated download URL."""
        self._project(project_id)
        export = ExportRecord.objects.filter(
            project_id=project_id,
            pk=export_id,
        ).first()
        if export is None:
            raise NotFound("Export was not found.")
        return self._export_dto(export)

    def verified_release(
        self,
        project_id: UUID,
        devops_decision_id: UUID,
    ) -> ReleaseEvidenceDTO:
        """Return evidence only for the exact project and approved plan UUID."""
        record = ReleaseRecord.objects.filter(
            project_id=project_id,
            devops_decision_id=devops_decision_id,
        ).first()
        if record is None:
            raise PortUnavailable(
                "No verified release record exists for this project and DevOps "
                "decision."
            )
        return ReleaseEvidenceDTO(
            project_id=record.project_id,
            devops_decision_id=record.devops_decision_id,
            deployment_ref=record.deployment_ref,
            verification_ref=record.verification_ref,
        )

    @staticmethod
    def _project(project_id: UUID) -> Project:
        project = Project.objects.filter(pk=project_id).first()
        if project is None:
            raise NotFound("Project was not found.")
        return project

    @staticmethod
    def _generation_request(
        project: Project,
        stages: list[StageDTO],
        stage_key: StageKey,
        artifact_type: ArtifactType,
        title: str,
        artifact_format: ArtifactFormat,
    ) -> ArtifactGenerationRequest:
        if not isinstance(project.brief, dict):
            raise PortUnavailable("Project brief is invalid for artifact generation.")
        completed_keys = {
            stage.key.value for stage in stages if stage.status == StageStatus.COMPLETED
        }
        approved = (
            Decision.objects.filter(
                stage__project=project,
                stage__key__in=completed_keys,
                stage__status=StageStatus.COMPLETED.value,
                status=DecisionStatus.APPROVED.value,
            )
            .select_related("stage")
            .order_by("stage__position", "created_at")
        )
        decisions = []
        for decision in approved:
            options = list(
                DecisionOption.objects.filter(decision=decision).order_by("position")
            )
            if not any(
                option.key == decision.selected_option_key for option in options
            ):
                raise PortUnavailable(
                    "Approved decision is missing its selected option."
                )
            decisions.append(
                ApprovedDecision(
                    decision_id=str(decision.pk),
                    stage_key=decision.stage.key,
                    question=decision.question,
                    selected_option_key=decision.selected_option_key,
                    justification=decision.justification,
                    options=[
                        DecisionOptionDTO(
                            option.key,
                            option.label,
                            option.pros,
                            option.cons,
                        )
                        for option in options
                    ],
                )
            )
        guidance_title, description, entry_condition, exit_condition = GUIDANCE[
            stage_key
        ]
        return ArtifactGenerationRequest(
            project_title=project.title,
            idea_text=project.idea_text,
            brief=project.brief,
            stage_key=stage_key.value,
            artifact_type=artifact_type.value,
            title=title,
            format=artifact_format.value,
            stage_guidance={
                "title": guidance_title,
                "description": description,
                "entry_condition": entry_condition,
                "exit_condition": exit_condition,
            },
            approved_decisions=decisions,
        )

    @staticmethod
    def _persist_generated(
        project_id: UUID,
        generated: list[
            tuple[
                StageKey,
                ArtifactType,
                str,
                ArtifactFormat,
                ArtifactRecord | None,
                ArtifactGenerationRequest,
                GeneratedArtifact,
                str,
            ]
        ],
        *,
        force: bool = False,
    ) -> list[ArtifactDTO]:
        created = []
        with transaction.atomic():
            project = Project.objects.select_for_update().get(pk=project_id)
            for (
                stage_key,
                artifact_type,
                title,
                artifact_format,
                expected_latest,
                request,
                result,
                provider_name,
            ) in generated:
                latest = (
                    ArtifactRecord.objects.select_for_update()
                    .filter(project=project, artifact_type=artifact_type.value)
                    .order_by("-version")
                    .first()
                )
                if not force:
                    if expected_latest is None and latest is not None:
                        continue
                    if expected_latest is not None and (
                        latest is None or latest.pk != expected_latest.pk
                    ):
                        continue
                version = latest.version + 1 if latest else 1
                if latest is not None:
                    latest.status = ArtifactStatus.SUPERSEDED.value
                    latest.save(update_fields=["status", "updated_at"])
                created.append(
                    ArtifactRecord.objects.create(
                        project=project,
                        artifact_type=artifact_type.value,
                        title=title,
                        version=version,
                        status=ArtifactStatus.DRAFT.value,
                        format=artifact_format.value,
                        content=result.content,
                        generation_provider=provider_name,
                        stage_key=stage_key.value,
                        decision_ids=[
                            decision.decision_id
                            for decision in request.approved_decisions
                        ],
                    )
                )
        return [EngineeringService._artifact_dto(record) for record in created]

    @staticmethod
    def _load_stages(project_id: UUID) -> list[StageDTO]:
        from apps.contracts.registry import registry

        return registry.mentor().get_stage_map(project_id)

    @staticmethod
    def _validate_content(content: str) -> None:
        encoded = content.encode("utf-8")
        if not encoded or len(encoded) > MAX_ARTIFACT_BYTES or b"\0" in encoded:
            raise ValidationFailed(
                "Generated artifact content is invalid or too large."
            )

    @staticmethod
    def _build_zip(project: Project, artifacts: list[ArtifactRecord]) -> bytes:
        buffer = io.BytesIO()
        readme = f"# {project.title}\n\nApproved ArchAI project artifacts.\n"
        total_size = len(readme.encode("utf-8"))
        with zipfile.ZipFile(
            buffer,
            mode="w",
            compression=zipfile.ZIP_DEFLATED,
            compresslevel=6,
        ) as archive:
            archive.writestr("README.md", readme)
            for artifact in artifacts:
                artifact_format = ArtifactFormat(artifact.format)
                suffix = ARTIFACT_SUFFIXES.get(artifact_format)
                if suffix is None:
                    raise ValidationFailed(
                        "ZIP export does not support "
                        f"{artifact_format.value} artifacts."
                    )
                try:
                    artifact_type = ArtifactType(artifact.artifact_type)
                except ValueError as exc:
                    raise ValidationFailed(
                        "ZIP export contains an invalid artifact type."
                    ) from exc
                EngineeringService._validate_content(artifact.content)
                total_size += len(artifact.content.encode("utf-8"))
                if total_size > MAX_EXPORT_BYTES:
                    raise ValidationFailed(
                        "The generated ZIP exceeds the export size limit."
                    )
                filename = (
                    f"artifacts/{artifact_type.value}-v{artifact.version}.{suffix}"
                )
                archive.writestr(filename, artifact.content)
        return buffer.getvalue()

    @staticmethod
    def _artifact_dto(record: ArtifactRecord) -> ArtifactDTO:
        return ArtifactDTO(
            id=record.pk,
            project_id=record.project_id,
            type=ArtifactType(record.artifact_type),
            title=record.title,
            version=record.version,
            status=ArtifactStatus(record.status),
            format=ArtifactFormat(record.format),
            content=record.content,
            stage_key=StageKey(record.stage_key) if record.stage_key else None,
            decision_ids=[UUID(value) for value in record.decision_ids],
            created_at=record.created_at.astimezone(UTC),
            approved_at=(
                record.approved_at.astimezone(UTC) if record.approved_at else None
            ),
        )

    @staticmethod
    def _export_dto(record: ExportRecord) -> ExportDTO:
        download_url = None
        if record.status == ExportStatus.READY.value and record.file:
            download_url = reverse(
                "engineering:export-download",
                kwargs={
                    "project_id": record.project_id,
                    "export_id": record.pk,
                },
            )
        return ExportDTO(
            id=record.pk,
            project_id=record.project_id,
            kind=ExportKind(record.kind),
            status=ExportStatus(record.status),
            download_url=download_url,
            repo_url=record.repo_url or None,
            created_at=record.created_at.astimezone(UTC),
        )

    def _publish_after_commit(self, event: DomainEvent) -> None:
        from apps.contracts.registry import registry

        sink = self._event_sink
        transaction.on_commit(lambda: (sink or registry.event_sink()).publish(event))
