"""Read project-scoped workflow state using only M2 records."""

from uuid import UUID

from apps.contracts.dtos import ProjectBriefDTO, StageDTO
from apps.contracts.enums import StageKey, StageStatus

from .models import ProjectStage, WorkflowCheckpoint
from .stages import GUIDANCE, STAGES


def get_confirmed_brief(project_id: UUID) -> ProjectBriefDTO | None:
    checkpoint = WorkflowCheckpoint.objects.filter(
        project_id=project_id, kind="brief_confirmed"
    ).first()
    if checkpoint is None:
        return None
    return ProjectBriefDTO.from_dict(checkpoint.data["brief"])


def get_stage_map(project_id: UUID) -> list[StageDTO]:
    rows = {row.key: row for row in ProjectStage.objects.filter(project_id=project_id)}
    stages = []
    for position, key in enumerate(STAGES, 1):
        row = rows.get(key)
        status = (
            StageStatus.CURRENT if key == StageKey.DISCOVERY else StageStatus.LOCKED
        )
        title, description, entry, exit_condition = GUIDANCE[key]
        stages.append(
            StageDTO(
                key=key,
                title=title,
                order=position,
                status=StageStatus(row.status) if row else status,
                description=description,
                entry_conditions=[entry],
                exit_conditions=[exit_condition],
                completed_at=row.completed_at if row else None,
            )
        )
    return stages
