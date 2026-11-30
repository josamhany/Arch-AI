"""Project and upload API endpoints."""

from django.http import FileResponse
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.exceptions import PermissionDenied, ValidationFailed

from .models import ProjectFile, ProjectMember
from .selectors import get_project_for_user, projects_for_user
from .serializers import (
    BriefUpdateSerializer,
    DiscoveryStartSerializer,
    MemberCreateSerializer,
    ProjectFileSerializer,
    ProjectMemberSerializer,
    ProjectPatchSerializer,
    ProjectSerializer,
    ProjectWriteSerializer,
)
from .services import BriefService, DiscoveryService, FileService, ProjectService


class OnboardingRequired(PermissionDenied):
    """A learner must complete onboarding before project creation."""

    code = "onboarding_required"


class ProjectListCreateView(APIView):
    """List visible projects or create a learner project."""

    permission_classes = [IsAuthenticated]

    def get(self, request) -> Response:
        projects = projects_for_user(
            request.user,
            status=request.query_params.get("status"),
        )
        search = request.query_params.get("search")
        if search:
            projects = projects.filter(title__icontains=search)
        ordering = request.query_params.get("ordering", "-updated_at")
        if ordering.lstrip("-") in {"updated_at", "created_at", "title"}:
            projects = projects.order_by(ordering)
        page = self.paginate_queryset(projects)
        serializer = ProjectSerializer(
            page,
            many=True,
            context={"request": request},
        )
        return self.get_paginated_response(serializer.data)

    def post(self, request) -> Response:
        if not request.user.is_learner:
            raise PermissionDenied("Only learners can create projects.")
        if not request.user.profile.onboarding_completed:
            raise OnboardingRequired("Complete onboarding before creating a project.")
        serializer = ProjectWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        project = ProjectService.create(
            request.user,
            serializer.validated_data["title"],
            serializer.validated_data.get("idea_text", ""),
        )
        return Response(
            ProjectSerializer(project, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )

    def paginate_queryset(self, queryset):
        from apps.core.pagination import StandardPagination

        self.paginator = StandardPagination()
        return self.paginator.paginate_queryset(queryset, self.request, view=self)

    def get_paginated_response(self, data):
        return self.paginator.get_paginated_response(data)


class ProjectDetailView(APIView):
    """Read, update, or archive a project visible to the caller."""

    permission_classes = [IsAuthenticated]

    def get(self, request, project_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        return Response(ProjectSerializer(project, context={"request": request}).data)

    def patch(self, request, project_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        if project.owner_id != request.user.pk:
            raise PermissionDenied("Only the project owner can update this project.")
        serializer = ProjectPatchSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        project = ProjectService.update(
            project,
            request.user,
            **serializer.validated_data,
        )
        return Response(ProjectSerializer(project, context={"request": request}).data)

    def delete(self, request, project_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        ProjectService.archive(project, request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MemberListCreateView(APIView):
    """List project members or add a registered learner."""

    permission_classes = [IsAuthenticated]

    def get(self, request, project_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        members = ProjectMember.objects.filter(project=project).select_related("user")
        return Response(ProjectMemberSerializer(members, many=True).data)

    def post(self, request, project_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        serializer = MemberCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        member = ProjectService.add_member(
            project,
            request.user,
            serializer.validated_data["email"],
            serializer.validated_data["role"],
        )
        member = ProjectMember.objects.select_related("user").get(pk=member.pk)
        return Response(
            ProjectMemberSerializer(member).data,
            status=status.HTTP_201_CREATED,
        )


class MemberDeleteView(APIView):
    """Remove a project member."""

    permission_classes = [IsAuthenticated]

    def delete(self, request, project_id, user_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        ProjectService.remove_member(project, request.user, user_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class FileListCreateView(APIView):
    """List project uploads or store a supported file."""

    permission_classes = [IsAuthenticated]

    def get(self, request, project_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        files = project.files.order_by("created_at")
        return Response(
            ProjectFileSerializer(
                files,
                many=True,
                context={"request": request},
            ).data
        )

    def post(self, request, project_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        if project.role_of(request.user) not in {"owner", "collaborator"}:
            raise PermissionDenied("Only owners and collaborators can upload files.")
        upload = request.FILES.get("file")
        if upload is None:
            raise ValidationFailed(
                "A file is required.",
                {"file": ["This field is required."]},
            )
        project_file = FileService.save(project, request.user, upload)
        return Response(
            ProjectFileSerializer(
                project_file,
                context={"request": request},
            ).data,
            status=status.HTTP_201_CREATED,
        )


class FileDeleteView(APIView):
    """Delete an upload as its owner or uploader."""

    permission_classes = [IsAuthenticated]

    def delete(self, request, project_id, file_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        project_file = get_object_or_404(ProjectFile, project=project, pk=file_id)
        FileService.delete(project_file, request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class FileDownloadView(APIView):
    """Stream a project file only to a project member."""

    permission_classes = [IsAuthenticated]

    def get(self, request, project_id, file_id):
        project = get_project_for_user(request.user, project_id)
        project_file = get_object_or_404(ProjectFile, project=project, pk=file_id)
        response = FileResponse(
            project_file.file.open("rb"),
            as_attachment=True,
            filename=project_file.original_name,
            content_type=project_file.mime_type,
        )
        response["X-Content-Type-Options"] = "nosniff"
        return response


class DiscoveryStartView(APIView):
    """Forward project context to the mentor discovery port."""

    permission_classes = [IsAuthenticated]

    def post(self, request, project_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        if project.owner_id != request.user.pk:
            raise PermissionDenied("Only the project owner can start discovery.")
        serializer = DiscoveryStartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = DiscoveryService.start(
            project,
            request.user,
            serializer.validated_data["idea_text"],
            [str(file_id) for file_id in serializer.validated_data["file_ids"]],
        )
        return Response(
            {
                "status": result.status,
                "questions": result.questions,
                "brief": result.brief.to_dict() if result.brief else None,
                "message": result.message.to_dict() if result.message else None,
            }
        )


class BriefView(APIView):
    """Read or edit the brief returned by MentorPort."""

    permission_classes = [IsAuthenticated]

    def get(self, request, project_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        return Response(
            {
                "brief": BriefService.get(project),
                "confirmed": project.brief_confirmed,
            }
        )

    def patch(self, request, project_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        if project.owner_id != request.user.pk:
            raise PermissionDenied("Only the project owner can edit the brief.")
        serializer = BriefUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        brief = BriefService.update(project, serializer.validated_data)
        return Response({"brief": brief, "confirmed": project.brief_confirmed})


class BriefConfirmView(APIView):
    """Confirm a brief and activate its project."""

    permission_classes = [IsAuthenticated]

    def post(self, request, project_id) -> Response:
        from apps.gamification.models import UserAchievement

        project = get_project_for_user(request.user, project_id)
        if project.owner_id != request.user.pk:
            raise PermissionDenied("Only the project owner can confirm the brief.")
        before = set(
            UserAchievement.objects.filter(user=request.user).values_list(
                "achievement__code",
                flat=True,
            )
        )
        BriefService.confirm(project, request.user)
        project.refresh_from_db()
        after = set(
            UserAchievement.objects.filter(user=request.user).values_list(
                "achievement__code",
                flat=True,
            )
        )
        return Response(
            {
                "project": ProjectSerializer(
                    project,
                    context={"request": request},
                ).data,
                "xp_awarded": 20,
                "new_achievements": sorted(after - before),
            }
        )
