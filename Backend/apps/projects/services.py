"""Project and upload use cases."""

import hashlib
import logging
from pathlib import Path
from uuid import UUID, uuid4

from django.conf import settings
from django.db import transaction

from apps.contracts.dtos import (
    DiscoveryResultDTO,
    DomainEvent,
    ExtractionResultDTO,
    FileInput,
    ProjectBriefDTO,
)
from apps.contracts.enums import EventType
from apps.contracts.ports import PortUnavailable
from apps.contracts.registry import confirmed_brief_receiver, registry
from apps.core.exceptions import Conflict, NotFound, PermissionDenied, ValidationFailed

from .models import Project, ProjectFile, ProjectMember

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}
logger = logging.getLogger(__name__)


class FileTooLarge(ValidationFailed):
    """An uploaded file exceeds the configured size limit."""

    code = "file_too_large"
    status_code = 413


class UnsupportedFileType(ValidationFailed):
    """An uploaded file does not use a supported extension."""

    code = "unsupported_file_type"
    status_code = 415


class ProjectService:
    """Create and manage project ownership and membership."""

    @staticmethod
    @transaction.atomic
    def create(user, title: str, idea_text: str = "") -> Project:
        """Create a project and its owner membership."""
        project = Project.objects.create(
            owner=user,
            title=title,
            idea_text=idea_text,
        )
        ProjectMember.objects.create(project=project, user=user, role="owner")

        def publish_created_event() -> None:
            from django.utils import timezone

            from apps.contracts.registry import registry

            registry.event_sink().publish(
                DomainEvent(
                    event_id=uuid4(),
                    type=EventType.PROJECT_CREATED,
                    occurred_at=timezone.now(),
                    user_id=user.pk,
                    project_id=project.pk,
                    stage_key=None,
                    payload={},
                )
            )

        transaction.on_commit(publish_created_event)
        return project

    @staticmethod
    def update(project: Project, user, **fields) -> Project:
        """Update title or idea text for the project owner."""
        if project.owner_id != user.pk:
            raise PermissionDenied("Only the project owner can update this project.")
        for field in ("title", "idea_text"):
            if field in fields:
                setattr(project, field, fields[field])
        project.save(update_fields=[*fields, "updated_at"])
        return project

    @staticmethod
    def archive(project: Project, user) -> None:
        """Soft archive a project owned by the caller."""
        if project.owner_id != user.pk:
            raise PermissionDenied("Only the project owner can archive this project.")
        project.archive()

    @staticmethod
    def add_member(project: Project, user, email: str, role: str) -> ProjectMember:
        """Add a registered learner as collaborator or reviewer."""
        if project.owner_id != user.pk:
            raise PermissionDenied("Only the project owner can add members.")
        if role not in {"collaborator", "reviewer"}:
            raise ValidationFailed("Member role must be collaborator or reviewer.")
        from apps.accounts.models import User

        member = User.objects.filter(email__iexact=email).first()
        if member is None:
            raise NotFound("No registered user has that email.")
        if ProjectMember.objects.filter(project=project, user=member).exists():
            raise Conflict("The user is already a project member.")
        return ProjectMember.objects.create(
            project=project,
            user=member,
            role=role,
        )

    @staticmethod
    def remove_member(project: Project, user, member_user_id) -> None:
        """Remove a collaborator or reviewer from a project."""
        if project.owner_id != user.pk:
            raise PermissionDenied("Only the project owner can remove members.")
        if project.owner_id == member_user_id:
            raise ValidationFailed("The project owner cannot be removed.")
        member = ProjectMember.objects.filter(
            project=project,
            user_id=member_user_id,
        ).first()
        if member is None:
            raise NotFound("Project member was not found.")
        member.delete()

    @staticmethod
    def apply_stage_cache(project_id, stage_key: str | None, pct: int) -> None:
        """Update the event-maintained stage and progress cache."""
        Project.objects.filter(pk=project_id).update(
            cached_stage_key=stage_key,
            cached_progress_pct=pct,
        )


class FileService:
    """Validate file type and size, then store the upload privately."""

    @staticmethod
    def save(project: Project, user, upload) -> ProjectFile:
        """Store an allowed upload and its required metadata."""
        extension = Path(upload.name).suffix.lower()
        if extension not in ALLOWED_EXTENSIONS:
            raise UnsupportedFileType("Only PDF, DOCX, TXT, and MD files are allowed.")
        max_bytes = getattr(settings, "MAX_UPLOAD_BYTES", 10 * 1024 * 1024)
        if upload.size > max_bytes:
            raise FileTooLarge("The uploaded file exceeds the maximum size.")
        if upload.size == 0:
            raise ValidationFailed("The uploaded file must not be empty.")

        digest = hashlib.sha256()
        for chunk in upload.chunks():
            digest.update(chunk)
        upload.seek(0)
        original_name = Path(upload.name).name[:255]
        content_type = (
            getattr(upload, "content_type", None) or "application/octet-stream"
        )
        project_file = ProjectFile(
            project=project,
            uploaded_by=user,
            original_name=original_name,
            mime_type=content_type,
            size_bytes=upload.size,
            sha256=digest.hexdigest(),
            extraction_status="pending",
        )
        storage_name = f"{uuid4().hex}_{original_name}"
        project_file.file.save(storage_name, upload, save=False)
        project_file.save()
        try:
            with project_file.file.open("rb") as stored_file:
                extraction = registry.knowledge().extract_text(
                    original_name,
                    content_type,
                    stored_file.read(),
                )
            if not isinstance(extraction, ExtractionResultDTO):
                raise PortUnavailable(
                    "Knowledge extraction returned an invalid response."
                )
            extraction = ExtractionResultDTO.from_dict(extraction.to_dict())
        except PortUnavailable as exc:
            logger.warning(
                "File extraction unavailable; upload retained file_id=%s error=%s",
                project_file.pk,
                exc,
            )
            project_file.extracted_text = ""
            project_file.extraction_status = "failed"
        else:
            project_file.extracted_text = extraction.text
            project_file.extraction_status = extraction.status.value
        project_file.save(
            update_fields=["extracted_text", "extraction_status"],
        )
        return project_file

    @staticmethod
    def delete(project_file: ProjectFile, user) -> None:
        """Allow the project owner or original uploader to delete the upload."""
        if (
            project_file.project.owner_id != user.pk
            and project_file.uploaded_by_id != user.pk
        ):
            raise PermissionDenied("Only the owner or uploader can delete this file.")
        project_file.delete_file()


class DiscoveryService:
    """Forward discovery input to the configured MentorPort."""

    @staticmethod
    def start(
        project: Project,
        user,
        idea_text: str,
        file_ids: list[str],
    ) -> DiscoveryResultDTO:
        """Call the mentor port and save only its returned project state."""
        selected_files = list(
            ProjectFile.objects.filter(project=project, pk__in=file_ids)
        )
        if len(selected_files) != len(set(file_ids)):
            raise ValidationFailed(
                "Every file must belong to this project.",
                {"file_ids": ["Unknown project file id."]},
            )
        files = [
            FileInput(
                file_id=item.pk,
                name=item.original_name,
                mime_type=item.mime_type,
                text=item.extracted_text,
            )
            for item in selected_files
        ]
        result = registry.mentor().start_discovery(
            user.pk,
            project.pk,
            idea_text,
            files,
        )
        project.idea_text = idea_text
        project.status = "discovery"
        if result.brief is not None:
            project.brief = result.brief.to_dict()
        project.save(update_fields=["idea_text", "status", "brief", "updated_at"])
        return result


class BriefService:
    """Read, edit, and confirm MentorPort-generated briefs."""

    editable_fields = {
        "problem",
        "target_users",
        "scope",
        "assumptions",
        "open_questions",
        "source_file_ids",
    }

    @staticmethod
    def get(project: Project) -> dict | None:
        """Return the stored brief, or None before discovery."""
        return project.brief or None

    @staticmethod
    def update(project: Project, updates: dict) -> dict:
        """Apply learner corrections to fields returned by the mentor."""
        if project.brief_confirmed:
            raise Conflict("The project brief is already confirmed.")
        project.brief = {**(project.brief or {}), **updates}
        project.save(update_fields=["brief", "updated_at"])
        return project.brief

    @staticmethod
    @transaction.atomic
    def confirm(project: Project, user) -> list:
        """Confirm the mentor brief, start the workflow, publish its event."""
        locked = Project.objects.select_for_update().get(pk=project.pk)
        if locked.owner_id != user.pk:
            raise PermissionDenied("Only the project owner can confirm the brief.")
        if locked.brief_confirmed:
            raise Conflict("The project brief is already confirmed.")
        brief = locked.brief or {}
        if not brief.get("problem") or not brief.get("scope"):
            raise ValidationFailed("A brief with a problem and scope is required.")
        locked.brief_confirmed = True
        locked.status = "active"
        locked.save(update_fields=["brief_confirmed", "status", "updated_at"])
        from django.utils import timezone

        event = DomainEvent(
            event_id=uuid4(),
            type=EventType.BRIEF_CONFIRMED,
            occurred_at=timezone.now(),
            user_id=user.pk,
            project_id=locked.pk,
            stage_key=None,
            payload={},
        )
        confirmed_brief_receiver().accept_confirmed_brief(
            confirmation_id=event.event_id,
            user_id=user.pk,
            project_id=locked.pk,
            brief=ProjectBriefDTO(
                problem=brief.get("problem", ""),
                target_users=list(brief.get("target_users") or []),
                scope=list(brief.get("scope") or []),
                assumptions=list(brief.get("assumptions") or []),
                open_questions=list(brief.get("open_questions") or []),
                source_file_ids=[
                    UUID(str(item)) for item in (brief.get("source_file_ids") or [])
                ],
            ),
        )
        transaction.on_commit(lambda: registry.event_sink().publish(event))
        project.refresh_from_db()
        return []
