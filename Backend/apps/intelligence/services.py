"""M3 KnowledgePort implementation with portable keyword retrieval."""

import re
from collections.abc import Mapping
from typing import Any
from uuid import UUID

from django.db import connection
from django.db.models import Case, F, FloatField, Q, Value, When

from apps.contracts.dtos import (
    CompetencyDTO,
    RetrievalHitDTO,
    SearchFiltersDTO,
    SourceRefDTO,
)
from apps.contracts.enums import (
    RetrievalMethod,
)
from apps.contracts.ports import PortValidationError

from .models import KnowledgeChunk, LicenseLevel


RRF_CONSTANT = 60


class KnowledgeService:
    """Serve competency lookups and ranked knowledge chunks."""

    @staticmethod
    def filters_from_request(data: Mapping[str, Any]) -> SearchFiltersDTO:
        """Convert JSON-shaped filter values to contract enums safely."""
        try:
            return SearchFiltersDTO.from_dict(data)
        except (TypeError, ValueError) as exc:
            raise PortValidationError(str(exc)) from exc

    def search(
        self,
        query: str,
        project_id: UUID,
        user_id: UUID,
        filters: SearchFiltersDTO | None = None,
        top_k: int = 5,
    ) -> list[RetrievalHitDTO]:
        """Return the top keyword matches with citation-safe content."""
        self._validate_search(query, project_id, user_id, filters, top_k)
        # DEC-07 leaves shared/private user-level visibility unresolved.
        queryset = KnowledgeChunk.objects.filter(project_id=project_id)
        assert isinstance(query, str)
        normalized_query = query.strip()
        terms = list(
            dict.fromkeys(
                term.casefold() for term in re.findall(r"\w+", normalized_query)
            )
        )
        if not terms:
            terms = [normalized_query]

        if filters is not None:
            if filters.stage_key is not None:
                queryset = queryset.filter(stage_key=filters.stage_key.value)
            if filters.domain is not None:
                queryset = queryset.filter(domain=filters.domain.value)
            if filters.language is not None:
                queryset = queryset.filter(language=filters.language.value)
            if filters.source_ids is not None:
                queryset = queryset.filter(source_id__in=filters.source_ids)

        match = Q()
        for term in terms:
            match |= Q(content__icontains=term)

        rank = Value(0.0, output_field=FloatField())
        for term in terms:
            rank += Case(
                When(content__icontains=term, then=Value(1.0)),
                default=Value(0.0),
                output_field=FloatField(),
            )

        # PostgreSQL gets a small exact-phrase boost; SQLite uses portable term
        # matching only, keeping the in-memory CI path simple.
        if connection.vendor == "postgresql":
            rank += Case(
                When(content__icontains=normalized_query, then=Value(1.0)),
                default=Value(0.0),
                output_field=FloatField(),
            )

        matches = (
            queryset.filter(match)
            .annotate(keyword_score=rank)
            .order_by(F("keyword_score").desc(), "ordinal", "id")[:top_k]
        )

        hits: list[RetrievalHitDTO] = []
        for rank_position, chunk in enumerate(matches, start=1):
            content = (
                ""
                if chunk.license_level == LicenseLevel.LINK_ONLY
                else chunk.content
            )
            hits.append(
                RetrievalHitDTO(
                    chunk_id=str(chunk.id),
                    source_id=chunk.source_id,
                    document_id=chunk.document_id,
                    title=chunk.title,
                    content=content,
                    section=chunk.section,
                    page=chunk.page,
                    url=chunk.url or None,
                    version=chunk.version or None,
                    cosine_score=None,
                    keyword_score=float(chunk.keyword_score),
                    rrf_score=1.0 / (RRF_CONSTANT + rank_position),
                    retriever=RetrievalMethod.KEYWORD,
                )
            )
        return hits

    def _semantic_search(
        self,
        query: str,
        project_id: UUID,
        user_id: UUID,
        filters: SearchFiltersDTO | None,
        top_k: int,
    ) -> list[RetrievalHitDTO]:
        """Reserve the semantic branch until vector storage is approved."""
        # DEC-03 is unresolved and pgvector is not installed, so semantic search
        # currently has no vector candidates to return.
        return []

    def get_competency(
        self,
        user_id: UUID,
        project_id: UUID | None,
    ) -> list[CompetencyDTO]:
        """Return no scores until M3 competency evidence is implemented."""
        # Blocker: M3 competency evidence and scoring have not been implemented.
        return []

    def get_sources_for_message(
        self,
        project_id: UUID,
        message_id: UUID,
    ) -> list[SourceRefDTO]:
        """Return no citations until mentor message retrieval hits are persisted."""
        # Blocker: message-to-retrieval-hit citation persistence is not implemented.
        return []

    @staticmethod
    def _validate_search(
        query: str,
        project_id: UUID,
        user_id: UUID,
        filters: SearchFiltersDTO | None,
        top_k: int,
    ) -> None:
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
            except (TypeError, ValueError) as exc:
                raise PortValidationError(str(exc)) from exc

