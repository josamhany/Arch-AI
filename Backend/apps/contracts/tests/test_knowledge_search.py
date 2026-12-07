from dataclasses import replace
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


def hit(method, cosine, keyword, *, content):
    return RetrievalHitDTO(
        "c",
        "s",
        "doc",
        "Title",
        content,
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
@pytest.mark.parametrize(
    "content",
    [
        pytest.param("", id="link-only"),
        pytest.param("Permitted excerpt.", id="text-bearing"),
    ],
)
def test_hit_content_round_trip(method, cosine, keyword, content):
    value = hit(method, cosine, keyword, content=content)
    assert RetrievalHitDTO.from_dict(value.to_dict()) == value
    assert value.to_dict()["content"] == content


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
def test_constructor_rejects_invalid_score_or_provenance(field, value):
    base = hit(RetrievalMethod.BOTH, 0.8, 0.2, content="Excerpt")
    with pytest.raises(ValueError):
        replace(base, **{field: value})


@pytest.mark.parametrize(
    "field,value,error",
    [
        ("rrf_score", None, TypeError),
        ("rrf_score", "0.1", TypeError),
        ("keyword_score", "0.2", ValueError),
        ("retriever", "unknown", ValueError),
    ],
)
def test_from_dict_rejects_invalid_wire_values(field, value, error):
    data = hit(RetrievalMethod.BOTH, 0.8, 0.2, content="Excerpt").to_dict()
    with pytest.raises(error):
        RetrievalHitDTO.from_dict(data | {field: value})


@pytest.mark.parametrize(
    "kwargs",
    [
        {"domain": "unknown"},
        {"stage_key": "requirements"},
        {"language": "fr"},
        {"source_ids": "source"},
        {"source_ids": [3]},
        {"source_ids": [" "]},
    ],
)
def test_constructor_rejects_invalid_filters(kwargs):
    with pytest.raises(ValueError):
        SearchFiltersDTO(**kwargs)


def test_port_revalidates_mutable_source_ids(service_registry):
    source_ids = ["s"]
    filters = SearchFiltersDTO(source_ids=source_ids)
    source_ids.append(" ")
    with pytest.raises(PortValidationError):
        service_registry.knowledge().search("question", uuid4(), uuid4(), filters)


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
