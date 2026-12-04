"""Atomic, project-scoped stage changes. The Discovery row serializes writers."""

from uuid import UUID, uuid4

from django.db import transaction
from django.utils import timezone

from apps.contracts.dtos import DomainEvent, ProjectBriefDTO
from apps.contracts.enums import DecisionStatus, EventType, StageKey, StageStatus
from apps.contracts.ports import PortValidationError
from apps.core.exceptions import Conflict, NotFound

from .models import Decision, ProjectStage, StageApproval, WorkflowCheckpoint
from .stages import STAGES, validate_advance


def _lock_workflow(project_id: UUID) -> ProjectStage:
    rows = ProjectStage.objects.select_for_update()
    discovery, created = rows.get_or_create(
        project_id=project_id,
        key=StageKey.DISCOVERY.value,
        defaults={
            "position": 1,
            "status": StageStatus.CURRENT.value,
            "started_at": timezone.now(),
        },
    )
    if created:
        ProjectStage.objects.bulk_create(
            [
                ProjectStage(
                    project_id=project_id,
                    key=key.value,
                    position=position,
                    status=StageStatus.LOCKED.value,
                )
                for position, key in enumerate(STAGES[1:], 2)
            ]
        )
    return discovery


def _advance(current: ProjectStage, target: ProjectStage, actor_id: UUID) -> list[dict]:
    validate_advance(
        StageKey(current.key),
        StageStatus(current.status),
        StageKey(target.key),
        StageStatus(target.status),
    )
    now = timezone.now()
    current.status = StageStatus.COMPLETED.value
    current.completed_at = now
    current.save(update_fields=["status", "completed_at", "updated_at"])
    target.status = StageStatus.CURRENT.value
    target.started_at = now
    target.save(update_fields=["status", "started_at", "updated_at"])
    # Store committed facts for the event-delivery integration milestone.
    payload = {
        "progress_pct": round(100 * current.position / len(STAGES)),
        "current_stage_key": target.key,
    }
    return [
        DomainEvent(
            event_id=uuid4(),
            type=event_type,
            occurred_at=now,
            user_id=actor_id,
            project_id=current.project_id,
            stage_key=StageKey(stage.key),
            payload=payload,
        ).to_dict()
        for event_type, stage in (
            (EventType.STAGE_COMPLETED, current),
            (EventType.STAGE_STARTED, target),
        )
    ]


class StageEngine:
    @staticmethod
    @transaction.atomic
    def confirm_brief(
        *,
        confirmation_id: UUID,
        user_id: UUID,
        project_id: UUID,
        brief: ProjectBriefDTO,
    ) -> None:
        # Validate nested lists as well as top-level fields before saving a snapshot.
        if not isinstance(brief, ProjectBriefDTO) or not all(
            isinstance(value, UUID) for value in (confirmation_id, user_id, project_id)
        ):
            raise PortValidationError(
                "Confirmation requires UUIDs and a project brief."
            )
        try:
            snapshot = brief.to_dict()
            validated = ProjectBriefDTO.from_dict(snapshot)
        except (TypeError, ValueError) as exc:
            raise PortValidationError("Malformed project brief.") from exc
        if not validated.problem.strip() or not any(
            item.strip() for item in validated.scope
        ):
            raise PortValidationError("A confirmed brief requires a problem and scope.")
        discovery = _lock_workflow(project_id)
        receipt = WorkflowCheckpoint.objects.filter(
            project_id=project_id, kind="brief_confirmed"
        ).first()
        data = {"confirmation_id": str(confirmation_id), "brief": snapshot}
        if receipt is not None:
            if receipt.data != data or receipt.actor_id != user_id:
                raise Conflict("The project already has a different confirmation.")
            return

        requirements = ProjectStage.objects.get(
            project_id=project_id, key=StageKey.REQUIREMENTS.value
        )
        events = _advance(discovery, requirements, user_id)
        StageApproval.objects.create(
            stage=discovery,
            triggered_by_id=user_id,
            basis="confirmed_brief",
            evidence={"confirmation_id": str(confirmation_id)},
            policy_version="1",
            approved_at=discovery.completed_at,
        )
        WorkflowCheckpoint.objects.create(
            project_id=project_id,
            version=1,
            kind="brief_confirmed",
            actor_id=user_id,
            dedupe_key=str(confirmation_id),
            data=data,
            events=events,
        )

    @staticmethod
    @transaction.atomic
    def complete_requirements(*, project_id: UUID, decision_id: UUID) -> None:
        """Apply an existing approved MVP decision; grading belongs to a later slice."""
        # A failed transition never initializes a workflow.
        root = (
            ProjectStage.objects.select_for_update()
            .filter(project_id=project_id, key=StageKey.DISCOVERY.value)
            .first()
        )
        if root is None or root.status != StageStatus.COMPLETED.value:
            raise Conflict("Confirm the project brief before completing Requirements.")
        requirements = ProjectStage.objects.get(
            project_id=project_id, key=StageKey.REQUIREMENTS.value
        )
        decision = (
            Decision.objects.select_for_update()
            .filter(pk=decision_id, stage=requirements)
            .first()
        )
        if decision is None:
            raise NotFound("Requirements decision was not found.")
        approval = StageApproval.objects.filter(stage=requirements).first()
        if approval and approval.decision_id == decision_id:
            return
        if (
            decision.card_key != "mvp_scope"
            or decision.status != DecisionStatus.APPROVED.value
            or not decision.submitted_by_id
            or not decision.decided_at
            or decision.attempts < 1
            or not decision.justification.strip()
            or not decision.decisionoption_set.filter(
                key=decision.selected_option_key
            ).exists()
        ):
            raise Conflict("An approved MVP scope decision is required.")
        architecture = ProjectStage.objects.get(
            project_id=project_id, key=StageKey.ARCHITECTURE.value
        )
        events = _advance(requirements, architecture, decision.submitted_by_id)
        StageApproval.objects.create(
            stage=requirements,
            triggered_by_id=decision.submitted_by_id,
            basis="approved_decision",
            decision=decision,
            evidence={"attempt": decision.attempts},
            policy_version="1",
            approved_at=requirements.completed_at,
        )
        latest = WorkflowCheckpoint.objects.filter(project_id=project_id).latest(
            "version"
        )
        WorkflowCheckpoint.objects.create(
            project_id=project_id,
            version=latest.version + 1,
            kind="stage_completed",
            actor_id=decision.submitted_by_id,
            decision=decision,
            data={"stage_key": requirements.key, "current_stage_key": architecture.key},
            events=events,
        )
