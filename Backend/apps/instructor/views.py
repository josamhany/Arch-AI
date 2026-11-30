"""Instructor learner and project report endpoints."""

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.pagination import StandardPagination
from apps.core.permissions import IsInstructor
from apps.projects.serializers import ProjectSerializer

from .services import InstructorReportService


class InstructorLearnersView(APIView):
    """List assigned active learners."""

    permission_classes = [IsAuthenticated, IsInstructor]

    def get(self, request) -> Response:
        rows = InstructorReportService.list_learners(
            request.user,
            request.query_params.get("search"),
        )
        ordering = request.query_params.get("ordering", "learner.full_name")
        if ordering in {
            "learner.full_name",
            "-learner.full_name",
            "level",
            "-total_xp",
        }:
            reverse = ordering.startswith("-")
            key = ordering.lstrip("-")
            if key == "learner.full_name":
                rows.sort(
                    key=lambda row: row["learner"]["full_name"].lower(),
                    reverse=reverse,
                )
            else:
                rows.sort(key=lambda row: row[key], reverse=reverse)
        paginator = StandardPagination()
        page = paginator.paginate_queryset(rows, request, view=self)
        return paginator.get_paginated_response(page)


class InstructorLearnerProjectsView(APIView):
    """List projects for an assigned learner."""

    permission_classes = [IsAuthenticated, IsInstructor]

    def get(self, request, learner_id) -> Response:
        learner, projects = InstructorReportService.learner_projects(
            request.user,
            learner_id,
        )
        return Response(
            {
                "learner": {
                    "id": str(learner.pk),
                    "full_name": learner.full_name,
                    "email": learner.email,
                },
                "projects": [
                    ProjectSerializer(project, context={"request": request}).data
                    for project in projects
                ],
            }
        )


class InstructorProjectReportView(APIView):
    """Return one assigned learner project report."""

    permission_classes = [IsAuthenticated, IsInstructor]

    def get(self, request, project_id) -> Response:
        return Response(
            InstructorReportService.project_report(request.user, project_id)
        )
