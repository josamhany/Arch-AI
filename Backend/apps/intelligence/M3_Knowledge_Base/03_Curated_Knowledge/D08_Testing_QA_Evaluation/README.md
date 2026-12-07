# D08 — Testing, QA & Evaluation

**Priority:** P0 (preserved from the workbook)  
**Scope:** Core  
**Status:** Original five-document pilot accepted as draft; two requested supplements added as drafts.

## Workbook topics

Unit/integration/API/end-to-end tests; test doubles; fixtures; test data; coverage; regression; acceptance criteria; retrieval precision/recall/MRR; faithfulness; answer relevance; robustness; evaluation datasets.

## Pilot documents

| Document | Coverage | Sources |
|---|---|---|
| [D08-PILOT-01 — pytest fixtures and parametrization](D08-PILOT-01_PYTEST_FIXTURES_AND_PARAMETRIZATION.md) | pytest 9.2.0 baseline, fixtures, scopes, parametrized tests | S16 |
| [D08-PILOT-02 — Ragas metric groups](D08-PILOT-02_RAGAS_METRIC_GROUPS.md) | Ragas 0.4.4; retrieval and generated-answer metric groups | S17 |
| [D08-PILOT-03 — BEIR retrieval benchmarks](D08-PILOT-03_BEIR_RETRIEVAL_BENCHMARKS.md) | BEIR v4, retrieval measures, limits and dataset licensing | S24 |
| [D08-PILOT-04 — MTEB embedding evaluation](D08-PILOT-04_MTEB_EMBEDDING_EVALUATION.md) | Task-specific embedding evaluation and benchmark limits | S27 |
| [D08-PILOT-05 — Evaluation layers and open decisions](D08-PILOT-05_EVALUATION_LAYERS_AND_OPEN_DECISIONS.md) | Evidence/version traceability and ArchAI-specific evaluation decisions | S16, S17, S24, S27 |
| [D08-PILOT-06 — Retrieval metric definitions and example](D08-PILOT-06_RETRIEVAL_METRIC_DEFINITIONS_AND_EXAMPLE.md) | Precision@K, Recall@K, MRR, nDCG@k, worked binary-relevance example | S17, S24 |
| [D08-PILOT-07 — Django and DRF testing layers](D08-PILOT-07_DJANGO_DRF_TESTING_LAYERS.md) | Unit/integration/API test scopes, Django test client and DRF API tools | S08, S09 |

Every draft has the required metadata, citations, and a **Common mistakes** list with a source citation on each bullet. Ragas metric labels match the versioned 0.4.4 docs. Its metric groups here are separated by what they assess, as a reporting aid. BEIR section anchors were checked against the paper's table of contents. The retrieval-metrics supplement separates classic rank metrics from Ragas Context Precision/Recall. Django 5.2 is pinned; the DRF documentation remains rolling and its package version is unpinned.

## Needs verification

ArchAI's scoring thresholds, metric subset, and CI integration remain unconfirmed. Phase 6 now preserves the original 30 questions and adds draft cases, but no evaluation has been run and no coverage claim is made. Arabic translations remain unverified.

## Collection status

Phase 5 D08: original pilot accepted as draft; requested two-document supplement is complete as draft. No tests, benchmark runs, embeddings, or application code were created. D01 has four drafts, and D06 and D09 each have three drafts.
