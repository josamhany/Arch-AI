# Phase 1 — Project and Workbook Inspection Report

**Project:** Model2Product AI (ArchAI)  
**Inspection date:** 2026-12-02  
**Scope:** Phase 1 only, as required by the execution control in `writing-block.md`.  
**Repository:** `Arch-AI/`  
**Workbook:** `M3_Knowledge_Base_Preparation.xlsx` (original left unchanged)

## Executive summary

ArchAI is currently a Django modular monolith whose implemented scope is primarily Member 1's learner platform. Cross-member functionality is represented by shared Python Protocols/DTOs and mock services. M3's `apps/intelligence/` directory contains only a README placeholder; there is no implemented knowledge ingestion, extraction, retrieval, RAG, competency engine, embedding, or vector persistence in the inspected code. The project has PostgreSQL runtime configuration, but pgvector enablement/version/permissions remain an open integration item. Project file upload and authenticated download exist, while extraction is deferred: uploaded records start with `extraction_status="pending"`, and discovery forwards an empty text value.

The preparation workbook contains the approved nine-domain plan, 20 proposed source entries, 30 evaluation questions, 10 team decisions, and an eight-criterion source quality rubric. It is suitable as the initial planning baseline. This inspection did not collect external sources or start later repository phases.

## What was inspected

### Repository structure and implementation evidence

Enumerated the repository files and inspected the root handoff, backend README, integration registry, architecture/API/specification and assumptions documents; Django configuration and dependency files; contracts, DTOs, enums, registry and knowledge mock; project models/services/views and file/discovery tests; workspace service; and the intelligence placeholder README. The repository includes Django apps for accounts, onboarding, projects, workspace, progress, gamification, instructor, contracts and core. Orchestration, intelligence and engineering are placeholders owned by M2, M3 and M4 respectively. Frontend assets are Django templates, CSS and vanilla JavaScript ES modules.

### Workbook

Opened and read all five worksheets, including all populated rows:

| Sheet | Inspected content |
|---|---|
| Knowledge Domains | 9 domains, priorities, topics, project evidence, source families and scope |
| Official Sources | 20 source records (S01–S20) across the nine domains |
| 30 Eval Questions | 30 questions (Q01–Q30), expected answers, expected source IDs, difficulty and type |
| Team Decisions | 10 open decisions (DEC-01–DEC-10) and required participants/questions |
| Source Quality Rubric | 8 review criteria and accept/reject guidance |

The Excel workbook was opened read-only and was not modified.

## Verified implementation facts

- **Architecture and stack:** Django 5.2 (`Django>=5.2,<5.3`), DRF (`djangorestframework>=3.15`), Python 3.12+ per project docs, PostgreSQL runtime configuration, Django templates, CSS and browser-native JavaScript modules. The configured test settings specify SQLite. No frontend build framework is listed.
- **Service boundaries:** `apps/contracts/ports.py` defines synchronous `KnowledgePort.get_competency(user_id, project_id)` and `get_sources_for_message(project_id, message_id)`. DTOs include `CompetencyDTO` and `SourceRefDTO`; `FileInput` carries `file_id`, name, MIME type and text. The shared contract is labeled draft/open in integration docs.
- **Knowledge mock:** `MockKnowledge` maps profile `skills_scores` into competency DTOs and returns no message sources/citations. The registry maps the real knowledge backend to `apps.intelligence.services.KnowledgeService`, but that implementation is absent. `SERVICE_BACKENDS` defaults to mocks; HTTP backends are not implemented.
- **Competency status:** No real competency evidence/rubric engine is implemented. The mock reads existing profile scores (0–100); DEC-04 leaves competency areas/rubric/evidence contract for M2 and M3 agreement.
- **Project uploads:** `ProjectFile` stores original file metadata, SHA-256, file location, `extracted_text`, and `extraction_status`. `FileService` validates extension and size and saves the original upload. The file tests verify upload/download and the pending/empty extraction state.
- **Discovery handoff:** `DiscoveryService` selects project-owned files and constructs `FileInput` objects with `text=""` before calling `MentorPort`. Integration item INT-011 is marked BLOCKED for extracted-text handoff. Ownership of extraction and the method for passing extracted content remain to be agreed.
- **Database/vector:** Runtime settings are PostgreSQL-capable and project docs describe a single PostgreSQL database. No pgvector extension setup or vector model/migration exists in the inspected project. INT-012 is open; DEC-03 and DEC-06 leave database permissions/version and embedding model/dimensions unresolved.
- **Security boundary:** Project membership is used to scope project access; file downloads require membership. Upload allow-list is `.pdf`, `.docx`, `.txt`, `.md`; configured default maximum is 10 MiB. The repo docs state private file storage and authenticated downloads. RAG-specific tenant filters and deletion/access lifecycle are not implemented here.
- **Tests:** Contract tests exercise the KnowledgePort mock; project tests cover uploads and discovery. Tests were inspected but not run, consistent with the instruction not to run tests unless asked.

## Documentation claims versus code

Project handoff and architecture documents describe the application as M1 platform infrastructure and explicitly classify real M2/M3/M4 services as not built. The inspected code supports those claims for M3: the intelligence app is a README placeholder, while the registry targets a real class path not present in the listed files. The handoff says file extraction is deferred; code confirms that uploads remain pending and discovery sends empty text. The docs describe PostgreSQL as the runtime database while test settings use SQLite, so these are different environments rather than conflicting runtime claims.

The handoff describes a broader working platform, but this inspection's M3 conclusions are limited to the concrete files listed above; no claim is made here that every application feature or endpoint was independently re-verified.

## Responsibility and integration map

- **M1:** Platform and learner experience, including accounts, onboarding, projects, uploads/storage, workspace gateways, progress, gamification, instructor views, shared contract draft, and service configuration.
- **M2:** Orchestration/AI Tech Lead workflow, mentor service and stage/decision behavior.
- **M3:** Intelligence layer: knowledge base, document ingestion/extraction handoff, chunking, embeddings, retrieval/RAG, citations, competency engine and AI evaluation pipeline.
- **M4 (verified against the documented task split and handoff):** Engineering Artifacts, Tools, and Delivery: artifacts, scaffolds, sandbox, tests, export, GitHub, and DevOps. The detailed handoff also covers EngineeringPort, artifact formats and approval semantics, exports/download behavior, storage/deployment decisions, Docker/production static and media setup, and CI checks. The root handoff confirms artifact generation, sandbox, and ZIP/GitHub export. Caveat: Backend/docs/SPEC.md says the split came from a chat, was not final, and is assumed to stand (A-001). This is the documented assignment, but final team confirmation is not independently verified.

These ownership assignments are stated in project handoff and architecture documents; implementation status above is separately based on code inspection.

## M3 integration requirements and unresolved decisions

1. **KnowledgePort (INT-003):** implement the real provider behind the existing interface and satisfy shared contract tests; agree retrieval/citation data shape with M2 where needed.
2. **File extraction handoff (INT-011 / DEC-02):** agree caller, file reference/content transfer, extracted text/metadata, error states, storage and permission checks. Current discovery passes blank text.
3. **PostgreSQL/pgvector (INT-012 / DEC-03):** confirm server and extension versions, availability, migration permissions and deployment ownership.
4. **Embedding choice (DEC-06):** agree provider/model, Arabic/English coverage, vector dimensions, cost/privacy/latency, versioning and re-embedding before schema lock.
5. **Shared contract freeze (INT-002 / DEC-05):** DTOs and enums remain draft pending review by all members.
6. **Competency contract (DEC-04):** agree areas, rubric dimensions/weights, evidence shape, score range and update/idempotency behavior.
7. **Corpus ownership/access (DEC-07):** agree shared versus project-private knowledge, tenant scoping, deletion/versioning and auditing.
8. **Retrieval/citations (DEC-08):** settle top-k, relevance threshold, hybrid retrieval/reranking, abstention and citation format before integration.
9. **Licensing and ingestion policy (DEC-09):** settle when to store full text versus excerpts/links and attribution requirements before bulk ingestion.
10. **MVP coverage (DEC-10):** team approval of P0 coverage and the intended scope of P1 frontend/DevOps content.

DEC-01 through DEC-10 are all recorded as open in the workbook; DEC-01, DEC-02, DEC-03, DEC-04, DEC-05, DEC-06, DEC-07, DEC-08, DEC-09 and DEC-10 should not be treated as decisions made by this report. The workbook says some block integration/schema/bulk ingestion while not blocking independent source preparation.

## Workbook assessment for planning

The nine domains and P0/P1 levels are explicit. P0: D01–D05, D07 and D08. P1: D06 and D09. The initial catalog covers recognized official or institutional sources and flags version, vendor-bias, permissions or scope considerations in its review notes. The 30 questions span all nine domains and already include expected answers and source IDs. A later phase should preserve these originals and validate the links between each expected source ID and the eventual reviewed catalog; no answers or source quality statuses were independently validated against external sources in Phase 1.

## Proposed knowledge architecture (recommendation only)

For later phases, keep source records and provenance separate from curated domain documents; preserve original source files unchanged; represent documents and chunks with stable source/document IDs, source location/version/access date, content hash and project/access scope; and keep retrieved text untrusted. Organize the corpus by the workbook's nine domains and link project-specific explanations to verified ArchAI evidence. Do not lock a vector dimension, embedding model, database migration, or final retrieval contract until the relevant team decisions are approved.

## Limitations and blockers

- This is a repository/workbook inspection only. No source websites were reviewed, downloaded or quality-scored; no corpus or evaluation dataset was created.
- Contract documentation and team decisions are drafts/open. In particular, extraction handoff, pgvector provisioning, embeddings, competency rubric, access model, licensing and retrieval behavior require team alignment.
- The inspection report is the only Phase 1 deliverable created. Later phases and broader repository generation are intentionally not started pending explicit approval.
- No tests or runtime checks were executed.

## Recommended next steps (approval required by execution control)

1. Review this report and resolve or assign the listed integration decisions.
2. Explicitly approve Phase 2 (knowledge repository architecture/directory setup) before that phase begins.
3. After each phase, review the deliverables and explicitly authorize the next phase, as required by `writing-block.md`.


### M4 responsibility verification (Phase 2 preflight)

The original short description of M4 was incomplete. Cross-checking Backend/docs/SPEC.md (four-way task split and M4 handoff) with HANDOFF.md, Backend/docs/ARCHITECTURE.md, and Backend/INTEGRATION.md confirms the documented M4 scope: Engineering Artifacts, Tools, and Delivery — artifacts, scaffolds, sandbox, tests, export, GitHub, and DevOps. The detailed handoff additionally assigns EngineeringPort, artifact formats and approval semantics, exports/download URLs, storage and deployment decisions, Docker/production static and media setup, and CI checks. The root handoff confirms artifact generation, sandbox, and ZIP/GitHub export.

Approval caveat: the specification says the split originated in a chat, was not final, and is assumed to stand as A-001. This report records the project-documented assignment; final team approval is not independently established by these files.
