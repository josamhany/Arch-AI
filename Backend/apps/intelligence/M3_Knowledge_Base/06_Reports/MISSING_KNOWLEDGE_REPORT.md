# Missing Knowledge Report

**As of:** 2026-12-06
**Purpose:** Record remaining research, curation, and project-verification gaps after the nine-domain coverage analysis. This report proposes later work; it does not authorize or perform new collection.

## Domain inventory and principal gaps

Source IDs and document IDs below are the current mappings in `MASTER_SOURCE_CATALOG.csv` and `05_Metadata/documents.json`. Counts include cross-listed sources. All 42 curated documents remain drafts.

| Domain | Priority | Sources (count) | Curated docs (count) | Highest-priority gap |
|---|---|---|---|---|
| D01 — Project Discovery & Requirements | P0 | S01, S02 (2) | D01-PILOT-01–04 (4) | Measurable NFR examples and deeper use-case/persona coverage. |
| D02 — Software Architecture & Design | P0 | S03–S05 (3) | D02-PILOT-01–05 (5) | Neutral ADR/quality-scenario detail and ArchAI capacity evidence. |
| D03 — Data & Database Engineering | P0 | S06, S07 (2) | D03-PILOT-01–05 (5) | PostgreSQL version/extension state, normalization and relational/document trade-offs. |
| D04 — AI/ML Product Integration & RAG | P0 | S07, S15, S17, S21–S29 (12) | D04-PILOT-01–05 (5) | Ingestion, extraction, access-aware metadata, end-to-end grounding and operational integration. |
| D05 — Backend Engineering & API Design | P0 | S08–S10, S13 (4) | D05-PILOT-01–05 (5) | Background jobs, caching, rate/abuse controls, and contract-to-implementation verification. |
| D06 — Frontend & User Experience | P1 | S10, S11 (2) | D06-PILOT-01–03 (3) | Actual template accessibility, focus/responsive behavior, user flows and assistive-technology review. |
| D07 — Security, Privacy & Responsible AI | P0 | S11–S15, S23 (6) | D07-PILOT-01–05 (5) | Verified project-file isolation, deletion lifecycle, upload controls and project-specific control assessment. |
| D08 — Testing, QA & Evaluation | P0 | S08, S09, S16, S17, S24, S27 (6) | D08-PILOT-01–07 (7) | Arabic/multilingual evaluation, thresholds, regression protocol, and CI execution. |
| D09 — DevOps, Cloud & Operations | P1 | S18–S20 (3) | D09-PILOT-01–03 (3) | Deployment target, observability, backup/recovery, rollback, scaling and costs. |

Full source titles, current versions, licensing, and limitations are in `../01_Source_Catalog/MASTER_SOURCE_CATALOG.csv` and `SOURCE_QUALITY_REVIEW.md`. Document titles and provenance are in `../05_Metadata/documents.json` and each domain README.

## Ranked remaining work

This ranking puts P0 work before P1, then orders within each priority by current product risk and size of the evidence gap.

1. **D04 (P0) — RAG ingestion and trustworthy retrieval.** Later propose authoritative sources for mixed-file extraction, provenance/access metadata, citation verification, and provider-neutral integration/evaluation. Resolve the Haystack hold only after page/version/license verification. Do not choose architecture or model as part of source work.
2. **D07 (P0) — Project data isolation and lifecycle.** Verify implemented file ownership/access controls, retrieval filters, deletion, and upload scanning; collect additional guidance only if this requires new sources.
3. **D08 (P0) — Evaluation readiness.** Propose Arabic/multilingual evaluation references, and obtain team decisions for labeled judgments, thresholds, regression policy, and CI integration. Keep the Arabic subset marked unverified until reviewed by a fluent human.
4. **D03 (P0) — Database decisions and fundamentals.** Obtain the exact server major and extension permissions; then assess whether new neutral sources are needed for normalization and relational/document trade-offs.
5. **D02 (P0) — Architecture reasoning.** Consider a neutral source and examples for ADR fields and measurable quality scenarios; validate assumptions about team capacity and the actual service boundaries.
6. **D05 (P0) — Backend topics not yet curated.** Consider approved references for background jobs, caching, and API rate/abuse controls; verify all guidance against current shared contracts.
7. **D01 (P0) — Requirements depth.** Consider sources and examples for measurable non-functional requirements, personas/use cases, and AI-product acceptance criteria if required by the learning outcomes.
8. **D09 (P1) — Operations path.** After the deployment target is chosen, propose sources for production configuration, observability, backups, recovery, rollback, scaling, and cost management.
9. **D06 (P1) — Broader UX and accessibility.** Consider official sources for focus visibility, responsive behavior, usability, and assistive-technology testing; inspect ArchAI templates before making conformance claims.

## Evaluation and decision blockers

- Sixteen of the original 30 evaluation questions remain flagged for human review. The detailed per-question dependencies are listed in `../04_Evaluation/PHASE_6_EVALUATION_PREPARATION_REPORT.md`.
- Q22 is partially supported; exact ArchAI UI states, permission behavior, timeout/retry policy, and transitions need product review. Q23 is supported by the D06 pilot drafts. Q30 is partially supported; the team must define mandatory CI checks and branch/approval policy.
- Q14, Q15, and Q17 depend on D04 trade-off, metadata/access, and abstention decisions. Q18 and Q25 depend on verified project-file isolation. Q11 depends on PostgreSQL/pgvector deployment facts. Q29 depends on a stable evaluation/regression protocol.
- DEC-01 through DEC-10 remain pending as listed in `../00_Project_Context/PENDING_TEAM_DECISIONS.md`. They include KnowledgePort, extraction handoff, database permissions, shared contracts, embedding/vector dimensions, access ownership, citation behavior, licensing, and MVP coverage.
- Source collection is not complete for the gaps above. New source proposals require separate approval. Haystack D04-4 remains on hold pending canonical page, version, and documentation-license verification.

## Scope boundary

Phase 8 added no sources, downloads, or curated knowledge documents. The repository has no generated chunks or embeddings, no selected embedding model, and no application-code changes. Arabic/multilingual evaluation remains a documented gap; the 10 Arabic questions are unverified translations, not evidence of language coverage.
