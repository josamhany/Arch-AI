"""M1-owned project, membership, and uploaded-file tables."""

from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone

from apps.core.models import BaseModel

PROJECT_STATUSES = ("draft", "discovery", "active", "completed", "archived")
MEMBER_ROLES = ("owner", "collaborator", "reviewer")
EXTRACTION_STATUSES = ("pending", "ok", "failed", "unsupported")


def project_file_path(instance, filename: str) -> str:
    """Keep uploaded files under their project's media directory."""
    return f"projects/{instance.project_id}/{uuid4().hex}_{Path(filename).name}"


class Project(BaseModel):
    """A learner-owned project and its cached workspace state."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="owned_projects",
    )
    title = models.CharField(max_length=200)
    idea_text = models.TextField(blank=True, default="")
    brief = models.JSONField(default=dict)
    brief_confirmed = models.BooleanField(default=False)
    status = models.CharField(max_length=12, default="draft")
    cached_stage_key = models.CharField(max_length=30, null=True, blank=True)
    cached_progress_pct = models.SmallIntegerField(default=0)
    archived_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "projects"
        constraints = [
            models.CheckConstraint(
                condition=Q(status__in=PROJECT_STATUSES),
                name="projects_status_check",
            ),
            models.CheckConstraint(
                condition=Q(cached_progress_pct__gte=0)
                & Q(cached_progress_pct__lte=100),
                name="projects_progress_check",
            ),
        ]
        indexes = [
            models.Index(fields=["owner", "status"], name="projects_owner_status_idx"),
            models.Index(fields=["-updated_at"], name="projects_updated_idx"),
            models.Index(
                fields=["owner"],
                condition=Q(archived_at__isnull=True),
                name="projects_owner_active_idx",
            ),
        ]

    def is_member(self, user) -> bool:
        """Return whether the user has a project membership row."""
        return self.members.filter(user=user).exists()

    def role_of(self, user) -> str | None:
        """Return the user's role on this project, if present."""
        return self.members.filter(user=user).values_list("role", flat=True).first()

    def archive(self) -> None:
        """Mark this project as archived."""
        self.status = "archived"
        self.archived_at = timezone.now()
        self.save(update_fields=["status", "archived_at", "updated_at"])

    def __str__(self) -> str:
        return self.title


class ProjectMember(models.Model):
    """A user's role on one project."""

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="members",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="project_memberships",
    )
    role = models.CharField(max_length=12)
    added_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "project_members"
        constraints = [
            models.UniqueConstraint(
                fields=["project", "user"],
                name="proj_members_user_uniq",
            ),
            models.CheckConstraint(
                condition=Q(role__in=MEMBER_ROLES),
                name="project_members_role_check",
            ),
        ]
        indexes = [models.Index(fields=["user"], name="project_members_user_idx")]


class ProjectFile(models.Model):
    """A project file stored privately under MEDIA_ROOT."""

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="files",
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="project_files",
    )
    original_name = models.CharField(max_length=255)
    file = models.FileField(max_length=500, upload_to=project_file_path)
    mime_type = models.CharField(max_length=100)
    size_bytes = models.IntegerField()
    sha256 = models.CharField(max_length=64)
    extracted_text = models.TextField(blank=True, default="")
    extraction_status = models.CharField(max_length=12, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "project_files"
        constraints = [
            models.CheckConstraint(
                condition=Q(size_bytes__gt=0),
                name="project_files_size_check",
            ),
            models.CheckConstraint(
                condition=Q(extraction_status__in=EXTRACTION_STATUSES),
                name="proj_files_extract_status_check",
            ),
        ]
        indexes = [
            models.Index(
                fields=["project", "created_at"],
                name="proj_files_project_created_idx",
            )
        ]

    def delete_file(self) -> None:
        """Remove the stored file and its database record."""
        self.file.delete(save=False)
        self.delete()

    def text_preview(self, n: int = 300) -> str:
        """Return the extracted text preview."""
        return self.extracted_text[:n]
