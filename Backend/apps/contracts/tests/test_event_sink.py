"""Shared event sink idempotency tests."""

from datetime import UTC, datetime
from uuid import uuid4

from apps.contracts.dtos import DomainEvent
from apps.contracts.enums import EventType
from apps.contracts.mocks.events import MockEventSink


def test_event_sink_ignores_duplicate_event_ids() -> None:
    event = DomainEvent(
        event_id=uuid4(),
        type=EventType.DECISION_APPROVED,
        occurred_at=datetime.now(UTC),
        user_id=uuid4(),
        project_id=uuid4(),
        stage_key=None,
        payload={},
    )
    sink = MockEventSink()

    sink.publish(event)
    sink.publish(event)

    assert sink.events == [event]
