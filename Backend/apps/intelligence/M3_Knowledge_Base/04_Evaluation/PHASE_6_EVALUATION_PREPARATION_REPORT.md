# Phase 6 — Evaluation and metadata preparation (draft)

**Prepared:** 2026-12-05  
**Status:** Draft; human review required before scoring

## Evaluation artifacts

- `initial_30_questions.json` and `.csv`: exact workbook IDs Q01–Q30, original question wording, original answer points and proposed source IDs retained in separate `original_*` fields.
- `evaluation_dataset.json` and `.csv`: 103 English cases: the 30 original questions plus 73 corpus-grounded draft additions Q031–Q103. No additions target D06 or D09.
- `arabic_question_subset.json` and `.csv`: 10 Arabic question translations linked to their unchanged English question IDs; each is marked `unverified_translation`. Answer keys remain English.
- `evaluation_methodology.md`: review, support, translation and execution boundaries.

## Original questions marked needs human review (16)

- **Q02 — How do functional requirements differ from non-functional requirements? Give one example of each for an AI customer-support product.**
  - Original source proposal (preserved): S01, S02.
  - Missing evidence: **D01** — A reviewed, source-grounded example applying functional and non-functional requirements to an AI customer-support product.
- **Q03 — A stakeholder requests 'make the system fast'. How should this be converted into a testable requirement?**
  - Original source proposal (preserved): S01, S02.
  - Missing evidence: **D01** — A supported method/example for specifying workload, latency percentile, environment and acceptance threshold for a performance requirement.
- **Q04 — When might a modular monolith be more appropriate than microservices for a small graduation team?**
  - Original source proposal (preserved): S03, S04, S05.
  - Missing evidence: **D02** — Evidence for the small-team/graduation context and actual operational capacity; sources give general trade-offs, not an ArchAI verdict.
- **Q06 — What information should an Architecture Decision Record contain?**
  - Original source proposal (preserved): S05.
  - Missing evidence: **D02** — The source-grounded note does not specify all proposed ADR fields such as date and owners; review that part of the original scoring rubric.
- **Q09 — Explain normalization and give one reason a team might deliberately denormalize a read model.**
  - Original source proposal (preserved): S06.
  - Missing evidence: **D03** — A reviewed source establishing normalization and denormalization methods and trade-offs; the current D03 note explicitly says its source set does not teach a complete modeling method.
- **Q10 — What is the difference between an index and a database constraint?**
  - Original source proposal (preserved): S06.
  - Missing evidence: **D03** — The docs support the core difference between index and constraint purposes but do not establish which constraints are backed by indexes; that scoring detail needs a direct reference.
- **Q11 — What must be checked before adding pgvector to the team's PostgreSQL database?**
  - Original source proposal (preserved): S06, S07.
  - Missing evidence: **D03** — ArchAI server compatibility, database-role privileges, installed extension/version, vector dimensions and migration ownership must be confirmed; the curated docs do not establish the project state.
- **Q12 — When should a team consider relational storage rather than a document database?**
  - Original source proposal (preserved): S06.
  - Missing evidence: **D03** — A curated source-grounded relational-versus-document database comparison; current D03 docs do not cover it.
- **Q14 — Why is chunking necessary, and what trade-offs arise when chunks are too small or too large?**
  - Original source proposal (preserved): S17.
  - Missing evidence: **D04** — A sourced treatment of small-versus-large chunk context/relevance trade-offs; current docs identify chunk size/overlap as tunable but do not establish a universal trade-off.
- **Q15 — What metadata should be stored with a knowledge chunk to support trustworthy retrieval and citations?**
  - Original source proposal (preserved): S07, S17.
  - Missing evidence: **D04** — Complete chunk-metadata coverage, especially tenant/access-scope and embedding-model/version fields; project metadata decisions remain open.
- **Q17 — How should a RAG system respond when retrieval finds no sufficiently relevant evidence?**
  - Original source proposal (preserved): S15, S17.
  - Missing evidence: **D04** — A team-approved evidence threshold, abstention/routing and logging policy; no source or policy is selected here.
- **Q18 — Why must project-specific uploaded files be isolated from general shared knowledge?**
  - Original source proposal (preserved): S15.
  - Missing evidence: **D07** — Verified ArchAI project-file isolation and deletion/access-lifecycle controls; current guidance is generic.
- **Q22 — What UI states should a knowledge search or mentor response component handle?**
  - Original source proposal (preserved): S10, S11.
  - Missing evidence: **D06** — Partially supported by D06-PILOT-02/03 for HTTP failures, cancellation and accessible status messages. Human review remains required for ArchAI-specific states, permission behavior, timeout/retry policy and transitions.
- **Q25 — Give two controls that reduce the risk of a learner seeing another learner's uploaded project documents through RAG.**
  - Original source proposal (preserved): S13, S14, S15.
  - Missing evidence: **D07** — Verified project-file isolation controls/tests. Current docs do not confirm implemented RAG enforcement.
- **Q29 — What is the purpose of a regression test set for a RAG pipeline?**
  - Original source proposal (preserved): S16, S17.
  - Missing evidence: **D08** — A curated regression protocol for stable cases, corpus/config revisions, thresholds and rerun policy.
- **Q30 — What should a minimal CI pipeline run before accepting a backend change?**
  - Original source proposal (preserved): S08, S16, S19.
  - Missing evidence: **D09** — Partially supported by D09-PILOT-02/03 for workflow triggers, job/step structure, Python dependency-install/test mechanics and security. Human review remains required for ArchAI’s mandatory checks and branch policy.

For these questions, `expected_answer_points` contains only the supported subset (or is empty); the original answer text remains separately preserved and is not treated as verified.

Q23 is no longer in the human-review set: draft D06-PILOT-01/02 support the recorded answer points for labels/instructions, keyboard operation, textual error identification, and safe correction suggestions.

## Metadata drafts

- `05_Metadata/sources.json`: 29 catalog records.
- `05_Metadata/documents.json`: 42 curated documents, including six new D06/D09 pilot drafts.
- `05_Metadata/domains.json`: all nine workbook domains and current curated-document counts; D06 and D09 each have three draft documents; domain priorities remain P1.
- `05_Metadata/chunks_metadata_schema.json`: proposed future chunk metadata fields, without embedding/model/provider choices.
- `05_Metadata/manifest.json`: counts and SHA-256 hashes for the package files.

Only current catalog source IDs and existing curated document IDs are referenced. No source was added; no benchmark/evaluation run, embedding, model selection, or application code was created.
