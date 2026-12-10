"""XP ledger, achievement evaluation, and event sink."""

import logging
from datetime import UTC
from uuid import uuid4

from django.db import transaction

from apps.accounts.models import Profile, User
from apps.contracts.dtos import DomainEvent
from apps.core.exceptions import NotFound
from apps.projects.models import Project

from .models import Achievement, ProcessedDomainEvent, UserAchievement, XPEvent
from .rules import XP_TABLE, level_for, xp_for_next, xp_into_level

logger = logging.getLogger(__name__)


class GamificationService:
    """Apply domain events to the XP ledger and achievement catalog."""

    @classmethod
    @transaction.atomic
    def award_xp(
        cls,
        user,
        amount: int,
        reason: str,
        project: Project | None = None,
        source_event_id=None,
    ) -> XPEvent | None:
        """Record XP once and update the locked profile cache."""
        profile = Profile.objects.select_for_update().get(user=user)
        if (
            source_event_id is not None
            and XPEvent.objects.filter(
                user=user,
                source_event_id=source_event_id,
                reason=reason,
            ).exists()
        ):
            return None
        event = XPEvent.objects.create(
            user=user,
            project=project,
            amount=amount,
            reason=reason,
            source_event_id=source_event_id,
        )
        total = profile.total_xp + amount
        profile.set_xp(total, level_for(total))
        return event

    @classmethod
    @transaction.atomic
    def handle_event(cls, event: DomainEvent) -> list[Achievement]:
        """Apply one typed domain event and return badges earned by it."""
        _, created = ProcessedDomainEvent.objects.get_or_create(event_id=event.event_id)
        if not created:
            logger.info("Ignoring duplicate domain event event_id=%s", event.event_id)
            return []
        user = User.objects.filter(pk=event.user_id).first()
        if user is None:
            raise NotFound("Event user was not found.")
        event_name = event.type.value
        return cls._process_event(
            user,
            event_name,
            event.project_id,
            event.event_id,
            event.stage_key.value if event.stage_key else None,
            event.payload,
        )

    @classmethod
    @transaction.atomic
    def handle_onboarding(cls, user) -> tuple[int, list[str]]:
        """Award first-completion onboarding XP without adding a contract enum."""
        earned = cls._process_event(
            user,
            "onboarding.completed",
            None,
            uuid4(),
            None,
            {},
        )
        return XP_TABLE["onboarding.completed"], [item.code for item in earned]

    @classmethod
    def _process_event(
        cls,
        user,
        event_name: str,
        project_id,
        source_event_id,
        stage_key: str | None,
        payload: dict,
    ) -> list[Achievement]:
        if XPEvent.objects.filter(
            user=user,
            source_event_id=source_event_id,
        ).exists():
            logger.info("Ignoring duplicate domain event event_id=%s", source_event_id)
            return []

        project = Project.objects.filter(pk=project_id).first() if project_id else None
        amount = XP_TABLE.get(event_name, 0)
        reason = event_name
        if event_name == "project.created":
            amount = 20 if Project.objects.filter(owner=user).count() == 1 else 5
        elif event_name == "decision.approved" and payload.get("attempts") == 1:
            amount += 10
        elif event_name == "stage.completed" and stage_key:
            reason = f"stage.completed:{stage_key}"
        elif event_name == "export.created":
            reason = f"export.created:{payload.get('kind', '')}"
            if (
                project
                and XPEvent.objects.filter(
                    user=user,
                    project=project,
                    reason=reason,
                ).exists()
            ):
                amount = 0
        if amount:
            cls.award_xp(user, amount, reason, project, source_event_id)

        earned = cls._earn_achievements(
            user,
            event_name,
            project,
            stage_key,
            payload,
            source_event_id,
        )
        return earned

    @classmethod
    def _earn_achievements(
        cls,
        user,
        event_name: str,
        project: Project | None,
        stage_key: str | None,
        payload: dict,
        source_event_id,
    ) -> list[Achievement]:
        earned = []
        prior_events = XPEvent.objects.filter(user=user, reason=event_name).exclude(
            source_event_id=source_event_id
        )
        if project is not None:
            prior_events = prior_events.filter(project=project)
        prior_count = prior_events.count()
        for achievement in Achievement.objects.filter(is_active=True):
            condition = achievement.condition
            matches = False
            if achievement.condition_type == "event":
                matches = condition.get("event") == event_name
                if "stage_key" in condition:
                    matches = matches and condition["stage_key"] == stage_key
                if "min_attempts" in condition:
                    matches = matches and (
                        payload.get("attempts", 0) >= condition["min_attempts"]
                    )
                if condition.get("count") == 1:
                    matches = matches and (
                        event_name != "project.created"
                        or Project.objects.filter(owner=user).count() == 1
                    )
                    if event_name not in {"project.created", "onboarding.completed"}:
                        matches = matches and prior_count == 0
            elif achievement.condition_type == "milestone":
                matches = payload.get("progress_pct", 0) >= condition.get(
                    "progress_pct", 101
                )
            if not matches:
                continue
            existing = UserAchievement.objects.filter(
                user=user,
                achievement=achievement,
                project=project,
            ).exists()
            if existing:
                continue
            UserAchievement.objects.create(
                user=user,
                achievement=achievement,
                project=project,
            )
            if achievement.xp_reward:
                cls.award_xp(
                    user,
                    achievement.xp_reward,
                    f"badge:{achievement.code}",
                    project,
                    source_event_id,
                )
            earned.append(achievement)
        return earned

    @staticmethod
    def summary(user) -> dict:
        """Return the XP summary used by account and progress endpoints."""
        profile = user.profile
        recent = XPEvent.objects.filter(user=user).order_by("-created_at")[:10]
        return {
            "total_xp": profile.total_xp,
            "level": profile.xp_level,
            "xp_into_level": xp_into_level(profile.total_xp),
            "xp_for_next": xp_for_next(profile.total_xp),
            "recent_events": [
                {
                    "amount": event.amount,
                    "reason": event.reason,
                    "created_at": event.created_at.astimezone(UTC)
                    .isoformat()
                    .replace("+00:00", "Z"),
                }
                for event in recent
            ],
        }

    @staticmethod
    def list_achievements(user) -> list[dict]:
        """Return the active achievement catalog and earned state."""
        earned = {
            item.achievement_id: item
            for item in UserAchievement.objects.filter(user=user).select_related(
                "achievement"
            )
        }
        items = []
        for achievement in Achievement.objects.filter(is_active=True).order_by("code"):
            record = earned.get(achievement.pk)
            items.append(
                {
                    "code": achievement.code,
                    "name": achievement.name,
                    "description": achievement.description,
                    "icon": achievement.icon,
                    "xp_reward": achievement.xp_reward,
                    "earned": record is not None,
                    "earned_at": record.earned_at.isoformat() if record else None,
                    "project_id": (
                        str(record.project_id) if record and record.project_id else None
                    ),
                }
            )
        return items


class PlatformEventSink:
    """Connect port events to gamification and project progress caches."""

    def publish(self, event: DomainEvent) -> None:
        """Apply gamification once and refresh the project cache when needed."""
        GamificationService.handle_event(event)
        if event.project_id is None:
            return
        event_name = event.type.value
        if event_name not in {
            "stage.started",
            "stage.completed",
            "project.completed",
        }:
            return
        from apps.projects.services import ProjectService

        progress = event.payload.get("progress_pct")
        current_stage = event.payload.get("current_stage_key")
        if progress is None:
            from apps.contracts.registry import registry

            stages = registry.mentor().get_stage_map(event.project_id)
            progress = (
                round(
                    100
                    * sum(stage.status.value == "completed" for stage in stages)
                    / len(stages)
                )
                if stages
                else 0
            )
            current = next(
                (
                    stage.key.value
                    for stage in stages
                    if stage.status.value == "current"
                ),
                None,
            )
            current_stage = current
        ProjectService.apply_stage_cache(
            event.project_id,
            current_stage or (event.stage_key.value if event.stage_key else None),
            progress,
        )
        if event_name == "project.completed":
            Project.objects.filter(pk=event.project_id).update(status="completed")
