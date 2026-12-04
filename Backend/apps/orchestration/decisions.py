"""Persist each accepted attempt before requesting its assessment from M3."""

import hashlib
import json
from uuid import UUID

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.contracts.dtos import DecisionDTO
from apps.contracts.enums import EventType, StageKey
from apps.contracts.ports import PortUnavailable, PortValidationError
from apps.core.exceptions import Conflict, NotFound

from .events import append_checkpoint, envelope
from .final_review import complete_review, release_snapshot
from .models import Decision, ProjectStage, WorkflowCheckpoint
from .providers import Assessment, EvaluationRequest, configured, invoke
from .records import get_decision
from .selectors import get_confirmed_brief
from .stages import decision_card_key
from .workflow import StageEngine


def _locked_decision(project_id, decision_id):
    # All writers acquire the same project lock before the decision lock.
    root = (
        ProjectStage.objects.select_for_update()
        .filter(project_id=project_id, key="discovery")
        .first()
    )
    if root is None:
        raise NotFound("Decision was not found.")
    try:
        return (
            Decision.objects.select_for_update(of=("self",))
            .select_related("stage")
            .get(pk=decision_id, stage__project_id=project_id)
        )
    except Decision.DoesNotExist as exc:
        raise NotFound("Decision was not found.") from exc


def submit(
    user_id, project_id, decision_id, option_id, justification, evaluator
) -> DecisionDTO:
    if (
        not isinstance(option_id, str)
        or not isinstance(justification, str)
        or not justification.strip()
    ):
        raise PortValidationError("An option and justification are required.")
    justification = justification.strip()
    key = hashlib.sha256(
        json.dumps([str(user_id), str(decision_id), option_id, justification]).encode()
    ).hexdigest()
    with transaction.atomic():
        row = _locked_decision(project_id, decision_id)
        if not row.decisionoption_set.filter(key=option_id).exists():
            raise PortValidationError("Option does not belong to this decision.")
        prior = WorkflowCheckpoint.objects.filter(
            project_id=project_id, dedupe_key=key
        ).first()
        if prior and (row.status != "submitted" or prior.attempt_no != row.attempts):
            return get_decision(project_id, decision_id)
        if prior is None:
            if (
                row.card_key != decision_card_key(StageKey(row.stage.key))
                or row.stage.status != "current"
                or row.status not in {"open", "needs_revision"}
            ):
                raise Conflict("This decision is not accepting a new submission.")
            brief = get_confirmed_brief(project_id)
            if brief is None:
                raise Conflict("A confirmed brief is required.")
            row.status, row.selected_option_key, row.justification = (
                "submitted",
                option_id,
                justification,
            )
            row.submitted_by_id, row.feedback, row.attempts = (
                user_id,
                "",
                row.attempts + 1,
            )
            row.save()
            prior = append_checkpoint(
                project_id,
                "attempt_received",
                actor_id=user_id,
                decision=row,
                attempt_no=row.attempts,
                dedupe_key=key,
                data={
                    "brief": brief.to_dict(),
                    "release_evidence": release_snapshot(project_id)
                    if row.stage.key == "final_review"
                    else None,
                    "decision": get_decision(project_id, decision_id).to_dict(),
                    "rubric_version": getattr(
                        settings,
                        f"M2_{row.stage.key.upper()}_RUBRIC_VERSION",
                        "1",
                    ),
                },
                events=[
                    envelope(
                        EventType.DECISION_SUBMITTED,
                        user_id,
                        project_id,
                        StageKey(row.stage.key),
                        {"decision_id": str(row.pk)},
                    )
                ],
            )
    return _evaluate(prior, evaluator)


def resume_attempt(project_id: UUID, decision_id: UUID) -> DecisionDTO:
    attempt = WorkflowCheckpoint.objects.filter(
        project_id=project_id, decision_id=decision_id, kind="attempt_received"
    ).latest("attempt_no")
    return _evaluate(attempt, None)


def _evaluate(attempt, evaluator):
    project_id, decision_id = attempt.project_id, attempt.decision_id
    current = get_decision(project_id, decision_id)
    if current.status.value != "submitted" or current.attempts != attempt.attempt_no:
        return current
    request = EvaluationRequest.from_dict(
        {
            "attempt_id": str(attempt.pk),
            "user_id": str(attempt.actor_id),
            "release_evidence": None,
            **attempt.data,
        }
    )
    provider = (
        evaluator if evaluator is not None else configured("M2_EVALUATION_PROVIDER")
    )
    result = invoke(provider.evaluate, Assessment, request)
    if (
        result.attempt_id != attempt.pk
        or result.rubric_version != request.rubric_version
        or (not result.meets_rubric and not result.feedback.strip())
    ):
        raise PortUnavailable("Assessment does not match the pending attempt.")
    with transaction.atomic():
        row = _locked_decision(project_id, decision_id)
        if row.status == "submitted" and row.attempts == attempt.attempt_no:
            deferred = (
                row.stage.key == "final_review" and row.selected_option_key == "defer"
            )
            accepted = result.meets_rubric and not deferred
            row.status = "approved" if accepted else "needs_revision"
            row.feedback = (
                "Release deferred by learner. Revisit readiness when ready."
                if deferred and result.meets_rubric
                else result.feedback
            )
            row.decided_at = timezone.now() if accepted else None
            row.save(update_fields=["status", "feedback", "decided_at", "updated_at"])
            kind = (
                EventType.DECISION_APPROVED
                if accepted
                else EventType.DECISION_NEEDS_REVISION
            )
            append_checkpoint(
                project_id,
                "attempt_evaluated",
                actor_id=attempt.actor_id,
                decision=row,
                attempt_no=row.attempts,
                data=result.to_dict(),
                events=[
                    envelope(
                        kind,
                        attempt.actor_id,
                        project_id,
                        StageKey(row.stage.key),
                        {"decision_id": str(row.pk), "attempts": row.attempts},
                    )
                ],
            )
            if accepted and row.stage.key == "final_review":
                complete_review(row)
            elif accepted and row.stage.key != StageKey.DEVOPS.value:
                StageEngine.complete_specialist(
                    stage=StageKey(row.stage.key),
                    project_id=project_id,
                    decision_id=decision_id,
                )
        return get_decision(project_id, decision_id)
