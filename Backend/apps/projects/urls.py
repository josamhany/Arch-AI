"""Versioned project, membership, and upload API routes."""

from django.urls import path

from .views import (
    BriefConfirmView,
    BriefView,
    DiscoveryStartView,
    FileDeleteView,
    FileDownloadView,
    FileListCreateView,
    MemberDeleteView,
    MemberListCreateView,
    ProjectDetailView,
    ProjectListCreateView,
)

app_name = "projects"

urlpatterns = [
    path("projects", ProjectListCreateView.as_view(), name="list-create"),
    path("projects/<uuid:project_id>", ProjectDetailView.as_view(), name="detail"),
    path(
        "projects/<uuid:project_id>/members",
        MemberListCreateView.as_view(),
        name="members",
    ),
    path(
        "projects/<uuid:project_id>/members/<uuid:user_id>",
        MemberDeleteView.as_view(),
        name="member-delete",
    ),
    path(
        "projects/<uuid:project_id>/files",
        FileListCreateView.as_view(),
        name="files",
    ),
    path(
        "projects/<uuid:project_id>/files/<uuid:file_id>",
        FileDeleteView.as_view(),
        name="file-delete",
    ),
    path(
        "projects/<uuid:project_id>/files/<uuid:file_id>/download",
        FileDownloadView.as_view(),
        name="file-download",
    ),
    path(
        "projects/<uuid:project_id>/discovery/start",
        DiscoveryStartView.as_view(),
        name="discovery-start",
    ),
    path("projects/<uuid:project_id>/brief", BriefView.as_view(), name="brief"),
    path(
        "projects/<uuid:project_id>/brief/confirm",
        BriefConfirmView.as_view(),
        name="brief-confirm",
    ),
]
