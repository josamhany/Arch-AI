"""M3-owned corpus, retrieval chunks, and message-source associations."""

from django.contrib.postgres.fields import ArrayField
from django.contrib.postgres.indexes import GinIndex
from django.contrib.postgres.search import SearchVector
from django.db import models

from apps.core.models import BaseModel


class LicenseLevel(models.TextChoices):
    LINK_ONLY = "link_only", "Link only"
    REUSABLE = "reusable", "Reusable"


class KnowledgeSource(models.Model):
    """Traceable source metadata referenced by curated knowledge chunks."""

    source_id = models.CharField(max_length=16, primary_key=True)
    title = models.CharField(max_length=500)
    url = models.URLField(max_length=2048)
    version = models.CharField(max_length=500, blank=True)
    license_level = models.CharField(
        max_length=16,
        choices=LicenseLevel.choices,
        default=LicenseLevel.LINK_ONLY,
    )

    class Meta:
        db_table = "m3_knowledge_sources"


class KnowledgeDocument(BaseModel):
    """One curated Markdown document from the manifest-verified corpus."""

    document_id = models.CharField(max_length=64, unique=True)
    domain_id = models.CharField(max_length=8)
    title = models.CharField(max_length=500)
    language = models.CharField(max_length=8)
    review_status = models.CharField(max_length=32)
    corpus_path = models.CharField(max_length=1024)
    source_ids = models.JSONField(default=list)
    content_sha256 = models.CharField(max_length=64)

    class Meta:
        db_table = "m3_knowledge_documents"
        indexes = [
            models.Index(fields=["domain_id", "language"], name="m3_doc_domain_lang"),
        ]


class KnowledgeChunk(BaseModel):
    """A section-preserving retrievable chunk with source and embedding data."""

    document = models.ForeignKey(
        KnowledgeDocument,
        to_field="document_id",
        db_column="document_id",
        on_delete=models.CASCADE,
        related_name="chunks",
    )
    chunk_index = models.PositiveIntegerField()
    section = models.TextField(blank=True)
    page = models.PositiveIntegerField(null=True, blank=True)
    content = models.TextField()
    source = models.ForeignKey(
        KnowledgeSource,
        on_delete=models.PROTECT,
        related_name="chunks",
    )
    embedding = ArrayField(models.FloatField(), default=list, blank=True)

    class Meta:
        db_table = "m3_knowledge_chunks"
        constraints = [
            models.UniqueConstraint(
                fields=["document", "chunk_index"],
                name="m3_chunk_doc_index",
            ),
        ]
        indexes = [
            models.Index(
                fields=["document", "chunk_index"],
                name="m3_chunk_doc_order",
            ),
            GinIndex(
                SearchVector("content", config="simple"),
                name="m3_chunk_content_fts",
            ),
        ]


class KnowledgeMessageSources(BaseModel):
    """M3-owned source IDs used to resolve citations for a mentor message."""

    project_id = models.UUIDField()
    message_id = models.UUIDField(unique=True)
    source_ids = models.JSONField(default=list)

    class Meta:
        db_table = "m3_message_sources"
        indexes = [
            models.Index(fields=["project_id", "message_id"], name="m3_msg_sources"),
        ]


class DecisionAssessmentRecord(BaseModel):
    """Idempotent deterministic rubric result for one M2 attempt UUID."""

    attempt_id = models.UUIDField(unique=True)
    request_sha256 = models.CharField(max_length=64)
    assessment_data = models.JSONField()

    class Meta:
        db_table = "m3_decision_assessments"
