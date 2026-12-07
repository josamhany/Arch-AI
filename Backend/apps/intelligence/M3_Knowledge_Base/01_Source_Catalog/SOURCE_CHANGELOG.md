# Source Changelog

| Date | Source ID | Change | Evidence / notes |
|---|---|---|---|
| 2026-12-02 | S01–S20 | Verified workbook sources; populated catalog and created web-only research notes | Official publisher/project pages; per-source notes in 02_Raw_Sources |
| 2026-12-02 | S02 | Flagged version mismatch | Official landing reports v2.15; download page result showed v2.14 |
| 2026-12-02 | S06 | Flagged documentation version discrepancy | Index announces PostgreSQL 19; current manual response showed PostgreSQL 18.7; project server major unresolved |
| 2026-12-02 | S07 | Downloaded tagged README and LICENSE unchanged | Official v0.8.7 tag; MIT license; SHA-256 in catalog |
| 2026-12-02 | S14 | Downloaded official English ASVS v5.0.0 PDF unchanged | Official download page; project lists CC BY-SA 4.0; SHA-256 in catalog |
| 2026-12-02 | S15 | Flagged superseded proposed edition | 2025 OWASP LLM source available; official project lists a 2026 edition |

Other sources remain web-only notes because full-page reuse terms were unclear or the source is maintained as web documentation.

| 2026-12-03 | S02 | Resolved current edition/license review | Official release history confirms v2.15 current; v2.14 previous. Recorded item-level/compilation terms. |
| 2026-12-03 | S06 | Set PostgreSQL 15 manual as Approved with limitations | User-selected baseline because project requires 15+; current PostgreSQL 15 manual is 15.20. Exact server major remains unconfirmed; update when team confirms. |
| 2026-12-03 | S15 | Replaced 2025 catalog edition with OWASP LLM Top 10 2026 | Official OWASP 2026 page/release announcement verified; 2025 retained in the research note as previous edition. Page states CC BY-SA 4.0 unless otherwise specified. Status Approved with limitations. |
| 2026-12-03 | S01–S20 | Completed Phase 4 rubric review | Per-source, per-criterion rationales in SOURCE_QUALITY_REVIEW.md. |
| 2026-12-03 | — | Added D04 source proposal; no candidates cataloged or collected | Four D04 candidates plus one D04/D08 candidate assessed against all eight criteria in 06_Reports/D04_ADDITIONAL_SOURCE_PROPOSAL.md. Proposal awaits explicit approval. |
| 2026-12-04 | S21 | Added D04-1 — RAG survey | User-approved supplemental Phase 3 source; verified arXiv v4/CC BY 4.0; web-only note; original not downloaded. Eight-criteria review added. |
| 2026-12-04 | S22 | Added D04-2 — foundational RAG paper | User-approved supplemental Phase 3 source; verified NeurIPS 2020/arXiv v4; arXiv distribution-only license recorded; web-only note; original not downloaded. Eight-criteria review added. |
| 2026-12-04 | S23 | Added D04-3 — NIST AI 600-1 | User-approved supplemental Phase 3 source; official DOI/publication and NIST use terms checked; web-only note; PDF not downloaded. Eight-criteria review added. |
| 2026-12-04 | S24 | Added D04/D08-1 — BEIR | User-approved supplemental Phase 3 source; verified NeurIPS 2021/arXiv v4/paper CC BY-SA 4.0; dataset-specific terms flagged; web-only note; no files or datasets downloaded. Eight-criteria review added. |
| 2026-12-04 | — | Added chunking/embedding/hybrid retrieval proposal | Five proposed candidates with eight-criterion reviews; proposal-only at that date. Later approved and collected as S25–S29 (see addendum). D04-4/Haystack remains held pending page, version, and docs-license verification. |
| 2026-12-04 | D04-4 proposal | Rechecked Haystack documentation page, version, and license | Current Pipelines and Advanced RAG Agent pages verified; site advertises 3.5 but page snapshot is not version-pinned; repository license config excludes docs/docs-website and no separate docs license was found. Remains held; not cataloged. |

## Approved P01–P05 collection addendum

| Date | Source ID | Change | Evidence / notes |
|---|---|---|---|
| 2026-12-04 | S25 | Added P01 semantic chunking paper | Verified ACL Anthology metadata and CC BY 4.0; web-only note and eight-criteria review; paper not downloaded. |
| 2026-12-04 | S26 | Added P02 LlamaIndex node parser docs | Verified official usage/modules pages; documentation license unverified; web-only note and eight-criteria review. |
| 2026-12-04 | S27 | Added P03 MTEB paper | Verified ACL Anthology metadata and CC BY 4.0; dataset/model licenses remain item-specific; web-only note and eight-criteria review. |
| 2026-12-04 | S28 | Added P04 Sentence Transformers docs | Verified official usage/search pages; docs and model rights not presumed from code license; web-only note and eight-criteria review. |
| 2026-12-04 | S29 | Added P05 Azure AI Search hybrid/RRF docs | Verified Microsoft Learn pages; exact page/sample reuse terms unverified; web-only note and eight-criteria review. |
| 2026-12-04 | P01–P05 | Updated proposal disposition | Approved candidates added as S25–S29; Haystack D04-4 remains on hold; no Phase 5 work started. |


## Phase 5 D04 pilot addendum

| Date | Source IDs | Change | Evidence / notes |
|---|---|---|---|
| 2026-12-04 | S07, S15, S17, S21–S29 (D04-mapped subset) | Created five D04 curated knowledge drafts | RAG basics, chunking, embeddings, hybrid retrieval, citations/grounding; original wording with inline citations; source versions, access dates, and license notes included. Catalog now links source IDs to draft IDs/paths. No embeddings, evaluation questions, or application code created. Pilot awaits approval. |


## Phase 5 D02 pilot addendum

| Date | Source IDs | Change | Evidence / notes |
|---|---|---|---|
| 2026-12-05 | S03–S05 | Created five D02 curated knowledge drafts | Drivers/quality attributes; architecture styles; boundaries/dependencies; quality trade-offs; decisions/evolution. Original wording with inline citations, source versions, access dates, and license notes. Catalog links source IDs to draft IDs/paths. No other domains, embeddings, evaluation questions, or application code changed. Pilot awaits approval. |

## Phase 5 D02 citation correction and D03 pilot addendum

| Date | Source IDs | Change | Evidence / notes |
|---|---|---|---|
| 2026-12-05 | S03–S05 | Corrected D02 citations after pilot acceptance | D02 is accepted as draft. Fixed the S04 microservices citation to the Microservices section and labeled the implication as an inference; linked AWS governance/evolution claims to their exact sections; spot-checked SEI/ATAM claims and linked the precise software-architecture page or report pages. D02 README now notes the three-source base and potential need for a vendor-neutral counterweight. |
| 2026-12-05 | S06–S07 | Created five D03 curated knowledge drafts | Relational modeling; transactions/concurrency; indexes/query plans; JSONB/vector data; backups/migrations/data lifecycle. Catalog now maps S06/S07 to D03 docs and preserves existing S07 D04 mappings. No embeddings, evaluation questions, or code created. |

## Phase 5 D03 citation fixes and D05 pilot addendum

| Date | Source IDs | Change | Evidence / notes |
|---|---|---|---|
| 2026-12-05 | S06 | Corrected two D03 citations after pilot acceptance | The §13.3/§13.5 retry guidance now links separately to the exact deadlocks and serialization-failure sections. The unique-row-identifier statement now explicitly attributes that wording to PostgreSQL 15 §5.1 and links the primary-key section for the recommended constraint. |
| 2026-12-05 | S08–S10, S13 | Created five D05 curated knowledge drafts | Django models/migrations; HTTP semantics; serializers/validation/errors; authentication/authorization/CSRF/API security; pagination/filtering/versioning. Verified section-level links before citation, including Django schema/data migrations and cross-listed OWASP API Security 2023 risks. Catalog maps the sources to D05 docs. D02/D03 are accepted as drafts; D05 awaits review. No embeddings, evaluation questions, or application code created. |

## Phase 5 D07 pilot addendum

| Date | Source IDs | Change | Evidence / notes |
|---|---|---|---|
| 2026-12-05 | S12–S15 | Created five D07 curated knowledge drafts | Threat modeling/verification; API authorization/data boundaries; prompt injection and RAG security; input/data/logging; supply chain/resource limits/failure handling. Exact OWASP risk-entry pages were checked before citation; ASVS references use exact pages in the preserved v5.0.0 PDF. ArchAI-specific file/data isolation is marked needs verification. Catalog maps sources to documents; D07 awaits review. No new sources, downloads, embeddings, evaluation questions, or code. |

## Phase 5 D08 pilot addendum

| Date | Source IDs | Change | Evidence / notes |
|---|---|---|---|
| 2026-12-05 | S16, S17, S24, S27 | Created five D08 curated knowledge drafts | pytest 9.2.0 and Ragas 0.4.4 cited as explicit baselines; Ragas metric labels preserve docs naming and are separated by evaluation target. BEIR anchors verified against the v4 paper contents. Each Common mistakes bullet is cited. The 30 questions are absent and no coverage claim is made; ArchAI dataset, thresholds, and CI remain needs verification. S27 is cross-listed to D08 with existing D04 links preserved. D08 awaits review; no tests/benchmarks/questions/code generated. |

## Phase 5 — D08 supplement and D01 pilot

| Date | Source IDs | Change | Evidence / notes |
|---|---|---|---|
| 2026-12-05 | S08, S09, S17, S24 | Added two D08 supplement drafts | D08-PILOT-06 defines Precision@K, Recall@K, MRR, and nDCG@k with an illustrative worked example and distinguishes these from Ragas Context Precision/Recall. D08-PILOT-07 summarizes Django 5.2 and DRF testing tools; DRF docs remain unpinned. Citations accompany every common-mistake bullet. No tests or benchmark runs. |
| 2026-12-05 | S01, S02 | Created four D01 curated drafts | Problem framing/stakeholders; elicitation/requirement quality; validation/acceptance; scope/prioritization/change. S01 is cited without reproducing its copyright-protected syllabus; S02's mixed licensing is observed and no third-party figures/text are reused. Catalog links and source access dates updated. |
| 2026-12-05 | — | Added Arabic/multilingual evaluation gap | Recorded in MISSING_KNOWLEDGE_REPORT.md as an evidence gap only; no sources were proposed or added. |


## Phase 5 D06/D09 and Phase 6 overlay update — 2026-12-06

| Date | Sources | Change | Notes |
|---|---|---|---|
| 2026-12-06 | S10, S11 | Three D06 draft docs | Labels/forms; validation/status; async UI/Fetch. Project-specific state inventory remains needs verification. |
| 2026-12-06 | S18, S19 | Three D09 draft docs | Compose config/startup; Actions workflow/tests; Actions security/gates. CI policy and deployment remain needs verification. |
| 2026-12-06 | S10, S11, S18, S19 | Catalog and metadata updated | Access date and curated links recorded; no new sources or downloads. |


## D08 cross-list correction — 2026-12-07

S08 (Django) and S09 (Django REST Framework) are now cross-listed under D08 because D08-PILOT-07 uses both official testing guides. Their D05 mappings and curated-document mappings are preserved; no new sources were added.

## S06 PostgreSQL 16 baseline update

| Date | Source ID | Change | Evidence / notes |
|---|---|---|---|
| 2026-12-07 | S06 | Updated the baseline to the PostgreSQL 16 manual | Project runtime is confirmed as PostgreSQL 16 (`postgres:16-alpine`); official PostgreSQL 16.16 manual linked. |
