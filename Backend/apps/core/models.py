"""Reusable model fields shared by M1-owned tables."""

from uuid import uuid4

from django.db import models


class BaseModel(models.Model):
    """Abstract base with UUID identity and UTC audit timestamps."""

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
