"""Onboarding question and attempt records."""

from uuid import uuid4

from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.contracts.enums import CompetencyArea, Level
from apps.core.models import BaseModel


class OnboardingQuestion(BaseModel):
    """A versioned assessment question with server-only answer data."""

    area = models.CharField(max_length=30)
    text = models.TextField()
    options = models.JSONField()
    correct_option_id = models.CharField(max_length=20)
    weight = models.SmallIntegerField(default=1)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "onboarding_questions"
        constraints = [
            models.CheckConstraint(
                condition=Q(area__in=[item.value for item in CompetencyArea]),
                name="onboarding_area_check",
            ),
            models.CheckConstraint(
                condition=Q(weight__gte=1) & Q(weight__lte=5),
                name="onboarding_weight_check",
            ),
        ]
        indexes = [
            models.Index(
                fields=["is_active", "order"],
                name="onboarding_active_order_idx",
            ),
            models.Index(fields=["area"], name="onboarding_area_idx"),
        ]

    def public_dict(self) -> dict:
        """Return the public question shape without its correct answer."""
        return {
            "id": str(self.pk),
            "area": self.area,
            "text": self.text,
            "options": self.options,
        }


class OnboardingAttempt(models.Model):
    """A single completed or in-progress onboarding submission."""

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="onboarding_attempts",
    )
    answers = models.JSONField()
    scores = models.JSONField()
    level = models.CharField(
        max_length=12,
        choices=[(item.value, item.value.title()) for item in Level],
    )
    started_at = models.DateTimeField()
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "onboarding_attempts"
        constraints = [
            models.CheckConstraint(
                condition=Q(level__in=[item.value for item in Level]),
                name="onboarding_attempt_level_check",
            )
        ]
        indexes = [
            models.Index(
                fields=["user", "-completed_at"],
                name="onboarding_user_completed_idx",
            )
        ]
