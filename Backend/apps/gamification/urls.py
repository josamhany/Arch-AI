"""Versioned gamification API routes."""

from django.urls import path

from .views import (
    AchievementCatalogView,
    AchievementsView,
    InternalEventsView,
    XPView,
)

app_name = "gamification"

urlpatterns = [
    path("me/xp", XPView.as_view(), name="xp"),
    path("me/achievements", AchievementsView.as_view(), name="achievements"),
    path("achievements", AchievementCatalogView.as_view(), name="catalog"),
    path("internal/events", InternalEventsView.as_view(), name="internal-events"),
]
