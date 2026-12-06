"""Django admin registrations for engineering artifacts and exports."""

from django.contrib import admin

from .models import ArtifactRecord, ExportRecord


@admin.register(ArtifactRecord)
class ArtifactRecordAdmin(admin.ModelAdmin):
    """Inspect generated artifact versions and approval state."""

    list_display = (
        "title",
        "project",
        "artifact_type",
        "version",
        "status",
        "stage_key",
        "created_at",
    )
    list_filter = ("status", "artifact_type", "stage_key")
    search_fields = ("title", "project__title")
    readonly_fields = ("created_at", "updated_at", "approved_at")


@admin.register(ExportRecord)
class ExportRecordAdmin(admin.ModelAdmin):
    """Inspect private project export records."""

    list_display = ("id", "project", "kind", "status", "requested_by", "created_at")
    list_filter = ("kind", "status")
    search_fields = ("project__title", "requested_by__email")
    readonly_fields = ("created_at", "updated_at")
