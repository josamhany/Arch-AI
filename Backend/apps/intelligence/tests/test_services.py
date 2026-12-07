"""SQLite tests for M3's first keyword retrieval slice."""

from uuid import uuid4

from django.db import IntegrityError, transaction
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
        "document_id": f"doc-{uuid4()}",
        "project_id": uuid4(),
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
    with pytest.raises(ValueError):
        SearchFiltersDTO(domain="D10")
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
    project_id = uuid4()
    lower = make_chunk(
        project_id=project_id, ordinal=3, content="retrieval techniques"
    )
    highest = make_chunk(
        project_id=project_id,
        ordinal=2,
        content="retrieval search improves generation",
    )
    make_chunk(
        project_id=project_id,
        ordinal=1,
        source_id="S99",
        content="retrieval search on another source",
    )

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
        project_id,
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
def test_search_is_scoped_to_the_requested_project():
    requested_project = uuid4()
    other_project = uuid4()
    requested_chunk = make_chunk(
        project_id=requested_project,
        content="retrieval for the requested project",
    )
    make_chunk(
        project_id=other_project,
        content="retrieval for another project",
    )

    hits = KnowledgeService().search(
        "retrieval", requested_project, uuid4(), top_k=10
    )

    assert [hit.chunk_id for hit in hits] == [str(requested_chunk.id)]


@pytest.mark.django_db
def test_search_trims_results_to_top_k():
    project_id = uuid4()
    chunks = [
        make_chunk(project_id=project_id, content=f"retrieval result {index}")
        for index in range(3)
    ]

    hits = KnowledgeService().search("retrieval", project_id, uuid4(), top_k=2)

    assert len(hits) == 2
    assert {hit.chunk_id for hit in hits} <= {str(chunk.id) for chunk in chunks}


@pytest.mark.parametrize(
    ("filter_name", "filter_value", "chunk_overrides"),
    [
        ("domain", "D05", {"domain": KnowledgeDomain.D04.value}),
        ("language", "ar", {"language": KnowledgeLanguage.EN.value}),
        ("stage_key", "requirements", {"stage_key": StageKey.AI_INTEGRATION.value}),
    ],
)
@pytest.mark.django_db
def test_domain_language_and_stage_filters_exclude_rows(
    filter_name, filter_value, chunk_overrides
):
    project_id = uuid4()
    make_chunk(
        project_id=project_id,
        content="retrieval should be excluded",
        **chunk_overrides,
    )
    filter_data = {
        "domain": None,
        "language": None,
        "stage_key": None,
        "source_ids": None,
    }
    filter_data[filter_name] = filter_value
    filters = KnowledgeService.filters_from_request(filter_data)

    hits = KnowledgeService().search("retrieval", project_id, uuid4(), filters)

    assert hits == []


@pytest.mark.django_db
def test_search_returns_empty_for_empty_corpus():
    assert KnowledgeService().search("retrieval", uuid4(), uuid4()) == []


@pytest.mark.django_db
def test_search_returns_empty_when_query_matches_nothing():
    project_id = uuid4()
    make_chunk(project_id=project_id, content="database indexing")

    assert KnowledgeService().search("unmatched term", project_id, uuid4()) == []


@pytest.mark.django_db
def test_document_ordinal_pair_is_unique():
    project_id = uuid4()
    make_chunk(document_id="D04-PILOT-01", project_id=project_id, ordinal=4)

    with pytest.raises(IntegrityError), transaction.atomic():
        make_chunk(document_id="D04-PILOT-01", project_id=project_id, ordinal=4)


@pytest.mark.django_db
def test_link_only_chunk_keeps_citation_metadata_but_hides_content():
    project_id = uuid4()
    chunk = make_chunk(
        project_id=project_id,
        content="copied source text must not be returned",
        license_level=LicenseLevel.LINK_ONLY,
    )

    [hit] = KnowledgeService().search("copied source", project_id, uuid4())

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
