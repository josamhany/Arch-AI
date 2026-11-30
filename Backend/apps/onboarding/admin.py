"""Onboarding question administration."""

from django.contrib import admin

from .models import OnboardingAttempt, OnboardingQuestion


@admin.register(OnboardingQuestion)
class OnboardingQuestionAdmin(admin.ModelAdmin):
    """Edit the question bank without changing application code."""

    list_display = ("order", "area", "text", "is_active", "weight")
    list_filter = ("area", "is_active")
    search_fields = ("text",)
    ordering = ("order",)


@admin.register(OnboardingAttempt)
class OnboardingAttemptAdmin(admin.ModelAdmin):
    """Inspect submitted learner assessments."""

    list_display = ("user", "level", "started_at", "completed_at")
    list_filter = ("level",)
    search_fields = ("user__email",)
    readonly_fields = (
        "id",
        "user",
        "answers",
        "scores",
        "level",
        "started_at",
        "completed_at",
    )
