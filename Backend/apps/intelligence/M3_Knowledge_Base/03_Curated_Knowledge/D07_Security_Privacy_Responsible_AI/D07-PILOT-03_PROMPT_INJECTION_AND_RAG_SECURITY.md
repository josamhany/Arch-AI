---
doc_id: D07-PILOT-03
domain: D07
source_ids: [S15, S14]
source_versions:
  S15: OWASP Top 10 for LLM Applications 2026
  S14: OWASP ASVS 5.0.0
access_date: 2026-12-05
license_note: Original wording with citations only. S15 page states CC BY-SA 4.0 unless otherwise specified; S14 is CC BY-SA 4.0. No passages copied.
review_status: draft
---

# Prompt injection and RAG security

## Treat retrieved material as untrusted input

OWASP’s 2026 LLM Top 10 describes prompt injection as input—including retrieved content, tool output, and persistent memory—that can change model behavior in unintended ways. It notes that models do not reliably distinguish instructions from data. In a RAG flow, a retrieved passage can therefore carry hostile or misleading instructions even when the user’s query is benign. [S15, LLM01:2026 Prompt Injection](https://genai.owasp.org/llm2026/llm012026-prompt-injection/)

The same entry describes RAG corpus poisoning and cross-session propagation: a tainted document can affect later sessions that retrieve it. The 2026 Vector and Embedding Weaknesses entry adds risks at the vector-store and retrieval layer. Treat document ingestion, vector indexing, retrieval, and generation as one security path; controls at only the chat-input boundary do not cover indirect prompt injection. [S15, LLM01:2026 Prompt Injection](https://genai.owasp.org/llm2026/llm012026-prompt-injection/) · [S15, LLM05:2026 Data and Model Poisoning](https://genai.owasp.org/llm2026/llm052026-data-and-model-poisoning/) · [S15, LLM09:2026 Vector and Embedding Weaknesses](https://genai.owasp.org/llm2026/llm092026-vector-and-embedding-weaknesses/)

OWASP also treats retrieved chunks and embeddings as potential disclosure surfaces. Its sensitive-information guidance warns that post-generation filtering cannot undo private content already supplied to the model and recommends authorizing before retrieval. This links D07 controls to D04’s RAG ingestion and retrieval design: content provenance, retrieval authorization, and handling of untrusted instructions should be documented together. [S15, LLM02:2026 Sensitive Information Disclosure](https://genai.owasp.org/llm2026/llm022026-sensitive-information-disclosure/) · [S15, LLM09:2026 Vector and Embedding Weaknesses](https://genai.owasp.org/llm2026/llm092026-vector-and-embedding-weaknesses/) · [D04 knowledge index](../D04_AI_ML_RAG/README.md)

ASVS 5.0.0 requires sensitive data to be identified and classified and calls for protection controls consistent with that classification. Apply that as a verification baseline around the data supplied to a model, while treating LLM-specific prompt-injection mitigations as a separate risk area described by S15. [S14, ASVS v5.0.0 PDF, PDF pp. 83–84](../../02_Raw_Sources/D07_Security_Privacy_Responsible_AI/S14_ASVS_v5.0.0.pdf#page=83) · [S15, LLM01:2026 Prompt Injection](https://genai.owasp.org/llm2026/llm012026-prompt-injection/)

## Common mistakes

- Assuming retrieved text is safe because it came from the project’s own corpus.
- Relying on a system prompt or text filter as the only prompt-injection defense.
- Applying access checks after private chunks have already entered the model context.
- Treating an embedding store as harmless merely because it does not hold plain-text documents.

## Needs verification

- ArchAI’s ingestion trust levels, document provenance, retrieval authorization, and vector-store boundaries need implementation-level verification.
- Whether prompt-injection defenses are effective against adaptive or multimodal inputs is not established for ArchAI; OWASP describes the risk and limits of individual mitigations, not ArchAI’s implementation.
- Isolation of files and retrieval results between different projects/users remains an explicit open requirement, not an assumed control.
