---
doc_id: D04-PILOT-03
domain: D04
source_ids: [S07, S21, S27, S28]
source_versions:
  S07: pgvector v0.8.7 (2026-10-01)
  S21: arXiv v4, revised 2026-05-19
  S27: EACL 2023, May 2023, pp. 2014–2037
  S28: Sentence Transformers living documentation; release unpinned
access_date: 2026-12-04 (curation; source-specific access dates listed below)
license_note: Original wording; links/citations only. S07 MIT; S21 and S27 ACL/arXiv paper items CC BY 4.0; associated benchmark data/models have separate terms; S28 docs and model licenses unverified. No model or dataset downloaded.
review_status: draft
---

# Embeddings for retrieval

## Role in a retrieval pipeline

An embedding is a numerical vector representation produced from an input such as a text chunk. The RAG survey describes dense encodings as vectors used for similarity-based retrieval and distinguishes them from sparse encodings that emphasize lexical features. [S21, §3.1.2](https://arxiv.org/html/2407.13193v4#S3.SS1)

For query-to-document retrieval, the query and candidate texts are encoded and compared by a retrieval system. Sentence Transformers documentation describes bi-encoder models that produce fixed-size representations, with similarity search as a common use and cross-encoder reranking as a possible second stage. Its current docs also distinguish query and document encoding methods. [S28, Usage](https://sbert.net/docs/sentence_transformer/usage/usage.html)

MTEB's central caution for selection is that one embedding method does not dominate all evaluated tasks. The paper spans eight task types; the benchmark's results should be treated as comparative evidence for its evaluated datasets, not a guarantee about ArchAI's language, corpus, or query distribution. [S27, ACL Anthology record and abstract](https://aclanthology.org/2023.eacl-main.148/)

In a PostgreSQL/pgvector context, the extension provides vector types, distance operators, and approximate or exact search options. That describes database capability, not a model choice or a claim that ArchAI's installed PostgreSQL has pgvector enabled. The source note records project privilege/availability as unresolved. [S07, official README and indexing section](https://github.com/pgvector/pgvector#querying) · [S07 research note](../../02_Raw_Sources/D03_Data_Database_Engineering/S07_RESEARCH_NOTE.md)

## Selection and traceability

- Choose evaluation tasks that resemble the intended retrieval use; MTEB's multi-task design cautions against selecting from a single semantic-similarity score alone. [S27](https://aclanthology.org/2023.eacl-main.148/)
- Pin the model identifier and revision, encoding mode, dimensions, distance/similarity convention, and index/query configuration in any future design record. This is a reproducibility recommendation derived from the benchmark's model/task dependence and the library's separate query/document encoding API. **Needs verification:** ArchAI-specific metadata fields and model-license terms. [S27](https://aclanthology.org/2023.eacl-main.148/) · [S28, Usage](https://sbert.net/docs/sentence_transformer/usage/usage.html)
- Treat model selection and vector storage as separate decisions. pgvector documents database-side vector search; it does not identify which embedding model best serves a product workload. [S07, Indexing](https://github.com/pgvector/pgvector#indexing)

## Common mistakes

- Assuming an embedding model that scores well on one task will lead on every task; MTEB reports no single method dominates all tasks. [S27](https://aclanthology.org/2023.eacl-main.148/)
- Treating a library's example model as a recommendation for ArchAI; Sentence Transformers illustrates APIs, while model suitability and terms vary by model. [S28, Usage](https://sbert.net/docs/sentence_transformer/usage/usage.html)
- Conflating lexical search, dense-vector retrieval, and reranking; the survey describes sparse and dense representations separately, and Sentence Transformers describes reranking as a separate possible stage. [S21, §3.1.2](https://arxiv.org/html/2407.13193v4#S3.SS1) · [S28](https://sbert.net/docs/sentence_transformer/usage/usage.html)
- Assuming database extension availability or model rights from the presence of a source link; S07's project privilege check and S28's model-specific license review remain distinct. [S07](https://github.com/pgvector/pgvector) · [S28](https://sbert.net/docs/sentence_transformer/usage/usage.html)

## References and provenance

| ID | Edition / access date | License note | Source |
|---|---|---|---|
| S07 | pgvector v0.8.7; accessed 2026-12-02 | MIT; retain notices if reproducing permitted material | [Official repository](https://github.com/pgvector/pgvector/tree/v0.8.7) |
| S21 | arXiv v4 (2026-05-19); accessed 2026-12-04 | Item CC BY 4.0 | [§3.1.2](https://arxiv.org/html/2407.13193v4#S3.SS1) |
| S27 | EACL 2023; accessed 2026-12-04 | Paper CC BY 4.0; data/model terms separate | [Publisher record](https://aclanthology.org/2023.eacl-main.148/) |
| S28 | Living docs, unpinned; accessed 2026-12-04 | Docs/model rights not verified | [Usage docs](https://sbert.net/docs/sentence_transformer/usage/usage.html) |

**Uncertainty:** Model, language, task and serving constraints, pgvector availability, and the project's precise similarity convention are **needs verification**.
