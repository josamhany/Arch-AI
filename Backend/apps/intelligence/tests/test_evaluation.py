"""M2 evaluation provider tests for the deterministic offline rubric."""

import socket
from uuid import uuid4

import pytest
from django.db import connection
from django.utils import timezone

from apps.contracts.dtos import (
    DecisionDTO,
    DecisionOptionDTO,
    ProjectBriefDTO,
)
from apps.contracts.enums import DecisionStatus, StageKey
from apps.contracts.ports import PortValidationError
from apps.intelligence.evaluation import DeterministicEvaluationProvider
from apps.orchestration.providers import EvaluationRequest

pytestmark = pytest.mark.django_db


def request(attempt_id, justification):
    now = timezone.now()
    project_id = uuid4()
    return EvaluationRequest(
        attempt_id=attempt_id,
        user_id=uuid4(),
        decision=DecisionDTO(
            id=uuid4(),
            project_id=project_id,
            stage_key=StageKey.BACKEND_API,
            question="How should order tracking be delivered?",
            options=[
                DecisionOptionDTO(
                    "focused",
                    "Build a focused API",
                    ["Lower delivery risk"],
                    ["Fewer features"],
                )
            ],
            status=DecisionStatus.SUBMITTED,
            selected_option_id="focused",
            justification=justification,
            feedback="",
            attempts=1,
            created_at=now,
            decided_at=None,
        ),
        brief=ProjectBriefDTO(
            problem="Shop owners need customer support automation.",
            target_users=["Shop owners"],
            scope=["Track order status", "Answer shop FAQs"],
            assumptions=[],
            open_questions=[],
            source_file_ids=[],
        ),
        rubric_version="1",
        release_evidence=None,
    )


def test_strong_and_weak_justifications_produce_repeatable_assessments():
    provider = DeterministicEvaluationProvider()
    strong_request = request(
        uuid4(),
        "We should track orders because this supports customer support needs "
        "and keeps order status available.",
    )
    weak_request = request(
        uuid4(),
        "I choose the focused API because I like it, with no scope evidence.",
    )

    strong = provider.evaluate(strong_request)
    weak = provider.evaluate(weak_request)

    assert strong.meets_rubric is True
    assert strong.rubric_version == "1"
    assert provider.evaluate(strong_request) == strong
    assert weak.meets_rubric is False
    assert "Needs revision" in weak.feedback
    assert provider.evaluate(weak_request) == weak


def test_attempt_id_cannot_be_reused_with_different_content():
    provider = DeterministicEvaluationProvider()
    attempt_id = uuid4()
    provider.evaluate(
        request(attempt_id, "I choose this option without useful reasons today.")
    )

    with pytest.raises(PortValidationError, match="different decision content"):
        provider.evaluate(
            request(
                attempt_id,
                "We should track order status because it supports customer support.",
            )
        )


def test_evaluator_rejects_justification_below_server_minimum():
    provider = DeterministicEvaluationProvider()

    with pytest.raises(PortValidationError, match="40-4000"):
        provider.evaluate(request(uuid4(), "x" * 39))


def test_evaluator_stays_offline_and_requires_rationale_marker(monkeypatch):
    connection.ensure_connection()

    def reject_network(*args, **kwargs):
        raise AssertionError("the deterministic evaluator must not use the network")

    monkeypatch.setattr(socket.socket, "connect", reject_network)
    result = DeterministicEvaluationProvider().evaluate(
        request(
            uuid4(),
            "This focused API supports shop owners with order status quickly.",
        )
    )

    assert result.meets_rubric is False
    assert "Needs revision" in result.feedback
