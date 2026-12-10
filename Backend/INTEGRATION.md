# Integration registry

## Read this first

1. Read `docs/CONVENTIONS.md`.
2. Read `apps/contracts/` for the shared enums, DTOs, ports, and events as they
   are implemented.
3. Identity is Django session auth with `request.user` and UUID user IDs. Port
   calls receive `user_id` and `project_id`, never `request`.
4. See section 8.4 of `docs/SPEC.md` for table ownership and FK rules.
5. Port implementations satisfy the Protocol and shared tests, and are selected
   through `SERVICE_BACKENDS`.
6. Publish cross-member events through the shared `EventSink`.
7. The mock-to-real switch is described in section 11.6 of `docs/SPEC.md`.
8. Track assumptions in `docs/ASSUMPTIONS_LOG.md`; discuss open decisions here.
9. Search code comments with `grep -R "TODO(M" apps`.

## Contract versions

| Contract | Version | Status |
|---|---:|---|
| `apps/contracts` | 1.0.0 | Draft |
| API `/api/v1/` | 1 | Draft |

## Open integration items

| ID | Item | Owner (provides) | Approval | Status | Where |
|---|---|---|---|---|---|
| INT-001 | MentorPort implementation | M2 | M2 | IMPLEMENTED | `apps/contracts/ports.py`; real `apps/orchestration/services.py` |
| INT-002 | Enum values and DTO freeze | All | M2, M3, M4 | OPEN | `apps/contracts/enums.py`, `dtos.py` |
| INT-003 | KnowledgePort and decision evaluator | M3 | M3 | IMPLEMENTED | `apps/intelligence/services.py`, `evaluation.py`; deterministic evaluator and embedding-dimension guard |
| INT-004 | EngineeringPort, artifact approval, exports | M4 | M4 | IMPLEMENTED | `apps/engineering/`; GitHub export awaits authorization |
| INT-005 | EventSink publishing | M2, M4 publish; M1 consumes | M2, M4 | IMPLEMENTED | M2 persists and drains workflow envelopes; M4 publishes after commit |
| INT-006 | ServiceRegistry and backend switch | M1 | All | IMPLEMENTED | `apps/contracts/registry.py` |
| INT-007 | Initial migrations and table ownership | M1 | M2, M3, M4 | OPEN | `docs/SPEC.md` section 8.4; mock state model deferred |
| INT-008 | Auth and identity | M1 | All | OPEN | `apps/accounts/` |
| INT-009 | API contract `/api/v1/` | M1 | All | OPEN | `docs/API.md` |
| INT-010 | Shared settings and environment names | M1 | All | OPEN | `.env.example` |
| INT-011 | File storage and extracted text | M1 | M3 | BLOCKED | `apps/projects/` |
| INT-012 | pgvector privileges and database roles | Database owner | M3 | OPEN | Database configuration |

## Item details

### INT-001 MentorPort (M1 needs, M2 provides)
- Status: IMPLEMENTED
- Owner who must act: M1/M2 for further integration defects
- What M1 assumes: The synchronous `MentorPort` contract in section 10.4 of `docs/SPEC.md`.
- What M2 supplies: `apps/orchestration.services.MentorService` satisfies all 11 MentorPort methods, including `get_mode`.
- Contract version: 1.0.0
- Used by: `apps/projects/` discovery/confirmation and `apps/workspace/` gateways.
- Mock to replace: `apps/contracts/mocks/mentor.py`.
- How to verify: M2 service tests with deterministic generation/evaluation providers; the live Gemini contract test is not run in this integration environment.
- Decision needed from the team? No.

### INT-002 Enum values and DTO freeze
- Status: OPEN
- Owner who must act: M2, M3, M4 approve; M1 maintains draft.
- What M1 assumes: Names and values in sections 10.2 and 10.3 of `docs/SPEC.md`.
- What others must supply: Review and approve the shared contract.
- Contract version: 1.0.0
- Used by (M1 files): `apps/contracts/`
- Mock to replace: Not applicable.
- How to verify: Contract tests and explicit approval from M2, M3, and M4.
- Decision needed from the team? Yes, freeze the draft.

### INT-003 KnowledgePort and decision evaluator (M1/M2 need, M3 provides)
- Status: IMPLEMENTED
- Owner who must act: M3 for future integration changes
- What M1 assumes: The synchronous `KnowledgePort` contract in section 10.4.
- What M3 supplies: A real `KnowledgeService` implementing retrieval, source associations, and competency evidence, plus an idempotent deterministic evaluation adapter. Evaluation remains rule-based and does not make model or network calls.
- Contract version: 1.0.0
- Used by (M1 files): `apps/workspace/`, `apps/progress/`, `apps/instructor/`
- Mock to replace: `apps/contracts/mocks/knowledge.py`.
- How to verify: `pytest apps/intelligence/tests apps/contracts/tests/test_knowledge_port.py`.
- Decision needed from the team? No.

### INT-004 EngineeringPort, approval, and exports (M1 needs, M4 provides)
- Status: IMPLEMENTED
- Owner who must act: M4 for GitHub authorization configuration
- What M1 assumes: The synchronous `EngineeringPort` contract in section 10.4.
- What M4 supplies: A persistent `EngineeringService`, configurable model-generated stage artifacts, versioned regeneration, owner-only approvals, latest-approved-version ZIP export, authenticated download, and post-commit events.
- Remaining: GitHub repository export requires team-provided authorization and consent-flow configuration.
- Contract version: 1.0.0
- Used by (M1 files): `apps/workspace/` artifact and export gateways.
- Mock: `apps/contracts/mocks/engineering.py` remains the default backend.
- How to verify: `pytest apps/engineering/tests` and the shared EngineeringPort tests; set `SERVICE_BACKENDS=mentor=mock,knowledge=mock,engineering=real` to exercise the real service.
- Decision needed from the team? No; project-owner approval was selected.

### INT-005 EventSink (M1 consumes; M2 and M4 publish)
- Status: IMPLEMENTED
- Owner who must act: M2 and M4 for any new event types
- What M1 assumes: Events use the `DomainEvent` DTO and `EventSink.publish` contract.
- What M4 supplies: `artifact.approved` and ZIP `export.created` events after commit. M2 persists stable event envelopes and drains them in order after commit.
- Contract version: 1.0.0
- Used by (M1 files): `apps/gamification/`, `apps/projects/`
- Mock to replace: `apps/contracts/mocks/events.py`.
- How to verify: Event contract tests and idempotent consumer tests.
- Decision needed from the team? No, confirm the event type freeze.

### INT-006 ServiceRegistry and backend switch (M1 provides)
- Status: IMPLEMENTED
- Owner who must act: M1 for further integration defects
- What M1 provides: Registry and `SERVICE_BACKENDS` selection (`mock`, `real`, or `http`); HTTP clients are not implemented in this step.
- What others must supply: Real classes and dotted-path settings when ready.
- Contract version: 1.0.0
- Used by (M1 files): `apps/contracts/registry.py` and service gateways.
- Mock to replace: `apps/contracts/mocks/mentor.py`, `knowledge.py`, and `engineering.py`.
- How to verify: Registry tests in mock mode; real mode gives a clear error until the owning class exists.
- Decision needed from the team? No.

### INT-007 Initial migrations and table ownership (M1 provides)
- Status: OPEN
- Owner who must act: M1
- What M1 provides: Initial migrations for M1-owned tables and ownership rules. `MockMentorState` is defined in `apps/workspace/mocks/models.py`, but Django registration is deferred until `projects.Project` exists (Step 4) so Step 1 checks remain valid.
- What others must supply: M2-M4 migrations depend on the frozen M1 user/project tables.
- Contract version: N/A
- Used by (M1 files): M1 model migrations.
- Mock to replace: In-memory state in `apps/contracts/mocks/mentor.py` will use the model once registered.
- How to verify: Migration checks and cross-member review.
- Decision needed from the team? No.

### INT-008 Auth and identity (M1 provides)
- Status: OPEN
- Owner who must act: M1
- What M1 provides: UUID `accounts.User`, learner `Profile`, Django session authentication, CSRF, and E-01 through E-09 under `/api/v1/`.
- What others must supply: Accept `user_id` and `project_id` in port calls; no request object. Reuse M1's session identity and permission classes rather than introducing another login system.
- Contract version: 1.0.0
- Used by (M1 files): `apps/accounts/`, `apps/core/`, and all port gateways.
- Mock to replace: N/A.
- How to verify: `pytest apps/accounts apps/core`; auth tests cover CSRF, session cookies, duplicate emails, password validation, role gating, and per-IP/per-email throttles.
- Decision needed from the team? No.

### INT-009 API contract `/api/v1/` (M1 provides)
- Status: OPEN
- Owner who must act: M1
- What M1 provides: Versioned browser-facing API and common error/pagination shapes.
- What others must supply: Review gateway routes if they need new browser operations.
- Contract version: 1
- Used by (M1 files): `config/urls.py` and M1 API apps.
- Mock to replace: N/A.
- How to verify: API tests and generated OpenAPI review.
- Decision needed from the team? No.

### INT-010 Shared settings and environment names (M1 provides)
- Status: OPEN
- Owner who must act: M1
- What M1 provides: `.env.example` and common backend-selection configuration.
- What others must supply: Review and use the shared variable names.
- Contract version: N/A
- Used by (M1 files): `config/settings/` and `.env.example`.
- Mock to replace: N/A.
- How to verify: Settings checks using a representative environment.
- Decision needed from the team? No.

### INT-011 File storage and extracted text (M1 provides; M3 reads)
- Status: BLOCKED
- Owner who must act: M1 and M3
- What M1 provides: Type/size-checked uploads in `MEDIA_ROOT` and authenticated downloads. Text extraction is not performed by M1; discovery currently passes an empty `FileInput.text`.
- What M3 must supply: Own extraction and agree how extracted text reaches `MentorPort` without direct access to M1's database tables.
- Contract version: 1.0.0
- Used by (M1 files): `apps/projects/` and discovery gateway.
- Mock to replace: N/A.
- How to verify: Upload storage/download tests and a discovery port test.
- Decision needed from the team? Yes, confirm M3's extraction handoff.
- Upload and download are implemented; extracted-text handoff remains blocked.

### INT-012 pgvector privileges and database roles
- Status: OPEN
- Owner who must act: Database owner
- What M1 assumes: M1 does not require the pgvector extension.
- What M3 must supply: Identify extension privileges required for the M3 migration.
- Contract version: N/A
- Used by (M1 files): No M1 code.
- Mock to replace: N/A.
- How to verify: M3 migration against the team database.
- Decision needed from the team? Yes, decide who can create the extension.
