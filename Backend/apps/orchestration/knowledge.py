"""Refresh citations for an existing project message via the confirmed M3 port."""

from django.conf import settings
from django.db import transaction

from apps.contracts.dtos import SourceRefDTO
from apps.contracts.ports import PortUnavailable
from apps.core.exceptions import NotFound

from .models import MentorMessage
from .records import message_dto


def refresh_message_sources(project_id, message_id, knowledge=None):
    rows = MentorMessage.objects.filter(
        project_id=project_id, pk=message_id, role="mentor"
    )
    if not rows.exists():
        raise NotFound("Mentor message was not found.")
    try:
        if knowledge is None:
            if settings.SERVICE_BACKENDS.get("knowledge") != "real":
                raise ValueError
            from apps.contracts.registry import registry

            knowledge = registry.knowledge()
        refs = knowledge.get_sources_for_message(project_id, message_id)
        if not isinstance(refs, list) or not all(
            isinstance(ref, SourceRefDTO) for ref in refs
        ):
            raise ValueError
        sources = [SourceRefDTO.from_dict(ref.to_dict()).to_dict() for ref in refs]
    except PortUnavailable:
        raise
    except (TypeError, ValueError) as exc:
        raise PortUnavailable(
            f"Message source retrieval returned invalid data: {exc}"
        ) from exc
    except Exception as exc:
        raise PortUnavailable("Message source retrieval is unavailable.") from exc
    with transaction.atomic():
        row = rows.select_for_update().get()
        if sources:
            row.sources = sources
            row.save(update_fields=["sources"])
        return message_dto(row)
