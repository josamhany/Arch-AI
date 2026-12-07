# Source Quality Review — Phase 4

**Review dates:** 2026-12-03 and 2026-12-04  
**Scope:** The 20 original workbook sources plus nine explicitly approved supplemental sources (S21–S29), individually evaluated on the eight approved workbook criteria. The supplemental sources were collected as web-only notes; no new originals were downloaded.

## S02 resolution

Official SEBoK release history identifies **v2.15 as current**, released 2026-11-30; v2.14 is previous. The older download-page result was stale. Catalog canonical version is the v2.15 online edition. Official copyright guidance distinguishes Stevens-owned SEBoK-original text under CC BY-NC-SA 3.0, permissioned third-party content excluded from that grant, and the mixed compilation under CC BY-NC-ND 3.0. The per-item labels (SEBoK Original, Public Domain, Used with Permission) determine whether and how figures/tables may be reused. Final status: Approved with limitations; use item-level review and attribution.

## S06 disposition

The catalog points to the versioned PostgreSQL 15 manual as the review baseline, per user direction, because the project requires PostgreSQL 15+. The current official versioned manual is PostgreSQL 15.20; the global index separately lists PostgreSQL 19 as current. This is a documentation-index/current-release versus project-baseline distinction, not a broken link. The actual ArchAI server major remains unconfirmed and the catalog must be updated when the team confirms it. **Final status: Approved with limitations.** Limitation: version alignment with the deployed server is pending; lift by confirming the server major and pinning its matching manual if different.

## S15 edition comparison

OWASP's official project identifies the 2026 Top 10 as its latest edition, published in September 2026. It updates the risk ranking and coverage (including vector/embedding weaknesses and hidden-context exposure). The catalog now carries the 2026 edition; 2025 is retained only as the previous edition for historical traceability and evaluation migration. OWASP's 2026 page states that content is CC BY-SA 4.0 unless otherwise specified. **Final status: Approved with limitations.** Limitation: this community Top 10 is a prioritized awareness/control guide, not a complete threat model or implementation standard; lift by mapping its categories to ArchAI-specific threats and verifiable controls.

## Individual source reviews

### S01 — CPRE Foundation Level syllabus
**Final status: Approved with limitations.**
- **Authority:** IREB authoritative; v3.3.0 verified.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** Current v3.3.0 (2026-04-01).
- **Relevance:** D01 requirements syllabus.
- **Traceability:** Official PDF/version history linked.
- **Licensing and reuse:** Copyright; reuse permission unclear.
- **Coverage:** Good foundation, not comprehensive.
- **Security and trust:** Treat PDF as untrusted; no execution.
- **Limitation / what lifts it:** Cite/link only; lift with reuse permission..

### S02 — Guide to the Systems Engineering Body of Knowledge (SEBoK)
**Final status: Approved with limitations.**
- **Authority:** SEBoK/BKCASE authority.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** v2.15 current; v2.14 previous.
- **Relevance:** D01 systems context.
- **Traceability:** Official release history/copyright page.
- **Licensing and reuse:** NC-SA for SEBoK-original; NC-ND compilation; third-party restricted.
- **Coverage:** Broad systems knowledge, not software-only.
- **Security and trust:** Item labels/permissioned content must be respected.
- **Limitation / what lifts it:** Per-item license limits; lift via item-level eligibility/permission..

### S03 — AWS Architecture Center / Well-Architected Framework
**Final status: Approved with limitations.**
- **Authority:** Official AWS primary source.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** Living; updated 2026-11-16.
- **Relevance:** D02 architecture patterns.
- **Traceability:** Official center/framework links.
- **Licensing and reuse:** No blanket docs reuse license confirmed.
- **Coverage:** AWS-weighted; needs neutral counterweight.
- **Security and trust:** Vendor claims require independent context.
- **Limitation / what lifts it:** Vendor bias/reuse; lift with neutral counterweight and page terms..

### S04 — Microsoft Azure Architecture Center
**Final status: Approved with limitations.**
- **Authority:** Official Microsoft Learn.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** Living docs; revisions vary.
- **Relevance:** D02 architecture patterns.
- **Traceability:** Canonical Learn URLs recorded.
- **Licensing and reuse:** No blanket center reuse license confirmed.
- **Coverage:** Azure-weighted; needs counterweight.
- **Security and trust:** Vendor examples treated as untrusted recommendations.
- **Limitation / what lifts it:** Vendor bias/reuse; lift with neutral source and page terms..

### S05 — SEI Software Architecture resources
**Final status: Approved with limitations.**
- **Authority:** CMU SEI research institution.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** Living index; ATAM paper 1998.
- **Relevance:** D02 quality attributes/trade-offs.
- **Traceability:** Individual report links/citations recorded.
- **Licensing and reuse:** Per-report rights; no blanket grant.
- **Coverage:** Relevant but some references dated.
- **Security and trust:** Research docs are untrusted; do not run artifacts.
- **Limitation / what lifts it:** Age/license varies; lift by selecting dated recent reports and checking terms..

### S06 — PostgreSQL Documentation
**Final status: Approved with limitations.**
- **Authority:** Official PostgreSQL Global Development Group.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** PostgreSQL 15.20 manual under the PostgreSQL 15 version path; global index lists v19 as current.
- **Relevance:** Core D03 SQL/index/transactions.
- **Traceability:** Versioned v15 canonical link; source discrepancy recorded.
- **Licensing and reuse:** PostgreSQL docs notice; cite/link.
- **Coverage:** Broad DB docs; pgvector separate.
- **Security and trust:** No commands executed.
- **Limitation / what lifts it:** Exact ArchAI server major is unconfirmed; project requires 15+. Update the catalog when the team confirms the server major, and pin its matching manual if needed.

### S07 — pgvector official repository and README
**Final status: Approved.**
- **Authority:** Official pgvector maintainers.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** Tag v0.8.7; 0.9.0 unreleased.
- **Relevance:** D03/D04 vector extension.
- **Traceability:** Tagged README/license local, hashes recorded.
- **Licensing and reuse:** MIT permits doc/software copying with notices.
- **Coverage:** Extension-focused, no comparative retrieval survey.
- **Security and trust:** Review code; none executed.
- **Limitation / what lifts it:** No source-quality limitation; project privileges separately pending..

### S08 — Django documentation
**Final status: Approved.**
- **Authority:** Django Software Foundation.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** Versioned 5.2 matches project constraint.
- **Relevance:** D05 Django APIs.
- **Traceability:** Versioned docs/release notes linked.
- **Licensing and reuse:** Code BSD; docs reuse not separately verified.
- **Coverage:** Strong framework ref, not general REST.
- **Security and trust:** Verify examples before use.
- **Limitation / what lifts it:** Link/cite only; verify docs reuse before reproducing text..

### S09 — Django REST Framework documentation
**Final status: Approved with limitations.**
- **Authority:** Official DRF maintainers.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** Rolling; 3.16 docs may exceed project minimum >=3.15.
- **Relevance:** D05 API serializers/auth/pagination.
- **Traceability:** Topic and release-note links recorded.
- **Licensing and reuse:** Docs-site terms unverified.
- **Coverage:** Framework guide, not REST standard.
- **Security and trust:** Check behavior against installed package.
- **Limitation / what lifts it:** Unpinned dependency/license; lift by pinning DRF and checking terms..

### S10 — MDN Web Docs
**Final status: Approved with limitations.**
- **Authority:** Mozilla/MDN contributors.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** Living pages.
- **Relevance:** D05 HTTP; D06 web UX.
- **Traceability:** Individual links recorded.
- **Licensing and reuse:** Usually CC BY-SA 2.5+; samples CC0; exceptions possible.
- **Coverage:** Broad practical ref; standards also needed.
- **Security and trust:** Community content should be validated.
- **Limitation / what lifts it:** Page-level license/revision required; lift with attribution/metadata..

### S11 — Web Content Accessibility Guidelines (WCAG) 2.2
**Final status: Approved with limitations.**
- **Authority:** W3C Recommendation.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** WCAG 2.2 Rec 2024-12-12.
- **Relevance:** D06 accessibility/D07 inclusion.
- **Traceability:** Fixed and latest URLs/citation guidance.
- **Licensing and reuse:** W3C terms; full reuse not established.
- **Coverage:** Normative success criteria; techniques separate.
- **Security and trust:** Applicability must be assessed.
- **Limitation / what lifts it:** Cite criteria, no full-text copying; permission lifts reuse limit..

### S12 — OWASP Top 10:2025
**Final status: Approved with limitations.**
- **Authority:** OWASP Foundation.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** General Web App Top 10:2025 current.
- **Relevance:** D07 awareness baseline.
- **Traceability:** Official edition/project pages.
- **Licensing and reuse:** Verify item-level reuse notice; OWASP often CC BY-SA.
- **Coverage:** Awareness list, not verification checklist.
- **Security and trust:** Validate risk against application evidence.
- **Limitation / what lifts it:** Needs ASVS/threat tests; page terms lift reuse caveat..

### S13 — OWASP API Security Top 10
**Final status: Approved with limitations.**
- **Authority:** Official OWASP API project.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** 2023 is latest listed.
- **Relevance:** D05 API/D07 security.
- **Traceability:** Edition, changelog and risk index linked.
- **Licensing and reuse:** CC BY-SA 4.0 explicitly.
- **Coverage:** Awareness list, not endpoint verification.
- **Security and trust:** Apply to app authorization cases.
- **Limitation / what lifts it:** Use tests and monitor new edition; share-alike for adaptations..

### S14 — OWASP Application Security Verification Standard (ASVS)
**Final status: Approved.**
- **Authority:** OWASP flagship standard.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** ASVS 5.0.0 stable 2025-05-30.
- **Relevance:** D07 testable controls.
- **Traceability:** Official PDF/local hash/release links.
- **Licensing and reuse:** CC BY-SA 4.0.
- **Coverage:** Broad requirements; tailor to scope.
- **Security and trust:** Security controls still need contextual judgment.
- **Limitation / what lifts it:** Routine attribution and scope selection; no blocking limitation..

### S15 — OWASP Top 10 for LLM Applications 2026
**Final status: Approved with limitations.**
- **Authority:** OWASP GenAI Security Project.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** 2026 is the latest edition (announced September 2026); 2025 is the previous edition.
- **Relevance:** D04 RAG security/D07 AI safety.
- **Traceability:** Official 2026 page and release announcement linked; previous 2025 page retained in the research note.
- **Licensing and reuse:** 2026 OWASP page states CC BY-SA 4.0 unless otherwise specified; check individual assets for exceptions and retain attribution/share-alike.
- **Coverage:** Current 2026 risk taxonomy; does not replace the need for a project-specific threat model or technical controls.
- **Security and trust:** Security guide is not a complete threat model.
- **Limitation / what lifts it:** High-level community Top 10 does not prove controls are implemented; lift through ArchAI-specific threat mapping and testable mitigations. OWASP disclaims warranties of service/accuracy.

### S16 — pytest documentation
**Final status: Approved with limitations.**
- **Authority:** Official pytest project.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** Stable docs; 9.2.0 changelog 2026-10-27.
- **Relevance:** D08 test framework.
- **Traceability:** Guides/changelog linked.
- **Licensing and reuse:** MIT software; docs-specific terms unclear.
- **Coverage:** Framework docs, not RAG evaluation.
- **Security and trust:** Treat examples as untrusted.
- **Limitation / what lifts it:** Project dependency unpinned/docs terms unclear; pin and verify terms..

### S17 — Ragas documentation — RAG evaluation
**Final status: Approved with limitations.**
- **Authority:** Official Ragas project docs.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** Rolling stable, no version on landing.
- **Relevance:** D04/D08 RAG metrics.
- **Traceability:** Exact metric URLs recorded.
- **Licensing and reuse:** Docs license unverified.
- **Coverage:** Metrics useful, incomplete and evaluator-dependent.
- **Security and trust:** Metric scores are not ground truth.
- **Limitation / what lifts it:** Pin package/docs and validate labeled cases; verify license..

### S18 — Docker documentation
**Final status: Approved with limitations.**
- **Authority:** Official Docker/Moby documentation.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** Living/product-specific.
- **Relevance:** D09 containers/Compose.
- **Traceability:** Engine/Compose/storage/license links.
- **Licensing and reuse:** Engine Apache-2; Desktop subscription; docs-wide terms unclear.
- **Coverage:** Docker-centric; Compose likely relevant.
- **Security and trust:** Review snippets for least privilege.
- **Limitation / what lifts it:** Product/license scope; lift by selecting product and checking page terms..

### S19 — GitHub Actions documentation
**Final status: Approved with limitations.**
- **Authority:** Official GitHub Docs.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** Living docs.
- **Relevance:** D09 CI/CD if GitHub chosen.
- **Traceability:** Workflows/security links recorded.
- **Licensing and reuse:** Site reuse terms unverified.
- **Coverage:** GitHub-specific, no provider comparison.
- **Security and trust:** Review workflow permissions/actions pinning.
- **Limitation / what lifts it:** Conditional/vendor-specific; lift by confirming GitHub and terms..

### S20 — Kubernetes documentation
**Final status: Approved with limitations.**
- **Authority:** Official Kubernetes project/CNCF.
- **Accuracy:** Official source identity/content checked; use the source-specific version and the catalog caveat where applicable.
- **Freshness:** Current docs v1.37.
- **Relevance:** D09 advanced deployment/ops.
- **Traceability:** Version selector/topic links recorded.
- **Licensing and reuse:** Docs reuse terms not confirmed.
- **Coverage:** Advanced P1; not MVP unless selected.
- **Security and trust:** Review examples with least-privilege guidance.
- **Limitation / what lifts it:** Optional scope/license unclear; lift if chosen and terms checked..

## Supplemental source reviews — approved additions (2026-12-04)

### S21 — Retrieval-Augmented Generation for Natural Language Processing: A Survey
**Final status: Approved with limitations.**
- **Authority:** Scholarly survey accepted by *Artificial Intelligence Review*.
- **Accuracy:** Official arXiv record and version checked; conclusions are secondary synthesis and should be traced to primary studies.
- **Freshness:** v4 revised 2026-05-19.
- **Relevance:** Direct coverage of retrievers, chunking, embeddings, indexing, fusion, evaluation, deployment, security, and privacy.
- **Traceability:** Stable arXiv ID, DOI, versioned HTML and exact section links in S21_RESEARCH_NOTE.md.
- **Licensing and reuse:** Item-level CC BY 4.0; attribute. Journal-version rights may differ.
- **Coverage:** Broad survey, not a project-specific implementation guide.
- **Security and trust:** Not a security standard; validate security claims against primary sources and ArchAI threat analysis.
- **Limitation / what lifts it:** Secondary and fast-moving field coverage; verify implementation decisions against current official component references.

### S22 — Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks
**Final status: Approved with limitations.**
- **Authority:** Foundational paper accepted at NeurIPS 2020.
- **Accuracy:** Record and version checked; findings apply to the paper's model and experimental setup.
- **Freshness:** v4 revised 2021-04-12; historical/foundational rather than current operational guidance.
- **Relevance:** Establishes RAG's retrieval-plus-generation model and retriever role for D04.
- **Traceability:** Stable arXiv record, version history, venue note, and section links in S22_RESEARCH_NOTE.md.
- **Licensing and reuse:** arXiv non-exclusive distribution license only; no broad reuse grant verified; link/cite only.
- **Coverage:** Narrow early architecture and evaluation; not current guidance for chunking, hybrid retrieval, or production safety.
- **Security and trust:** Research paper, not a control baseline; review assumptions and experiments.
- **Limitation / what lifts it:** Age, narrow datasets/model, and reuse restrictions; use for foundations with current sources and concise attributed notes.

### S23 — NIST AI 600-1 Generative Artificial Intelligence Profile
**Final status: Approved with limitations.**
- **Authority:** Official NIST technical profile.
- **Accuracy:** DOI, NIST publication record, and official PDF identity checked; scope is AI RMF profiling, not a RAG implementation manual.
- **Freshness:** Published 2024-07-26; supplement where newer operational risks apply.
- **Relevance:** Supports AI product risk/trust work in D04 and D07; indirect for retrieval engineering.
- **Traceability:** DOI, publication record, PDF, and NIST reuse policy recorded in S23_RESEARCH_NOTE.md.
- **Licensing and reuse:** NIST web materials are public unless marked copyrighted; third-party or marked content may carry separate rights. No original copied.
- **Coverage:** Broad governance, mapping, measurement, and management guidance; no detailed chunking/embedding procedures.
- **Security and trust:** Non-vendor risk guidance; not a certification or evidence that controls work.
- **Limitation / what lifts it:** Indirect D04 relevance and 2024 publication; pair with technical sources and map actions to project-specific controls and tests.

### S24 — BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models
**Final status: Approved with limitations.**
- **Authority:** Peer-reviewed paper accepted at NeurIPS 2021 Dataset and Benchmark Track.
- **Accuracy:** Record, version, and benchmark methodology checked; results depend on datasets and experimental conditions.
- **Freshness:** v4 revised 2021-10-21; methodologically useful, though newer models/corpora exist.
- **Relevance:** D04 retrieval generalization and D08 evaluation; complements end-to-end RAG metrics.
- **Traceability:** Stable arXiv record, DOI, venue note, current repository redirect, and exact sections in S24_RESEARCH_NOTE.md.
- **Licensing and reuse:** Paper item CC BY-SA 4.0. Individual datasets have distinct terms; inspect before use. No data or paper downloaded.
- **Coverage:** Retrieval benchmark, not complete answer quality or safety evaluation.
- **Security and trust:** Benchmark scores are not security evidence; evaluate provenance, contamination, and fit to ArchAI workload.
- **Limitation / what lifts it:** Age, per-dataset licensing, and retrieval-only scope; choose suitable licensed data and pair with current project-specific RAG evaluation.

## Cross-catalog findings

### Duplicates and links
- No duplicate catalog entries found; AWS and Azure are complementary vendor viewpoints.
- No confirmed broken canonical source links. IREB landing page and GitHub tag-tree page were not readable through the browsing connector, but official IREB syllabus PDF/version history were reachable and tagged pgvector raw files were downloaded and verified. Treat this as connector-limited checking, not proof every section link resolves.
- Some URLs redirect by locale or version; prefer canonical destinations and recheck section links before ingestion.

### Outdated/conflicting/vendor-biased sources
- S02 v2.14 download result was stale; official release history confirms v2.15 current.
- S06 global index lists PostgreSQL 19 while the selected project baseline is the PostgreSQL 15 manual (currently 15.20); actual server major is unconfirmed.
- S15 now uses OWASP 2026; 2025 is retained as the previous edition. The 2026 page gives CC BY-SA 4.0 terms unless otherwise noted.
- S05 ATAM paper is from 1998; use as historical method reference, not sole current architecture source. S13 (2023) should be monitored for a new edition.
- No direct factual contradiction was established. AWS (S03) and Azure (S04) are vendor-biased and need SEI or other neutral counterweights. Docker (S18) and GitHub (S19) are tool-specific; use only if selected.

### Licensing uncertainty
- Unclear/page-specific documentation reuse remains for S01, S03–S05, S08–S12, S16–S20, S22, S26, S28 and S29; S23 has NIST-specific exceptions, S24 dataset licenses remain item-specific, and S27 dataset/model licenses are separate.
- Better established: S02 item-level distinctions; S06 PostgreSQL legal notice; S07 MIT; S10 CC BY-SA docs/CC0 samples; S13, S14 and S15 CC BY-SA 4.0; S21 and S25/S27 paper CC BY 4.0; S24 paper CC BY-SA 4.0.
- No source files were downloaded for the nine supplemental web-only records (S21–S29); no source text was reproduced.

### Domain coverage balance
- Source counts (cross-listed entries counted in each domain): D01 2; D02 3; D03 2; D04 12; D05 4; D06 2; D07 6; D08 3; D09 3.
- **D04 remains under-covered for P0 despite nine approved additions:** S21–S29 add RAG foundations/risk/evaluation and specific chunking, embeddings, and hybrid retrieval references. Provider-neutral ingestion/extraction, metadata, citation fidelity, privacy, and end-to-end integration still need targeted references. P01–P05 are now cataloged as S25–S29; Haystack D04-4 remains held.
- D01, D03 and D08 are still comparatively sparse (2, 2 and 3 sources). D07 has six entries but awareness material should remain distinct from testable controls.

## Status totals

| Status | Count | Sources |
|---|---:|---|
| Approved | 3 | S07, S08, S14 |
| Approved with limitations | 26 | S01, S02, S03, S04, S05, S06, S09, S10, S11, S12, S13, S15, S16, S17, S18, S19, S20, S21, S22, S23, S24, S25, S26, S27, S28, S29 |
| Needs review | 0 | — |
| Rejected | 0 | — |
| Unavailable | 0 | — |

## Phase boundary

The original Phase 4 review covered S01–S20. Approved supplemental collections added S21–S24 and S25–S29 as web-only notes, each reviewed using the same eight criteria. No curated knowledge, embeddings, RAG, application changes, or new original source downloads were performed. Phase 5 requires explicit approval.
