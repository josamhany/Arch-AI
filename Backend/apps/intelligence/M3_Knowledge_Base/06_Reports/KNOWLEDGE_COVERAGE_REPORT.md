# Knowledge Coverage Report

**As of:** 2026-12-06

**Scope:** Final Phase 8 analysis of the approved nine-domain plan. No sources or curated documents were added in this phase.

## Overall inventory and interpretation

- The source catalog contains **29 source records**. A source is counted in every domain to which it is cross-listed.
- The curated corpus contains **42 draft documents** across all nine domains. A topic marked “covered” below means it has a source-linked draft; it does not mean the draft is approved as final product guidance or that ArchAI implements it.
- The catalog currently has 3 sources marked **Approved** and 26 marked **Approved with limitations**. Source limitations and review rationale are in `../01_Source_Catalog/SOURCE_QUALITY_REVIEW.md` and the master catalog.
- The evaluation package has 30 original questions, 73 additional draft questions, and 10 Arabic translations marked `unverified_translation`. Sixteen original questions still need human review; see `../04_Evaluation/PHASE_6_EVALUATION_PREPARATION_REPORT.md`.

## Domain-by-domain coverage

### D01 — Project Discovery & Requirements (P0)

**Sources (2):** S01 IREB CPRE Foundation syllabus; S02 SEBoK.

**Curated documents (4):** D01-PILOT-01 problem framing/stakeholders; D01-PILOT-02 elicitation/requirement quality; D01-PILOT-03 validation/acceptance; D01-PILOT-04 scope/prioritization/change.

- **Covered in drafts:** framing a need, identifying stakeholders, eliciting and expressing requirements, basic validation, acceptance, prioritization, and change traceability.
- **Partially covered:** personas/use cases, assumptions/constraints/risks, and acceptance criteria are introductory; examples are not tailored to ArchAI’s AI Tech Lead scenarios.
- **Missing:** a deeper source-grounded treatment of measurable non-functional requirements, workload/latency thresholds, and complete requirements examples for an AI customer-support or project-mentoring product.

### D02 — Software Architecture & Design (P0)

**Sources (3):** S03 AWS Architecture/Well-Architected; S04 Microsoft Azure Architecture Center; S05 SEI architecture resources.

**Curated documents (5):** D02-PILOT-01 drivers/quality attributes; D02-PILOT-02 architecture styles; D02-PILOT-03 boundaries/dependencies; D02-PILOT-04 quality trade-offs; D02-PILOT-05 decisions/evolution.

- **Covered in drafts:** architecture drivers, quality attributes, comparing styles, boundaries, dependency reasoning, trade-offs, and recording/evolving decisions.
- **Partially covered:** modular-monolith trade-offs, coupling/cohesion, and operational characteristics are discussed at a framing level. The sources include vendor architecture guidance; SEI is a neutral counterweight but the set remains small.
- **Missing:** a fuller neutral treatment of ADR fields and examples, measurable quality scenarios, and ArchAI-specific validation of team size, operational capacity, and service boundaries.

### D03 — Data & Database Engineering (P0)

**Sources (2):** S06 PostgreSQL documentation; S07 pgvector official repository/README.

**Curated documents (5):** D03-PILOT-01 relational tables/keys/constraints; D03-PILOT-02 transactions/concurrency; D03-PILOT-03 indexes/query plans; D03-PILOT-04 JSONB/vector data; D03-PILOT-05 backups/migrations/lifecycle.

- **Covered in drafts:** PostgreSQL tables and constraints, transactions, indexes and plans, JSONB, vector extension concepts, migrations, and backup/lifecycle distinctions.
- **Partially covered:** query tuning and extension operation are introductory and depend on version and deployment context. The PostgreSQL 15 manual is the agreed baseline for a project requiring 15+, but the exact server major remains unconfirmed.
- **Missing:** relational-versus-document database trade-offs, a complete normalization method, deeper backup/restore operations, and verified ArchAI extension installation privileges, version, and migration ownership.

### D04 — AI/ML Product Integration & RAG (P0)

**Sources (12):** S07 pgvector; S15 OWASP LLM Top 10:2026; S17 Ragas; S21 RAG survey; S22 foundational RAG paper; S23 NIST Generative AI Profile; S24 BEIR; S25 semantic chunking study; S26 LlamaIndex node-parser docs; S27 MTEB; S28 Sentence Transformers; S29 Azure AI Search hybrid/RRF docs.

**Curated documents (5):** D04-PILOT-01 RAG basics; D04-PILOT-02 chunking; D04-PILOT-03 embeddings; D04-PILOT-04 hybrid retrieval; D04-PILOT-05 citations/grounding.

- **Covered in drafts:** RAG purpose/pipeline, chunking concepts and trade-offs, embedding role and traceability, hybrid retrieval/RRF, and evidence/citation grounding.
- **Partially covered:** metadata, reranking/filtering, context assembly, evaluation, privacy, latency/cost, prompt/version handling, and fallback behavior are surfaced but not developed into a project-ready design.
- **Missing:** ingestion and mixed-file extraction, end-to-end provenance/citation verification, access-aware metadata and tenant isolation, provider-neutral operational integration, and approved abstention/quality thresholds. Haystack D04-4 remains held pending page/version/license verification.

### D05 — Backend Engineering & API Design (P0)

**Sources (4):** S08 Django; S09 Django REST Framework; S10 MDN Web Docs; S13 OWASP API Security Top 10.

**Curated documents (5):** D05-PILOT-01 Django models/migrations; D05-PILOT-02 HTTP semantics; D05-PILOT-03 serialization/validation/errors; D05-PILOT-04 authentication/authorization/CSRF/API security; D05-PILOT-05 pagination/filtering/versioning.

- **Covered in drafts:** Django models and migrations, HTTP method/status semantics, serializers and validation, error handling, authentication versus authorization, CSRF, pagination, filtering, and versioning.
- **Partially covered:** resource modeling, idempotency/retries, and mapping generic OWASP risks onto actual ArchAI endpoints require project-specific review.
- **Missing:** background jobs, caching, rate/abuse controls, and full verification against the current shared API contracts and DTOs.

### D06 — Frontend & User Experience (P1)

**Sources (2):** S10 MDN Web Docs; S11 WCAG 2.2.

**Curated documents (3):** D06-PILOT-01 accessible forms/labels; D06-PILOT-02 validation errors/status messages; D06-PILOT-03 asynchronous UI/Fetch failures.

- **Covered in drafts:** form labels and instructions, keyboard operability, textual error identification, correction suggestions, accessible status announcements, and Fetch response/cancellation distinctions.
- **Partially covered:** the UI-state checklist is an explicitly labeled inference. Focus visibility, responsive layouts, form flows, and assistive-technology behavior in actual templates remain unverified.
- **Missing:** broader user flows, information architecture, usability methods, CSS/JavaScript organization, and an implementation-level accessibility review of ArchAI’s Django Templates and Vanilla JavaScript.

### D07 — Security, Privacy & Responsible AI (P0)

**Sources (6):** S11 WCAG 2.2; S12 OWASP Top 10:2025; S13 OWASP API Security Top 10; S14 OWASP ASVS 5.0.0; S15 OWASP LLM Top 10:2026; S23 NIST Generative AI Profile.

**Curated documents (5):** D07-PILOT-01 threat modeling/verification; D07-PILOT-02 API authorization/data boundaries; D07-PILOT-03 prompt injection/RAG security; D07-PILOT-04 input/secrets/data/logging; D07-PILOT-05 dependencies/resource limits/failure handling.

- **Covered in drafts:** threat modeling, object/action authorization, untrusted retrieved content and prompt injection, input handling, secrets/logging, supply-chain risk, resource limits, and safe failures.
- **Partially covered:** control verification is generic and requires mapping to the actual application, storage paths, APIs, and RAG flow.
- **Missing:** verified learner/project-file isolation, deletion and lifecycle enforcement, implemented upload controls, and a project-specific security/privacy control assessment.

### D08 — Testing, QA & Evaluation (P0)

**Sources (6):** S08 Django; S09 Django REST Framework; S16 pytest; S17 Ragas; S24 BEIR; S27 MTEB.

**Curated documents (7):** D08-PILOT-01 pytest fixtures/parametrization; D08-PILOT-02 Ragas metrics; D08-PILOT-03 BEIR; D08-PILOT-04 MTEB; D08-PILOT-05 evaluation layers/open decisions; D08-PILOT-06 retrieval metrics/example; D08-PILOT-07 Django/DRF testing layers.

- **Covered in drafts:** unit/integration/API testing tools, pytest fixtures/parametrization, retrieval measures (Precision@K, Recall@K, MRR, nDCG@k), Ragas retrieval/generation metric groups, and benchmark scope/limitations.
- **Partially covered:** test doubles, test data, coverage and regression strategy are discussed but not converted into an ArchAI execution protocol. The 103 English cases remain draft and 16 original questions need human review.
- **Missing:** approved acceptance thresholds, actual evaluation runs, CI integration, a stable labeled regression protocol, and verified Arabic/multilingual retrieval and generation evaluation. The 10 Arabic translations remain unverified.

### D09 — DevOps, Cloud & Operations (P1)

**Sources (3):** S18 Docker; S19 GitHub Actions; S20 Kubernetes.

**Curated documents (3):** D09-PILOT-01 Compose services/configuration; D09-PILOT-02 Actions workflows/test jobs; D09-PILOT-03 Actions security/CI gates.

- **Covered in drafts:** Compose service/configuration concepts, environment-variable distinctions, health-aware startup, workflow/job/step basics, example Python test workflow, token permissions, secret handling, and action pinning.
- **Partially covered:** ArchAI’s CI pipeline is not specified; team approval is required for mandatory checks and branch protections. Kubernetes is only a cataloged source and is not curated.
- **Missing:** chosen deployment target/path, production topology, observability/logs/metrics/tracing, backup/restore/rollback, scaling/cost, and project-specific operational runbooks.

## Remaining collection work ranked by priority

The following are recommendations for later approval only; no candidate source was added in Phase 8.

| Rank | Domain / priority | Recommended collection or resolution | Why it remains |
|---:|---|---|---|
| 1 | D04 / P0 | Seek authoritative, provider-neutral ingestion/extraction, provenance, access-aware metadata, and end-to-end RAG evaluation references; resolve Haystack hold only after its version/license is verified. | Core Intelligence Layer has the largest gap between the five drafts and the planned integration surface. |
| 2 | D07 / P0 | Collect/curate only after mapping authoritative file-storage and access-control guidance to verified ArchAI behavior. | Cross-project document isolation and deletion are safety-critical and currently unverified. |
| 3 | D08 / P0 | Propose authoritative Arabic/multilingual retrieval and generation evaluation references; separately agree on labels, thresholds, regression policy, and CI. | Current Arabic translations are unverified and no evaluation has run. |
| 4 | D03 / P0 | Confirm the PostgreSQL server major and permissions; then consider a neutral relational-modeling source for normalization and relational/document trade-offs. | Version and extension deployment details affect correct guidance. |
| 5 | D02 / P0 | Consider a neutral architecture/ADR reference and fuller examples for quality scenarios and decision records. | Existing source set is small and includes vendor-specific guidance. |
| 6 | D05 / P0 | Consider official/recognized references for background jobs, caching, and API rate/abuse controls; reconcile with shared contracts. | These workbook topics are not represented by the five drafts. |
| 7 | D01 / P0 | Consider a source for measurable requirements and richer use-case/persona examples if the team wants those outcomes in scoring. | Current drafts are foundational and do not support the full original NFR examples. |
| 8 | D09 / P1 | After selecting a deployment target, propose authoritative deployment, observability, backup, and recovery sources. | The three pilot documents cover local Compose and CI security, not operations. |
| 9 | D06 / P1 | Consider official accessibility/usability references for focus visibility, responsive behavior, and practical assistive-technology review. | The pilot is limited to forms, errors, and asynchronous status behavior. |

All proposed collection requires separate approval. Existing open team decisions are tracked in `../00_Project_Context/PENDING_TEAM_DECISIONS.md`.
