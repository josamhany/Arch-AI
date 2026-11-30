"""Seed the achievement catalog idempotently by code."""

import json
from pathlib import Path

from django.core.management.base import BaseCommand

from apps.gamification.models import Achievement


class Command(BaseCommand):
    """Create or update catalog rows from the specification fixture."""

    help = "Seed the achievement catalog."

    def handle(self, *args, **options) -> None:
        fixture_path = Path(__file__).parents[2] / "fixtures/achievements.json"
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        for item in fixture:
            Achievement.objects.update_or_create(
                code=item["code"],
                defaults={
                    "name": item["name"],
                    "description": item["description"],
                    "icon": item["icon"],
                    "xp_reward": item["xp_reward"],
                    "condition_type": item["condition_type"],
                    "condition": item["condition"],
                    "is_active": True,
                },
            )
        self.stdout.write(self.style.SUCCESS("Seeded 12 achievements."))
