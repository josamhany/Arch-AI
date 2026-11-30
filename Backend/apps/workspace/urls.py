"""Versioned workspace API routes."""

from django.urls import path

from .views import (
    ArtifactApproveView,
    ArtifactDetailView,
    ArtifactListView,
    DecisionDetailView,
    DecisionListView,
    DecisionSubmitView,
    ExportCreateView,
    ExportDetailView,
    MentorMessagesView,
    MentorModeView,
    StageListView,
    WorkspaceView,
)

app_name = "workspace"

urlpatterns = [
    path(
        "projects/<uuid:project_id>/workspace",
        WorkspaceView.as_view(),
        name="workspace",
    ),
    path("projects/<uuid:project_id>/stages", StageListView.as_view(), name="stages"),
    path(
        "projects/<uuid:project_id>/mentor/messages",
        MentorMessagesView.as_view(),
        name="mentor-messages",
    ),
    path(
        "projects/<uuid:project_id>/mentor/mode",
        MentorModeView.as_view(),
        name="mentor-mode",
    ),
    path(
        "projects/<uuid:project_id>/decisions",
        DecisionListView.as_view(),
        name="decisions",
    ),
    path(
        "projects/<uuid:project_id>/decisions/<uuid:decision_id>",
        DecisionDetailView.as_view(),
        name="decision",
    ),
    path(
        "projects/<uuid:project_id>/decisions/<uuid:decision_id>/submit",
        DecisionSubmitView.as_view(),
        name="decision-submit",
    ),
    path(
        "projects/<uuid:project_id>/artifacts",
        ArtifactListView.as_view(),
        name="artifacts",
    ),
    path(
        "projects/<uuid:project_id>/artifacts/<uuid:artifact_id>",
        ArtifactDetailView.as_view(),
        name="artifact",
    ),
    path(
        "projects/<uuid:project_id>/artifacts/<uuid:artifact_id>/approve",
        ArtifactApproveView.as_view(),
        name="artifact-approve",
    ),
    path(
        "projects/<uuid:project_id>/exports",
        ExportCreateView.as_view(),
        name="exports",
    ),
    path(
        "projects/<uuid:project_id>/exports/<uuid:export_id>",
        ExportDetailView.as_view(),
        name="export",
    ),
]
