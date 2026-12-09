from uuid import uuid4

import pytest

from apps.contracts.dtos import RetrievalHitDTO, SearchFiltersDTO
from apps.contracts.enums import (
    KnowledgeDomain,
    KnowledgeLanguage,
    RetrievalMethod,
    StageKey,
)
from apps.contracts.ports import KnowledgePort, PortValidationError


def hit(method, cosine, keyword):
    return RetrievalHitDTO(
        "c",
        "s",
        "doc",
        "Title",
        "",
        None,
        None,
        "https://example.org",
        None,
        cosine,
        keyword,
        0.01,
        method,
    )


@pytest.mark.parametrize(
    "method,cosine,keyword",
    [
        (RetrievalMethod.KEYWORD, None, 0.2),
        (RetrievalMethod.SEMANTIC, 0.8, None),
        (RetrievalMethod.BOTH, 0.8, 0.2),
        (RetrievalMethod.KEYWORD, -0.1, 0.3),
    ],
)
def test_link_only_hit_round_trip(method, cosine, keyword):
    value = hit(method, cosine, keyword)
    assert RetrievalHitDTO.from_dict(value.to_dict()) == value
    assert value.content == ""


@pytest.mark.parametrize(
    "field,value",
    [
        ("cosine_score", -1.01),
        ("cosine_score", 1.01),
        ("cosine_score", None),
        ("keyword_score", -0.1),
        ("keyword_score", None),
        ("rrf_score", -1.0),
        ("rrf_score", None),
        ("rrf_score", float("inf")),
        ("keyword_score", float("-inf")),
        ("cosine_score", float("nan")),
        ("retriever", "bogus"),
    ],
)
def test_invalid_score_or_provenance(field, value):
    data = hit(RetrievalMethod.BOTH, 0.8, 0.2).to_dict()
    with pytest.raises((ValueError, TypeError)):
        RetrievalHitDTO.from_dict(data | {field: value})


def test_filters_round_trip_and_enum_values():
    assert [d.value for d in KnowledgeDomain] == [f"D{i:02}" for i in range(1, 10)]
    assert {v.value for v in KnowledgeLanguage} == {"ar", "en"}
    filters = SearchFiltersDTO(
        StageKey.DATABASE, KnowledgeDomain.D03, KnowledgeLanguage.AR, ["s"]
    )
    assert SearchFiltersDTO.from_dict(filters.to_dict()) == filters
    for field in ("stage_key", "domain", "language", "extra"):
        with pytest.raises(ValueError):
            SearchFiltersDTO.from_dict(filters.to_dict() | {field: "bogus"})


@pytest.mark.parametrize(
    "args",
    [
        {"query": "  "},
        {"query": None},
        {"project_id": "id"},
        {"user_id": None},
        {"filters": {}},
        {"filters": SearchFiltersDTO(domain="unknown")},
        {"filters": SearchFiltersDTO(source_ids=[3])},
        {"filters": SearchFiltersDTO(source_ids=[" "])},
        {"top_k": 0},
        {"top_k": 11},
        {"top_k": True},
        {"top_k": 1.5},
    ],
)
def test_invalid_search(service_registry, args):
    params = dict(query="question", project_id=uuid4(), user_id=uuid4())
    with pytest.raises(PortValidationError):
        service_registry.knowledge().search(**(params | args))


def test_registered_mock_search(service_registry):
    knowledge = service_registry.knowledge()
    assert isinstance(knowledge, KnowledgePort)
    args = ("question", uuid4(), uuid4())
    assert knowledge.search(*args) == []
    for limit in (1, 10):
        assert knowledge.search(*args, SearchFiltersDTO(), limit) == []
