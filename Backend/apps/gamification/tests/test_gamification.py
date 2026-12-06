"""XP ledger, levels, badges, and rebuild tests."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from rest_framework.test import APIClient

from apps.contracts.dtos import DomainEvent
from apps.contracts.enums import EventType, StageKey
from apps.gamification.models import UserAchievement, XPEvent
from apps.gamification.rules import level_for
from apps.gamification.services import GamificationService
from apps.projects.models import Project

pytestmark = pytest.mark.django_db

BADGE_EVENTS = {
    "project_starter": (EventType.PROJECT_CREATED, None, {}),
    "brief_ready": (EventType.BRIEF_CONFIRMED, None, {}),
    "first_decision": (EventType.DECISION_APPROVED, None, {"attempts": 2}),
    "retry_master": (EventType.DECISION_APPROVED, None, {"attempts": 2}),
    "architect": (
        EventType.STAGE_COMPLETED,
        StageKey.ARCHITECTURE,
        {"progress_pct": 30},
    ),
    "db_designer": (
        EventType.STAGE_COMPLETED,
        StageKey.DATABASE,
        {"progress_pct": 40},
    ),
    "quality_guardian": (
        EventType.STAGE_COMPLETED,
        StageKey.QA_SECURITY,
        {"progress_pct": 80},
    ),
    "quarter_way": (EventType.STAGE_COMPLETED, None, {"progress_pct": 25}),
    "half_way": (EventType.STAGE_COMPLETED, None, {"progress_pct": 50}),
    "almost_there": (EventType.STAGE_COMPLETED, None, {"progress_pct": 75}),
    "ship_it": (EventType.PROJECT_COMPLETED, None, {}),
}


def _event(user, project, event_type, stage_key=None, payload=None):
    return DomainEvent(
        event_id=uuid4(),
        type=event_type,
        occurred_at=datetime.now(UTC),
        user_id=user.pk,
        project_id=project.pk if project else None,
        stage_key=stage_key,
        payload=payload or {},
    )


@pytest.mark.parametrize("code", ["first_steps", *BADGE_EVENTS])
def test_each_seeded_badge_can_be_earned(code):
    call_command("seed_achievements")
    user = get_user_model().objects.create_user(
        f"{code}@example.test",
        "ArchAI-Secure-Password-42!",
    )
    project = Project.objects.create(owner=user, title=f"{code} project")

    if code == "first_steps":
        GamificationService.handle_onboarding(user)
    else:
        event_type, stage_key, payload = BADGE_EVENTS[code]
        GamificationService.handle_event(
            _event(user, project, event_type, stage_key, payload)
        )

    assert UserAchievement.objects.filter(
        user=user,
        achievement__code=code,
    ).exists()


def test_event_replay_awards_xp_and_badges_only_once():
    call_command("seed_achievements")
    user = get_user_model().objects.create_user(
        "event@example.test",
        "ArchAI-Secure-Password-42!",
    )
    project = Project.objects.create(owner=user, title="Event project")
    event = _event(user, project, EventType.PROJECT_CREATED)

    GamificationService.handle_event(event)
    GamificationService.handle_event(event)
    user.profile.refresh_from_db()

    assert user.profile.total_xp == 30
    assert XPEvent.objects.filter(user=user).count() == 2
    assert UserAchievement.objects.filter(user=user).count() == 1


def test_export_xp_is_awarded_once_per_kind_and_project():
    user = get_user_model().objects.create_user(
        "export-xp@example.test",
        "ArchAI-Secure-Password-42!",
    )
    project = Project.objects.create(owner=user, title="Export XP project")
    first_zip = _event(
        user,
        project,
        EventType.EXPORT_CREATED,
        payload={"kind": "zip"},
    )
    second_zip = _event(
        user,
        project,
        EventType.EXPORT_CREATED,
        payload={"kind": "zip"},
    )
    github = _event(
        user,
        project,
        EventType.EXPORT_CREATED,
        payload={"kind": "github"},
    )

    for event in (first_zip, second_zip, github):
        GamificationService.handle_event(event)
    user.profile.refresh_from_db()

    assert user.profile.total_xp == 40
    assert XPEvent.objects.filter(user=user, reason="export.created:zip").count() == 1
    assert (
        XPEvent.objects.filter(user=user, reason="export.created:github").count() == 1
    )


@pytest.mark.parametrize(
    ("total", "level"),
    [(0, 1), (99, 1), (100, 2), (250, 3), (4600, 10), (5800, 11)],
)
def test_xp_level_thresholds(total, level):
    assert level_for(total) == level


def test_rebuild_xp_matches_the_ledger():
    call_command("seed_achievements")
    user = get_user_model().objects.create_user(
        "rebuild@example.test",
        "ArchAI-Secure-Password-42!",
    )
    project = Project.objects.create(owner=user, title="Rebuild project")
    GamificationService.handle_event(_event(user, project, EventType.PROJECT_CREATED))
    user.profile.set_xp(1, 1)

    call_command("rebuild_xp")
    user.profile.refresh_from_db()

    ledger_total = sum(
        XPEvent.objects.filter(user=user).values_list("amount", flat=True)
    )
    assert user.profile.total_xp == ledger_total


def test_xp_and_achievement_endpoints_return_catalog_and_user_state():
    call_command("seed_achievements")
    user = get_user_model().objects.create_user(
        "badges-api@example.test",
        "ArchAI-Secure-Password-42!",
    )
    client = APIClient()
    client.force_authenticate(user)

    xp = client.get("/api/v1/me/xp")
    earned = client.get("/api/v1/me/achievements")
    catalog = client.get("/api/v1/achievements")

    assert xp.status_code == 200
    assert xp.data["total_xp"] == 0
    assert earned.status_code == 200
    assert earned.data["total_earned"] == 0
    assert len(earned.data["locked"]) == 12
    assert catalog.status_code == 200
    assert len(catalog.data["achievements"]) == 12
