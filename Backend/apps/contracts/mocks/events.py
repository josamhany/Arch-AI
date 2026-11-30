"""In-memory event sink used by contracts and mock services."""

import logging
from uuid import UUID

from apps.contracts.dtos import DomainEvent

logger = logging.getLogger(__name__)


class MockEventSink:
    """Record each event once and ignore duplicate event IDs."""

    def __init__(self) -> None:
        self._events: dict[UUID, DomainEvent] = {}

    @property
    def events(self) -> list[DomainEvent]:
        """Return the unique events in publish order."""
        return list(self._events.values())

    def publish(self, event: DomainEvent) -> None:
        """Record an event once; duplicate publications are logged and ignored."""
        if event.event_id in self._events:
            logger.info("Ignoring duplicate domain event event_id=%s", event.event_id)
            return
        self._events[event.event_id] = event
