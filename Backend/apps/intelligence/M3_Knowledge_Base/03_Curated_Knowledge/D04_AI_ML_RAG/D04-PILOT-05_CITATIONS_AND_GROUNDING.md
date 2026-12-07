---
doc_id: D04-PILOT-05
domain: D04
source_ids: [S15, S17, S21, S22, S23, S26]
source_versions:
  S15: OWASP Top 10 for LLM Applications 2026 edition
  S17: Ragas stable documentation, rolling/unpinned
  S21: arXiv v4, revised 2026-05-19
  S22: arXiv v4, revised 2021-04-12; NeurIPS 2020
  S23: NIST AI 600-1, published 2024-07-26
  S26: LlamaIndex living documentation; package/docs release unpinned
access_date: 2026-12-04 (curation; source-specific access dates listed below)
license_note: Original wording; links/citations only. S15 states CC BY-SA 4.0 unless otherwise specified; S17 docs license unverified; S21 item CC BY 4.0; S22 no general reuse grant verified; S23 NIST public-information exceptions apply; S26 documentation license unverified. No source passages copied.
review_status: draft
---

# Citations and grounding

## Distinguish the goals

A grounded answer is supported by the retrieved context; a citation makes the supporting source or passage inspectable. The RAG survey discusses verifiable attribution as a desired generator behavior and treats grounding/faithfulness, answer relevance, and correctness as distinct evaluation dimensions. Faithfulness to retrieved context does not by itself prove that the context is factually correct. [S21, §5](https://arxiv.org/html/2407.13193v4#S5) · [S21, §7.1](https://arxiv.org/html/2407.13193v4#S7.SS1)

The survey also notes that citations and abstention when information is missing are common requirements for RAG applications, while implementation approaches vary. This document therefore records a design principle—attach claims to traceable evidence and represent missing support explicitly—not a claim that a prompt alone guarantees citation accuracy. [S21, §5.4](https://arxiv.org/html/2407.13193v4#S5.SS4)

Ragas' current documentation lists context precision/recall and faithfulness metrics. These are useful named evaluation dimensions, but the documentation is rolling and these metrics do not replace manual verification of whether a citation supports a particular claim. [S17, metrics](https://docs.ragas.io/en/stable/concepts/metrics/) · [S17, faithfulness](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/faithfulness/)

## Evidence handling principles

- Keep a stable source identifier and a precise source location with each retrieved unit so a response can point back to the evidence. LlamaIndex documents child-node metadata inheritance, and the RAG survey discusses citations/provenance as supporting auditability. **ArchAI field design needs verification.** [S26, Node Parser Usage Pattern](https://developers.llamaindex.ai/python/framework/module_guides/loading/node_parsers/) · [S21, §9](https://arxiv.org/html/2407.13193v4#S9)
- Separate “supported by the retrieved text” from “factually correct.” The survey explicitly distinguishes answer faithfulness from correctness and notes that a faithful answer can still rely on incorrect context. [S21, §7.1](https://arxiv.org/html/2407.13193v4#S7.SS1)
- When evidence is missing, contradictory, or irrelevant, abstention or a qualified response is a behavior to specify and assess. The survey describes this challenge; it does not establish ArchAI's refusal policy. **Needs verification.** [S21, §7.2](https://arxiv.org/html/2407.13193v4#S7.SS2)
- Treat retrieved documents as untrusted input. OWASP 2026 identifies prompt injection, sensitive information disclosure, hidden context exposure, and vector/embedding weaknesses; NIST AI 600-1 supplies a broader risk-management profile. Map these risks to system-specific controls rather than assuming citations neutralize them. [S15, 2026 risk list](https://genai.owasp.org/top-10-for-llm-applications-2026/) · [S23, NIST AI 600-1](https://doi.org/10.6028/NIST.AI.600-1)

## Common mistakes

- Counting a citation marker as proof that the cited passage supports the nearby claim; verify claim-to-passage entailment. The survey distinguishes attribution/faithfulness from relevance and correctness. [S21, §7.1](https://arxiv.org/html/2407.13193v4#S7.SS1)
- Treating answer faithfulness as factual correctness; both need separate evidence and assessment. [S21, §7.1](https://arxiv.org/html/2407.13193v4#S7.SS1)
- Reusing stale, irrelevant, or conflicting retrieved context without signaling uncertainty; the survey identifies noise, missing evidence, and abstention as evaluation challenges. [S21, §7.2](https://arxiv.org/html/2407.13193v4#S7.SS2)
- Assuming RAG citations prevent prompt injection, data disclosure, or hidden-context risks; OWASP 2026 lists these as separate LLM-application risks. [S15, 2026 risk list](https://genai.owasp.org/top-10-for-llm-applications-2026/)
- Treating an automatic faithfulness score as a complete correctness check; Ragas metric names cover separate dimensions and the survey distinguishes correctness from faithfulness. [S17, faithfulness](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/faithfulness/) · [S21, §7.1](https://arxiv.org/html/2407.13193v4#S7.SS1)

## References and provenance

| ID | Edition / access date | License note | Source |
|---|---|---|---|
| S15 | OWASP 2026; accessed 2026-12-03 | CC BY-SA 4.0 unless otherwise specified; attribution/share-alike | [Official risk list](https://genai.owasp.org/top-10-for-llm-applications-2026/) |
| S17 | Rolling stable docs; accessed 2026-12-02 | Docs reuse license unverified; link/cite only | [Ragas metrics](https://docs.ragas.io/en/stable/concepts/metrics/) |
| S21 | arXiv v4 (2026-05-19); accessed 2026-12-04 | Item CC BY 4.0 | [§5 and §7](https://arxiv.org/html/2407.13193v4#S5) |
| S22 | arXiv v4 (2021-04-12), NeurIPS 2020; accessed 2026-12-04 | No general reuse grant verified; cited for foundational context only | [Original paper](https://arxiv.org/html/2005.11401v4) |
| S23 | NIST AI 600-1 (2024-07-26); accessed 2026-12-04 | NIST public information subject to marked/third-party exceptions | [Official profile](https://doi.org/10.6028/NIST.AI.600-1) |
| S26 | Living docs, unpinned; accessed 2026-12-04 | Docs license unverified; link/cite only | [Node Parser Usage Pattern](https://developers.llamaindex.ai/python/framework/module_guides/loading/node_parsers/) |

**Uncertainty:** The right granularity for citations, ArchAI's abstention behavior, source-authority rules, conflict resolution, and acceptance thresholds are **needs verification**. This pilot makes no application or policy decision.
