# Proposed Additional Sources — D04 and Related Coverage

**Prepared:** 2026-12-03  
**Decision state:** Four of the original candidates were later approved and collected as web-only records S21–S24; D04-4/Haystack remains on hold pending verification. This file preserves the original proposal and rubric assessments.  
**Rubric:** Authority, Accuracy, Freshness, Relevance, Traceability, Licensing and reuse, Coverage, Security and trust.

## Recommendation summary

Four D04 candidates were considered, plus one cross-listed D04/D08 evaluation candidate. D04-1, D04-2, D04-3, and D04/D08-1 have been approved and collected as notes; D04-4 remains held. No additional source was proposed for D01 or D03 at this time: D01 already has broad systems-engineering and requirements foundations; D03 already has the PostgreSQL manual and pgvector, with the manual baseline awaiting server-major confirmation. Those domains should be revisited if a specific gap is identified.

## D04 candidates

### Candidate D04-1 — Retrieval-Augmented Generation for Natural Language Processing: A Survey

- **Suggested domain:** D04
- **Authors/publisher:** Shangyu Wu et al.; arXiv preprint; accepted by *Artificial Intelligence Review*.
- **Canonical URL:** https://arxiv.org/abs/2407.13193
- **Version/date:** v4, revised 2026-05-19 (submitted 2024-07-18).
- **Access date:** 2026-12-03
- **Source type:** Peer-reviewed survey / research paper.
- **License:** arXiv item page links CC BY 4.0 for this record; retain attribution and license link. Recheck the journal version's terms before using that version.
- **Proposed disposition:** Approve with limitations.
- **Authority:** Strong scholarly source; peer-reviewed venue acceptance is stated on the item page.
- **Accuracy:** Presents a systematic taxonomy and comparisons; secondary synthesis should be checked against primary papers for implementation decisions.
- **Freshness:** Revised in 2026, making it the freshest broad RAG survey among candidates reviewed.
- **Relevance:** Direct coverage of retrievers, retrieval fusion, evaluation, deployment, security, and graph retrieval.
- **Traceability:** Version history and item-level metadata are on the canonical arXiv record.
- **Licensing and reuse:** CC BY 4.0 per item record; attribution is required. Confirm whether the eventual use is of the arXiv or journal version.
- **Coverage:** Broad, but not a project-specific build guide and cannot replace source documentation for selected components.
- **Security and trust:** Research synthesis is not a security standard; validate claims against primary sources and project threat analysis.
- **Limitations / what lifts them:** Secondary overview may age as the field changes; pair it with primary, version-pinned component documentation and recheck before curation.

### Candidate D04-2 — Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks

- **Suggested domain:** D04
- **Authors/publisher:** Patrick Lewis et al.; NeurIPS 2020; arXiv record.
- **Canonical URL:** https://arxiv.org/abs/2005.11401
- **Version/date:** v4, revised 2021-04-12; accepted at NeurIPS 2020.
- **Access date:** 2026-12-03
- **Source type:** Foundational peer-reviewed research paper.
- **License:** arXiv item record grants arXiv a non-exclusive license to distribute; no broad reuse license was verified for the paper. Link/cite only unless separate permission or a clear publisher license is confirmed.
- **Proposed disposition:** Approve with limitations.
- **Authority:** Foundational peer-reviewed work by the RAG authors.
- **Accuracy:** Clearly describes its evaluated model and retrieval setup; results should not be generalized to modern production RAG stacks.
- **Freshness:** Older (2020/2021); foundational rather than current operational guidance.
- **Relevance:** Establishes the retrieval plus generation pattern and provenance/update motivation.
- **Traceability:** Stable arXiv record, version history, and conference acceptance are listed.
- **Licensing and reuse:** Distribution permission to arXiv is not a blanket reuse grant; keep notes concise and attributed.
- **Coverage:** Narrower historical architecture; does not cover current chunking, hybrid search, vector databases, or modern safety practices comprehensively.
- **Security and trust:** Research results are not a security control baseline; evaluate assumptions and experimental setup.
- **Limitations / what lifts them:** Age and narrow experimental setup; use only for historical foundations, alongside current surveys and official component docs.

### Candidate D04-3 — Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile (NIST AI 600-1)

- **Suggested domains:** D04; D07
- **Publisher:** National Institute of Standards and Technology (NIST).
- **Canonical URL:** https://doi.org/10.6028/NIST.AI.600-1
- **Version/date:** NIST AI 600-1, published 2024-07-26.
- **Access date:** 2026-12-03
- **Source type:** Government technical profile / risk-management guidance.
- **License:** NIST states information on its sites is public information except where marked copyrighted; inspect the specific PDF for third-party or marked material before reproducing any content.
- **Proposed disposition:** Approve with limitations.
- **Authority:** Official U.S. government standards and measurement institute.
- **Accuracy:** Carefully framed as a profile of AI RMF 1.0 for generative AI, not a technical RAG recipe.
- **Freshness:** 2024 publication; remains a stable framework profile, but newer project threats and practices may need supplementation.
- **Relevance:** Useful for lifecycle risks, governance, measurement, and trust considerations around an AI product; indirect for retrieval implementation.
- **Traceability:** DOI, NIST publication record, and official PDF are available.
- **Licensing and reuse:** General NIST public-information rule applies except to marked/copyrighted or third-party material; inspect specific content and preserve requested credits.
- **Coverage:** Broad risk profile, not detailed on ingestion, embeddings, retrieval, or evaluation implementation.
- **Security and trust:** Risk-oriented and non-vendor-specific; does not establish that a system is safe or compliant by itself.
- **Limitations / what lifts them:** Indirect technical relevance and dated baseline; pair with current RAG engineering references and map actions to ArchAI's threat model.

### Candidate D04-4 — Haystack documentation: RAG pipelines

- **Suggested domain:** D04
- **Publisher:** deepset / Haystack project.
- **Canonical URL:** https://docs.haystack.deepset.ai/docs/rag_pipelines
- **Version/date:** Living documentation; official site currently advertises Haystack 3.5 (verified 2026-12-03). Pin the docs version at collection time.
- **Access date:** 2026-12-03
- **Source type:** Official framework documentation and implementation guide.
- **License:** Haystack repository code is Apache-2.0; documentation-site reuse terms were not verified. Do not infer a docs license from the code license.
- **Proposed disposition:** Approve with limitations.
- **Authority:** Primary documentation from the framework maintainers.
- **Accuracy:** Useful for the documented framework's own components; claims and sample code are framework-specific.
- **Freshness:** Actively maintained; version must be pinned when collected.
- **Relevance:** Practical examples of composing retrieval and generation pipelines.
- **Traceability:** Canonical docs URL and associated source repository are identifiable; specific page was not accessible to the browser verifier in this review, so verify exact section links at collection time.
- **Licensing and reuse:** Repository license does not establish the docs site's terms; retain links and original concise notes unless terms are confirmed.
- **Coverage:** Strong practical framework examples; vendor/project-specific and not neutral architecture guidance.
- **Security and trust:** Treat runnable examples as untrusted until reviewed; framework docs do not replace security review or project controls.
- **Limitations / what lifts them:** Framework bias, unpinned docs, and inaccessible page during verification; lift by verifying page/version and docs terms, then balance with neutral sources.

## Cross-listed D04 / D08 candidate

### Candidate D04/D08-1 — BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models

- **Suggested domains:** D04; D08
- **Authors/publisher:** Nandan Thakur et al.; NeurIPS 2021 Dataset and Benchmark Track; arXiv record and project repository.
- **Canonical URL:** https://arxiv.org/abs/2104.08663
- **Version/date:** v4, revised 2021-10-21; accepted at NeurIPS 2021.
- **Access date:** 2026-12-03
- **Source type:** Peer-reviewed retrieval benchmark paper and benchmark implementation.
- **License:** Paper record links CC BY-SA 4.0. Dataset licenses vary by dataset; review each dataset separately before collection or use. The repository's code license does not grant rights to all benchmark data.
- **Proposed disposition:** Approve with limitations.
- **Authority:** Peer-reviewed benchmark with a documented set of retrieval systems and datasets.
- **Accuracy:** Paper reports benchmark methodology and results; conclusions are bounded to its datasets and test setup.
- **Freshness:** 2021 benchmark; foundational and useful, but retrieval models and corpus conditions have evolved.
- **Relevance:** Tests lexical, sparse, dense, late-interaction, and reranking retrieval across heterogeneous tasks; relevant to D04 retrieval and D08 evaluation design.
- **Traceability:** Stable arXiv version history, conference acceptance, and linked project repository.
- **Licensing and reuse:** Paper CC BY-SA 4.0; dataset rights are item-specific and must be checked individually.
- **Coverage:** Retrieval-focused rather than end-to-end RAG answer quality; complements rather than replaces Ragas and project-specific answer evaluation.
- **Security and trust:** Benchmark scores are not security evidence; dataset provenance and contamination must be assessed.
- **Limitations / what lifts them:** Age, dataset-specific rights, and no complete generation evaluation; select current, appropriately licensed subsets and pair with end-to-end RAG evaluation.

## Other domain review

- **D01:** No new candidate proposed. Existing IREB and SEBoK sources cover project discovery and requirements/system context; no identified gap justifies a low-relevance general-purpose source. Reassess against a specific uncovered learning objective.
- **D03:** No new candidate proposed. S06 covers the PostgreSQL manual and S07 covers pgvector. Confirm the deployed PostgreSQL major first; add a source only if the confirmed stack exposes a specific gap.
- **D08:** BEIR is proposed above as a cross-listed retrieval benchmark; it would complement existing pytest and Ragas materials rather than replace them.

## Coverage gap and approval boundary

D04 remains P0 and under-covered. D04-1 through D04-3 and D04/D08-1 (BEIR) were approved and collected as S21–S24. Chunking, embedding evaluation/use, and hybrid retrieval candidates P01–P05 were later approved and collected as S25–S29 (see `D04_CHUNKING_EMBEDDINGS_HYBRID_PROPOSAL.md`). D04-4/Haystack remains pending and uncollected. At the time this proposal update was recorded, Phase 5 had not started; the later D04 pilot status is in `COLLECTION_PROGRESS.md`.

## D04-4 Haystack verification update — 2026-12-04

- **Page:** The previously proposed `https://docs.haystack.deepset.ai/docs/rag_pipelines` path was not verified. The current official [Pipelines page](https://docs.haystack.deepset.ai/docs/pipelines) is reachable, and the official [Advanced RAG Agent page](https://docs.haystack.deepset.ai/docs/advanced-rag-agent) contains a hybrid retrieval/RRF example.
- **Version:** The official site advertises Haystack 3.5 and its docs-site README says versions are released alongside framework releases. The specific live documentation page does not identify the exact version snapshot, so an exact page-to-version pin remains unverified.
- **Documentation license:** The source repository's license configuration explicitly excludes `docs` and `docs-website`; the Apache-2.0 project license therefore cannot be assumed to cover the web documentation. No separate docs-site content license was verified.
- **Disposition:** **Still held; not added to the catalog and not collected.** To lift the hold, identify and pin a versioned documentation URL and obtain/verify the documentation content license. Code samples may have their own terms.
