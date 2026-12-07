# Proposed Sources — Chunking, Embeddings, and Hybrid Retrieval

**Prepared:** 2026-12-04  
**Status:** Approved and collected as web-only research notes on 2026-12-04; catalog IDs S25–S29. No originals, code, models, or datasets downloaded.  
**Scope:** Five candidates targeted at remaining D04 engineering gaps. The eight approved source-quality criteria are applied to every candidate.

## Disposition

P01–P05 were approved and collected as S25–S29. The canonical metadata, collection status, and final eight-criteria reviews are in the master catalog and source quality review. Haystack remains separately held.

## Summary

| Proposal ID | Topic | Candidate | Proposed disposition |
|---|---|---|---|
| P01 | Chunking | Qu et al., *Is Semantic Chunking Worth the Computational Cost?* | Approve with limitations |
| P02 | Chunking | LlamaIndex Node Parser documentation | Approve with limitations |
| P03 | Embeddings | Muennighoff et al., MTEB paper | Approve with limitations |
| P04 | Embeddings | Sentence Transformers usage/semantic-search documentation | Approve with limitations |
| P05 | Hybrid retrieval | Microsoft Learn hybrid-query and RRF documentation | Approve with limitations |

## P01 — Is Semantic Chunking Worth the Computational Cost?

- **Domain:** D04
- **Authors/publisher:** Renyi Qu, Ruixuan Tu, Forrest Sheng Bao; *Findings of NAACL 2025*, Association for Computational Linguistics.
- **Canonical URL:** https://aclanthology.org/2025.findings-naacl.114/
- **Version/date:** April 2025, pp. 2155–2177; DOI 10.18653/v1/2025.findings-naacl.114.
- **Access date:** 2026-12-04
- **Source type:** Peer-reviewed research paper.
- **License:** ACL Anthology states post-2016 materials are CC BY 4.0. Attribution is required; page-specific assets should still be checked.
- **Proposed disposition:** Approve with limitations.
- **Authority:** Peer-reviewed NAACL Findings paper, published in the ACL Anthology.
- **Accuracy:** Reports a systematic comparison across retrieval/evidence retrieval/answer-generation tasks; claims are bounded by its benchmark setup.
- **Freshness:** 2025 study; recent enough to inform current chunking strategy.
- **Relevance:** Directly compares semantic and fixed-size chunking and reports computational tradeoffs.
- **Traceability:** DOI, canonical anthology record, page range, and PDF link are stable.
- **Licensing and reuse:** CC BY 4.0 for the paper; attribute any use. Do not copy text into knowledge materials without the required attribution.
- **Coverage:** Focuses on semantic versus fixed-size chunking; does not cover all document structures, languages, or parser strategies.
- **Security and trust:** Research benchmark is not security guidance; use project-owned corpora and avoid leaking sensitive content to any external evaluator.
- **Limitations / what lifts them:** Two authors are affiliated with Vectara, a retrieval vendor, which can create a commercial perspective; replicate findings on ArchAI-like data and balance with neutral framework-independent evidence.

## P02 — LlamaIndex Node Parser Usage Pattern and Modules

- **Domain:** D04
- **Publisher:** LlamaIndex project.
- **Canonical URLs:** https://developers.llamaindex.ai/python/framework/module_guides/loading/node_parsers/ and https://developers.llamaindex.ai/python/framework/module_guides/loading/node_parsers/modules/
- **Version/date:** Living documentation; exact package/docs version is not pinned in the page. Version to be captured at collection time.
- **Access date:** 2026-12-04
- **Source type:** Official framework documentation.
- **License:** LlamaIndex code is open source, but the documentation-site reuse license was not verified. Do not infer docs reuse terms from the package license.
- **Proposed disposition:** Approve with limitations.
- **Authority:** First-party maintainer documentation.
- **Accuracy:** Describes the framework's own node parsers and shows parameter behavior; verify against the matching release's API reference.
- **Freshness:** Living docs, but unpinned and subject to release changes.
- **Relevance:** Practical chunking, overlap, metadata propagation, and integration with ingestion transformations.
- **Traceability:** Official page URLs and stable headings are available; pin a release tag when collecting.
- **Licensing and reuse:** Docs terms are unclear; link/cite only until the docs license is confirmed.
- **Coverage:** Useful implementation patterns but LlamaIndex-specific and not an independent comparison of chunk quality.
- **Security and trust:** Code examples need dependency, data-flow, and privacy review before use; do not run snippets from a note automatically.
- **Limitations / what lifts them:** Vendor/framework bias, unpinned version, and unclear docs rights; record a specific release, verify license, and compare with ArchAI's selected stack.

## P03 — MTEB: Massive Text Embedding Benchmark

- **Domain:** D04
- **Authors/publisher:** Niklas Muennighoff, Nouamane Tazi, Loic Magne, Nils Reimers; EACL 2023, Association for Computational Linguistics.
- **Canonical URL:** https://aclanthology.org/2023.eacl-main.148/
- **Version/date:** May 2023; pp. 2014–2037; DOI 10.18653/v1/2023.eacl-main.148.
- **Access date:** 2026-12-04
- **Source type:** Peer-reviewed benchmark paper.
- **License:** ACL Anthology states post-2016 materials are CC BY 4.0. Benchmark datasets have their own terms; evaluate each dataset/model separately.
- **Proposed disposition:** Approve with limitations.
- **Authority:** Peer-reviewed EACL paper; maintained MTEB project and public leaderboard provide ongoing context.
- **Accuracy:** Paper documents benchmark tasks and reports that no one embedding model dominates every task; conclusions are limited to evaluated models/data.
- **Freshness:** Original paper is 2023; the MTEB benchmark continues to evolve, so use the paper for methodology and current leaderboard/project docs for model results.
- **Relevance:** Helps select embedding models based on retrieval and other task-specific performance rather than a single general score.
- **Traceability:** DOI, ACL Anthology record, paper, and project leaderboard are identifiable.
- **Licensing and reuse:** Paper CC BY 4.0; dataset and model licenses are separate and must be checked before reuse or deployment.
- **Coverage:** Broad tasks and datasets, but benchmark results may not represent ArchAI's language, document type, or domain distribution.
- **Security and trust:** Scores are not a privacy, security, or robustness guarantee; consider data leakage and benchmark contamination.
- **Limitations / what lifts them:** Age and benchmark/task mismatch; use current evaluation artifacts and a held-out ArchAI-specific test set, reviewing each model's terms.

## P04 — Sentence Transformers usage and semantic-search documentation

- **Domain:** D04
- **Publisher:** Sentence Transformers project / Hugging Face.
- **Canonical URLs:** https://sbert.net/docs/sentence_transformer/usage/usage.html and https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html
- **Version/date:** Living documentation; no fixed docs version is identified on the landing page. Pin package and chosen model separately.
- **Access date:** 2026-12-04
- **Source type:** Official open-source library documentation.
- **License:** Project code repository is Apache-2.0; that does not automatically grant the same license to the web docs or pretrained models. Review the specific model card/license.
- **Proposed disposition:** Approve with limitations.
- **Authority:** Maintainer documentation for a widely used embedding library.
- **Accuracy:** Provides first-party API semantics for encoding queries/documents and semantic search; confirm against the installed version.
- **Freshness:** Rolling docs include current model/API examples but are unpinned.
- **Relevance:** Directly relevant to embedding generation, query/document encoding, similarity search, and retrieve/rerank workflows.
- **Traceability:** Canonical docs URLs and linked API entries are stable enough to cite; pin a release before implementation.
- **Licensing and reuse:** Docs and pretrained-model rights must be examined per item; do not treat Apache-2.0 code as a blanket model or docs license.
- **Coverage:** Focused on the library, not comparative embedding quality, privacy, or architecture-neutral decision-making.
- **Security and trust:** Model provenance, deserialization format, remote code, and data flow should be reviewed; do not load arbitrary models from unverified publishers.
- **Limitations / what lifts them:** Library-specific, rolling, and model-license-dependent; pin the package, verify model cards/terms, and evaluate locally on representative data.

## P05 — Azure AI Search hybrid queries and Reciprocal Rank Fusion (RRF)

- **Domain:** D04
- **Publisher:** Microsoft Learn / Microsoft Azure AI Search (Foundry IQ).
- **Canonical URLs:** https://learn.microsoft.com/en-us/azure/search/hybrid-search-how-to-query and https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking
- **Version/date:** Living product documentation; versioned API references are included. Accessed 2026-12-04; review API stability labels when collecting.
- **Access date:** 2026-12-04
- **Source type:** Official vendor implementation documentation.
- **License:** Microsoft Learn site terms and code-example terms apply; no blanket documentation reproduction grant was verified for this exact page. Link/cite; check each sample's terms before copying.
- **Proposed disposition:** Approve with limitations.
- **Authority:** First-party Microsoft documentation for its hosted search service.
- **Accuracy:** Clearly describes the service's BM25/vector query fusion and RRF behavior; product behavior must not be generalized to every search stack.
- **Freshness:** Living docs with changing API versions and preview parameters.
- **Relevance:** Concrete examples of keyword-plus-vector retrieval, RRF result fusion, weighting, and query tuning.
- **Traceability:** Canonical Learn pages, API labels, section headings, and release links are available.
- **Licensing and reuse:** Terms depend on page content and sample; link/cite until exact rights are confirmed.
- **Coverage:** Practical but Azure-specific and potentially shaped by Microsoft product design; it does not independently establish which hybrid strategy is best.
- **Security and trust:** Apply tenant permissions, filtering, data residency, preview-feature, and service configuration reviews; avoid treating vendor guidance as independent assurance.
- **Limitations / what lifts them:** Vendor bias, rolling APIs, and page/sample reuse caveats; balance with neutral retrieval research and verify ArchAI's chosen database/search stack before applying.

## Approval boundary

P01–P05 are resolved as S25–S29 and collected. D04-4 Haystack remains separately on hold pending verification of its page, version, and documentation license. No other candidates are included. At the time this proposal update was recorded, Phase 5 had not started; the later D04 pilot status is in `COLLECTION_PROGRESS.md`.
