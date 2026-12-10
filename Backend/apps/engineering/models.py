"""Persistent M4-owned artifacts and project exports."""

from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.contracts.enums import (
    ArtifactFormat,
    ArtifactStatus,
    ArtifactType,
    ExportKind,
    ExportStatus,
    StageKey,
)
from apps.core.models import BaseModel


def export_file_path(instance, filename: str) -> str:
    """Store generated exports in a project-specific private media directory."""
    return f"engineering/{instance.project_id}/exports/{instance.pk.hex}.zip"


class ArtifactRecord(BaseModel):
    """Persist the content and review state for one generated artifact version."""

    project = models.ForeignKey(
        "projects.Project",
        on_delete=models.CASCADE,
        related_name="engineering_artifacts",
    )
    artifact_type = models.CharField(
        max_length=32,
        choices=[(item.value, item.value) for item in ArtifactType],
    )
    title = models.CharField(max_length=200)
    version = models.PositiveSmallIntegerField(default=1)
    status = models.CharField(
        max_length=20,
        choices=[(item.value, item.value) for item in ArtifactStatus],
        default=ArtifactStatus.DRAFT.value,
    )
    format = models.CharField(
        max_length=12,
        choices=[(item.value, item.value) for item in ArtifactFormat],
    )
    content = models.TextField()
    generation_provider = models.CharField(max_length=255, blank=True, default="")
    stage_key = models.CharField(
        max_length=30,
        choices=[(item.value, item.value) for item in StageKey],
        null=True,
        blank=True,
    )
    decision_ids = models.JSONField(default=list, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "artifacts"
        constraints = [
            models.UniqueConstraint(
                fields=["project", "artifact_type", "version"],
                name="artifacts_project_type_version_uniq",
            ),
            models.CheckConstraint(
                condition=Q(version__gt=0),
                name="artifacts_version_positive",
            ),
        ]
        indexes = [
            models.Index(
                fields=["project", "stage_key"],
                name="artifacts_project_stage_idx",
            ),
            models.Index(
                fields=["project", "status"],
                name="artifacts_project_status_idx",
            ),
        ]


class ExportRecord(BaseModel):
    """Persist a ZIP export and its authenticated download metadata."""

    project = models.ForeignKey(
        "projects.Project",
        on_delete=models.CASCADE,
        related_name="engineering_exports",
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="engineering_exports",
    )
    kind = models.CharField(
        max_length=12,
        choices=[(item.value, item.value) for item in ExportKind],
    )
    status = models.CharField(
        max_length=12,
        choices=[(item.value, item.value) for item in ExportStatus],
        default=ExportStatus.PENDING.value,
    )
    file = models.FileField(
        max_length=512,
        upload_to=export_file_path,
        blank=True,
    )
    repo_url = models.URLField(blank=True)

    class Meta:
        db_table = "exports"
        indexes = [
            models.Index(
                fields=["project", "created_at"],
                name="exports_project_created_idx",
            ),
            models.Index(
                fields=["project", "status"],
                name="exports_project_status_idx",
            ),
        ]


class ReleaseRecord(BaseModel):
    """Deployment and health-check evidence written by verify_release only."""

    project = models.ForeignKey(
        "projects.Project",
        on_delete=models.CASCADE,
        related_name="engineering_release_records",
    )
    devops_decision_id = models.UUIDField()
    deployment_ref = models.URLField(max_length=2048)
    verification_ref = models.TextField()
    commit_sha = models.CharField(max_length=64)
    verified_at = models.DateTimeField()

    class Meta:
        db_table = "release_records"
        constraints = [
            models.UniqueConstraint(
                fields=["project", "devops_decision_id"],
                name="eng_release_proj_decision",
            ),
        ]
        indexes = [
            models.Index(
                fields=["project", "verified_at"],
                name="eng_release_project_verified",
            ),
        ]
