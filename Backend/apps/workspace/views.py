"""Workspace API views backed only by the shared ports."""

from uuid import UUID

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.contracts.enums import DecisionStatus, ExportKind, MentoringMode, StageKey
from apps.contracts.ports import PortUnavailable
from apps.core.exceptions import PermissionDenied, UpstreamUnavailable, ValidationFailed
from apps.gamification.models import UserAchievement
from apps.projects.selectors import get_project_for_user
from apps.projects.serializers import ProjectSerializer

from .services import WorkspaceService, enum_value


def _uuid(value: str | None, field_name: str) -> UUID | None:
    if value is None:
        return None
    try:
        return UUID(value)
    except ValueError as exc:
        raise ValidationFailed(
            f"Invalid {field_name}.",
            {field_name: ["Enter a valid UUID."]},
        ) from exc


def _before_after(user):
    profile = user.profile
    before_xp = profile.total_xp
    before_badges = set(
        UserAchievement.objects.filter(user=user).values_list(
            "achievement__code",
            flat=True,
        )
    )
    return before_xp, before_badges


def _event_changes(user, before):
    before_xp, before_badges = before
    user.profile.refresh_from_db()
    after_badges = set(
        UserAchievement.objects.filter(user=user).values_list(
            "achievement__code",
            flat=True,
        )
    )
    return user.profile.total_xp - before_xp, sorted(after_badges - before_badges)


class WorkspaceView(APIView):
    """Aggregate the project and its current port-provided workspace state."""

    permission_classes = [IsAuthenticated]

    def get(self, request, project_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        degraded = []
        try:
            stages = WorkspaceService.stages(project)
        except (PortUnavailable, UpstreamUnavailable):
            stages = []
            degraded.append("stages")
        try:
            decisions = WorkspaceService.decisions(project, None)
        except (PortUnavailable, UpstreamUnavailable):
            decisions = []
            degraded.append("decisions")
        try:
            blockers = WorkspaceService.blockers(project)
        except (PortUnavailable, UpstreamUnavailable):
            blockers = []
            degraded.append("blockers")
        try:
            artifacts = WorkspaceService.artifacts(project, None)
        except (PortUnavailable, UpstreamUnavailable):
            artifacts = []
            degraded.append("artifacts")
        try:
            mode = WorkspaceService.mode(project)
        except (PortUnavailable, UpstreamUnavailable):
            mode = MentoringMode.LEARN
            degraded.append("mode")

        current = next(
            (stage for stage in stages if stage.status.value == "current"),
            None,
        )
        open_decisions = sum(
            decision.status.value in {"open", "submitted", "needs_revision"}
            for decision in decisions
        )
        return Response(
            {
                "project": ProjectSerializer(
                    project,
                    context={"request": request},
                ).data,
                "stages": [stage.to_dict() for stage in stages],
                "current_stage": current.to_dict() if current else None,
                "mode": mode.value,
                "open_decisions": open_decisions,
                "blockers": len(blockers),
                "artifact_count": len(artifacts),
                "degraded": degraded,
            }
        )


class StageListView(APIView):
    """Return stages from MentorPort."""

    permission_classes = [IsAuthenticated]

    def get(self, request, project_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        return Response(
            {"stages": [stage.to_dict() for stage in WorkspaceService.stages(project)]}
        )


class MentorMessagesView(APIView):
    """Read message history or forward one learner turn."""

    permission_classes = [IsAuthenticated]

    def get(self, request, project_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        before = _uuid(request.query_params.get("before"), "before")
        try:
            limit = int(request.query_params.get("limit", 30))
        except ValueError as exc:
            raise ValidationFailed(
                "Invalid limit.",
                {"limit": ["Enter an integer."]},
            ) from exc
        if not 1 <= limit <= 100:
            raise ValidationFailed("Invalid limit.", {"limit": ["Choose 1 to 100."]})
        page = WorkspaceService.messages(request.user, project, before, limit + 1)
        has_more = len(page) > limit
        if has_more:
            page = page[-limit:]
        return Response(
            {
                "messages": [message.to_dict() for message in page],
                "has_more": has_more,
            }
        )

    def post(self, request, project_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        text = request.data.get("text")
        if not isinstance(text, str) or not text.strip() or len(text.strip()) > 4000:
            raise ValidationFailed(
                "Message text must contain 1 to 4000 characters.",
                {"text": ["Enter 1 to 4000 characters."]},
            )
        mode = request.data.get("mode")
        parsed_mode = (
            enum_value(MentoringMode, mode, "mode") if mode is not None else None
        )
        before = _before_after(request.user)
        reply = WorkspaceService.send_message(
            request.user,
            project,
            text.strip(),
            parsed_mode,
        )
        history = WorkspaceService.messages(request.user, project, None, 2)
        user_message = next(
            (item for item in reversed(history) if item.role.value == "user"),
            None,
        )
        xp_awarded, new_achievements = _event_changes(request.user, before)
        return Response(
            {
                "reply": reply.message.to_dict(),
                "user_message": user_message.to_dict() if user_message else None,
                "stage_map_changed": reply.stage_map_changed,
                "decision": reply.decision.to_dict() if reply.decision else None,
                "suggested_next": reply.suggested_next,
                "xp_awarded": xp_awarded,
                "new_achievements": new_achievements,
            }
        )


class MentorModeView(APIView):
    """Forward a mode change to MentorPort."""

    permission_classes = [IsAuthenticated]

    def post(self, request, project_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        mode = enum_value(MentoringMode, request.data.get("mode"), "mode")
        result = WorkspaceService.set_mode(request.user, project, mode)
        return Response({"mode": result.value})


class DecisionListView(APIView):
    """Return decisions from MentorPort."""

    permission_classes = [IsAuthenticated]

    def get(self, request, project_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        stage_value = request.query_params.get("stage_key")
        stage = enum_value(StageKey, stage_value, "stage_key") if stage_value else None
        decisions = WorkspaceService.decisions(project, stage)
        status_value = request.query_params.get("status")
        if status_value:
            selected = enum_value(DecisionStatus, status_value, "status")
            decisions = [item for item in decisions if item.status == selected]
        return Response({"decisions": [item.to_dict() for item in decisions]})


class DecisionDetailView(APIView):
    """Return one project decision from MentorPort."""

    permission_classes = [IsAuthenticated]

    def get(self, request, project_id, decision_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        decision = WorkspaceService.decision(project, decision_id)
        return Response(decision.to_dict())


class DecisionSubmitView(APIView):
    """Forward a learner decision without evaluating its quality."""

    permission_classes = [IsAuthenticated]

    def post(self, request, project_id, decision_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        option_id = request.data.get("option_id")
        justification = request.data.get("justification")
        if not isinstance(option_id, str) or not isinstance(justification, str):
            raise ValidationFailed(
                "option_id and justification are required.",
                {"option_id": ["Required."], "justification": ["Required."]},
            )
        before = _before_after(request.user)
        decision = WorkspaceService.submit_decision(
            request.user,
            project,
            decision_id,
            option_id,
            justification,
        )
        xp_awarded, new_achievements = _event_changes(request.user, before)
        return Response(
            {
                "decision": decision.to_dict(),
                "stage_map_changed": decision.status.value == "approved",
                "xp_awarded": xp_awarded,
                "new_achievements": new_achievements,
            }
        )


class ArtifactListView(APIView):
    """List project artifacts without artifact content."""

    permission_classes = [IsAuthenticated]

    def get(self, request, project_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        stage_value = request.query_params.get("stage_key")
        stage = enum_value(StageKey, stage_value, "stage_key") if stage_value else None
        artifacts = WorkspaceService.artifacts(project, stage)
        values = []
        for artifact in artifacts:
            data = artifact.to_dict()
            data.pop("content", None)
            values.append(data)
        return Response({"artifacts": values})


class ArtifactDetailView(APIView):
    """Return a project artifact including its content."""

    permission_classes = [IsAuthenticated]

    def get(self, request, project_id, artifact_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        artifact = WorkspaceService.artifact(project, artifact_id)
        return Response(artifact.to_dict())


class ArtifactApproveView(APIView):
    """Proxy an owner artifact approval to EngineeringPort."""

    permission_classes = [IsAuthenticated]

    def post(self, request, project_id, artifact_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        if project.owner_id != request.user.pk:
            raise PermissionDenied("Only the project owner can approve artifacts.")
        artifact = WorkspaceService.approve_artifact(
            request.user,
            project,
            artifact_id,
        )
        return Response(artifact.to_dict())


class ExportCreateView(APIView):
    """Proxy an export request to EngineeringPort."""

    permission_classes = [IsAuthenticated]

    def post(self, request, project_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        if project.owner_id != request.user.pk:
            raise PermissionDenied("Only the project owner can request exports.")
        kind = enum_value(ExportKind, request.data.get("kind"), "kind")
        export = WorkspaceService.request_export(request.user, project, kind)
        return Response(export.to_dict(), status=202)


class ExportDetailView(APIView):
    """Poll an export status from EngineeringPort."""

    permission_classes = [IsAuthenticated]

    def get(self, request, project_id, export_id) -> Response:
        project = get_project_for_user(request.user, project_id)
        export = WorkspaceService.export(project, export_id)
        return Response(export.to_dict())
