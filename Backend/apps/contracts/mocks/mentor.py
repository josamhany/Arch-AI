"""Stateful in-process mentor implementation used by M1 and contract tests."""

import json
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from pathlib import Path
from uuid import NAMESPACE_URL, UUID, uuid5

from apps.core.exceptions import Conflict, NotFound

from ..dtos import (
    AgentContributionDTO,
    BlockerDTO,
    DecisionDTO,
    DecisionOptionDTO,
    DiscoveryResultDTO,
    DomainEvent,
    FileInput,
    MentorMessageDTO,
    MentorReplyDTO,
    ProjectBriefDTO,
    StageDTO,
)
from ..enums import (
    DecisionStatus,
    EventType,
    MentoringMode,
    MessageRole,
    StageKey,
    StageStatus,
)
from ..ports import EventSink, PortUnavailable, PortValidationError
from .events import MockEventSink

STAGE_ORDER = tuple(StageKey)
DISCOVERY_QUESTIONS = [
    "Who are the main users?",
    "What problem do they need to solve?",
    "What would a successful first release do?",
]


@dataclass(slots=True)
class _ProjectState:
    stage_index: int = 0
    turn_count: int = 0
    mode: MentoringMode = MentoringMode.LEARN
    discovery_started: bool = False
    messages: list[MentorMessageDTO] = field(default_factory=list)
    decisions: list[DecisionDTO] = field(default_factory=list)


class MockMentor:
    """Implement the mentor port with deterministic, script-driven behavior."""

    def __init__(
        self,
        event_sink: EventSink | None = None,
        script_path: Path | None = None,
    ) -> None:
        fixture_path = (
            script_path or Path(__file__).parent / "fixtures/mentor_script.json"
        )
        self._script = json.loads(fixture_path.read_text(encoding="utf-8"))["stages"]
        self._event_sink = event_sink or MockEventSink()
        self._states: dict[UUID, _ProjectState] = {}

    def _state(self, project_id: UUID) -> _ProjectState:
        return self._states.setdefault(project_id, _ProjectState())

    def _message(
        self,
        project_id: UUID,
        state: _ProjectState,
        role: MessageRole,
        content: str,
        stage_key: StageKey | None,
        decision_id: UUID | None = None,
    ) -> MentorMessageDTO:
        message_id = uuid5(
            NAMESPACE_URL,
            f"archai-mock:{project_id}:message:{len(state.messages)}",
        )
        return MentorMessageDTO(
            id=message_id,
            role=role,
            content_md=content,
            stage_key=stage_key,
            mode=state.mode,
            created_at=datetime.now(UTC),
            sources=[],
            decision_id=decision_id,
        )

    def _decision(
        self,
        project_id: UUID,
        stage_key: StageKey,
        stage_script: dict[str, object],
    ) -> DecisionDTO | None:
        script = stage_script["decision"]
        if script is None:
            return None
        decision_id = uuid5(
            NAMESPACE_URL,
            f"archai-mock:{project_id}:decision:{stage_key.value}",
        )
        existing = next(
            (
                decision
                for decision in self._state(project_id).decisions
                if decision.id == decision_id
            ),
            None,
        )
        if existing is not None:
            return existing
        decision_data = script
        options = [
            DecisionOptionDTO(
                id=option["id"],
                label=option["label"],
                pros=option["pros"],
                cons=option["cons"],
            )
            for option in decision_data["options"]
        ]
        decision = DecisionDTO(
            id=decision_id,
            project_id=project_id,
            stage_key=stage_key,
            question=decision_data["question"],
            options=options,
            status=DecisionStatus.OPEN,
            selected_option_id=None,
            justification="",
            feedback="",
            attempts=0,
            created_at=datetime.now(UTC),
            decided_at=None,
        )
        self._state(project_id).decisions.append(decision)
        return decision

    def start_discovery(
        self,
        user_id: UUID,
        project_id: UUID,
        idea_text: str,
        files: list[FileInput],
    ) -> DiscoveryResultDTO:
        """Return discovery questions first, then a brief once context exists."""
        state = self._state(project_id)
        has_file_text = any(file.text.strip() for file in files)
        if not state.discovery_started and not has_file_text:
            state.discovery_started = True
            return DiscoveryResultDTO(
                status="questions",
                questions=DISCOVERY_QUESTIONS.copy(),
                brief=None,
                message=None,
            )

        state.discovery_started = True
        if state.stage_index == 0:
            state.stage_index = 1
        brief = ProjectBriefDTO(
            problem=idea_text[:200],
            target_users=["People described in the project idea."],
            scope=[
                "Capture the primary user workflow.",
                "Store information needed for that workflow.",
                "Show whether the workflow succeeded or failed.",
            ],
            assumptions=[],
            open_questions=[],
            source_file_ids=[file.file_id for file in files],
        )
        return DiscoveryResultDTO(
            status="brief_ready",
            questions=[],
            brief=brief,
            message=None,
        )

    def send_message(
        self,
        user_id: UUID,
        project_id: UUID,
        text: str,
        mode: MentoringMode | None,
    ) -> MentorReplyDTO:
        """Append a learner turn and return the next scripted mentor response."""
        clean_text = text.strip()
        if not clean_text or len(clean_text) > 4000:
            raise PortValidationError("Message text must contain 1 to 4000 characters.")
        state = self._state(project_id)
        if mode is not None:
            state.mode = mode
        if state.stage_index >= len(STAGE_ORDER):
            raise Conflict("The project has completed all stages.")

        stage_key = STAGE_ORDER[state.stage_index]
        stage_script = self._script[stage_key.value]
        lines = stage_script["lines"]
        state.turn_count += 1
        user_message = self._message(
            project_id,
            state,
            MessageRole.USER,
            clean_text,
            stage_key,
        )
        state.messages.append(user_message)

        line_index = min(state.turn_count - 1, len(lines) - 1)
        decision = (
            self._decision(project_id, stage_key, stage_script)
            if state.turn_count >= 2
            else None
        )
        mentor_message = self._message(
            project_id,
            state,
            MessageRole.MENTOR,
            f"[{state.mode.value}] {lines[line_index]}",
            stage_key,
            decision.id if decision else None,
        )
        state.messages.append(mentor_message)
        return MentorReplyDTO(
            message=mentor_message,
            stage_map_changed=False,
            decision=decision,
            suggested_next=(
                ["Choose an option and explain the trade-off."]
                if decision
                else ["Share one more detail."]
            ),
        )

    def list_messages(
        self,
        user_id: UUID,
        project_id: UUID,
        before: UUID | None,
        limit: int,
    ) -> list[MentorMessageDTO]:
        """Return an oldest-first page of messages before the optional cursor."""
        if limit < 1:
            raise PortValidationError("Message limit must be a positive integer.")
        messages = self._state(project_id).messages
        end = len(messages)
        if before is not None:
            cursor = next(
                (
                    index
                    for index, message in enumerate(messages)
                    if message.id == before
                ),
                None,
            )
            if cursor is None:
                raise NotFound("Message cursor was not found.")
            end = cursor
        return messages[max(0, end - limit) : end]

    def set_mode(
        self,
        user_id: UUID,
        project_id: UUID,
        mode: MentoringMode,
    ) -> MentoringMode:
        """Persist the selected mentoring tone for this in-process project."""
        self._state(project_id).mode = mode
        return mode

    def get_mode(self, project_id: UUID) -> MentoringMode:
        """Return the selected mentoring mode for the project."""
        return self._state(project_id).mode

    def get_stage_map(self, project_id: UUID) -> list[StageDTO]:
        """Return all ten stages with statuses derived from the mock state."""
        state = self._state(project_id)
        stages = []
        for index, stage_key in enumerate(STAGE_ORDER):
            stage = self._script[stage_key.value]
            if index < state.stage_index:
                status = StageStatus.COMPLETED
            elif index == state.stage_index:
                status = StageStatus.CURRENT
            else:
                status = StageStatus.LOCKED
            stages.append(
                StageDTO(
                    key=stage_key,
                    title=stage["title"],
                    order=index + 1,
                    status=status,
                    description=stage["description"],
                    entry_conditions=stage["entry_conditions"],
                    exit_conditions=stage["exit_conditions"],
                    completed_at=None,
                )
            )
        return stages

    def list_decisions(
        self,
        project_id: UUID,
        stage_key: StageKey | None,
    ) -> list[DecisionDTO]:
        """List decisions, optionally restricted to one stage."""
        decisions = self._state(project_id).decisions
        if stage_key is None:
            return decisions.copy()
        return [decision for decision in decisions if decision.stage_key == stage_key]

    def get_decision(self, project_id: UUID, decision_id: UUID) -> DecisionDTO:
        """Return a project decision or raise a not-found domain error."""
        decision = next(
            (
                decision
                for decision in self._state(project_id).decisions
                if decision.id == decision_id
            ),
            None,
        )
        if decision is None:
            raise NotFound("Decision was not found.")
        return decision

    def submit_decision(
        self,
        user_id: UUID,
        project_id: UUID,
        decision_id: UUID,
        option_id: str,
        justification: str,
    ) -> DecisionDTO:
        """Evaluate the deterministic mock rule and publish its domain events."""
        state = self._state(project_id)
        decision = self.get_decision(project_id, decision_id)
        if decision.status == DecisionStatus.APPROVED:
            raise Conflict("This decision submission has already been processed.")
        if decision.status not in {
            DecisionStatus.OPEN,
            DecisionStatus.NEEDS_REVISION,
        }:
            raise Conflict("The decision cannot be submitted in its current state.")
        if option_id not in {option.id for option in decision.options}:
            raise PortValidationError(
                "The selected option is not part of this decision."
            )

        clean_justification = justification.strip()
        if (
            decision.status == DecisionStatus.NEEDS_REVISION
            and decision.selected_option_id == option_id
            and decision.justification == clean_justification
        ):
            raise Conflict("This decision submission has already been processed.")
        attempts = decision.attempts + 1
        if len(clean_justification) < 40:
            updated = replace(
                decision,
                status=DecisionStatus.NEEDS_REVISION,
                selected_option_id=option_id,
                justification=clean_justification,
                feedback="Explain the trade-off in more detail",
                attempts=attempts,
            )
            self._replace_decision(state, updated)
            self._publish(
                event_type=EventType.DECISION_NEEDS_REVISION,
                user_id=user_id,
                project_id=project_id,
                stage_key=decision.stage_key,
                event_key=f"{decision.id}:needs_revision:{attempts}",
                payload={"decision_id": str(decision.id), "attempts": attempts},
            )
            return updated

        now = datetime.now(UTC)
        updated = replace(
            decision,
            status=DecisionStatus.APPROVED,
            selected_option_id=option_id,
            justification=clean_justification,
            feedback="",
            attempts=attempts,
            decided_at=now,
        )
        self._replace_decision(state, updated)
        completed_index = state.stage_index
        state.stage_index = min(completed_index + 1, len(STAGE_ORDER))
        state.turn_count = 0

        self._publish(
            event_type=EventType.DECISION_APPROVED,
            user_id=user_id,
            project_id=project_id,
            stage_key=decision.stage_key,
            event_key=f"{decision.id}:approved",
            payload={"decision_id": str(decision.id), "attempts": attempts},
        )
        progress_pct = round(state.stage_index * 100 / len(STAGE_ORDER))
        self._publish(
            event_type=EventType.STAGE_COMPLETED,
            user_id=user_id,
            project_id=project_id,
            stage_key=decision.stage_key,
            event_key=f"{decision.id}:stage_completed",
            payload={
                "progress_pct": progress_pct,
                "current_stage_key": (
                    STAGE_ORDER[state.stage_index].value
                    if state.stage_index < len(STAGE_ORDER)
                    else None
                ),
            },
        )
        if state.stage_index == len(STAGE_ORDER):
            self._publish(
                event_type=EventType.PROJECT_COMPLETED,
                user_id=user_id,
                project_id=project_id,
                stage_key=decision.stage_key,
                event_key=f"{project_id}:project_completed",
                payload={},
            )
        return updated

    def get_blockers(self, project_id: UUID) -> list[BlockerDTO]:
        """Return one blocker when a decision needs stronger justification."""
        decision = next(
            (
                item
                for item in self._state(project_id).decisions
                if item.status == DecisionStatus.NEEDS_REVISION
            ),
            None,
        )
        if decision is None:
            return []
        return [
            BlockerDTO(
                id=str(decision.id),
                stage_key=decision.stage_key,
                text="Decision needs a stronger justification",
                severity="blocking",
            )
        ]

    def get_agent_contribution(self, project_id: UUID) -> AgentContributionDTO:
        """Count mentor and learner messages in the mock conversation."""
        messages = self._state(project_id).messages
        mentor_count = sum(message.role == MessageRole.MENTOR for message in messages)
        learner_count = sum(message.role == MessageRole.USER for message in messages)
        total_messages = mentor_count + learner_count
        return AgentContributionDTO(
            total_runs=mentor_count,
            ai_messages=mentor_count,
            learner_messages=learner_count,
            ai_share_pct=(
                round(100 * mentor_count / total_messages) if total_messages else 0
            ),
            runs_by_agent={"mentor": mentor_count},
            tokens_used=None,
        )

    def open_final_review(self, project_id: UUID) -> DecisionDTO:
        raise PortUnavailable(
            "Final Review requires a verified release and the real mentor backend."
        )

    @staticmethod
    def _replace_decision(state: _ProjectState, decision: DecisionDTO) -> None:
        index = next(
            index
            for index, item in enumerate(state.decisions)
            if item.id == decision.id
        )
        state.decisions[index] = decision

    def _publish(
        self,
        event_type: EventType,
        user_id: UUID,
        project_id: UUID,
        stage_key: StageKey | None,
        event_key: str,
        payload: dict[str, object],
    ) -> None:
        event = DomainEvent(
            event_id=uuid5(NAMESPACE_URL, f"archai-mock-event:{event_key}"),
            type=event_type,
            occurred_at=datetime.now(UTC),
            user_id=user_id,
            project_id=project_id,
            stage_key=stage_key,
            payload=payload,
        )
        self._event_sink.publish(event)
