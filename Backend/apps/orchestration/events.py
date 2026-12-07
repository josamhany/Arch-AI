"""Persist ordered envelopes under the workflow lock and deliver after commit."""

from uuid import UUID, uuid4

from django.db import transaction
from django.db.models import Func, IntegerField, Max
from django.utils import timezone

from apps.contracts.dtos import DomainEvent
from apps.contracts.enums import EventType, StageKey

from .models import WorkflowCheckpoint


def version(project_id: UUID) -> int:
    return (
        WorkflowCheckpoint.objects.filter(project_id=project_id).aggregate(
            v=Max("version")
        )["v"]
        or 0
    )


def envelope(
    kind: EventType, actor: UUID, project: UUID, stage: StageKey, payload: dict
) -> dict:
    return DomainEvent(
        uuid4(), kind, timezone.now(), actor, project, stage, payload
    ).to_dict()


def append_checkpoint(project_id: UUID, kind: str, **fields) -> WorkflowCheckpoint:
    """Caller holds the Discovery row lock until the outer transaction commits."""
    row = WorkflowCheckpoint.objects.create(
        project_id=project_id, version=version(project_id) + 1, kind=kind, **fields
    )
    if row.events:
        transaction.on_commit(lambda: drain_project(project_id), robust=True)
    return row


class EventCount(Func):
    function = "JSON_ARRAY_LENGTH"
    output_field = IntegerField()

    def as_postgresql(self, compiler, connection, **extra):
        return self.as_sql(compiler, connection, function="JSONB_ARRAY_LENGTH", **extra)


def pending_events():
    return WorkflowCheckpoint.objects.filter(delivered_count__lt=EventCount("events"))


def drain_project(project_id: UUID) -> None:
    from apps.contracts.registry import registry

    rows = pending_events().filter(project_id=project_id).order_by("version")
    for pk, envelopes, delivered in rows.values_list("pk", "events", "delivered_count"):
        for index in range(delivered, len(envelopes)):
            with transaction.atomic():
                row = WorkflowCheckpoint.objects.select_for_update().get(pk=pk)
                if row.delivered_count > index:
                    continue
                registry.event_sink().publish(DomainEvent.from_dict(row.events[index]))
                row.delivered_count = index + 1
                row.save(update_fields=["delivered_count"])
