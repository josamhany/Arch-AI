from uuid import UUID

from django.db.models import Count, Prefetch, Sum

from apps.contracts.dtos import (
    AgentContributionDTO,
    BlockerDTO,
    DecisionDTO,
    DecisionOptionDTO,
    MentorMessageDTO,
    SourceRefDTO,
)
from apps.contracts.enums import DecisionStatus, MentoringMode, MessageRole, StageKey
from apps.contracts.ports import PortValidationError
from apps.core.exceptions import NotFound

from .models import (
    AgentRun,
    Decision,
    DecisionOption,
    MentorMessage,
    WorkflowCheckpoint,
)


def project_decisions(project_id):
    return (
        Decision.objects.filter(stage__project_id=project_id)
        .select_related("stage")
        .prefetch_related(
            Prefetch(
                "decisionoption_set",
                queryset=DecisionOption.objects.order_by("position"),
            )
        )
        .order_by("created_at", "id")
    )


def decision_dto(row):
    options = [
        DecisionOptionDTO(o.key, o.label, o.pros, o.cons)
        for o in row.decisionoption_set.all()
    ]
    return DecisionDTO(
        row.pk,
        row.stage.project_id,
        StageKey(row.stage.key),
        row.question,
        options,
        DecisionStatus(row.status),
        row.selected_option_key,
        row.justification,
        row.feedback,
        row.attempts,
        row.created_at,
        row.decided_at,
    )


def list_decisions(project_id: UUID, stage_key: StageKey | None) -> list[DecisionDTO]:
    rows = project_decisions(project_id)
    if stage_key is not None:
        rows = rows.filter(stage__key=stage_key.value)
    return [decision_dto(row) for row in rows]


def get_decision(project_id: UUID, decision_id: UUID) -> DecisionDTO:
    try:
        return decision_dto(project_decisions(project_id).get(pk=decision_id))
    except Decision.DoesNotExist as exc:
        raise NotFound("Decision was not found.") from exc


def message_dto(row):
    return MentorMessageDTO(
        row.pk,
        MessageRole(row.role),
        row.content_md,
        StageKey(row.stage.key) if row.stage_id else None,
        MentoringMode(row.mode),
        row.created_at,
        [SourceRefDTO.from_dict(source) for source in row.sources],
        row.decision_id,
    )


def messages(
    project_id: UUID, before: UUID | None, limit: int
) -> list[MentorMessageDTO]:
    if type(limit) is not int or limit < 1:
        raise PortValidationError("Message limit must be positive.")
    rows = MentorMessage.objects.filter(project_id=project_id)
    if before is not None:
        cursor = rows.filter(pk=before).values_list("sequence", flat=True).first()
        if cursor is None:
            raise NotFound("Message cursor was not found.")
        rows = rows.filter(sequence__lt=cursor)
    return [
        message_dto(row)
        for row in reversed(
            list(rows.select_related("stage").order_by("-sequence")[:limit])
        )
    ]


def effective_mode(project_id):
    data = (
        WorkflowCheckpoint.objects.filter(project_id=project_id, kind="mode")
        .order_by("-version")
        .values_list("data", flat=True)
        .first()
    )
    return MentoringMode(data["mode"]) if data else MentoringMode.LEARN


def blockers(project_id: UUID) -> list[BlockerDTO]:
    rows = (
        Decision.objects.filter(
            stage__project_id=project_id, status__in=["needs_revision", "submitted"]
        )
        .select_related("stage")
        .order_by("created_at", "id")
    )
    result = [
        BlockerDTO(
            str(row.pk),
            StageKey(row.stage.key),
            (
                row.feedback
                if row.status == "needs_revision"
                else "Awaiting decision evaluation."
            ),
            "blocking",
        )
        for row in rows
    ]
    approved_plan = Decision.objects.filter(
        stage__project_id=project_id,
        stage__key="devops",
        stage__status="current",
        card_key="devops",
        status="approved",
    ).first()
    if approved_plan:
        result.append(
            BlockerDTO(
                str(approved_plan.pk),
                StageKey.DEVOPS,
                "Final Review awaits evidence of deployment and verification.",
                "blocking",
            )
        )
    return result


def contribution(project_id: UUID) -> AgentContributionDTO:
    runs = AgentRun.objects.filter(project_id=project_id)
    by_agent = dict(
        runs.values("agent_key").annotate(n=Count("id")).values_list("agent_key", "n")
    )
    counts = dict(
        MentorMessage.objects.filter(project_id=project_id)
        .values("role")
        .annotate(n=Count("id"))
        .values_list("role", "n")
    )
    ai, learner = counts.get("mentor", 0), counts.get("user", 0)
    tokens = runs.aggregate(
        total=Sum("tokens_used"), known=Count("tokens_used"), runs=Count("id")
    )
    return AgentContributionDTO(
        sum(by_agent.values()),
        ai,
        learner,
        round(100 * ai / (ai + learner)) if ai + learner else 0,
        by_agent,
        tokens["total"] if tokens["known"] == tokens["runs"] else None,
    )
