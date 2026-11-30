"""Rebuild cached profile XP from the ledger."""

from django.core.management.base import BaseCommand
from django.db.models import Sum

from apps.accounts.models import Profile
from apps.gamification.models import XPEvent
from apps.gamification.rules import level_for


class Command(BaseCommand):
    """Recompute every profile's total XP and level."""

    help = "Rebuild profile XP totals from xp_events."

    def handle(self, *args, **options) -> None:
        totals = dict(
            XPEvent.objects.values("user_id")
            .annotate(total=Sum("amount"))
            .values_list("user_id", "total")
        )
        for profile in Profile.objects.all():
            total = totals.get(profile.user_id, 0) or 0
            profile.set_xp(total, level_for(total))
        self.stdout.write(f"Rebuilt XP for {Profile.objects.count()} profiles.")
