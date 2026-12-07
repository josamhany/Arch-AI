"""Private adapter interfaces. No shared protocol or provider SDK dependency."""

import os
from dataclasses import dataclass, field
from typing import Protocol
from uuid import UUID

from django.conf import settings
from django.utils.module_loading import import_string

from apps.contracts.dtos import (
    ContractDTO,
    DecisionDTO,
    DecisionOptionDTO,
    DiscoveryResultDTO,
    FileInput,
    MentorMessageDTO,
    ProjectBriefDTO,
    SourceRefDTO,
)
from apps.contracts.enums import MentoringMode, StageKey
from apps.contracts.ports import PortUnavailable


@dataclass(frozen=True)
class Context:
    project_id: UUID
    user_id: UUID
    stage: StageKey
    mode: MentoringMode
    brief: ProjectBriefDTO | None
    history: list[MentorMessageDTO]
    decisions: list[DecisionDTO]


@dataclass(frozen=True)
class Card(ContractDTO):
    question: str
    options: list[DecisionOptionDTO]


@dataclass(frozen=True)
class Turn(ContractDTO):
    content_md: str
    card: Card | None = None
    sources: list[SourceRefDTO] = field(default_factory=list)
    suggested_next: list[str] = field(default_factory=list)
    tokens_used: int | None = None


def validate_discovery(
    result: DiscoveryResultDTO, files: list[FileInput]
) -> DiscoveryResultDTO:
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
    return result


class GenerationProvider(Protocol):
    def discover(
        self, idea: str, files: list[FileInput], history: list[dict]
    ) -> DiscoveryResultDTO: ...
    def generate(self, instructions: str, context: Context, text: str) -> Turn: ...


@dataclass(frozen=True)
class EvaluationRequest(ContractDTO):
    attempt_id: UUID
    user_id: UUID
    decision: DecisionDTO
    brief: ProjectBriefDTO
    rubric_version: str
    release_evidence: dict | None = None


@dataclass(frozen=True)
class Assessment(ContractDTO):
    attempt_id: UUID
    assessment_id: UUID
    rubric_version: str
    meets_rubric: bool
    feedback: str
    sources: list[SourceRefDTO] = field(default_factory=list)


class EvaluationProvider(Protocol):
    def evaluate(self, request: EvaluationRequest) -> Assessment: ...


def configured(name: str):
    default = (
        "apps.orchestration.gemini.GeminiGenerationProvider"
        if name == "M2_GENERATION_PROVIDER"
        else None
    )
    path = getattr(settings, name, None)
    if path is None:
        path = os.environ.get(name, default)
    if not path:
        raise PortUnavailable(f"{name} is not configured.")
    try:
        implementation = import_string(path)
    except (ImportError, AttributeError) as exc:
        raise PortUnavailable(f"{name} could not be loaded: {exc}") from exc
    try:
        adapter = implementation()
    except Exception as exc:
        raise PortUnavailable(f"{name} could not be initialized: {exc}") from exc
    methods = {
        "M2_GENERATION_PROVIDER": ("discover", "generate"),
        "M2_EVALUATION_PROVIDER": ("evaluate",),
        "M2_RELEASE_PROVIDER": ("verified_release",),
    }[name]
    missing = [
        method for method in methods if not callable(getattr(adapter, method, None))
    ]
    if missing:
        raise PortUnavailable(
            f"{name} is missing required methods: {', '.join(missing)}."
        )
    return adapter


def invoke(call, result_type, *args):
    """Validate even an in-process provider's response before it can change state."""
    try:
        result = call(*args)
    except PortUnavailable:
        raise
    except Exception as exc:
        raise PortUnavailable(f"Provider call failed: {exc}") from exc
    if not isinstance(result, result_type):
        raise PortUnavailable(
            f"Provider returned {type(result).__name__}; expected "
            f"{result_type.__name__}."
        )
    try:
        return result_type.from_dict(result.to_dict())
    except (TypeError, ValueError) as exc:
        raise PortUnavailable(f"Provider returned an invalid DTO: {exc}") from exc


def authorize_tool_start(*, project_id: UUID, user_id: UUID, tool_key: str) -> None:
    from .authorization import ToolAuthorization

    ToolAuthorization().authorize(
        project_id=project_id, user_id=user_id, tool_key=tool_key
    )
