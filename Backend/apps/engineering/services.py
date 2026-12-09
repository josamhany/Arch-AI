"""Persistent artifact generation, approval, and safe ZIP export services."""

import io
import logging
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
    DomainEvent,
    ExportDTO,
    ReleaseEvidenceDTO,
    StageDTO,
)
from apps.contracts.enums import (
    ArtifactFormat,
    ArtifactStatus,
    ArtifactType,
    EventType,
    ExportKind,
    ExportStatus,
    StageKey,
    StageStatus,
)
from apps.contracts.ports import EventSink, PortUnavailable
from apps.core.exceptions import Conflict, NotFound, PermissionDenied, ValidationFailed
from apps.projects.models import Project

from .models import ArtifactRecord, ExportRecord, ReleaseRecord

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


class EngineeringService:
    """Implement EngineeringPort with project-scoped database records."""

    def __init__(
        self,
        stage_provider: Callable[[UUID], list[StageDTO]] | None = None,
        event_sink: EventSink | None = None,
    ) -> None:
        self._stage_provider = stage_provider or self._load_stages
        self._event_sink = event_sink

    @transaction.atomic
    def list_artifacts(
        self,
        project_id: UUID,
        stage_key: StageKey | None,
    ) -> list[ArtifactDTO]:
        """Create missing static artifacts for completed stages and list them."""
        project = self._project(project_id)
        stages = self._stage_provider(project_id)
        completed_stages = {
            stage.key for stage in stages if stage.status == StageStatus.COMPLETED
        }
        for key, (artifact_type, title, artifact_format) in GENERATED_ARTIFACTS.items():
            if key not in completed_stages:
                continue
            content = self._generate_content(project, key, artifact_format)
            self._validate_content(content)
            ArtifactRecord.objects.get_or_create(
                project=project,
                artifact_type=artifact_type.value,
                version=1,
                defaults={
                    "title": title,
                    "status": ArtifactStatus.DRAFT.value,
                    "format": artifact_format.value,
                    "content": content,
                    "stage_key": key.value,
                },
            )

        records = ArtifactRecord.objects.filter(project=project)
        if completed_stages:
            records = records.filter(
                stage_key__in=[key.value for key in completed_stages]
            )
        else:
            records = records.none()
        if stage_key is not None:
            records = records.filter(stage_key=stage_key.value)
        return [self._artifact_dto(record) for record in records.order_by("created_at")]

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
            ).order_by("artifact_type", "version")
        )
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
    def _load_stages(project_id: UUID) -> list[StageDTO]:
        from apps.contracts.registry import registry

        return registry.mentor().get_stage_map(project_id)

    @staticmethod
    def _generate_content(
        project: Project,
        stage_key: StageKey,
        artifact_format: ArtifactFormat,
    ) -> str:
        """Generate deterministic project documents; never execute project code."""
        brief = project.brief if isinstance(project.brief, dict) else {}
        if stage_key == StageKey.REQUIREMENTS:
            problem = brief.get("problem") or project.idea_text or "Not specified"
            return "\n".join(
                [
                    f"# {project.title} — Requirements",
                    "",
                    "## Problem",
                    str(problem),
                    "",
                    "## Target users",
                    EngineeringService._markdown_list(brief.get("target_users")),
                    "",
                    "## Initial scope",
                    EngineeringService._markdown_list(brief.get("scope")),
                    "",
                    "## Assumptions",
                    EngineeringService._markdown_list(brief.get("assumptions")),
                    "",
                    "## Open questions",
                    EngineeringService._markdown_list(brief.get("open_questions")),
                    "",
                ]
            )
        if stage_key == StageKey.ARCHITECTURE:
            return "\n".join(
                [
                    "flowchart LR",
                    "  users[Project users] --> client[Client application]",
                    "  client --> api[Backend API]",
                    "  api --> data[(Project data)]",
                    "",
                ]
            )
        if stage_key == StageKey.DATABASE and artifact_format == ArtifactFormat.SQL:
            table_name = f"project_records_{project.pk.hex[:12]}"
            return "\n".join(
                [
                    f"CREATE TABLE {table_name} (",
                    "    id UUID PRIMARY KEY,",
                    "    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),",
                    "    data JSONB NOT NULL DEFAULT '{}'::jsonb",
                    ");",
                    "",
                ]
            )
        raise ValidationFailed("No static generator is configured for this stage.")

    @staticmethod
    def _markdown_list(value) -> str:
        if not isinstance(value, list) or not value:
            return "- Not specified"
        items = [
            item.strip() for item in value if isinstance(item, str) and item.strip()
        ]
        return "\n".join(f"- {item}" for item in items) or "- Not specified"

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
