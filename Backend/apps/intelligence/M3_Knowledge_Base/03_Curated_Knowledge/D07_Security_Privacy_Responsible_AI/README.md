# D07 — Security, Privacy & Responsible AI

**Priority:** P0 (preserved from the workbook)  
**Scope:** Core  
**Status:** Phase 5 pilot complete; five original-worded knowledge drafts await review.

## Workbook topics

Threat modeling; access control; authentication; secrets; input validation; injection; file upload security; data isolation; encryption; logging; privacy; prompt injection; sensitive data disclosure; supply-chain risks.

## Pilot documents

| Document | Coverage | Sources |
|---|---|---|
| [D07-PILOT-01 — Threat modeling and verification](D07-PILOT-01_THREAT_MODELING_AND_VERIFICATION.md) | Security risks, threat records, ASVS verification baseline | S12, S14 |
| [D07-PILOT-02 — API authorization and data boundaries](D07-PILOT-02_API_AUTHORIZATION_AND_DATA_BOUNDARIES.md) | Object/action/property authorization; data boundaries | S12, S13, S14 |
| [D07-PILOT-03 — Prompt injection and RAG security](D07-PILOT-03_PROMPT_INJECTION_AND_RAG_SECURITY.md) | Priority topic; indirect injection, corpus poisoning, vector risks; cross-reference to D04 | S14, S15 |
| [D07-PILOT-04 — Input, data, and logging controls](D07-PILOT-04_INPUT_DATA_LOGGING_CONTROLS.md) | Validation, secrets, sensitive data, logging | S12, S14 |
| [D07-PILOT-05 — Supply chain, limits, and failures](D07-PILOT-05_SUPPLY_CHAIN_LIMITS_AND_FAILURES.md) | Software/AI supply chain, resource limits, exceptional paths | S12, S13, S14, S15 |

Each document has the approved metadata header, original wording, source citations, common mistakes, and explicit **needs verification** items. For ASVS, references identify exact pages in the preserved v5.0.0 PDF. Web citations point directly to the official risk entry pages whose titles and content were checked on 2026-12-05.

## Project-specific boundaries

ArchAI’s implementation and policy are not inferred from general guidance. In particular, isolation of user files, retrieved chunks, and generated answers between projects/users remains a requirement to verify against the actual architecture and tests. Threat-model ownership, ASVS verification scope, secrets, uploads, logging, resource limits, and incident response also require team evidence.

## Collection status

Phase 5 D07 pilot: complete as draft, awaiting review. Only approved sources S12–S15 were used. No new sources, downloads, embeddings, evaluation questions, or application code were created. The D08 pilot and its requested supplement are also complete as drafts.
