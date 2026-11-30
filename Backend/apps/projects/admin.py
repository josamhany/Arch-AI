"""Django admin views for projects, members, and uploads."""

from django.contrib import admin

from .models import Project, ProjectFile, ProjectMember


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    """Inspect learner projects."""

    list_display = ("title", "owner", "status", "brief_confirmed", "updated_at")
    list_filter = ("status", "brief_confirmed")
    search_fields = ("title", "owner__email")


@admin.register(ProjectMember)
class ProjectMemberAdmin(admin.ModelAdmin):
    """Inspect project memberships."""

    list_display = ("project", "user", "role", "added_at")
    list_filter = ("role",)
    search_fields = ("project__title", "user__email")


@admin.register(ProjectFile)
class ProjectFileAdmin(admin.ModelAdmin):
    """Inspect file metadata without serving public media URLs."""

    list_display = (
        "original_name",
        "project",
        "uploaded_by",
        "size_bytes",
        "created_at",
    )
    search_fields = ("original_name", "project__title", "uploaded_by__email")
    readonly_fields = ("sha256", "extracted_text")
