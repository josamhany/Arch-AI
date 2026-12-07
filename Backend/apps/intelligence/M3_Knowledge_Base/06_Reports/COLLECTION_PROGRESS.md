# Collection Progress

| Phase | Status | Evidence |
|---|---|---|
| 1 — Repository and workbook inspection | Complete | PHASE_1_INSPECTION_REPORT.md |
| 2 — Knowledge architecture | Complete | PHASE_2_ARCHITECTURE_REPORT.md |
| 3 — Source collection | Complete; 9 approved supplemental sources collected as web-only notes | SOURCE_COLLECTION_REPORT.md |
| 4 — Source quality review | Complete; S06/S15 decisions updated and S21–S29 reviewed on the same eight criteria | SOURCE_QUALITY_REPORT.md and 01_Source_Catalog/SOURCE_QUALITY_REVIEW.md |
| 5 — Curated knowledge (one P0 domain at a time) | D04 pilot approved; D01–D09 have 42 curated drafts, including three each for D06 and D09 | Domain indexes, pilot documents, and source catalog links |
| 6 — Evaluation preparation | Complete as draft; 30 original cases preserved, 73 additions, 10 Arabic translations marked unverified | 04_Evaluation/PHASE_6_EVALUATION_PREPARATION_REPORT.md |
| 7 — Metadata preparation | Complete as draft; source, document, domain, chunk schema and manifest files created | 05_Metadata/*.json |
| 8 — Coverage analysis | Complete as draft | KNOWLEDGE_COVERAGE_REPORT.md; MISSING_KNOWLEDGE_REPORT.md |
| 9 — Final handoff | Complete as draft | 00_Project_Context/FINAL_HANDOFF.md |

## Current counts (2026-12-07)

- Original workbook sources reviewed: 20
- Supplemental approved sources reviewed and collected: 9 (S21–S29)
- Total source catalog records / research notes: 29 (26 web-only notes; 3 original files from 2 records retained)
- Original source files downloaded: 3 (S07: README + LICENSE; S14: ASVS PDF)
- Catalog quality status: Approved 3; Approved with limitations 26; Needs review 0; Rejected 0; Unavailable 0
- Domain indexes: 9 (P0: 7; P1: 2)
- Curated technical knowledge documents: 42 total (D01: 4; D02: 5; D03: 5; D04: 5; D05: 5; D06: 3; D07: 5; D08: 7; D09: 3; all maintained as drafts)
- Evaluation dataset: 30 original workbook cases (Q01–Q30) preserved, 73 added draft cases (Q031–Q103) grounded in curated docs, and 10 unverified Arabic translations. Sixteen original cases need human review; see the Phase 6 report. No evaluation was run.
- Ingestion metadata records: 0; source/document/domain metadata and a draft chunk schema exist, but no chunk records or embeddings were created.
- D06 and D09 have three Phase 5 pilot drafts each; broader coverage remains limited.

## 2026-12-05 — D08 supplement and D01 pilot

- Added D08-PILOT-06 with definitions and a worked example for Precision@K, Recall@K, MRR, and nDCG@k using only existing sources S17 and S24. Added D08-PILOT-07 on Django/DRF testing scopes and test clients using only S08 and S09.
- Created four D01 drafts using only S01 (IREB) and S02 (SEBoK). The syllabus is link/cite only; SEBoK's mixed item licensing is preserved in each metadata note, and no passages or figures were reproduced.
- Added Arabic/multilingual evaluation to the missing-knowledge report without adding sources. Updated domain/global indexes and catalog paths. No embeddings, evaluation questions, tests, benchmarks, or application code were created.
- D08 and D01 are complete within this turn's scope as drafts. D06, D09, and Phase 6 remain unstarted.

## Follow-up flags

- S02: Resolved; v2.15 is the official current online edition; 25/30 Nov release-date inconsistency noted; v2.14 is previous; item licensing recorded.
- S06: PostgreSQL 15 manual (currently 15.20) is Approved with limitations because the project requires 15+; exact ArchAI server major is unconfirmed and the catalog should be updated after team confirmation.
- S15: OWASP LLM Top 10 2026 is now the catalog edition; 2025 is recorded as the previous edition.

## 2026-12-03 follow-up

- Created `D04_ADDITIONAL_SOURCE_PROPOSAL.md` with four D04 candidates and one D04/D08 candidate, each evaluated against the eight approved criteria. No source was added to the catalog or collected.
- No additional D01 or D03 candidates proposed; existing coverage was judged sufficient absent a specific gap. BEIR is the proposed D08 cross-list.
- At the time of this source-collection update, Phase 5 had not started; the current D04 pilot status is recorded below.

## 2026-12-04 approved supplement

- Added web-only research notes and eight-criteria reviews for S21 (D04-1 RAG survey), S22 (D04-2 foundational RAG paper), S23 (D04-3 NIST AI 600-1), and S24 (D04/D08-1 BEIR).
- No originals, PDFs, code, or datasets were downloaded; all source notes are link/cite only.
- Haystack D04-4 remains on hold: current Pipelines and Advanced RAG Agent pages are verified, but the specific page is not version-pinned and no documentation content license was verified. The repository's license configuration excludes `docs` and `docs-website`.
- At proposal time, `D04_CHUNKING_EMBEDDINGS_HYBRID_PROPOSAL.md` contained five candidates. Subsequent approval and collection are recorded below as S25–S29.
- At the time of this source-collection update, Phase 5 had not started; the current D04 pilot status is recorded below.


## Phase 5 — D04 pilot (2026-12-04)

- Created five original-worded draft documents in `03_Curated_Knowledge/D04_AI_ML_RAG/`: RAG basics, chunking, embeddings, hybrid retrieval, and citations/grounding.
- Every draft includes doc_id, domain, source IDs and versions, access dates, license notes, `review_status: draft`, inline source citations, and common mistakes. Unresolved ArchAI-specific decisions are marked **needs verification**.
- Added curated document IDs/paths to the source catalog for the twelve cited D04 source records. Updated the D04 domain README, source changelog, and this progress report.
- No embeddings, evaluation questions, or application code were created. At that point Phase 5 was limited to the D04 pilot; subsequent domain work is recorded in the dated entries below.

## 2026-12-04 approved P01–P05 collection

- Added S25 (semantic chunking paper), S26 (LlamaIndex parsers), S27 (MTEB), S28 (Sentence Transformers), and S29 (Azure AI Search hybrid/RRF) to D04.
- All five have access dates, canonical source links, license/reuse notes, and eight-criteria dispositions. All are Approved with limitations. No originals, code, datasets, or models were downloaded.
- P01–P05 proposal is now resolved as collected; Haystack D04-4 remains held pending page/version/docs-license verification.
- At this point: 29 source records; 3 Approved, 26 Approved with limitations, 0 Needs review. D04 has 12 catalog records and five approved pilot documents; later domain dispositions are recorded below.


## Phase 5 — D02 pilot (2026-12-05)

- Created five original-worded D02 drafts: architecture drivers/quality attributes; architecture styles; boundaries/dependencies; quality trade-offs; and decisions/evolution.
- Each draft has the required metadata header, inline citations, source versions, access dates, license notes, common mistakes, and explicit **needs verification** items.
- Added curated IDs and paths to S03–S05 in the source catalog; updated the D02 domain index, changelog, global README, and this report.
- No other domain files were modified during the D02 pilot. No embeddings, evaluation questions, or application code were created. D02 was accepted as draft; D03 was next by priority at that point.

## Phase 5 — D03 pilot (2026-12-05)

- Created five original-worded drafts: relational modeling; transactions/concurrency; indexes/query plans; JSONB/vector data; backups/migrations/data lifecycle.
- Each draft has the required metadata header, inline citations to approved sources S06 and/or S07, source versions, access date, license note, `review_status: draft`, common mistakes, and explicit **needs verification** markers for unsupported or project-specific claims.
- Added curated document IDs/paths to S06 and S07 in the source catalog; updated the D03 domain README, changelog, global README, and this report. S07's existing D04 links were preserved.
- Scope was limited to D02 corrections and D03 documentation/catalog/progress changes. No embeddings, evaluation questions, or application code were created. D05 is next by collection priority and has not started.

## Phase 5 — D05 pilot (2026-12-05)

- Created five original-worded drafts: Django models/migrations; HTTP/API semantics; serialization/validation/errors; authentication/authorization/CSRF/API security; pagination/filtering/versioning.
- Every draft has the required metadata header, verified section-level citations to S08–S10 and cross-listed S13 where applicable, source versions, access date, license note, `review_status: draft`, common mistakes, and explicit **needs verification** items.
- Added curated IDs and paths to S08, S09, S10, and S13 in the source catalog; updated the D05 domain README, changelog, global README, and this report. D05-PILOT-01 documents Django 5.2 schema and data migration coverage, closing the Django-specific migration knowledge gap while leaving ArchAI deployment policy open.
- Also fixed the two requested D03 citation issues. No embeddings, evaluation questions, or application code were created. D07 is next by priority and has not started.
## Phase 5 — D07 pilot (2026-12-05)

- Created five original-worded D07 drafts using only approved sources S12–S15: threat modeling/verification; API authorization/data boundaries; prompt injection and RAG security; input/data/logging controls; supply chain/resource limits/exception handling.
- Every draft has doc_id, domain, source IDs and versions, access date, license note, `review_status: draft`, citations, common mistakes, and explicit **needs verification** items. Web references link to the checked official OWASP risk-entry pages; ASVS references cite exact PDF pages from the preserved v5.0.0 file.
- Prioritized S15 prompt injection and RAG security, with an explicit link to D04. ArchAI-specific isolation of project files and retrieved content is marked as needing verification.
- Updated the D07 index, catalog links, changelog, global README, and this progress report. No new sources or downloads, embeddings, evaluation questions, or application code were created. The D07 pilot awaits review; D08 has not started.

## Phase 5 — D08 pilot (2026-12-05)

- Created five original-worded D08 drafts using only approved sources S16, S17, S24, and S27: pytest fixtures/parametrization; Ragas metrics; BEIR retrieval benchmarks; MTEB embedding evaluation; and evaluation layers/open decisions.
- Version baselines are pinned in the drafts: pytest 9.2.0 and Ragas 0.4.4. Ragas metric labels preserve the versioned docs' exact names and separate retrieval-focused measures from answer-generation measures for reporting. BEIR section anchors were verified against the paper contents; remaining citations use direct source pages.
- Each Common mistakes bullet has a citation. The 30 evaluation questions are not in the repository; no question coverage is claimed. ArchAI dataset, thresholds, and CI integration are explicitly marked **needs verification**.
- Added D08 curated IDs/paths to S16, S17, S24, and S27; cross-listed S27 under D08 while preserving D04 mappings. Updated the D08 index, source notes/catalog, changelog, global README, and progress report.
- No new sources/downloads, generated evaluation questions, executed benchmarks, embeddings, or application code were created. At D08 completion, D01 already had four drafts; D06 and D09 had not yet started. Their later pilot work is recorded in the 2026-12-06 entry below.



## Phase 6 — Evaluation and metadata preparation (2026-12-05)

- Preserved Q01–Q30 IDs, original wording and original answer/source proposals. Reviewed answer points use only current curated support; 16 unsupported or partly supported originals are marked `needs human review` with a missing domain/evidence note.
- Expanded to 103 English draft cases (30 original + 73 additions) grounded only in existing curated docs; added 10 linked Arabic translations marked unverified.
- Created draft metadata for 29 sources and 36 documents at initial Phase 6 preparation; the current metadata has 42 documents after six D06/D09 drafts were added. D06/D09 status is recorded in the 2026-12-06 addendum below.
- No new sources, benchmarks, embeddings, model selection, or application code.


## Phase 5 D06/D09 pilot + Phase 6 overlay update (2026-12-06)

- Added three D06 and three D09 drafts, each with the requested metadata header and citations on all Common mistakes bullets. Official WCAG/MDN/Docker/GitHub pages were verified.
- Preserved P1 priorities. Updated domain indexes, catalog mappings/access dates, source/document/domain metadata and Phase 6 reports. No sources were added.
- Updated Q22/Q23/Q30 overlays without changing original fields: Q23 supported; Q22 and Q30 partial with human-review dependencies. Manifest now tracks 42 documents and LF-normalized artifacts.
- No chunks, embeddings, model choice or application code.

## Phases 8–9 — Coverage analysis and final handoff (2026-12-06)

- Rebuilt the coverage and missing-knowledge reports across all nine domains using the current source catalog, domain plan, and 42-document metadata inventory. The reports list sources and curated drafts per domain, covered/partial/missing topics, and ranked later collection work; no sources or curated docs were added.
- Created `00_Project_Context/FINAL_HANDOFF.md` with repository navigation, review and maintenance guidance, ingestion prerequisites, and the eight-point Definition of Done summary.
- The handoff marks the repository reviewable but not ingestion-ready. Team decisions, human review, multilingual evaluation, and project-specific verification remain outstanding. No chunks, embeddings, model selection, or application code were created.
