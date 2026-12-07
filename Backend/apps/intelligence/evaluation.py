"""Deterministic, offline evaluator implementing the M2 evaluation provider."""

import hashlib
import json
import re
from uuid import NAMESPACE_URL, uuid5

from django.db import IntegrityError, transaction

from apps.contracts.enums import DecisionStatus
from apps.contracts.ports import PortValidationError
from apps.orchestration.providers import Assessment, EvaluationRequest

from .models import DecisionAssessmentRecord

WORD_PATTERN = re.compile(r"[^\W_]+", re.UNICODE)
RATIONALE_MARKERS = {
    "although",
    "because",
    "since",
    "therefore",
    "though",
    "tradeoff",
    "trade-off",
    "whereas",
    "while",
}
COMMON_WORDS = {
    "about",
    "after",
    "also",
    "and",
    "are",
    "because",
    "between",
    "from",
    "into",
    "more",
    "most",
    "our",
    "that",
    "their",
    "then",
    "this",
    "through",
    "with",
    "would",
}


class DeterministicEvaluationProvider:
    """Assess reasoning quality without network or model-provider calls."""

    def evaluate(self, request: EvaluationRequest) -> Assessment:
        if not isinstance(request, EvaluationRequest):
            raise PortValidationError("Expected an EvaluationRequest.")
        decision = request.decision
        justification = decision.justification.strip()
        if (
            decision.status != DecisionStatus.SUBMITTED
            or not any(
                option.id == decision.selected_option_id
                for option in decision.options
            )
            or not 40 <= len(justification) <= 4000
        ):
            raise PortValidationError(
                "The pending decision requires a valid option and a 40-4000 "
                "character justification."
            )

        payload = json.dumps(
            request.to_dict(),
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        )
        request_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        result = _assess(request)
        try:
            with transaction.atomic():
                record = DecisionAssessmentRecord.objects.create(
                    attempt_id=request.attempt_id,
                    request_sha256=request_hash,
                    assessment_data=result.to_dict(),
                )
        except IntegrityError:
            record = DecisionAssessmentRecord.objects.get(
                attempt_id=request.attempt_id
            )
        if record.request_sha256 != request_hash:
            raise PortValidationError(
                "An attempt ID cannot be reused with different decision content."
            )
        return Assessment.from_dict(record.assessment_data)


def _assess(request: EvaluationRequest) -> Assessment:
    decision = request.decision
    justification_words = {
        word.casefold() for word in WORD_PATTERN.findall(decision.justification)
    }
    scope_words = {
        word.casefold()
        for text in (
            request.brief.problem,
            *request.brief.target_users,
            *request.brief.scope,
            *request.brief.assumptions,
        )
        for word in WORD_PATTERN.findall(text)
        if len(word) > 3 and word.casefold() not in COMMON_WORDS
    }
    has_rationale = bool(
        justification_words.intersection(RATIONALE_MARKERS)
    )
    grounded_in_scope = bool(justification_words.intersection(scope_words))
    enough_detail = len(justification_words) >= 8
    meets_rubric = enough_detail and has_rationale and grounded_in_scope
    feedback = (
        "Approved: the justification explains a trade-off and connects the choice "
        "to the confirmed project scope."
        if meets_rubric
        else "Needs revision: explain the trade-off, add concrete reasoning, and "
        "connect the choice to the confirmed project scope."
    )
    return Assessment(
        attempt_id=request.attempt_id,
        assessment_id=uuid5(NAMESPACE_URL, f"archai-assessment:{request.attempt_id}"),
        rubric_version=request.rubric_version,
        meets_rubric=meets_rubric,
        feedback=feedback,
        sources=[],
    )
