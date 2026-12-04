"""M2 implementation of the proposed synchronous confirmed-brief receiver."""

from uuid import UUID

from apps.contracts.dtos import ProjectBriefDTO

from .workflow import StageEngine


class ConfirmedBriefReceiver:
    def accept_confirmed_brief(
        self,
        *,
        confirmation_id: UUID,
        user_id: UUID,
        project_id: UUID,
        brief: ProjectBriefDTO,
    ) -> None:
        StageEngine.confirm_brief(
            confirmation_id=confirmation_id,
            user_id=user_id,
            project_id=project_id,
            brief=brief,
        )
