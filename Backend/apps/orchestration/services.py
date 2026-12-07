"""Platform entry points for mentoring and synchronous brief confirmation."""

from uuid import UUID

from django.apps import apps
from django.core.exceptions import ImproperlyConfigured
from django.db import transaction

from apps.contracts.dtos import (
    AgentContributionDTO,
    BlockerDTO,
    DecisionDTO,
    DiscoveryResultDTO,
    FileInput,
    MentorMessageDTO,
    MentorReplyDTO,
    ProjectBriefDTO,
    StageDTO,
)
from apps.contracts.enums import MentoringMode, StageKey
from apps.contracts.ports import KnowledgePort, PortValidationError

from .agents import TechLead
from .final_review import FinalReview, ReleaseProvider
from .providers import EvaluationProvider, GenerationProvider, configured

if apps.is_installed("apps.orchestration"):
    from . import conversation, decisions, records, selectors
    from .workflow import StageEngine, lock_workflow
else:
    raise ImproperlyConfigured(
        "apps.orchestration.services requires "
        "apps.orchestration.apps.OrchestrationConfig in INSTALLED_APPS."
    )


class ConfirmedBriefReceiver:
    def accept_confirmed_brief(
        self,
        *,
        confirmation_id: UUID,
        user_id: UUID,
        project_id: UUID,
        brief: ProjectBriefDTO,
    ) -> None:
        StageEngine.confirm_brief(
            confirmation_id=confirmation_id,
            user_id=user_id,
            project_id=project_id,
            brief=brief,
        )


class MentorService(ConfirmedBriefReceiver):
    """Synchronous MentorPort adapter resolved by the platform registry."""

    def __init__(
        self,
        *,
        generation: GenerationProvider | None = None,
        evaluation: EvaluationProvider | None = None,
        knowledge: KnowledgePort | None = None,
        release_provider: ReleaseProvider | None = None,
    ):
        self.generation = generation
        self.knowledge = knowledge
        self.evaluation = evaluation
        self.release_provider = release_provider
        self.lead = TechLead()

    def _generator(self):
        return (
            self.generation
            if self.generation is not None
            else configured("M2_GENERATION_PROVIDER")
        )

    def start_discovery(
        self, user_id: UUID, project_id: UUID, idea_text: str, files: list[FileInput]
    ) -> DiscoveryResultDTO:
        return conversation.discover(
            self._generator(), user_id, project_id, idea_text, files
        )

    def send_message(
        self, user_id: UUID, project_id: UUID, text: str, mode: MentoringMode | None
    ) -> MentorReplyDTO:
        if mode is not None and not isinstance(mode, MentoringMode):
            raise PortValidationError("Unknown mentoring mode.")
        return conversation.send(
            self._generator, self.lead, user_id, project_id, text, mode, self.knowledge
        )

    def list_messages(
        self, user_id: UUID, project_id: UUID, before: UUID | None, limit: int
    ) -> list[MentorMessageDTO]:
        return records.messages(project_id, before, limit)

    @transaction.atomic
    def set_mode(
        self, user_id: UUID, project_id: UUID, mode: MentoringMode
    ) -> MentoringMode:
        if not isinstance(mode, MentoringMode):
            raise PortValidationError("Unknown mentoring mode.")
        lock_workflow(project_id)
        conversation.store_mode(project_id, user_id, mode)
        return mode

    def get_stage_map(self, project_id: UUID) -> list[StageDTO]:
        return selectors.get_stage_map(project_id)

    def list_decisions(
        self, project_id: UUID, stage_key: StageKey | None
    ) -> list[DecisionDTO]:
        return records.list_decisions(project_id, stage_key)

    def get_decision(self, project_id: UUID, decision_id: UUID) -> DecisionDTO:
        return records.get_decision(project_id, decision_id)

    def open_final_review(self, project_id: UUID) -> DecisionDTO:
        return FinalReview(self.release_provider).open(project_id)

    def submit_decision(
        self,
        user_id: UUID,
        project_id: UUID,
        decision_id: UUID,
        option_id: str,
        justification: str,
    ) -> DecisionDTO:
        return decisions.submit(
            user_id, project_id, decision_id, option_id, justification, self.evaluation
        )

    def get_mode(self, project_id: UUID) -> MentoringMode:
        return records.effective_mode(project_id)

    def refresh_message_sources(
        self, project_id: UUID, message_id: UUID
    ) -> MentorMessageDTO:
        from .knowledge import refresh_message_sources

        return refresh_message_sources(project_id, message_id, self.knowledge)

    def get_blockers(self, project_id: UUID) -> list[BlockerDTO]:
        return records.blockers(project_id)

    def get_agent_contribution(self, project_id: UUID) -> AgentContributionDTO:
        return records.contribution(project_id)
