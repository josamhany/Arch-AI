# Phase 3 — Source Collection Report

**Status:** Original workbook collection complete for 20 sources; four user-approved supplemental sources added as web-only notes on 2026-12-04.  
**Access date:** 2026-12-02.  
**Scope:** Phase 3 only. Phase 3 collection is complete; Phase 4 quality review is recorded separately.

## Method

Reviewed the official publisher/project page for each workbook entry. Catalog records include source ID, domains, title, canonical URL, publisher, version/date, access date, source type, license information, collection status, local note path, quality status, and review rationale.

Created one concise original web research note per source under 02_Raw_Sources, with relevant exact section links. Downloaded only two clearly licensed sources: the official pgvector v0.8.7 README and LICENSE under MIT, and the official OWASP ASVS 5.0.0 English PDF under CC BY-SA 4.0. Files are unchanged; paths and SHA-256 values are in the catalog and notes. Other sources remain web-only notes because reuse terms were unclear, mixed, or the source is maintained as web documentation.

## P0-first coverage

Reviewed P0 domains D01–D05, D07 and D08 first, including shared-domain S10 (D05/D06) and S11 (D06/D07). Reviewed P1-only sources S18–S20 afterward. The approved nine-domain structure and priorities were preserved.

## Results

| Measure | Result |
|---|---:|
| Proposed sources reviewed | 20 / 20 |
| Web-only research notes | 20 |
| Original files downloaded | 3 files from 2 source records |
| Approved | 3 |
| Approved with limitations | 14 |
| Needs review | 3 |
| Rejected | 0 |
| Unavailable | 0 |

## Blockers and follow-up flags

- **S02 — SEBoK:** official landing reports v2.15 (2026-11-30), but official PDF download page result showed v2.14. Online v2.15 links were recorded; recheck offline version before any later download.
- **S06 — PostgreSQL:** documentation index announces PostgreSQL 19 (2026-11-19), while the current manual response displayed 18.7. ArchAI server major is unresolved; pin a manual after team confirmation.
- **S15 — OWASP LLM Top 10:** proposed 2025 edition is accessible, but the official project lists a 2026 edition dated 2026-08-03. Review/update selection before curation.
- Reuse rights are clear for some records (pgvector MIT, OWASP API Security/ASVS CC BY-SA 4.0, MDN CC BY-SA with CC0 code samples, SEBoK mixed terms). For others, documentation-wide permissions were not verified; only links and notes are retained.
- Only the licensed pgvector README/LICENSE and ASVS PDF were downloaded. Other sources remain link-and-note records; this is not a complete offline corpus.

## Records

- Catalog: ../01_Source_Catalog/MASTER_SOURCE_CATALOG.csv
- Quality dispositions: ../01_Source_Catalog/SOURCE_QUALITY_REVIEW.md
- Changelog: ../01_Source_Catalog/SOURCE_CHANGELOG.md
- Notes: 02_Raw_Sources, grouped by primary domain

## Stop condition

The original 20-source Phase 3 collection is complete. The approved 2026-12-04 supplements added S21–S29 as web-only research notes with eight-criteria reviews; no new originals, PDFs, code, or datasets were downloaded. The current catalog contains 29 records, including 26 web-only research notes; S07 and S14 originals remain unchanged. Haystack D04-4 remains on hold pending page, version, and documentation-license verification. The approved chunking/embedding/hybrid candidates P01–P05 are collected as S25–S29 web-only notes. Haystack remains held. At issuance, Phase 5 had not started; the later D04 pilot drafts are tracked in COLLECTION_PROGRESS.md.

## Approved supplemental collection — 2026-12-04

| Source | Domain(s) | Collection | Review |
|---|---|---|---|
| S21 — RAG survey, arXiv:2407.13193 v4 | D04 | Web-only note; original not downloaded | Approved with limitations; CC BY 4.0 item record; secondary synthesis |
| S22 — Foundational RAG paper, arXiv:2005.11401 v4 | D04 | Web-only note; original not downloaded | Approved with limitations; arXiv distribution license only; link/cite |
| S23 — NIST AI 600-1 | D04; D07 | Web-only note; PDF not downloaded | Approved with limitations; NIST public-information exceptions noted |
| S24 — BEIR, arXiv:2104.08663 v4 | D04; D08 | Web-only note; paper/code/datasets not downloaded | Approved with limitations; paper CC BY-SA 4.0; dataset terms vary |

All notes contain concise original descriptions, canonical links, citations, access dates, and section references. Source prose has not been reproduced.



## Approved follow-on collection — P01–P05 (2026-12-04)

| Source | Domain | Collection | Review |
|---|---|---|---|
| S25 — Semantic chunking tradeoffs (NAACL Findings 2025) | D04 | Web-only note; paper not downloaded | Approved with limitations; ACL CC BY 4.0 noted |
| S26 — LlamaIndex Node Parser docs | D04 | Web-only note; docs not downloaded | Approved with limitations; docs reuse license unverified |
| S27 — MTEB (EACL 2023) | D04 | Web-only note; paper/data not downloaded | Approved with limitations; paper CC BY 4.0; data/model terms separate |
| S28 — Sentence Transformers docs | D04 | Web-only note; package/models not downloaded | Approved with limitations; docs/model terms unverified |
| S29 — Azure AI Search hybrid/RRF docs | D04 | Web-only note; no code/docs downloaded | Approved with limitations; page/sample reuse terms unverified |

All five have access date 2026-12-04, canonical links, license notes, and eight-criteria reviews. No source text was reproduced. Haystack D04-4 remains on hold.
