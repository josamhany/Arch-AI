"""Deterministic competency mock backed by learner profile scores."""

from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from uuid import UUID

from apps.core.exceptions import NotFound

from ..dtos import (
    CompetencyDTO,
    ExtractionResultDTO,
    RetrievalHitDTO,
    SearchFiltersDTO,
    SourceRefDTO,
)
from ..enums import CompetencyArea, ExtractionStatus
from ..ports import PortUnavailable, PortValidationError


class MockKnowledge:
    """Expose profile competency scores through the KnowledgePort contract."""

    def __init__(
        self,
        profile_loader: Callable[[UUID], Mapping[str, int]] | None = None,
    ) -> None:
        self._profile_loader = profile_loader or self._load_profile
        self._test_profiles: dict[UUID, dict[str, int]] = {}
        self._message_sources: dict[tuple[UUID, UUID], list[str]] = {}

    def set_profile_scores(self, user_id: UUID, scores: Mapping[str, int]) -> None:
        """Supply profile scores to the in-memory mock in isolated contract tests."""
        self._validate_scores(scores)
        self._test_profiles[user_id] = dict(scores)

    def search(
        self,
        query: str,
        project_id: UUID,
        user_id: UUID,
        filters: SearchFiltersDTO | None = None,
        top_k: int = 5,
    ) -> list[RetrievalHitDTO]:
        if not isinstance(query, str) or not query.strip():
            raise PortValidationError("Expected a nonblank query.")
        if not isinstance(project_id, UUID) or not isinstance(user_id, UUID):
            raise PortValidationError("Expected project and user UUIDs.")
        if type(top_k) is not int or not 1 <= top_k <= 10:
            raise PortValidationError("Expected top_k between 1 and 10.")
        if filters is not None:
            if not isinstance(filters, SearchFiltersDTO):
                raise PortValidationError("Expected SearchFiltersDTO.")
            try:
                filters.validate()
            except ValueError as exc:
                raise PortValidationError(str(exc)) from exc
            if filters.stage_key is not None:
                raise PortValidationError(
                    "Stage filtering is unavailable until stage/domain semantics "
                    "are approved."
                )
        return []

    def get_competency(
        self,
        user_id: UUID,
        project_id: UUID | None,
    ) -> list[CompetencyDTO]:
        """Return deterministic scores derived from the learner profile."""
        scores = self._test_profiles.get(user_id)
        if scores is None:
            scores = self._profile_loader(user_id)
        self._validate_scores(scores)
        now = datetime.now(UTC)
        return [
            CompetencyDTO(
                area=area,
                score=scores.get(area.value, 0),
                evidence_count=int(area.value in scores),
                updated_at=now,
            )
            for area in CompetencyArea
        ]

    def get_sources_for_message(
        self,
        project_id: UUID,
        message_id: UUID,
    ) -> list[SourceRefDTO]:
        """Return no citations because the deterministic mock uses no sources."""
        return []

    def record_message_sources(
        self,
        project_id: UUID,
        message_id: UUID,
        source_ids: list[str],
    ) -> None:
        """Retain message-source associations for contract-compatible calls."""
        if not isinstance(project_id, UUID) or not isinstance(message_id, UUID):
            raise PortValidationError("Expected project and message UUIDs.")
        if not isinstance(source_ids, list) or not all(
            isinstance(source_id, str) and source_id.strip()
            for source_id in source_ids
        ):
            raise PortValidationError("Expected nonblank source IDs.")
        self._message_sources[(project_id, message_id)] = list(
            dict.fromkeys(source_ids)
        )

    def extract_text(
        self,
        name: str,
        mime_type: str,
        content: bytes,
    ) -> ExtractionResultDTO:
        """Decode simple text files without pretending to parse binary formats."""
        if not isinstance(content, bytes):
            raise PortValidationError("File content must be bytes.")
        if name.lower().endswith((".txt", ".md")):
            try:
                text = content.decode("utf-8-sig").strip()
            except UnicodeDecodeError:
                return ExtractionResultDTO(ExtractionStatus.FAILED, "")
            return ExtractionResultDTO(
                ExtractionStatus.OK if text else ExtractionStatus.FAILED,
                text,
            )
        return ExtractionResultDTO(ExtractionStatus.UNSUPPORTED, "")

    @staticmethod
    def _validate_scores(scores: Mapping[str, int]) -> None:
        if not isinstance(scores, Mapping):
            raise PortValidationError("Profile skills_scores must be a mapping.")
        for area, score in scores.items():
            if area not in {item.value for item in CompetencyArea}:
                raise PortValidationError(f"Unknown competency area: {area!r}.")
            if type(score) is not int or not 0 <= score <= 100:
                raise PortValidationError(
                    f"Competency score for {area!r} must be an integer from 0 to 100."
                )

    @staticmethod
    def _load_profile(user_id: UUID) -> Mapping[str, int]:
        try:
            from apps.accounts.models import Profile
        except ImportError as exc:
            raise PortUnavailable(
                "Learner profiles are unavailable until the accounts models are built."
            ) from exc
        try:
            profile = Profile.objects.get(user_id=user_id)
        except Profile.DoesNotExist as exc:
            raise NotFound("Learner profile was not found.") from exc
        return profile.skills_scores
