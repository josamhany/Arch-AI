"""Reserve an agent run, invoke the provider, then commit a complete turn."""

from contextlib import contextmanager
from datetime import timedelta

from django.db import transaction
from django.db.models import Max
from django.utils import timezone

from apps.contracts.dtos import DiscoveryResultDTO, MentorReplyDTO
from apps.contracts.enums import EventType, MentoringMode, StageKey
from apps.contracts.ports import PortUnavailable, PortValidationError
from apps.core.exceptions import Conflict

from . import records
from .events import append_checkpoint, envelope, version
from .models import (
    AgentRun,
    Decision,
    DecisionOption,
    MentorMessage,
    ProjectStage,
    WorkflowCheckpoint,
)
from .providers import Context, invoke
from .selectors import get_confirmed_brief
from .workflow import lock_workflow


@contextmanager
def reserved_run(project_id, stage, user_id, mode):
    now = timezone.now()
    with transaction.atomic():
        root = lock_workflow(project_id)
        current = ProjectStage.objects.filter(
            project_id=project_id, status="current"
        ).first()
        if current is None or current.key != stage.value:
            raise Conflict("The requested stage is not current.")
        if (
            stage == StageKey.DISCOVERY
            and not WorkflowCheckpoint.objects.filter(
                project_id=project_id, kind="discovery_started"
            ).exists()
        ):
            append_checkpoint(
                project_id,
                "discovery_started",
                actor_id=user_id,
                events=[
                    envelope(
                        EventType.STAGE_STARTED,
                        user_id,
                        project_id,
                        StageKey.DISCOVERY,
                        {
                            "progress_pct": 0,
                            "stage_key": root.key,
                            "current_stage_key": root.key,
                        },
                    )
                ],
            )
        active = AgentRun.objects.filter(project_id=project_id, status="running")
        active.filter(lease_until__lte=now).update(
            status="failed", finished_at=now, error_code="expired"
        )
        if active.exists():
            raise Conflict("Another mentor turn is running.")
        run = AgentRun.objects.create(
            project_id=project_id,
            stage=current,
            actor_id=user_id,
            agent_key=current.key,
            mode=(mode or records.effective_mode(project_id)).value,
            status="running",
            input_version=version(project_id),
            started_at=now,
            lease_until=now + timedelta(minutes=2),
        )
    try:
        yield run
    except Exception:
        AgentRun.objects.filter(pk=run.pk, status="running").update(
            status="failed", finished_at=timezone.now(), error_code="turn_failed"
        )
        raise


def finish(run, tokens=None):
    """Called inside the transaction that writes the reply."""
    lock_workflow(run.project_id)
    if version(run.project_id) != run.input_version or not AgentRun.objects.filter(
        pk=run.pk, status="running", lease_until__gt=timezone.now()
    ).update(status="succeeded", finished_at=timezone.now(), tokens_used=tokens):
        raise Conflict(
            "The workflow changed during this turn. Retry with current context."
        )


def store_mode(project_id, user_id, mode):
    if records.effective_mode(project_id) != mode:
        append_checkpoint(
            project_id, "mode", actor_id=user_id, data={"mode": mode.value}
        )


def add_messages(run, text, content, sources, decision=None):
    rows = MentorMessage.objects.filter(project_id=run.project_id)
    last = rows.aggregate(n=Max("sequence"))["n"] or 0
    common = dict(project_id=run.project_id, stage=run.stage, run=run, mode=run.mode)
    MentorMessage.objects.create(
        **common,
        author_id=run.actor_id,
        sequence=last + 1,
        role="user",
        content_md=text,
    )
    mentor = MentorMessage.objects.create(
        **common,
        sequence=last + 2,
        role="mentor",
        content_md=content,
        sources=[source.to_dict() for source in sources],
        decision=decision,
    )
    return records.message_dto(mentor)


def discover(provider, user_id, project_id, idea, files):
    if not isinstance(idea, str) or not idea.strip():
        raise PortValidationError("A project idea is required.")
    with reserved_run(project_id, StageKey.DISCOVERY, user_id, None) as run:
        history = list(
            WorkflowCheckpoint.objects.filter(
                project_id=project_id, kind="discovery_draft"
            )
            .order_by("version")
            .values_list("data", flat=True)
        )
        result = invoke(
            provider.discover,
            DiscoveryResultDTO,
            idea,
            files,
            history,
        )
        if result.status == "questions":
            valid = (
                result.brief is None
                and bool(result.questions)
                and all(q.strip() for q in result.questions)
            )
        else:
            brief = result.brief
            valid = (
                result.status == "brief_ready"
                and brief
                and brief.problem.strip()
                and any(x.strip() for x in brief.scope)
                and set(brief.source_file_ids).issubset({f.file_id for f in files})
            )
        if not valid or (result.message and not result.message.content_md.strip()):
            raise PortUnavailable("Invalid discovery result.")
        with transaction.atomic():
            finish(run)
            message = None
            if result.message:
                message = add_messages(
                    run, idea, result.message.content_md, result.message.sources
                )
            result = DiscoveryResultDTO(
                result.status, result.questions, result.brief, message
            )
            append_checkpoint(
                project_id,
                "discovery_draft",
                actor_id=user_id,
                data={"idea": idea, "result": result.to_dict()},
            )
            return result


def send(provider, lead, user_id, project_id, text, mode):
    if not isinstance(text, str) or not 1 <= len(text.strip()) <= 4000:
        raise PortValidationError("Message text must contain 1 to 4000 characters.")
    text = text.strip()
    stage = ProjectStage.objects.filter(project_id=project_id, status="current").first()
    brief = get_confirmed_brief(project_id)
    if not stage or not brief:
        raise Conflict("Confirm the project brief before chatting.")
    key = StageKey(stage.key)
    specialist = lead.route(key)
    with reserved_run(project_id, key, user_id, mode) as run:
        context = Context(
            project_id,
            user_id,
            key,
            MentoringMode(run.mode),
            brief,
            records.messages(project_id, None, 101),
            records.list_decisions(project_id, None),
        )
        turn = specialist.respond(provider, context, text)
        with transaction.atomic():
            finish(run, turn.tokens_used)
            store_mode(project_id, user_id, context.mode)
            decision = None
            if turn.card:
                decision, created = Decision.objects.get_or_create(
                    stage=run.stage,
                    card_key="mvp_scope",
                    defaults={"question": turn.card.question},
                )
                if created:
                    DecisionOption.objects.bulk_create(
                        [
                            DecisionOption(
                                decision=decision,
                                key=o.id,
                                position=i,
                                label=o.label,
                                pros=o.pros,
                                cons=o.cons,
                            )
                            for i, o in enumerate(turn.card.options, 1)
                        ]
                    )
            message = add_messages(run, text, turn.content_md, turn.sources, decision)
            append_checkpoint(
                project_id,
                "mentor_turn",
                actor_id=user_id,
                data={"run_id": str(run.pk)},
            )
            return MentorReplyDTO(
                message,
                False,
                records.get_decision(project_id, decision.pk) if decision else None,
                turn.suggested_next,
            )
