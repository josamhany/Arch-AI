"""Versioned progress API routes."""

from django.urls import path

from .views import MyDashboardView, ProjectProgressView

app_name = "progress"

urlpatterns = [
    path(
        "projects/<uuid:project_id>/progress",
        ProjectProgressView.as_view(),
        name="project-progress",
    ),
    path("me/dashboard", MyDashboardView.as_view(), name="dashboard"),
]
