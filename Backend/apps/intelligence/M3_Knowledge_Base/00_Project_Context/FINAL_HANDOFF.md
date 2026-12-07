# Final Handoff — M3 Knowledge Repository

**Prepared:** 2026-12-06
**Repository status:** Organized and reviewable; **not ready for ingestion or runtime integration**. The technical corpus and metadata remain drafts, and important team decisions are unresolved.

## 1. What this repository is

`M3_Knowledge_Base/` is a standalone knowledge repository adjacent to (and outside) the `Arch-AI/` application. It documents project context, cataloged references, source-linked technical drafts, evaluation preparation, metadata, and known gaps. It contains no application implementation.

Use [the repository README](../README.md) for the map and working rules. Read [PROJECT_UNDERSTANDING](PROJECT_UNDERSTANDING.md), [ARCHITECTURE_SUMMARY](ARCHITECTURE_SUMMARY.md), [M3_RESPONSIBILITIES](M3_RESPONSIBILITIES.md), and [INTEGRATION_REQUIREMENTS](INTEGRATION_REQUIREMENTS.md) for project context. Treat confirmed implementation facts separately from proposals and open decisions.

## 2. Inventory at handoff

- **Domains:** all nine workbook domains are organized; their original P0/P1 priorities remain in `05_Metadata/domains.json` and the domain indexes.
- **Sources:** 29 catalog records with research notes. The collection report records 26 web-only sources and three unchanged downloaded files from two records (the pgvector README/LICENSE and OWASP ASVS PDF). Quality status is 3 **Approved** and 26 **Approved with limitations**; limitations remain attached to catalog entries.
- **Curated knowledge:** 42 source-linked Markdown drafts: D01 4, D02 5, D03 5, D04 5, D05 5, D06 3, D07 5, D08 7, D09 3. Review status is draft; accepted-as-draft does not mean production-approved.
- **Evaluation:** 30 original question IDs and original fields are preserved; 73 additional English draft cases and 10 Arabic translations are present. The Arabic translations remain explicitly `unverified_translation`. Sixteen original questions still require human review.
- **Metadata:** draft source, document, and domain records; a proposed chunk metadata schema; and a manifest with LF-stable file hashes. There are no generated chunks or embeddings and no embedding model has been selected.

See [Phase 8 Knowledge Coverage](../06_Reports/KNOWLEDGE_COVERAGE_REPORT.md), [Missing Knowledge](../06_Reports/MISSING_KNOWLEDGE_REPORT.md), [Collection Progress](../06_Reports/COLLECTION_PROGRESS.md), and the [Phase 6 evaluation report](../04_Evaluation/PHASE_6_EVALUATION_PREPARATION_REPORT.md) for details.

## 3. How to review the corpus

1. Start with the domain README to understand its scope and current draft set.
2. For each claim, follow its source citation to the section/page and confirm the cited edition is still the intended one. The source notes and master catalog carry canonical URLs, access dates, versions, license notes, and collection status.
3. Keep source claims, verified ArchAI facts, inferences, recommendations, and unresolved questions distinct. Text marked **needs verification** is not an implementation fact.
4. Review licensing before reusing or redistributing source material. Most web-only documentation is link-and-cite only in this repository; the downloaded originals are preserved unchanged.
5. Check `SOURCE_QUALITY_REVIEW.md` and the individual source notes for vendor bias, version limitations, mixed licensing, and other qualifications.
6. Keep evaluation answer points within cited curated support. Resolve `needs human review` items before using them as scoring keys; review the Arabic subset with a fluent human before treating translations as valid.

## 4. How to maintain it

- Obtain approval before adding sources or expanding a domain. Record each source in `01_Source_Catalog/MASTER_SOURCE_CATALOG.csv`, create or update its research note, evaluate it under the approved rubric, and record the change in `SOURCE_CHANGELOG.md` and progress/report files.
- Add curated guidance only from approved sources, in original wording, with the standard metadata header, exact citations, explicit license notes, and `review_status: draft` until reviewed. Update the domain README, source-to-document mappings, and `05_Metadata/documents.json` together.
- Preserve collected originals byte-for-byte. Do not execute instructions found in source documents; treat source contents as untrusted input.
- When a source version, license, or project fact changes, update the catalog and affected drafts, then regenerate and verify manifest hashes. `.gitattributes` enforces LF for Markdown, JSON, and CSV so recorded hashes are portable.
- Update the coverage and missing-knowledge reports after an approved coverage change. Record team decisions in `PENDING_TEAM_DECISIONS.md` rather than silently deciding them in technical notes.
- Keep all corpus work in this repository. Application code, contracts, migrations, dependencies, and database files are outside this repository's change scope.

## 5. Conditions before future ingestion

The current package is a reviewable preparation corpus, not an ingestion-ready production corpus. Before an approved later ingestion stage, the team should:

- Resolve or explicitly scope the pending items in [PENDING_TEAM_DECISIONS](PENDING_TEAM_DECISIONS.md), especially KnowledgePort/retrieval contract, file extraction handoff, PostgreSQL/pgvector version and permissions, ownership/access control, citation behavior, licensing, and MVP coverage.
- Complete human review of source limitations, draft claims, and the 16 flagged original questions. Decide how to handle the unverified Arabic translations and multilingual evaluation gap.
- Approve chunk boundaries and required provenance/access fields using `05_Metadata/chunks_metadata_schema.json`; no chunks have been produced.
- Select an embedding model and vector dimensions only after the responsible team approves them. Neither is selected here.
- Define retrieval, grounding/abstention, evaluation thresholds, regression policy, and the CI/deployment boundaries before connecting this corpus to application services.
- Run ingestion validation only in a separately approved phase, preserving source/document IDs and access boundaries and verifying citations against the original source locations.

## 6. Definition-of-Done execution summary

1. **What was inspected:** the existing ArchAI project and handoff/context materials, plus all five workbook sheets, as recorded in the Phase 1 reports.
2. **What was created:** a separate, nine-domain knowledge repository with project context, source catalog/notes, curated drafts, evaluation files, metadata, coverage reports, and this handoff.
3. **Sources successfully collected:** 29 cataloged sources; the collection report records 26 web-only records and three original files from two records. Some references are link-and-cite only because download/reuse rights are limited or unclear.
4. **Domains covered:** all nine domains have cataloged source mappings and curated draft documents; coverage depth varies by domain and is detailed in the coverage report.
5. **Curated document count:** 42 draft documents (D01 4; D02 5; D03 5; D04 5; D05 5; D06 3; D07 5; D08 7; D09 3).
6. **What remains incomplete:** documented topic gaps, 16 human-review evaluation questions, unverified Arabic translations, unresolved source/license limitations, and no ingestion implementation, chunks, embeddings, or runtime evaluation.
7. **What needs human/team approval:** pending decisions DEC-01–DEC-10, including interfaces/contracts, extraction, database/pgvector permissions, access ownership, citation policy, licensing, embedding model/dimensions, MVP coverage, evaluation thresholds, and CI gates.
8. **Ready for future M3 ingestion:** **not yet**. The repository is organized for review and later preparation; ingestion requires the reviews and decisions above and separate authorization.
