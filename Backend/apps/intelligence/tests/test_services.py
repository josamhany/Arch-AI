"""SQLite tests for M3's first keyword retrieval slice."""

from uuid import uuid4

import pytest

from apps.contracts.dtos import SearchFiltersDTO
from apps.contracts.enums import (
    KnowledgeDomain,
    KnowledgeLanguage,
    RetrievalMethod,
    StageKey,
)
from apps.contracts.ports import KnowledgePort, PortValidationError
from apps.intelligence.models import KnowledgeChunk, LicenseLevel
from apps.intelligence.services import KnowledgeService


def make_chunk(**overrides):
    values = {
        "document_id": "D04-PILOT-01",
        "source_id": "S21",
        "domain": KnowledgeDomain.D04.value,
        "language": KnowledgeLanguage.EN.value,
        "stage_key": StageKey.AI_INTEGRATION.value,
        "section": "Retriever basics",
        "page": None,
        "ordinal": 0,
        "content": "retrieval augmented generation",
        "token_count": 3,
        "license_level": LicenseLevel.REUSABLE,
        "title": "RAG survey",
        "url": "https://example.org/rag",
        "version": "v4",
    }
    values.update(overrides)
    return KnowledgeChunk.objects.create(**values)


@pytest.mark.django_db
def test_invalid_filter_values_raise_port_validation_error():
    service = KnowledgeService()
    with pytest.raises(PortValidationError):
        service.search(
            "retrieval",
            uuid4(),
            uuid4(),
            SearchFiltersDTO(domain="D10"),
        )
    with pytest.raises(PortValidationError):
        service.filters_from_request(
            {
                "stage_key": "ai_integration",
                "domain": "D10",
                "language": "en",
                "source_ids": ["S21"],
            }
        )


@pytest.mark.django_db
def test_keyword_search_ranks_and_applies_filters():
    lower = make_chunk(ordinal=3, content="retrieval techniques")
    highest = make_chunk(ordinal=2, content="retrieval search improves generation")
    make_chunk(ordinal=1, source_id="S99", content="retrieval search on another source")

    service = KnowledgeService()
    filters = service.filters_from_request(
        {
            "domain": "D04",
            "language": "en",
            "stage_key": "ai_integration",
            "source_ids": ["S21"],
        }
    )
    assert filters.domain is KnowledgeDomain.D04

    hits = service.search(
        "retrieval search",
        uuid4(),
        uuid4(),
        filters,
        top_k=5,
    )

    assert [hit.chunk_id for hit in hits] == [str(highest.id), str(lower.id)]
    assert hits[0].keyword_score == 2.0
    assert hits[0].cosine_score is None
    assert hits[0].retriever is RetrievalMethod.KEYWORD
    assert hits[0].rrf_score == pytest.approx(1 / 61)


@pytest.mark.django_db
def test_link_only_chunk_keeps_citation_metadata_but_hides_content(
):
    chunk = make_chunk(
        content="copied source text must not be returned",
        license_level=LicenseLevel.LINK_ONLY,
    )

    [hit] = KnowledgeService().search("copied source", uuid4(), uuid4())

    assert hit.chunk_id == str(chunk.id)
    assert hit.content == ""
    assert hit.url == chunk.url
    assert hit.title == chunk.title
    assert hit.version == chunk.version
    assert hit.keyword_score == 2.0


def test_semantic_path_is_empty_until_dec_03_is_resolved():
    assert KnowledgeService()._semantic_search("query", uuid4(), uuid4(), None, 5) == []


def test_service_satisfies_knowledge_port_protocol():
    assert isinstance(KnowledgeService(), KnowledgePort)
