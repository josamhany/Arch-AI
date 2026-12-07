"""Thin project workspace services using the selected shared ports."""

from uuid import UUID

from apps.contracts.enums import ExportKind, MentoringMode, StageKey
from apps.contracts.registry import registry
from apps.core.exceptions import Conflict, ValidationFailed


class ProjectNotActive(Conflict):
    """The workspace is unavailable until discovery is confirmed."""

    code = "project_not_active"


def require_active(project) -> None:
    """Require the project to be active before a workspace port call."""
    if project.status != "active":
        raise ProjectNotActive("Confirm the project brief before using the workspace.")


class WorkspaceService:
    """Forward workspace operations to the selected shared ports."""

    @staticmethod
    def stages(project):
        require_active(project)
        return registry.mentor().get_stage_map(project.pk)

    @staticmethod
    def messages(user, project, before: UUID | None, limit: int):
        require_active(project)
        return registry.mentor().list_messages(
            user.pk,
            project.pk,
            before,
            limit,
        )

    @staticmethod
    def send_message(user, project, text: str, mode: MentoringMode | None):
        require_active(project)
        return registry.mentor().send_message(
            user.pk,
            project.pk,
            text,
            mode,
        )

    @staticmethod
    def set_mode(user, project, mode: MentoringMode):
        require_active(project)
        return registry.mentor().set_mode(user.pk, project.pk, mode)

    @staticmethod
    def mode(project):
        require_active(project)
        return registry.mentor().get_mode(project.pk)

    @staticmethod
    def decisions(project, stage_key: StageKey | None):
        require_active(project)
        return registry.mentor().list_decisions(project.pk, stage_key)

    @staticmethod
    def decision(project, decision_id: UUID):
        require_active(project)
        return registry.mentor().get_decision(project.pk, decision_id)

    @staticmethod
    def submit_decision(
        user,
        project,
        decision_id: UUID,
        option_id: str,
        justification: str,
    ):
        require_active(project)
        clean_justification = justification.strip()
        if not 40 <= len(clean_justification) <= 4000:
            raise ValidationFailed(
                "A decision justification must contain 40 to 4000 characters.",
                {"justification": ["Enter 40 to 4000 characters."]},
            )
        return registry.mentor().submit_decision(
            user.pk,
            project.pk,
            decision_id,
            option_id,
            clean_justification,
        )

    @staticmethod
    def blockers(project):
        require_active(project)
        return registry.mentor().get_blockers(project.pk)

    @staticmethod
    def artifacts(project, stage_key: StageKey | None):
        require_active(project)
        return registry.engineering().list_artifacts(project.pk, stage_key)

    @staticmethod
    def artifact(project, artifact_id: UUID):
        require_active(project)
        return registry.engineering().get_artifact(project.pk, artifact_id)

    @staticmethod
    def approve_artifact(user, project, artifact_id: UUID):
        require_active(project)
        return registry.engineering().approve_artifact(
            user.pk,
            project.pk,
            artifact_id,
        )

    @staticmethod
    def request_export(user, project, kind: ExportKind):
        require_active(project)
        return registry.engineering().request_export(user.pk, project.pk, kind)

    @staticmethod
    def export(project, export_id: UUID):
        require_active(project)
        return registry.engineering().get_export(project.pk, export_id)


def enum_value(enum_type, value, field_name: str):
    """Parse a shared enum value as a field validation error."""
    try:
        return enum_type(value)
    except ValueError as exc:
        raise ValidationFailed(
            f"Invalid {field_name}.",
            {field_name: [f"Choose a valid {field_name}."]},
        ) from exc
