---
doc_id: D04-PILOT-02
domain: D04
source_ids: [S21, S25, S26]
source_versions:
  S21: arXiv v4, revised 2026-05-19
  S25: Findings of NAACL 2025, April 2025, pp. 2155–2177
  S26: LlamaIndex living documentation; package/docs release unpinned
access_date: 2026-12-04 (curation; source-specific access dates listed below)
license_note: Original wording; links and citations only. S21 item CC BY 4.0; S25 ACL paper CC BY 4.0; S26 documentation license unverified. No source passages or code copied.
review_status: draft
---

# Chunking for retrieval

## What chunking changes

Chunking divides a source document into smaller units that can be indexed and retrieved. The RAG survey treats corpus chunking as part of retriever construction; LlamaIndex's node-parser documentation describes parser outputs as nodes linked to parent documents, with document attributes and metadata inherited by child nodes. [S21, §3.1.1](https://arxiv.org/html/2407.13193v4#S3.SS1) · [S26, Node Parser Usage Pattern](https://developers.llamaindex.ai/python/framework/module_guides/loading/node_parsers/)

The two broad approaches directly compared by Qu et al. are fixed-size consecutive segments and semantic segments intended to preserve meaningful units. Their 2025 study covers document retrieval, evidence retrieval, and retrieval-based answer generation. Its publisher abstract reports that semantic chunking did not deliver consistent gains sufficient to justify its computational cost in those tested tasks. This is bounded evidence, not a universal result for every corpus or parser. [S25, ACL Anthology abstract and citation](https://aclanthology.org/2025.findings-naacl.114/)

LlamaIndex documentation illustrates that splitter configuration can include chunk size and overlap, and that parsers can be used in ingestion transformations. Those values are examples in framework documentation; they are not recommended ArchAI settings. [S26, Standalone and Transformation Usage](https://developers.llamaindex.ai/python/framework/module_guides/loading/node_parsers/#standalone-usage)

## Working principles for the pilot

- Treat segmentation strategy and chunk-size/overlap as tunable design choices, not constants established by these sources. The cited papers and docs do not identify an ArchAI-optimal configuration. **Needs verification:** choose using representative ArchAI retrieval and answer evidence, once separately authorized evaluation work exists. [S21, §7](https://arxiv.org/html/2407.13193v4#S7) · [S25](https://aclanthology.org/2025.findings-naacl.114/)
- Preserve the relationship between each chunk and its parent/source metadata so retrieved evidence can be traced. The parser documentation supports metadata inheritance; which exact fields ArchAI needs remains **needs verification**. [S26, Node Parser Usage Pattern](https://developers.llamaindex.ai/python/framework/module_guides/loading/node_parsers/)
- Compare simple segmentation with more costly semantic methods instead of assuming semantic chunking wins. The S25 findings are limited to the study's tasks and setup. [S25, ACL Anthology record](https://aclanthology.org/2025.findings-naacl.114/)

## Common mistakes

- Assuming semantic chunking always improves retrieval or answer quality; the controlled study reports no consistent gain across its three task types. [S25](https://aclanthology.org/2025.findings-naacl.114/)
- Copying framework example sizes into production as if they were universal defaults; the official page shows API usage, not ArchAI-calibrated values. [S26, Standalone Usage](https://developers.llamaindex.ai/python/framework/module_guides/loading/node_parsers/#standalone-usage)
- Losing source metadata when splitting; source attribution downstream depends on retaining traceable document relationships. [S26, Node Parser Usage Pattern](https://developers.llamaindex.ai/python/framework/module_guides/loading/node_parsers/)
- Optimizing only for chunk boundaries while ignoring retrieval and generation outcomes; the survey describes RAG performance as an interaction of retriever and generator. [S21, §7](https://arxiv.org/html/2407.13193v4#S7)

## References and provenance

| ID | Edition / access date | License note | Source |
|---|---|---|---|
| S21 | arXiv v4 (2026-05-19); accessed 2026-12-04 | Item CC BY 4.0; attribute if reusing | [§3.1.1 and §7](https://arxiv.org/html/2407.13193v4#S3.SS1) |
| S25 | NAACL Findings 2025; accessed 2026-12-04 | ACL post-2016 paper CC BY 4.0 | [Publisher record](https://aclanthology.org/2025.findings-naacl.114/) |
| S26 | Living docs, unpinned; accessed 2026-12-04 | Documentation license not verified; link/cite only | [Node Parser Usage Pattern](https://developers.llamaindex.ai/python/framework/module_guides/loading/node_parsers/) |

**Uncertainty:** No source here establishes ideal chunk size, overlap, parser, or language/document-specific strategy for ArchAI; each is **needs verification**.
