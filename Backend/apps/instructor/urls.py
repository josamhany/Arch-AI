"""Versioned instructor API routes."""

from django.urls import path

from .views import (
    InstructorLearnerProjectsView,
    InstructorLearnersView,
    InstructorProjectReportView,
)

app_name = "instructor"

urlpatterns = [
    path("instructor/learners", InstructorLearnersView.as_view(), name="learners"),
    path(
        "instructor/learners/<uuid:learner_id>/projects",
        InstructorLearnerProjectsView.as_view(),
        name="learner-projects",
    ),
    path(
        "instructor/projects/<uuid:project_id>/report",
        InstructorProjectReportView.as_view(),
        name="project-report",
    ),
]
