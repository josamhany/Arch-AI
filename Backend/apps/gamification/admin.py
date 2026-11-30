"""Admin views for the achievement catalog and XP records."""

from django.contrib import admin

from .models import Achievement, UserAchievement, XPEvent


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    """Manage available achievement definitions."""

    list_display = ("code", "name", "condition_type", "xp_reward", "is_active")
    list_filter = ("condition_type", "is_active")
    search_fields = ("code", "name")


@admin.register(UserAchievement)
class UserAchievementAdmin(admin.ModelAdmin):
    """Inspect earned achievements."""

    list_display = ("user", "achievement", "project", "earned_at")
    list_filter = ("achievement",)
    search_fields = ("user__email", "achievement__code")
    readonly_fields = ("id", "user", "achievement", "project", "earned_at")


@admin.register(XPEvent)
class XPEventAdmin(admin.ModelAdmin):
    """Inspect the XP ledger."""

    list_display = ("user", "project", "amount", "reason", "created_at")
    list_filter = ("reason",)
    search_fields = ("user__email", "reason")
    readonly_fields = (
        "id",
        "user",
        "project",
        "amount",
        "reason",
        "source_event_id",
        "created_at",
    )
