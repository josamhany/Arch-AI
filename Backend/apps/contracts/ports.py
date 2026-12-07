"""Synchronous member-facing Protocols and their contract exceptions."""

from typing import Protocol, runtime_checkable
from uuid import UUID

from apps.core.exceptions import DomainError

from .dtos import (
    AgentContributionDTO,
    ArtifactDTO,
    BlockerDTO,
    CompetencyDTO,
    DecisionDTO,
    DiscoveryResultDTO,
    DomainEvent,
    ExportDTO,
    ExtractionResultDTO,
    FileInput,
    MentorMessageDTO,
    MentorReplyDTO,
    ReleaseEvidenceDTO,
    RetrievalHitDTO,
    SearchFiltersDTO,
    SourceRefDTO,
    StageDTO,
)
from .enums import ExportKind, MentoringMode, StageKey


class PortError(DomainError):
    """Base exception for member port errors."""

    code = "port_error"
    status_code = 500


class PortUnavailable(PortError):
    """A configured member service cannot currently serve the request."""

    code = "upstream_unavailable"
    status_code = 503


class PortValidationError(PortError):
    """A port request contains invalid values."""

    code = "validation_failed"
    status_code = 400


@runtime_checkable
class MentorPort(Protocol):
    """Service boundary for mentor discovery and project workflow."""

    def start_discovery(
        self,
        user_id: UUID,
        project_id: UUID,
        idea_text: str,
        files: list[FileInput],
    ) -> DiscoveryResultDTO: ...

    def send_message(
        self,
        user_id: UUID,
        project_id: UUID,
        text: str,
        mode: MentoringMode | None,
    ) -> MentorReplyDTO: ...

    def list_messages(
        self,
        user_id: UUID,
        project_id: UUID,
        before: UUID | None,
        limit: int,
    ) -> list[MentorMessageDTO]: ...

    def set_mode(
        self,
        user_id: UUID,
        project_id: UUID,
        mode: MentoringMode,
    ) -> MentoringMode: ...

    def get_mode(self, project_id: UUID) -> MentoringMode: ...

    def get_stage_map(self, project_id: UUID) -> list[StageDTO]: ...

    def list_decisions(
        self,
        project_id: UUID,
        stage_key: StageKey | None,
    ) -> list[DecisionDTO]: ...

    def get_decision(self, project_id: UUID, decision_id: UUID) -> DecisionDTO: ...

    def open_final_review(self, project_id: UUID) -> DecisionDTO: ...

    def submit_decision(
        self,
        user_id: UUID,
        project_id: UUID,
        decision_id: UUID,
        option_id: str,
        justification: str,
    ) -> DecisionDTO: ...

    def get_blockers(self, project_id: UUID) -> list[BlockerDTO]: ...

    def get_agent_contribution(self, project_id: UUID) -> AgentContributionDTO: ...


@runtime_checkable
class KnowledgePort(Protocol):
    """Service boundary for learner competency and source lookups."""

    def search(
        self,
        query: str,
        project_id: UUID,
        user_id: UUID,
        filters: SearchFiltersDTO | None = None,
        top_k: int = 5,
    ) -> list[RetrievalHitDTO]: ...

    def get_competency(
        self,
        user_id: UUID,
        project_id: UUID | None,
    ) -> list[CompetencyDTO]: ...

    def get_sources_for_message(
        self,
        project_id: UUID,
        message_id: UUID,
    ) -> list[SourceRefDTO]: ...

    def record_message_sources(
        self,
        project_id: UUID,
        message_id: UUID,
        source_ids: list[str],
    ) -> None: ...

    def extract_text(
        self,
        name: str,
        mime_type: str,
        content: bytes,
    ) -> ExtractionResultDTO: ...


@runtime_checkable
class EngineeringPort(Protocol):
    """Service boundary for generated artifacts and project exports."""

    def list_artifacts(
        self,
        project_id: UUID,
        stage_key: StageKey | None,
    ) -> list[ArtifactDTO]: ...

    def get_artifact(self, project_id: UUID, artifact_id: UUID) -> ArtifactDTO: ...

    def approve_artifact(
        self,
        user_id: UUID,
        project_id: UUID,
        artifact_id: UUID,
    ) -> ArtifactDTO: ...

    def request_export(
        self,
        user_id: UUID,
        project_id: UUID,
        kind: ExportKind,
    ) -> ExportDTO: ...

    def get_export(self, project_id: UUID, export_id: UUID) -> ExportDTO: ...

    def verified_release(
        self,
        project_id: UUID,
        devops_decision_id: UUID,
    ) -> ReleaseEvidenceDTO: ...


@runtime_checkable
class EventSink(Protocol):
    """Idempotent receiver for events published by member services."""

    def publish(self, event: DomainEvent) -> None: ...
