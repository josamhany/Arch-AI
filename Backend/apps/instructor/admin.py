"""Admin tools for assigning learners to instructors."""

from django.contrib import admin

from .models import InstructorAssignment


@admin.register(InstructorAssignment)
class InstructorAssignmentAdmin(admin.ModelAdmin):
    """Manage instructor assignments."""

    list_display = ("instructor", "learner", "active", "assigned_at")
    list_filter = ("active",)
    search_fields = ("instructor__email", "learner__email")
