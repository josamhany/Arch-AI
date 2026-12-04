"""Open a readiness decision only on independently verified release evidence."""

from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from django.db import transaction
from django.utils import timezone

from apps.contracts.dtos import ContractDTO
from apps.contracts.enums import EventType, StageKey
from apps.contracts.ports import PortUnavailable
from apps.core.exceptions import Conflict

from .events import append_checkpoint, envelope
from .models import (
    Decision,
    DecisionOption,
    ProjectStage,
    StageApproval,
    WorkflowCheckpoint,
)
from .providers import configured, invoke
from .records import get_decision
from .stages import STAGES
from .workflow import StageEngine


@dataclass(frozen=True)
class ReleaseEvidence(ContractDTO):
    project_id: UUID
    devops_decision_id: UUID
    deployment_ref: str
    verification_ref: str


class ReleaseProvider(Protocol):
    def verified_release(
        self, project_id: UUID, devops_decision_id: UUID
    ) -> ReleaseEvidence: ...


def release_snapshot(project_id):
    receipt = WorkflowCheckpoint.objects.filter(
        project_id=project_id, kind="verified_release"
    ).first()
    if receipt is None:
        raise Conflict("Deployment and verification have not been attested.")
    return receipt.data


class FinalReview:
    def __init__(self, evidence_provider: ReleaseProvider | None = None):
        self.provider = evidence_provider

    def open(self, project_id: UUID):
        reviews = Decision.objects.filter(
            stage__project_id=project_id,
            stage__key="final_review",
            card_key="final_review",
        )
        with transaction.atomic():
            root = (
                ProjectStage.objects.select_for_update()
                .filter(project_id=project_id, key="discovery")
                .first()
            )
            if not root:
                raise Conflict("The project workflow has not started.")
            existing = reviews.first()
            if existing:
                return get_decision(project_id, existing.pk)
            plan = Decision.objects.filter(
                stage__project_id=project_id,
                stage__key="devops",
                stage__status="current",
                card_key="devops",
                status="approved",
            ).first()
            if not plan:
                raise Conflict("An approved DevOps decision is required.")
        provider = (
            self.provider
            if self.provider is not None
            else configured("M2_RELEASE_PROVIDER")
        )
        receipt = invoke(
            provider.verified_release, ReleaseEvidence, project_id, plan.pk
        )
        if (
            receipt.project_id != project_id
            or receipt.devops_decision_id != plan.pk
            or not receipt.deployment_ref.strip()
            or not receipt.verification_ref.strip()
        ):
            raise PortUnavailable(
                "Release evidence did not match the approved deployment plan."
            )
        with transaction.atomic():
            ProjectStage.objects.select_for_update().get(
                project_id=project_id, key="discovery"
            )
            existing = reviews.first()
            if existing:
                return get_decision(project_id, existing.pk)
            required = {s.value for s in STAGES[:-2]}
            prior = StageApproval.objects.filter(
                stage__project_id=project_id, stage__status="completed"
            ).values_list("stage__key", flat=True)
            if set(prior) != required:
                raise Conflict("Preceding stage approvals are incomplete.")
            append_checkpoint(
                project_id, "verified_release", decision=plan, data=receipt.to_dict()
            )
            StageEngine.complete_specialist(
                project_id=project_id, decision_id=plan.pk, stage=StageKey.DEVOPS
            )
            stage = ProjectStage.objects.get(
                project_id=project_id, key="final_review", status="current"
            )
            review = Decision.objects.create(
                stage=stage,
                card_key="final_review",
                question="Is the verified release ready? Explain your choice.",
            )
            DecisionOption.objects.bulk_create(
                [
                    DecisionOption(
                        decision=review,
                        key="release",
                        position=1,
                        label="Confirm readiness",
                        pros=["Complete the project"],
                        cons=["Accept residual release risks"],
                    ),
                    DecisionOption(
                        decision=review,
                        key="defer",
                        position=2,
                        label="Defer completion",
                        pros=["Allow further review"],
                        cons=["Delay completion"],
                    ),
                ]
            )
            return get_decision(project_id, review.pk)


@transaction.atomic
def complete_review(decision):
    project_id = decision.stage.project_id
    ProjectStage.objects.select_for_update().get(project_id=project_id, key="discovery")
    stage = ProjectStage.objects.get(project_id=project_id, key="final_review")
    decision = Decision.objects.select_for_update().get(pk=decision.pk, stage=stage)
    snapshot = release_snapshot(project_id)
    if (
        stage.pk != decision.stage_id
        or stage.status != "current"
        or decision.status != "approved"
        or decision.card_key != "final_review"
        or decision.selected_option_key != "release"
        or not WorkflowCheckpoint.objects.filter(
            project_id=project_id,
            decision=decision,
            kind="attempt_evaluated",
            attempt_no=decision.attempts,
            data__meets_rubric=True,
        ).exists()
    ):
        raise Conflict("An evaluated release readiness approval is required.")
    stage.status = "completed"
    stage.completed_at = timezone.now()
    stage.save(update_fields=["status", "completed_at", "updated_at"])
    actor = decision.submitted_by_id
    StageApproval.objects.create(
        stage=stage,
        decision=decision,
        triggered_by_id=actor,
        basis="approved_decision",
        policy_version="1",
        approved_at=stage.completed_at,
        evidence=snapshot,
    )
    events = [
        envelope(
            kind,
            actor,
            project_id,
            StageKey.FINAL_REVIEW,
            {"progress_pct": 100, "current_stage_key": None},
        )
        for kind in (EventType.STAGE_COMPLETED, EventType.PROJECT_COMPLETED)
    ]
    append_checkpoint(
        project_id,
        "project_completed",
        actor_id=actor,
        decision=decision,
        events=events,
    )
