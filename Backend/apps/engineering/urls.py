"""Authenticated routes for M4-owned export downloads."""

from django.urls import path

from .views import ExportDownloadView

app_name = "engineering"

urlpatterns = [
    path(
        "projects/<uuid:project_id>/exports/<uuid:export_id>/download",
        ExportDownloadView.as_view(),
        name="export-download",
    ),
]
