"""Persistent knowledge chunks used by the M3 retrieval service."""

from uuid import uuid4

from django.db import models

from apps.contracts.enums import KnowledgeDomain, KnowledgeLanguage, StageKey


class LicenseLevel(models.TextChoices):
    """Controls whether source content may be returned to a caller."""

    LINK_ONLY = "link_only", "Link only"
    REUSABLE = "reusable", "Reusable"


class KnowledgeChunk(models.Model):
    """One searchable, provenance-bearing segment of a curated document."""

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    document_id = models.CharField(max_length=100)
    project_id = models.UUIDField(db_index=True)
    source_id = models.CharField(max_length=50)
    domain = models.CharField(
        max_length=3,
        choices=[(item.value, item.value) for item in KnowledgeDomain],
    )
    language = models.CharField(
        max_length=2,
        choices=[(item.value, item.value) for item in KnowledgeLanguage],
    )
    stage_key = models.CharField(
        max_length=30,
        choices=[(item.value, item.value) for item in StageKey],
        blank=True,
        null=True,
    )
    section = models.CharField(max_length=255, blank=True, null=True)
    page = models.PositiveIntegerField(blank=True, null=True)
    ordinal = models.PositiveIntegerField()
    content = models.TextField()
    token_count = models.PositiveIntegerField()
    license_level = models.CharField(
        max_length=16,
        choices=LicenseLevel.choices,
        default=LicenseLevel.LINK_ONLY,
    )
    # Denormalized citation metadata lets each hit satisfy RetrievalHitDTO.
    title = models.CharField(max_length=300)
    url = models.URLField(blank=True)
    version = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "intelligence"
        indexes = [
            models.Index(
                fields=["project_id", "source_id"],
                name="knowledge_project_source_idx",
            ),
            models.Index(
                fields=["project_id", "document_id"],
                name="knowledge_project_document_idx",
            ),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["document_id", "ordinal"],
                name="knowledge_document_ordinal_uniq",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.document_id}:{self.ordinal}"
