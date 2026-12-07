---
doc_id: D04-PILOT-01
domain: D04
source_ids: [S21, S22, S15, S17, S26]
source_versions:
  S21: arXiv v4, revised 2026-05-19
  S22: arXiv v4, revised 2021-04-12; NeurIPS 2020
  S15: OWASP Top 10 for LLM Applications 2026 edition
  S17: Ragas stable documentation, rolling/unpinned
  S26: LlamaIndex living documentation; package/docs release unpinned
access_date: 2026-12-04 (curation; source-specific access dates listed below)
license_note: Original wording; link/cite only. S21's arXiv item is CC BY 4.0; S22 has no general reuse grant verified; S15 states CC BY-SA 4.0 unless otherwise specified; S17 and S26 documentation reuse licenses unverified. No passages copied.
review_status: draft
---

# RAG basics

## Purpose and boundaries

Retrieval-augmented generation (RAG) combines a retriever that selects external information with a generator that produces a response conditioned on the query and retrieved material. The foundational Lewis et al. paper describes a model that brings retrieved passages into generation; the later survey presents a broader pipeline with indexing, retrieval, fusion, and generation stages. [S22, §§2–3](https://arxiv.org/html/2005.11401v4#S2) · [S21, §§2–5](https://arxiv.org/html/2407.13193v4#S2)

For this pilot, think of the system as two linked paths: **prepare the knowledge** (parse documents, divide them into retrievable units, encode or otherwise index them) and **answer a query** (retrieve candidates, assemble relevant context, then generate). These are conceptual stages in the RAG survey, not an ArchAI implementation specification. [S21, §3.1](https://arxiv.org/html/2407.13193v4#S3.SS1) · [S21, §3.2](https://arxiv.org/html/2407.13193v4#S3.SS2) · [S21, §5.1](https://arxiv.org/html/2407.13193v4#S5.SS1)

RAG can provide a route to external evidence, but retrieval alone does not guarantee that the retrieved material is relevant, correct, current, or faithfully reflected in the answer. The survey distinguishes retrieval quality, answer faithfulness/grounding, answer relevance, and answer correctness; these dimensions can fail independently. [S21, §7.1](https://arxiv.org/html/2407.13193v4#S7.SS1)

## Practical reading of the pipeline

1. **Prepare sources with provenance.** Keep the original source identity and location associated with derived text units. LlamaIndex's current node-parser documentation describes child nodes inheriting document attributes and metadata; this is an implementation example, not a selected ArchAI dependency. [S26, Node Parser Usage Pattern](https://developers.llamaindex.ai/python/framework/module_guides/loading/node_parsers/)
2. **Retrieve evidence for a query.** Retrieval might be lexical, vector-based, or combined. The RAG survey distinguishes sparse/lexical and dense representations and describes query encoding and retrieval. [S21, §3.1.2](https://arxiv.org/html/2407.13193v4#S3.SS1) · [S21, §3.2](https://arxiv.org/html/2407.13193v4#S3.SS2)
3. **Pass selected context to the generator.** The generator should use retrieved information and ideally provide verifiable attribution; the survey notes this as a design goal rather than a guarantee. [S21, §5](https://arxiv.org/html/2407.13193v4#S5)
4. **Assess retrieval and generation separately.** Ragas documents metrics such as context precision/recall and faithfulness. The source's documentation is rolling and its license is unverified, so these are examples of evaluation dimensions, not a prescribed ArchAI test plan. [S17, metrics index](https://docs.ragas.io/en/stable/concepts/metrics/) · [S21, §7](https://arxiv.org/html/2407.13193v4#S7)

## Common mistakes

- Treating retrieved passages as automatically true or current; assess source quality and distinguish faithfulness to context from factual correctness. [S21, §7.1](https://arxiv.org/html/2407.13193v4#S7.SS1)
- Treating a generator's fluent answer as evidence that retrieval succeeded; retrieval and generation are distinct components with separate failure modes. [S21, §7](https://arxiv.org/html/2407.13193v4#S7)
- Assuming a historical foundational architecture is a current production recipe; S22 is a 2020 paper and the catalog review limits it to foundational context. [S22, §6](https://arxiv.org/html/2005.11401v4#S6)
- Treating RAG as a security boundary by itself; OWASP 2026 includes vector/embedding weaknesses and hidden-context exposure among LLM-application risks. Apply risk-specific review. [S15, 2026 risk list](https://genai.owasp.org/top-10-for-llm-applications-2026/)

## References and provenance

| ID | Edition / access date | License note | Source |
|---|---|---|---|
| S21 | arXiv v4 (2026-05-19); accessed 2026-12-04 | Item CC BY 4.0; attribute if reusing | [Survey, §§2–7](https://arxiv.org/html/2407.13193v4) |
| S22 | arXiv v4 (2021-04-12), NeurIPS 2020; accessed 2026-12-04 | No general paper reuse license verified; link/cite | [Foundational paper, §2](https://arxiv.org/html/2005.11401v4#S2) |
| S15 | OWASP 2026; accessed 2026-12-03 | CC BY-SA 4.0 unless otherwise specified; no text reproduced | [Official 2026 edition](https://genai.owasp.org/top-10-for-llm-applications-2026/) |
| S17 | Rolling stable docs; accessed 2026-12-02 | Documentation reuse license unverified; link/cite | [Ragas metrics](https://docs.ragas.io/en/stable/concepts/metrics/) |
| S26 | Living docs, unpinned; accessed 2026-12-04 | Docs license unverified; link/cite only | [Node Parser Usage Pattern](https://developers.llamaindex.ai/python/framework/module_guides/loading/node_parsers/) |

**Uncertainty:** Current production choices, component versions, ArchAI data handling, and the project's required grounding behavior need verification before implementation.
