---
doc_id: D04-PILOT-04
domain: D04
source_ids: [S07, S21, S24, S29]
source_versions:
  S07: pgvector v0.8.7 (2026-10-01)
  S21: arXiv v4, revised 2026-05-19
  S24: arXiv v4, revised 2021-10-21; NeurIPS 2021
  S29: Microsoft Learn living docs; API version not pinned
access_date: 2026-12-04 (curation; source-specific access dates listed below)
license_note: Original wording; links/citations only. S07 MIT; S21 item CC BY 4.0; S24 paper CC BY-SA 4.0 with dataset-specific licenses; S29 exact docs/sample reuse terms unverified. No code or data copied.
review_status: draft
---

# Hybrid retrieval

## Concept

Hybrid retrieval combines more than one retrieval signal, commonly lexical matching and dense-vector similarity. The RAG survey distinguishes sparse/lexical and dense representations and surveys retrieval-fusion methods, including hybrid fusion. [S21, §3.1.2](https://arxiv.org/html/2407.13193v4#S3.SS1) · [S21, §4.6](https://arxiv.org/html/2407.13193v4#S4.SS6)

Microsoft's Azure AI Search documentation provides a product-specific example: keyword and vector queries can execute in parallel, and their ranked results are combined using Reciprocal Rank Fusion (RRF). The ranking page explains that RRF merges ranked lists into a unified order. These pages document Azure behavior; they do not establish that Azure or its settings are right for ArchAI. [S29, hybrid query](https://learn.microsoft.com/en-us/azure/search/hybrid-search-how-to-query) · [S29, RRF ranking](https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking)

BEIR compares lexical, sparse, dense, late-interaction, and reranking systems across heterogeneous retrieval datasets. The paper reports BM25 as a robust baseline and stronger average zero-shot results for reranking and late-interaction systems at higher computational cost in its benchmark. This is benchmark evidence from 2021, not a current performance guarantee. [S24, paper record/abstract](https://arxiv.org/abs/2104.08663)

The approved pgvector source documents vector retrieval and index methods for PostgreSQL. It can inform the vector-search side of an architecture discussion, but it does not supply a lexical search component or decide the hybrid fusion method. **Needs verification:** the project's enabled extension and chosen full-text/search architecture. [S07, indexing](https://github.com/pgvector/pgvector#indexing)

## Design questions to carry forward

- Which queries need exact-term recall, semantic similarity, or both? The sources establish different retrieval families but do not quantify ArchAI's query mix. **Needs verification.** [S21, §3.1.2](https://arxiv.org/html/2407.13193v4#S3.SS1) · [S24](https://arxiv.org/abs/2104.08663)
- How will candidate lists be combined, filtered, and optionally reranked? RRF is one documented fusion approach; study its behavior against project data rather than assuming a vendor example generalizes. [S21, §4.6](https://arxiv.org/html/2407.13193v4#S4.SS6) · [S29, RRF ranking](https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking)
- What latency and resource limits apply? BEIR reports tradeoffs for evaluated systems, while the RAG survey treats system efficiency as a separate evaluation dimension. No ArchAI target values are established here. **Needs verification.** [S24](https://arxiv.org/abs/2104.08663) · [S21, §7.1](https://arxiv.org/html/2407.13193v4#S7.SS1)

## Common mistakes

- Assuming a hybrid query always beats a tuned single retriever; sources present methods and benchmark-specific outcomes, not a universal result. [S21, §4.6](https://arxiv.org/html/2407.13193v4#S4.SS6) · [S24](https://arxiv.org/abs/2104.08663)
- Copying Azure query behavior as if it were platform-neutral; Microsoft docs describe Azure AI Search specifically, and some features are marked preview. [S29, hybrid query](https://learn.microsoft.com/en-us/azure/search/hybrid-search-how-to-query)
- Comparing raw scores from heterogeneous retrievers without a fusion or calibration plan; Microsoft describes rank fusion for Azure's parallel lists, while the survey categorizes multiple fusion approaches. **Specific ArchAI approach needs verification.** [S29, RRF ranking](https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking) · [S21, §4](https://arxiv.org/html/2407.13193v4#S4)
- Treating an older benchmark's aggregate ordering as a product decision; BEIR's 2021 tasks and tested systems do not establish ArchAI relevance. [S24](https://arxiv.org/abs/2104.08663)

## References and provenance

| ID | Edition / access date | License note | Source |
|---|---|---|---|
| S07 | pgvector v0.8.7; accessed 2026-12-02 | MIT; retain notices for reproduced material | [Official repository](https://github.com/pgvector/pgvector/tree/v0.8.7) |
| S21 | arXiv v4 (2026-05-19); accessed 2026-12-04 | Item CC BY 4.0 | [§4 retrieval fusions](https://arxiv.org/html/2407.13193v4#S4) |
| S24 | arXiv v4 (2021-10-21), NeurIPS 2021; accessed 2026-12-04 | Paper CC BY-SA 4.0; datasets separately licensed | [BEIR paper](https://arxiv.org/abs/2104.08663) |
| S29 | Living Microsoft Learn pages; accessed 2026-12-04 | Exact page/sample reuse terms not verified; link/cite only | [Hybrid query](https://learn.microsoft.com/en-us/azure/search/hybrid-search-how-to-query) · [RRF ranking](https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking) |

**Uncertainty:** ArchAI query distribution, database/search implementation, access-control filters, latency budget, API versions, and fusion/reranking choice are **needs verification**.
