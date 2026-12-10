"""Typed, JSON-safe data transfer objects shared across member boundaries."""

import math
import types
from collections.abc import Mapping
from dataclasses import dataclass, fields, is_dataclass
from datetime import UTC, datetime
from enum import Enum
from typing import Any, TypeVar, Union, get_args, get_origin, get_type_hints
from uuid import UUID

from .enums import (
    ArtifactFormat,
    ArtifactStatus,
    ArtifactType,
    CompetencyArea,
    DecisionStatus,
    EventType,
    ExportKind,
    ExportStatus,
    ExtractionStatus,
    KnowledgeDomain,
    KnowledgeLanguage,
    MentoringMode,
    MessageRole,
    RetrievalMethod,
    StageKey,
    StageStatus,
)

TDTO = TypeVar("TDTO", bound="ContractDTO")


def _serialize(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, UUID):
        return str(value)
    if value is None or isinstance(value, (str, bool, int, float)):
        return value
    if isinstance(value, datetime):
        if value.utcoffset() is None:
            raise ValueError("DTO datetimes must be timezone-aware.")
        return value.astimezone(UTC).isoformat().replace("+00:00", "Z")
    if is_dataclass(value) and not isinstance(value, type):
        return value.to_dict()
    if isinstance(value, Mapping):
        if not all(isinstance(key, str) for key in value):
            raise TypeError("DTO mapping keys must be strings.")
        return {key: _serialize(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_serialize(item) for item in value]
    raise TypeError(f"Cannot serialize {type(value).__name__} in a DTO.")


def _deserialize(value: Any, target: Any) -> Any:
    if target is Any:
        return value

    origin = get_origin(target)
    args = get_args(target)
    if origin in (types.UnionType, Union):
        errors = []
        for option in args:
            try:
                return _deserialize(value, option)
            except (TypeError, ValueError) as exc:
                errors.append(exc)
        raise ValueError(f"{value!r} does not match {target}: {errors}")
    if origin is list:
        if not isinstance(value, list):
            raise TypeError(f"Expected a list, got {type(value).__name__}.")
        (item_type,) = args
        return [_deserialize(item, item_type) for item in value]
    if origin is dict:
        if not isinstance(value, Mapping):
            raise TypeError(f"Expected a mapping, got {type(value).__name__}.")
        key_type, item_type = args
        return {
            _deserialize(key, key_type): _deserialize(item, item_type)
            for key, item in value.items()
        }
    if target is type(None):
        if value is not None:
            raise TypeError(f"Expected None, got {type(value).__name__}.")
        return None
    if isinstance(target, type) and issubclass(target, Enum):
        if isinstance(value, target):
            return value
        try:
            return target(value)
        except ValueError as exc:
            raise ValueError(f"Invalid {target.__name__} value: {value!r}.") from exc
    if target is UUID:
        if isinstance(value, UUID):
            return value
        if not isinstance(value, str):
            raise TypeError(f"Expected a UUID string, got {type(value).__name__}.")
        try:
            return UUID(value)
        except ValueError as exc:
            raise ValueError(f"Invalid UUID value: {value!r}.") from exc
    if target is datetime:
        if not isinstance(value, str):
            raise TypeError(f"Expected a datetime string, got {type(value).__name__}.")
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError(f"Invalid datetime value: {value!r}.") from exc
        if parsed.utcoffset() is None:
            raise ValueError("DTO datetimes must include a UTC offset.")
        return parsed.astimezone(UTC)
    if isinstance(target, type) and is_dataclass(target):
        if not isinstance(value, Mapping):
            raise TypeError(f"Expected an object for {target.__name__}.")
        return target.from_dict(value)
    if target is bool:
        if type(value) is not bool:
            raise TypeError(f"Expected bool, got {type(value).__name__}.")
        return value
    if target is int:
        if type(value) is not int:
            raise TypeError(f"Expected int, got {type(value).__name__}.")
        return value
    if target is str:
        if not isinstance(value, str):
            raise TypeError(f"Expected str, got {type(value).__name__}.")
        return value
    if isinstance(value, target):
        return value
    raise TypeError(f"Expected {target}, got {type(value).__name__}.")


class ContractDTO:
    """Provide strict JSON serialization for frozen contract dataclasses."""

    __slots__ = ()

    def to_dict(self) -> dict[str, Any]:
        """Return this DTO as a JSON-safe dictionary."""
        return {
            field.name: _serialize(getattr(self, field.name)) for field in fields(self)
        }

    @classmethod
    def from_dict(cls: type[TDTO], data: Mapping[str, Any]) -> TDTO:
        """Validate and construct this DTO from a JSON-shaped mapping."""
        if not isinstance(data, Mapping):
            raise TypeError(f"Expected an object for {cls.__name__}.")
        if not all(isinstance(key, str) for key in data):
            raise TypeError(f"Expected string field names for {cls.__name__}.")
        expected = {field.name for field in fields(cls)}
        supplied = set(data)
        missing = expected - supplied
        extra = supplied - expected
        if missing or extra:
            raise ValueError(
                f"Invalid {cls.__name__} fields; missing={sorted(missing)}, "
                f"extra={sorted(extra)}."
            )
        hints = get_type_hints(cls)
        values = {
            field.name: _deserialize(data[field.name], hints[field.name])
            for field in fields(cls)
        }
        return cls(**values)


@dataclass(frozen=True, slots=True)
class FileInput(ContractDTO):
    """Extracted project-file content passed to a member service."""

    file_id: UUID
    name: str
    mime_type: str
    text: str


@dataclass(frozen=True, slots=True)
class ExtractionResultDTO(ContractDTO):
    """Extracted text and outcome for an uploaded project file."""

    status: ExtractionStatus
    text: str


@dataclass(frozen=True, slots=True)
class ProjectBriefDTO(ContractDTO):
    """Discovery output describing the product problem and scope."""

    problem: str
    target_users: list[str]
    scope: list[str]
    assumptions: list[str]
    open_questions: list[str]
    source_file_ids: list[UUID]


@dataclass(frozen=True, slots=True)
class DiscoveryResultDTO(ContractDTO):
    """Result of starting or continuing discovery."""

    status: str
    questions: list[str]
    brief: ProjectBriefDTO | None
    message: "MentorMessageDTO | None"


@dataclass(frozen=True, slots=True)
class StageDTO(ContractDTO):
    """Current state and guidance for one project stage."""

    key: StageKey
    title: str
    order: int
    status: StageStatus
    description: str
    entry_conditions: list[str]
    exit_conditions: list[str]
    completed_at: datetime | None


@dataclass(frozen=True, slots=True)
class DecisionOptionDTO(ContractDTO):
    """One option and its trade-offs for a learner decision."""

    id: str
    label: str
    pros: list[str]
    cons: list[str]


@dataclass(frozen=True, slots=True)
class DecisionDTO(ContractDTO):
    """A decision card and its current learner response."""

    id: UUID
    project_id: UUID
    stage_key: StageKey
    question: str
    options: list[DecisionOptionDTO]
    status: DecisionStatus
    selected_option_id: str | None
    justification: str
    feedback: str
    attempts: int
    created_at: datetime
    decided_at: datetime | None


@dataclass(frozen=True, slots=True)
class SourceRefDTO(ContractDTO):
    """A source citation attached to mentor content."""

    source_id: str
    title: str
    url: str | None
    version: str | None


@dataclass(frozen=True, slots=True)
class MentorMessageDTO(ContractDTO):
    """One learner, mentor, or system message."""

    id: UUID
    role: MessageRole
    content_md: str
    stage_key: StageKey | None
    mode: MentoringMode
    created_at: datetime
    sources: list[SourceRefDTO]
    decision_id: UUID | None


@dataclass(frozen=True, slots=True)
class MentorReplyDTO(ContractDTO):
    """Mentor response and optional stage or decision updates."""

    message: MentorMessageDTO
    stage_map_changed: bool
    decision: DecisionDTO | None
    suggested_next: list[str]


@dataclass(frozen=True, slots=True)
class BlockerDTO(ContractDTO):
    """A learner-facing issue preventing stage progress."""

    id: str
    stage_key: StageKey
    text: str
    severity: str


@dataclass(frozen=True, slots=True)
class ArtifactDTO(ContractDTO):
    """Generated project artifact metadata and content."""

    id: UUID
    project_id: UUID
    type: ArtifactType
    title: str
    version: int
    status: ArtifactStatus
    format: ArtifactFormat
    content: str
    stage_key: StageKey | None
    decision_ids: list[UUID]
    created_at: datetime
    approved_at: datetime | None


@dataclass(frozen=True, slots=True)
class ExportDTO(ContractDTO):
    """Status and links for a requested project export."""

    id: UUID
    project_id: UUID
    kind: ExportKind
    status: ExportStatus
    download_url: str | None
    repo_url: str | None
    created_at: datetime


@dataclass(frozen=True, slots=True)
class ReleaseEvidenceDTO(ContractDTO):
    """Externally verified deployment evidence bound to a DevOps decision."""

    project_id: UUID
    devops_decision_id: UUID
    deployment_ref: str
    verification_ref: str


@dataclass(frozen=True, slots=True)
class CompetencyDTO(ContractDTO):
    """Competency score and evidence summary for one area."""

    area: CompetencyArea
    score: int
    evidence_count: int
    updated_at: datetime


@dataclass(frozen=True, slots=True)
class AgentContributionDTO(ContractDTO):
    """Summary of learner and AI activity for an instructor report."""

    total_runs: int
    ai_messages: int
    learner_messages: int
    ai_share_pct: int
    runs_by_agent: dict[str, int]
    tokens_used: int | None


@dataclass(frozen=True, slots=True)
class DomainEvent(ContractDTO):
    """An immutable event published across member boundaries."""

    event_id: UUID
    type: EventType
    occurred_at: datetime
    user_id: UUID
    project_id: UUID | None
    stage_key: StageKey | None
    payload: dict[str, Any]


@dataclass(frozen=True, slots=True)
class SearchFiltersDTO(ContractDTO):
    stage_key: StageKey | None = None
    domain: KnowledgeDomain | None = None
    language: KnowledgeLanguage | None = None
    source_ids: list[str] | None = None

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        for value, enum in (
            (self.stage_key, StageKey),
            (self.domain, KnowledgeDomain),
            (self.language, KnowledgeLanguage),
        ):
            if value is not None and not isinstance(value, enum):
                raise ValueError(f"Expected {enum.__name__}.")
        if self.source_ids is not None and (
            not isinstance(self.source_ids, list)
            or not all(isinstance(s, str) and s.strip() for s in self.source_ids)
        ):
            raise ValueError("Expected a list of nonblank source IDs.")


@dataclass(frozen=True, slots=True)
class RetrievalHitDTO(ContractDTO):
    chunk_id: str
    source_id: str
    document_id: str
    title: str
    content: str
    section: str | None
    page: int | None
    url: str | None
    version: str | None
    cosine_score: float | None
    keyword_score: float | None
    rrf_score: float
    retriever: RetrievalMethod

    def __post_init__(self) -> None:
        if not isinstance(self.retriever, RetrievalMethod):
            raise ValueError("Invalid retrieval method.")
        for score in (self.rrf_score, self.keyword_score, self.cosine_score):
            if score is not None and (
                not isinstance(score, float) or not math.isfinite(score)
            ):
                raise ValueError("Expected a finite float score.")
        if self.rrf_score is None or self.rrf_score < 0:
            raise ValueError("RRF score must be nonnegative.")
        if self.cosine_score is not None and not -1 <= self.cosine_score <= 1:
            raise ValueError("Cosine score must be between -1 and 1.")
        if self.keyword_score is not None and self.keyword_score < 0:
            raise ValueError("Keyword score must be nonnegative.")
        if self.retriever != RetrievalMethod.KEYWORD and self.cosine_score is None:
            raise ValueError("Semantic admission requires a cosine score.")
        if self.retriever != RetrievalMethod.SEMANTIC and self.keyword_score is None:
            raise ValueError("Keyword admission requires a keyword score.")
