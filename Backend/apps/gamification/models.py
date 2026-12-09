"""Achievement catalog, earned badges, and the XP ledger."""

from uuid import uuid4

from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone

from apps.core.models import BaseModel


class Achievement(BaseModel):
    """One badge in the achievement catalog."""

    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField()
    icon = models.CharField(max_length=50)
    xp_reward = models.IntegerField(default=0)
    condition_type = models.CharField(max_length=12)
    condition = models.JSONField()
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "achievements"
        constraints = [
            models.CheckConstraint(
                condition=Q(xp_reward__gte=0),
                name="achievements_xp_check",
            ),
            models.CheckConstraint(
                condition=Q(condition_type__in=("event", "threshold", "milestone")),
                name="achieve_condition_type_check",
            ),
        ]


class UserAchievement(models.Model):
    """An achievement earned by a user, optionally within one project."""

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="achievements",
    )
    achievement = models.ForeignKey(
        Achievement,
        on_delete=models.PROTECT,
        related_name="earners",
    )
    project = models.ForeignKey(
        "projects.Project",
        on_delete=models.SET_NULL,
        related_name="user_achievements",
        null=True,
        blank=True,
    )
    earned_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "user_achievements"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "achievement"],
                condition=Q(project__isnull=True),
                name="user_achievement_global_uniq",
            ),
            models.UniqueConstraint(
                fields=["user", "achievement", "project"],
                condition=Q(project__isnull=False),
                name="user_achievement_project_uniq",
            ),
        ]
        indexes = [
            models.Index(
                fields=["user", "-earned_at"],
                name="user_achievement_earned_idx",
            )
        ]


class XPEvent(models.Model):
    """One positive or negative adjustment in the user's XP ledger."""

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="xp_events",
    )
    project = models.ForeignKey(
        "projects.Project",
        on_delete=models.SET_NULL,
        related_name="xp_events",
        null=True,
        blank=True,
    )
    amount = models.IntegerField()
    reason = models.CharField(max_length=50)
    source_event_id = models.UUIDField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "xp_events"
        constraints = [
            models.CheckConstraint(
                condition=~Q(amount=0),
                name="xp_events_amount_nonzero_check",
            ),
            models.UniqueConstraint(
                fields=["user", "source_event_id", "reason"],
                condition=Q(source_event_id__isnull=False),
                name="xp_source_reason_uniq",
            ),
        ]
        indexes = [
            models.Index(fields=["user", "-created_at"], name="xp_user_created_idx"),
            models.Index(fields=["project"], name="xp_project_idx"),
        ]


class ProcessedDomainEvent(models.Model):
    """Receipt that makes event delivery idempotent, including zero-XP events."""

    event_id = models.UUIDField(primary_key=True, editable=False)
    processed_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "processed_domain_events"
