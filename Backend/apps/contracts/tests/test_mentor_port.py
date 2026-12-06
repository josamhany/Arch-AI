"""Shared behavior tests for any MentorPort implementation."""

from uuid import uuid4

import pytest

from apps.contracts.dtos import FileInput
from apps.contracts.enums import DecisionStatus, MentoringMode, StageKey, StageStatus
from apps.contracts.ports import MentorPort, PortValidationError


def test_mentor_port_discovery_decision_retry_and_approval(
    service_registry,
) -> None:
    mentor = service_registry.mentor()
    assert isinstance(mentor, MentorPort)
    user_id = uuid4()
    project_id = uuid4()
    file_id = uuid4()
    assert mentor.get_mode(project_id) == MentoringMode.LEARN
    selected_mode = mentor.set_mode(user_id, project_id, MentoringMode.PAIR)
    assert selected_mode == MentoringMode.PAIR
    assert mentor.get_mode(project_id) == MentoringMode.PAIR

    discovery = mentor.start_discovery(
        user_id,
        project_id,
        "An AI assistant for a small online shop.",
        [FileInput(file_id, "idea.txt", "text/plain", "Shop support idea.")],
    )
    assert discovery.status == "brief_ready"
    assert discovery.brief is not None
    assert discovery.brief.source_file_ids == [file_id]

    first_reply = mentor.send_message(
        user_id, project_id, "I need a support assistant.", None
    )
    second_reply = mentor.send_message(
        user_id, project_id, "It should answer order questions.", None
    )
    decision = second_reply.decision
    assert first_reply.decision is None
    assert decision is not None
    assert decision.id == mentor.get_decision(project_id, decision.id).id

    weak = mentor.submit_decision(
        user_id,
        project_id,
        decision.id,
        decision.options[0].id,
        "too short",
    )
    assert weak.status == DecisionStatus.NEEDS_REVISION
    assert weak.feedback == "Explain the trade-off in more detail"
    assert weak.attempts == 1
    assert len(mentor.get_blockers(project_id)) == 1

    strong = mentor.submit_decision(
        user_id,
        project_id,
        decision.id,
        decision.options[0].id,
        "This option covers the core user need while keeping the first release small.",
    )
    assert strong.status == DecisionStatus.APPROVED
    assert strong.attempts == 2
    assert mentor.get_blockers(project_id) == []
    stages = mentor.get_stage_map(project_id)
    assert len(stages) == 10
    assert stages[0].status == StageStatus.COMPLETED
    assert stages[1].status == StageStatus.COMPLETED
    assert stages[2].status == StageStatus.CURRENT
    assert [event.type.value for event in service_registry.event_sink().events] == [
        "decision.needs_revision",
        "decision.approved",
        "stage.completed",
    ]


def test_mentor_port_handles_question_then_brief_and_message_cursor() -> None:
    from apps.contracts.mocks.mentor import MockMentor

    mentor = MockMentor()
    user_id = uuid4()
    project_id = uuid4()
    first = mentor.start_discovery(user_id, project_id, "An idea.", [])
    second = mentor.start_discovery(user_id, project_id, "An idea.", [])
    assert first.status == "questions"
    assert len(first.questions) == 3
    assert second.status == "brief_ready"
    assert second.brief is not None

    mentor.send_message(user_id, project_id, "First message", None)
    mentor.send_message(user_id, project_id, "Second message", None)
    messages = mentor.list_messages(user_id, project_id, None, 10)
    assert len(messages) == 4
    assert mentor.list_messages(user_id, project_id, messages[2].id, 10) == messages[:2]
    with pytest.raises(PortValidationError):
        mentor.list_messages(user_id, project_id, None, 0)


def test_mentor_port_validates_message_length_and_option() -> None:
    from apps.contracts.mocks.mentor import MockMentor

    mentor = MockMentor()
    user_id = uuid4()
    project_id = uuid4()
    with pytest.raises(PortValidationError):
        mentor.send_message(user_id, project_id, "  ", None)

    mentor.start_discovery(
        user_id,
        project_id,
        "An idea.",
        [FileInput(uuid4(), "idea.txt", "text/plain", "Some text.")],
    )
    mentor.send_message(user_id, project_id, "First message", None)
    decision = mentor.send_message(user_id, project_id, "Second message", None).decision
    assert decision is not None
    with pytest.raises(PortValidationError):
        mentor.submit_decision(user_id, project_id, decision.id, "invalid", "x" * 50)


def test_stage_order_matches_the_shared_stage_keys() -> None:
    from apps.contracts.mocks.mentor import MockMentor

    stages = MockMentor().get_stage_map(uuid4())
    assert [stage.key for stage in stages] == list(StageKey)
