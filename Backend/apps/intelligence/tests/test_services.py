"""M3 retrieval, ingestion, evidence, and extraction service tests."""

from types import SimpleNamespace
from uuid import uuid4

import pytest
from django.utils import timezone

from apps.contracts.dtos import (
    ArtifactDTO,
    CompetencyDTO,
    DecisionDTO,
    DecisionOptionDTO,
    SearchFiltersDTO,
    SourceRefDTO,
    StageDTO,
)
from apps.contracts.enums import (
    ArtifactFormat,
    ArtifactStatus,
    ArtifactType,
    CompetencyArea,
    DecisionStatus,
    KnowledgeDomain,
    KnowledgeLanguage,
    StageKey,
    StageStatus,
)
from apps.contracts.ports import PortUnavailable, PortValidationError
from apps.intelligence.models import (
    KnowledgeChunk,
    KnowledgeDocument,
    KnowledgeSource,
    LicenseLevel,
)
from apps.intelligence.services import (
    KnowledgeService,
    _document_embeddings,
    _license_level,
    _local_embedding,
)

pytestmark = pytest.mark.django_db


def _chunk():
    source = KnowledgeSource.objects.create(
        source_id="S01",
        title="Retrieval source",
        url="https://example.test/retrieval",
        version="v1",
    )
    document = KnowledgeDocument.objects.create(
        document_id="D04-TEST-01",
        domain_id="D04",
        title="Retrieval and citations",
        language="en",
        review_status="draft",
        corpus_path="D04/test.md",
        source_ids=["S01"],
        content_sha256="a" * 64,
    )
    return KnowledgeChunk.objects.create(
        document=document,
        chunk_index=0,
        section="Retrieval > Citations",
        content="Hybrid retrieval combines semantic retrieval and keyword search.",
        source=source,
        embedding=_local_embedding(
            "hybrid retrieval combines semantic retrieval and keyword search"
        ),
    )


def test_search_returns_citations_and_all_available_scores(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    chunk = _chunk()
    project_id, user_id = uuid4(), uuid4()

    hits = KnowledgeService().search(
        "hybrid retrieval keyword search",
        project_id,
        user_id,
        SearchFiltersDTO(
            domain=KnowledgeDomain.D04,
            language=KnowledgeLanguage.EN,
            source_ids=["S01"],
        ),
    )

    assert len(hits) == 1
    hit = hits[0]
    assert hit.chunk_id == str(chunk.pk)
    assert hit.source_id == "S01"
    assert hit.title == "Retrieval and citations"
    assert hit.section == "Retrieval > Citations"
    assert hit.url == "https://example.test/retrieval"
    assert hit.version == "v1"
    assert hit.cosine_score is not None
    assert hit.keyword_score is not None
    assert hit.rrf_score > 0
    assert hit.retriever.value == "both"
    assert type(hit).from_dict(hit.to_dict()) == hit


def test_search_hides_link_only_content_but_keeps_citation(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    chunk = _chunk()
    chunk.source.license_level = LicenseLevel.LINK_ONLY
    chunk.source.save(update_fields=["license_level"])

    hits = KnowledgeService().search(
        "hybrid retrieval keyword search",
        uuid4(),
        uuid4(),
    )

    assert len(hits) == 1
    hit = hits[0]
    assert hit.content == ""
    assert hit.source_id == chunk.source_id
    assert hit.document_id == chunk.document_id
    assert hit.title == chunk.document.title
    assert hit.url == chunk.source.url
    assert hit.version == chunk.source.version
    assert hit.section == chunk.section
    assert hit.page == chunk.page


def test_search_returns_content_for_reusable_source(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    chunk = _chunk()
    chunk.source.license_level = LicenseLevel.REUSABLE
    chunk.source.save(update_fields=["license_level"])

    hits = KnowledgeService().search(
        "hybrid retrieval keyword search",
        uuid4(),
        uuid4(),
    )

    assert len(hits) == 1
    assert hits[0].content == chunk.content


@pytest.mark.parametrize(
    ("status", "expected"),
    [
        ("reusable", LicenseLevel.REUSABLE),
        (" ReUsAbLe ", LicenseLevel.REUSABLE),
        ("cleared_for_reuse", LicenseLevel.REUSABLE),
        ("limitations_recorded", LicenseLevel.LINK_ONLY),
        ("needs_review", LicenseLevel.LINK_ONLY),
        (None, LicenseLevel.LINK_ONLY),
    ],
)
def test_license_level_uses_only_explicit_status(status, expected):
    assert _license_level(status) == expected


def test_search_empty_corpus_and_unsupported_stage_filter(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    service = KnowledgeService()
    assert service.search("empty corpus", uuid4(), uuid4()) == []
    with pytest.raises(PortValidationError, match="Stage filtering"):
        service.search(
            "query",
            uuid4(),
            uuid4(),
            SearchFiltersDTO(stage_key=StageKey.DATABASE),
        )


def test_search_surfaces_embedding_outage(monkeypatch):
    _chunk()

    def fail_embedding(*args, **kwargs):
        raise PortUnavailable("embedding provider returned HTTP 504")

    monkeypatch.setattr(
        "apps.intelligence.services._embedding",
        fail_embedding,
    )

    with pytest.raises(PortUnavailable, match="HTTP 504"):
        KnowledgeService().search("retrieval", uuid4(), uuid4())


def test_search_rejects_mixed_embedding_dimensions(monkeypatch):
    _chunk()
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setattr(
        "apps.intelligence.services._embedding",
        lambda *args, **kwargs: [0.1, 0.2, 0.3],
    )

    with pytest.raises(PortUnavailable, match="re-ingest the corpus"):
        KnowledgeService().search("retrieval", uuid4(), uuid4())


def test_sources_are_resolved_from_m3_owned_association():
    service = KnowledgeService()
    _chunk()
    project_id, message_id = uuid4(), uuid4()

    service.record_message_sources(project_id, message_id, ["S01"])

    assert service.get_sources_for_message(project_id, message_id) == [
        SourceRefDTO(
            "S01",
            "Retrieval source",
            "https://example.test/retrieval",
            "v1",
        )
    ]
    assert service.get_sources_for_message(uuid4(), message_id) == []


def test_ingest_knowledge_verifies_manifest_and_loads_curated_documents(
    monkeypatch,
):
    monkeypatch.setenv("GEMINI_API_KEY", "")

    document_count, chunk_count = KnowledgeService().ingest_corpus()

    assert document_count == 42
    assert chunk_count > document_count
    assert KnowledgeDocument.objects.count() == document_count
    assert KnowledgeChunk.objects.count() == chunk_count
    assert KnowledgeChunk.objects.filter(document__domain_id="D04").exists()
    sources = {
        source.source_id: source.license_level
        for source in KnowledgeSource.objects.all()
    }
    assert len(sources) == 29
    assert set(sources.values()) == {LicenseLevel.LINK_ONLY}


def test_document_embeddings_retries_after_provider_rate_limit(monkeypatch):
    from google import genai

    monkeypatch.setenv("GEMINI_API_KEY", "test-only")
    delays = []

    class RateLimitError(Exception):
        code = 429
        details = {
            "error": {
                "details": [
                    {
                        "@type": "type.googleapis.com/google.rpc.RetryInfo",
                        "retryDelay": "17.5s",
                    }
                ]
            }
        }

    class FakeClient:
        def __init__(self):
            self.models = self
            self.calls = 0

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def embed_content(self, **kwargs):
            self.calls += 1
            if self.calls == 1:
                raise RateLimitError
            return SimpleNamespace(embeddings=[SimpleNamespace(values=[0.1, 0.2])])

    client = FakeClient()
    monkeypatch.setattr(genai, "Client", lambda **kwargs: client)
    monkeypatch.setattr("apps.intelligence.services.time.sleep", delays.append)

    assert _document_embeddings(["first chunk"]) == [[0.1, 0.2]]
    assert client.calls == 2
    assert delays == [17.5]


def test_competency_uses_decision_stage_and_artifact_evidence(monkeypatch):
    from apps.contracts.registry import registry

    now = timezone.now()
    user_id, project_id = uuid4(), uuid4()
    decision_id = uuid4()
    option = DecisionOptionDTO("focused", "Keep scope focused", [], [])
    decision = DecisionDTO(
        decision_id,
        project_id,
        StageKey.ARCHITECTURE,
        "Which design?",
        [option],
        DecisionStatus.APPROVED,
        "focused",
        "This works because it supports the project.",
        "Approved",
        2,
        now,
        now,
    )
    stages = [
        StageDTO(
            key,
            key.value,
            index,
            (
                StageStatus.COMPLETED
                if key == StageKey.ARCHITECTURE
                else StageStatus.LOCKED
            ),
            "",
            [],
            [],
            now if key == StageKey.ARCHITECTURE else None,
        )
        for index, key in enumerate(StageKey, start=1)
    ]
    artifact = ArtifactDTO(
        uuid4(),
        project_id,
        ArtifactType.ARCHITECTURE_DIAGRAM,
        "Architecture",
        1,
        ArtifactStatus.APPROVED,
        ArtifactFormat.MERMAID,
        "flowchart TD",
        StageKey.ARCHITECTURE,
        [decision_id],
        now,
        now,
    )

    class MentorEvidence:
        def get_stage_map(self, project_id):
            return stages

        def list_decisions(self, project_id, stage_key):
            return [decision]

    class EngineeringEvidence:
        def list_artifacts(self, project_id, stage_key):
            return [artifact]

    monkeypatch.setattr(registry, "mentor", lambda: MentorEvidence())
    monkeypatch.setattr(registry, "engineering", lambda: EngineeringEvidence())

    scores = KnowledgeService().get_competency(user_id, project_id)

    architecture = next(
        score for score in scores if score.area == CompetencyArea.ARCHITECTURE
    )
    assert isinstance(architecture, CompetencyDTO)
    assert architecture.score == 85
    assert architecture.evidence_count == 4
    assert all(
        score.score == 0
        for score in scores
        if score.area != CompetencyArea.ARCHITECTURE
    )
