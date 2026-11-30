"""Progress API endpoints."""

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import IsLearner
from apps.projects.selectors import get_project_for_instructor, get_project_for_user

from .services import ProgressService


class ProjectProgressView(APIView):
    """Return one project's progress for a member or assigned instructor."""

    permission_classes = [IsAuthenticated]

    def get(self, request, project_id) -> Response:
        if request.user.role == "instructor":
            project = get_project_for_instructor(request.user, project_id)
        else:
            project = get_project_for_user(request.user, project_id)
        return Response(ProgressService.project_progress(request.user, project))


class MyDashboardView(APIView):
    """Return cached learner dashboard data without member-port calls."""

    permission_classes = [IsAuthenticated, IsLearner]

    def get(self, request) -> Response:
        return Response(ProgressService.user_dashboard(request.user))
