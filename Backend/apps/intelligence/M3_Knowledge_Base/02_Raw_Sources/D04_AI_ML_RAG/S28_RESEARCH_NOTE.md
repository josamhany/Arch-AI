# S28 — Sentence Transformers Usage and Semantic Search Documentation

**Domain:** D04  
**Publisher:** Sentence Transformers project / Hugging Face  
**Canonical sources:** https://sbert.net/docs/sentence_transformer/usage/usage.html and https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html  
**Version/date:** Living documentation; package/docs version not pinned. Pretrained model licenses are model-specific.  
**Access date:** 2026-12-04  
**Source type:** Official open-source library documentation  
**License/reuse:** Project code repository is Apache-2.0; documentation-site and individual model licenses are separate and were not verified here. Link/cite only; no examples copied.

## Verification and collection status

Verified current first-party usage and semantic-search pages. They describe embeddings, query/document encoding, model task fit, and retrieve/rerank workflows. This is a web-only note; no package or model was downloaded.

## Citation and relevant locations

- [Usage and model encoding](https://sbert.net/docs/sentence_transformer/usage/usage.html)
- [Semantic Search](https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html)
- [Project repository](https://github.com/UKPLab/sentence-transformers)

## Eight-criteria quality review

**Final status: Approved with limitations.**

- **Authority:** Maintainer documentation for the Sentence Transformers library.
- **Accuracy:** Current API guidance checked against official docs; verify behavior against a pinned package release.
- **Freshness:** Rolling docs with current examples, but no fixed documentation version.
- **Relevance:** Covers embedding creation, asymmetric query/document encoding, semantic search, and reranking.
- **Traceability:** Canonical project documentation and repository linked; pin release and model identifiers for reproducibility.
- **Licensing and reuse:** Apache-2.0 code license does not establish docs-site or model rights; review each model card and docs terms.
- **Coverage:** Library-focused; does not compare all embedding models or guarantee fit to ArchAI workloads.
- **Security and trust:** Verify model publisher, artifact provenance, remote-code settings, and data handling before use.

**Limitations / what lifts them:** Unpinned rolling docs, model-specific rights, and library perspective; pin package/model versions and verify each applicable license and data-flow decision.
