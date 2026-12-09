# Part C: Full specification (save as docs/SPEC.md)

Image references like `img/erd.png` point to the diagrams in the PDF; the text describes the same content.

---

---
title: "ArchAI (Model2Product AI): Member 1 Build Specification"
subtitle: "Platform and Learner Experience. Django + DRF backend, Django templates + vanilla JS frontend. Complete spec for an AI coding model."
---

<div class="cover">

# Member 1 Build Specification

**Project:** Model2Product AI (product name ArchAI), DEPI graduation project, team of 4.
**Part:** Member 1 only, "Platform and Learner Experience".
**Stack:** Python, Django, Django REST Framework, PostgreSQL, Django templates, static HTML/CSS/vanilla JavaScript.
**Audience:** an AI coding model that will build Member 1's part, and the 3 other team members who must integrate with it.
**Status:** v1.0 specification. Items are labelled **[TEAM]** (agreed or written in the team's own chats and documents) or **[ASSUMPTION]** / **[PROPOSAL]** (decided here by Member 1's assistant, to be confirmed). See Section 4.

</div>

## How to read this document

1. Sections 1 and 2 tell the coding AI how to work and what the product is.
2. Sections 3 to 6 fix scope, decisions, assumptions, stack and team conventions.
3. Sections 7 to 9 give folder structure, configuration, and the full database design (with ERD).
4. Sections 10 to 12 give every class, every interaction with M2, M3 and M4, and every endpoint.
5. Sections 13 to 15 give pages, JavaScript modules, design system, gamification and mock mentor specs.
6. Sections 16 to 19 give tests, the day-by-day plan (D1 to D10), the full checklist and the day-1 team agenda.
7. Appendices hold seed data, config samples and a glossary.

Legend used throughout: **[TEAM]** = team-decided, from the team's chats and plan documents. **[ASSUMPTION]** = a choice made in this document because the team documents are silent. **[PROPOSAL]** = a recommended convention that other members are asked to adopt. **TODO(member)** = an integration point where another member must act.

<div class="pb"></div>

# 1. Instructions to the coding AI

You are building Member 1's part of a 4-person Django project. Other members build their parts in parallel. Read this whole section before writing any code.

## 1.1 Your mission

Build, test and document everything in Sections 7 to 15 so that a learner can: register, log in, complete onboarding, create a project, upload a proposal, run discovery, enter the workspace (mentor chat, stage map, decision cards, artifact viewer), see a progress dashboard, earn XP and badges; and so that an instructor can review assigned learners. All mentor, knowledge and artifact logic belongs to other members. You consume it through **ports** (Section 10.3) and you ship **mock implementations** so you never wait for anyone.

## 1.2 Hard rules

1. **Stay inside Member 1's apps.** You own: `apps/contracts` (drafted by you, then shared and frozen by the team), `apps/core`, `apps/accounts`, `apps/onboarding`, `apps/projects`, `apps/workspace`, `apps/progress`, `apps/gamification`, `apps/instructor`, plus `templates/`, `static/`, and project config in `config/`. Never edit `apps/orchestration` (M2), `apps/intelligence` (M3) or `apps/engineering` (M4). If you need a change there, write a TODO and an INTEGRATION.md entry instead.
2. **Never query another member's tables.** Talk to their code only through the ports in `apps/contracts/ports.py`, through DTOs, and through domain events.
3. **Never invent a contract silently.** If this document is silent, choose the simplest option, record it in `docs/ASSUMPTIONS_LOG.md` with an ID `A-NNN`, and continue. Do not stop and ask unless the work is blocked.
4. **Views are thin.** A view validates input, checks permissions, calls one service function, and serializes the result. Business logic lives in `services.py`. Read queries live in `selectors.py`.
5. **Do not add dependencies** outside Section 5.3 without logging the reason in `docs/ASSUMPTIONS_LOG.md`.
6. **Never commit secrets.** Use `.env`; commit only `.env.example`.
7. **No stage or decision state is stored or decided by M1.** Stage status changes only through M2 (the orchestrator) [TEAM]. M1 only renders it and keeps a cached copy (`cached_stage_key`, `cached_progress_pct`) refreshed from events.
8. **Security basics are mandatory:** CSRF on all unsafe browser requests, per-user data isolation, upload validation, HTML escaping and sanitising of any markdown from the mentor, rate limiting on login and register.

## 1.3 Deliverable 1: README and docs (write them as you build)

Create and keep current:

- `README.md` (root of M1's work): what it is, requirements, setup (venv, `pip install -r requirements/dev.txt`, `.env`, `createdb`, `python manage.py migrate`, `python manage.py seed_demo`, `python manage.py runserver`), how to run tests, how to switch mock to real, URL map, folder map, troubleshooting.
- `docs/ARCHITECTURE.md`: short version of Sections 5 to 11 with the diagrams (export PNGs into `docs/img/`).
- `docs/API.md`: link to the generated OpenAPI (`/api/v1/schema/`) and Swagger (`/api/v1/docs/`), plus the error format.
- `docs/ASSUMPTIONS_LOG.md`: every assumption you make (format in 1.7).
- `INTEGRATION.md` (root): the integration registry (1.6). **Highest-value file for the rest of the team.**
- `docs/CONVENTIONS.md`: Section 6, copied and kept in sync.

## 1.4 Deliverable 2: commit message style

Use **Conventional Commits**: `<type>(<scope>): <summary>` in the imperative, max 72 characters, optional body wrapped at 80, optional footer.

- Types: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `build`, `ci`, `perf`, `style`.
- Scopes: `accounts`, `onboarding`, `projects`, `workspace`, `progress`, `gamification`, `instructor`, `contracts`, `core`, `web` (templates/static), `config`, `docs`.
- Examples: `feat(accounts): add register and login endpoints`, `test(gamification): cover idempotent XP awards`, `docs(integration): register MentorPort contract INT-001`.
- Footer for integration work: `Integration: INT-001` so commits link to INTEGRATION.md entries. Breaking contract change: add `BREAKING CHANGE:` in the footer and bump the contract version (1.6).
- One logical change per commit. Commit after each checklist item in Section 18 that passes its tests. Never commit failing tests, generated files (`__pycache__`, `.env`, uploaded media, `db.sqlite3`).

## 1.5 Deliverable 3: TODO(member) comments at every integration point

Wherever another member must act, leave a comment in the code using exactly this grammar so it can be searched with `grep -rn "TODO(M"`:

```
# TODO(M2): [INT-001] Provide MentorService.send_message() in apps/orchestration implementing MentorPort.
#           Needed by: apps/workspace/services.py MentorGateway.send(). Mock lives in apps/workspace/mocks/mentor.py.
```

Rules:

- Tag is one of `TODO(M2)`, `TODO(M3)`, `TODO(M4)`, `TODO(TEAM)` (needs a group decision), `TODO(M1)` (own follow-up).
- Always include the `[INT-nnn]` registry ID, what the other member must provide or decide, where it is used, and where the mock or placeholder is.
- Place a TODO at: every call through `ServiceRegistry`, every place a contract field is assumed, every enum value another member may extend, the event publishing hook, the artifact approve action, the export action, the shared file storage decision, the auth/identity assumption, deployment settings, and the day-7 mock-to-real switch.
- JavaScript uses the same text in `// TODO(M2): [INT-001] ...`. HTML templates use `{# TODO(M2): [INT-001] ... #}`.
- Never leave an untagged `TODO`. When an item is resolved, change it to `DONE(INT-nnn)` in INTEGRATION.md and delete the comment in a separate commit.

## 1.6 Deliverable 4: INTEGRATION.md (the shared hand-off file)

Maintain `INTEGRATION.md` at the repository root. For every thing that is shared with others, or needs their approval or integration, add an entry in this format:

```
### INT-001 MentorPort (M1 needs, M2 provides)
- Status: proposed | agreed | implemented | verified | blocked
- Owner who must act: M2
- What M1 assumes: <exact signature / JSON / enum values>
- What M2 must supply: <file path, class name, methods>
- Contract version: 1.0 (apps/contracts/ports.py)
- Used by (M1 files): apps/workspace/services.py, apps/progress/services.py
- Mock to replace: apps/workspace/mocks/mentor.py
- How to verify: pytest apps/contracts/tests/test_mentor_port.py --backend=real
- TODO markers: grep -rn "INT-001"
- Decision needed from the team? yes/no, question: ...
- Notes / date: ...
```

Also keep at the top: (a) "Read this first" list for the team (Section 19.3), (b) the contract version table, (c) a table of all open INT items sorted by owner (M2, M3, M4, TEAM) so each member sees exactly what to supply. Pre-register every item from Section 19.2 on day 1. Update the status as work proceeds. Every PR that touches `apps/contracts` must update this file.

## 1.7 Deliverable 5: what the team must read before starting their own parts

Put this block at the top of `INTEGRATION.md` and repeat it in `README.md`:

1. `docs/CONVENTIONS.md` (naming, IDs, errors, pagination, commits, branching).
2. `apps/contracts/enums.py`, `dtos.py`, `ports.py`, `events.py` (the contract; freeze on day 1 to 2).
3. How identity works: Django session, `request.user`, UUID user ids; ports receive `user_id` and `project_id`, never `request`.
4. DB ownership: one PostgreSQL database, each member owns their app's tables, M1 owns `users` and `projects`; others reference them by foreign key only and never alter them (Section 8.4).
5. How to implement a port: subclass or satisfy the Protocol, register the dotted path in `SERVICE_BACKENDS`, pass the shared contract tests.
6. How to publish domain events to M1 (`registry.event_sink().publish(DomainEvent(...))`).
7. The mock-to-real switch (Section 11.6) and who flips it on day 7.
8. The ASSUMPTIONS_LOG and the open decisions list (Section 19.1).
9. TODO(member) grep command and INT registry meaning.

## 1.8 Order of work for the coding AI

Follow Section 18 in order. After each group (A to P), run `pytest`, `ruff check .`, and `python manage.py check`. Keep the app runnable at all times: `runserver` must start and the login page must load after group A.

## 1.9 Definition of done (per feature)

Model and migration exist; service with unit tests; endpoint(s) with API tests including permission and isolation tests; OpenAPI shows the endpoint with examples; page + JS module works against the mock; empty/loading/error states; keyboard and screen reader checked; README and INTEGRATION.md updated; TODO(member) markers placed; Conventional Commit made.

<div class="pb"></div>

# 2. Product context

## 2.1 What the platform is for

Students and junior engineers who have an AI product idea tend to jump to code, or ask a chatbot to build everything. They end with something they do not understand, with no requirements and no recorded reasoning. ArchAI acts as a **tech lead** that makes the learner work like an engineer, one stage at a time: it asks questions, makes them compare options, makes them write a justification for each decision, checks readiness, and only then unlocks the next stage and produces artifacts (requirements document, architecture diagram, ERD, schema, API spec). Instructors can review the learner's decisions afterwards. It is **not** a study planner, not a plain chatbot, and not an autonomous code generator [TEAM].

Core loop [TEAM]: check prerequisites, learn, compare options, decide, justify, verify, approve, produce artifact, save, advance.

## 2.2 End-to-end scenario (what Member 1 makes visible)

Sara, a third-year student, wants to build "an AI customer support assistant for a small online shop".

1. **Register.** She signs up as a Learner. (M1: accounts)
2. **Onboarding.** She states her level and goals and takes a 12-question skills quiz. She scores well on backend, poorly on databases. Her profile saves `level=intermediate` and scores per area. She gets her first XP. (M1: onboarding, FR-01)
3. **Create project and discovery.** She creates "Shop Support Bot", writes the idea in a paragraph and uploads her proposal PDF. M3 extracts the text; it reaches MentorPort without direct access to M1's database tables. The mentor asks clarifying questions and returns a **Project Brief** (problem, users, scope, assumptions, open questions). Sara reads and confirms it. (M1: upload and discovery UI, FR-03; M3: extraction; M2: mentor)
4. **Workspace.** She enters the workspace: **Stage Map** (left) shows Discovery done, Requirements current, the rest locked; **Mentor chat** (center); **Decision cards and Artifact viewer** (right). (M1: UI; M2 data)
5. **Decision.** The mentor presents "Which database?" with options PostgreSQL and MongoDB, each with pros and cons. Sara picks PostgreSQL and writes a justification. The first attempt is weak, so the mentor returns feedback and she retries. It passes. M2 approves the stage; the next stage unlocks. (M1: UI only; M2/M3 decide)
6. **Artifacts.** After approval the requirements document and ERD appear in the Artifact viewer (markdown, Mermaid diagram). (M1: viewer; M4 artifacts)
7. **Gamification.** Each approval gives XP. She earns the badge "First Decision" and hits the 25 percent milestone. A toast announces it. (M1: FR-18)
8. **Dashboard.** Her dashboard shows completed, current and locked stages, decisions, blockers, XP, badges. (M1: FR-17)
9. **Instructor.** Dr. Hany (instructor role, assigned to Sara) opens the instructor dashboard, drills into Sara's project, and sees progress, each decision with her justification, competency scores and how much the AI contributed versus Sara. (M1: FR-20)
10. **Committee demo test** [TEAM]: new idea in, guided stage by stage, early implementation refused, decisions recorded, artifacts after approval, scaffold tested, dashboard and export shown, no manual DB edits during the demo.

## 2.3 The four-way split [TEAM, from Ashraf's "full project split" chat]

| Member | Feature | Main scope | FRs | Effort |
|---|---|---|---|---|
| **M1 (this document)** | Platform and Learner Experience | Auth, Projects, Onboarding, Workspace UI, Dashboard, Instructor, Gamification | FR-01, 03, 17, 18, 20 | 65 to 80 h (calc 72 h, 23 percent) |
| M2 | AI Tech Lead and Orchestration | Stage engine, specialist agents, decisions, memory, mentoring modes | FR-02, 04, 05, 06, 08, 10, 12 | 75 to 90 h |
| M3 | Knowledge, RAG, Learning Intelligence | Knowledge base, retrieval, rubrics, competency, AI evaluation | FR-07, 11, 19 | 70 to 85 h |
| M4 | Engineering Artifacts, Tools, Delivery | Artifacts, scaffolds, sandbox, tests, export, GitHub, DevOps | FR-09, 13, 14, 15, 16, 21, 22 | 75 to 90 h |

The chat said the split was not final and asked about each member's skills; this document assumes it stands (A-001).

## 2.4 Functional requirements owned by M1

| FR | Name | M1 deliverable |
|---|---|---|
| FR-01 | Profile and Skill Assessment | Onboarding wizard, skills quiz, profile storing level and scores |
| FR-03 | File Upload and Context Handoff | Upload UI, validation, original-file storage/download; M3 owns text extraction and the MentorPort handoff; Project Brief view |
| FR-17 | Progress Dashboard | Dashboard page and read API aggregating stages, decisions, blockers, XP |
| FR-18 | Gamification | XP ledger, badges, milestones, UI |
| FR-20 | Instructor Dashboard | Instructor role, assignments, learner list, project report |

Plus platform features around them [TEAM]: authentication (register, login, logout, sessions, roles Learner and Instructor), project management (create, edit, view, manage own projects), workspace UI (mentor chat, stage map, decision cards, artifact viewer), responsive design, loading/error states, accessibility. NFRs (security, privacy, performance, reliability, accessibility) are not automatic; M1 must test them for its own feature [TEAM].

<div class="pb"></div>

# 3. Scope boundaries

**In M1 scope:** everything a learner or instructor sees and the data behind identity, profile, projects, files, XP, badges and instructor assignments; the gateway layer that connects the UI to ports; mocks of M2/M3/M4; the shared contract draft; project skeleton and conventions.

**Not in M1 scope (provided by others):** mentor intelligence, stage engine, decision evaluation, agents (M2); knowledge base, retrieval, rubrics, competency calculation (M3); artifact generation, scaffolds, sandbox, tests, export, GitHub integration, CI/CD and deployment (M4).

**Shared and undecided:** file storage location beyond the configured `MEDIA_ROOT`, deployment provider [TEAM: undecided], and LLM provider (M2/M3). Artifact approval is project-owner-only (A-025).

**Cut order if time runs out [PROPOSAL]:** keep auth, projects, discovery, workspace and dashboard first. Gamification and instructor dashboard can be simplified (static XP table, one report page). Collaborators/members can be reduced to owner-only. Arabic/RTL is optional.
<div class="pb"></div>

# 4. Decisions: team-decided versus assumed

## 4.1 Team-decided items [TEAM]

| ID | Decision | Source |
|---|---|---|
| T-01 | Backend is **Django** (with DRF). The FastAPI mentions in the plan documents are ignored. | Stated by Mohamed, "the team agreed on Django" |
| T-02 | M1 frontend is plain HTML/CSS/JavaScript files served by Django (no separate Angular app for now). | Stated by Mohamed |
| T-03 | Database is PostgreSQL (pgvector for M3). | Plan documents, Ashraf's split chat |
| T-04 | Four vertical features, one per member, built end to end (UI, backend, DB, tests). | Ashraf's split chat |
| T-05 | M1 owns tables `users`, `profiles`, `projects`, `project_members`, `achievements`, `user_achievements`, plus read APIs for dashboard and instructor reports. | Ashraf's split chat |
| T-06 | Each person owns their tables, routes and service logic; nobody alters another person's schema directly. | Ashraf's split chat |
| T-07 | Each person builds a mock API matching the contract so work continues without others. M1 mocks the mentor from day 1. | Ashraf's split chat |
| T-08 | Shared contracts are frozen on day 1 to 2; breaking changes are reviewed by the affected person. | Ashraf's split chat |
| T-09 | No direct reads of another feature's tables in business logic; use services or defined read interfaces. | Ashraf's split chat |
| T-10 | Only the orchestrator (M2) changes stage status and grants permission to run implementation tools. | Ashraf's split chat |
| T-11 | Each feature has its own unit and integration tests; the UI running is not "done". | Ashraf's split chat |
| T-12 | Modular monolith (one backend, one module per person), not real microservices. Monorepo. | Ashraf's split chat (chat's recommendation, team accepted Django) |
| T-13 | M1 plan: D1-2 design system, auth, project APIs, UI shell; D3-4 onboarding, discovery, workspace, stage map; D5-6 gamification, instructor dashboard, progress UI; D7-8 wire APIs, UX states, responsive, accessibility; D9-10 fix bugs and cross-test the whole user flow. | Ashraf's split chat |
| T-14 | Day-1 freeze checklist (7 points): unified stack; one LLM provider with working keys; shared Project Context, Stage Status and Decision Status definitions; rubric and stage-approval rules; artifact schemas and tool permissions; monorepo, branch naming, merge rules; deployment provider chosen and tested. | Ashraf's split chat |
| T-15 | Success: all 22 FRs implemented and demonstrable, 10 Acceptance Criteria pass; no critical security bugs, stage gates work, data persists, APIs documented, E2E tests pass. | Ashraf's split chat |
| T-16 | Product is ArchAI: a stage-gated AI Tech Lead Mentor, not a study planner or plain chatbot. | Project documents (Ahmed's UI chat) |
| T-17 | Mentoring modes exist: Learn, Pair, Assist, Review, Recovery. Specialist agents: Requirements, Architecture, Database, AI Integration, Backend/API, Frontend/UX, QA/Security, DevOps. Stage flow runs from Discovery to Final Review. | Ashraf's split chat |

## 4.2 Explicit ASSUMPTIONS [ASSUMPTION]

Every item below is a choice made in this document because the team's material is silent. Each has a short reason. The coding AI must copy this list into `docs/ASSUMPTIONS_LOG.md` as A-001 onward. The team can overturn any of them; if changed, update this log and INTEGRATION.md.

| ID | Assumption | Reason | Impact if wrong |
|---|---|---|---|
| A-001 | Ashraf's 4-feature split is final, and Mohamed is M1. | Mohamed said "Ashraf's split" and "Part 1". | Re-scope Section 2.3 |
| A-002 | One Django project, one PostgreSQL database; each member is a set of Django apps (`apps/orchestration` M2, `apps/intelligence` M3, `apps/engineering` M4). | Matches "modular monolith" and Django app model. | Ports become HTTP clients (Section 11.7) |
| A-003 | Integration between members is **in-process Python Protocols (ports) plus DTO dataclasses**, with the browser only talking to M1's `/api/v1/` endpoints (M1 proxies mentor, decisions, artifacts). | Simplest in Django, fast, testable, no CORS. | If M2 wants its own REST routes, mount them under `/api/v1/mentor/` and keep the same JSON |
| A-004 | Browser auth = Django **session cookie + CSRF** (same origin). | Natural with templates and vanilla JS. | Switch to token auth if a separate SPA is built later |
| A-005 | Other members' services receive `user_id` and `project_id` (UUID), never `request`. | Keeps services testable and transport independent. | Adjust signatures |
| A-006 | All primary keys are **UUID v4**, including `users.id`. | Safe to expose in URLs; no enumeration. | Use bigint; update contracts |
| A-007 | Custom user model `accounts.User`, login by **email**, no username. Roles: `learner`, `instructor`. Admin is `is_staff`/`is_superuser` via Django admin. | DEPI project; email is natural. | Allow username |
| A-008 | Instructors are created by an admin (Django admin or management command), not self-registered. Learners self-register. | Prevents privilege escalation. | Add invite flow |
| A-009 | An instructor sees only learners explicitly **assigned** to them (`instructor_assignments`). Assignments are made in Django admin. | Privacy by default. | Allow cohort codes |
| A-010 | Stage keys (10): `discovery, requirements, architecture, database, ai_integration, backend_api, frontend_ux, qa_security, devops, final_review`. Stage statuses: `locked, current, in_review, completed`. Decision statuses: `open, submitted, needs_revision, approved`. | Derived from team docs (stages Discovery to Final Review; 8 agents). Definitions must be frozen by the team. | Replace enums; UI reads them dynamically |
| A-011 | Mentoring modes use the team's names lowercased: `learn, pair, assist, review, recovery`. | [TEAM] names. | None |
| A-012 | **M1 stores uploaded files** locally in `MEDIA_ROOT` (outside static) and serves them only through an authenticated download view. M4 may later move storage to object storage behind `FileService`. | Needed for FR-03; storage not decided. | Swap storage backend |
| A-013 | M3 extracts text from original uploads and supplies it to M2's MentorPort; M1 stores and serves original uploads only. | M3 owns extraction; M1 owns original-upload storage and download. | M2 does extraction |
| A-014 | Allowed uploads: PDF, DOCX, TXT, MD; max 10 MB each; max 10 files per project. | Reasonable defaults. | Config constants |
| A-015 | Mentor replies are plain request/response (no streaming) in v1. The `send_message` port returns a full `MentorReplyDTO`. Streaming (SSE) can be added later behind `?stream=1`. | Simplicity. | Add SSE |
| A-016 | The mentor message list is **owned by M2** (`list_messages`). M1 caches nothing. | One source of truth. | M1 stores messages |
| A-017 | Decision justification minimum length: 40 characters, validated by M1 as a UX guard; the real quality check is M2/M3. | Prevents empty submits. | Tune |
| A-018 | Gamification rules (XP table, levels, badges) are defined in M1 (Section 14) and can be tuned. M2 emits domain events; M1 never reads M2 tables. | FR-18 is M1's. | Move rules |
| A-019 | Cached project progress (`cached_stage_key`, `cached_progress_pct`) is updated only by events, and only for list views. Detail pages call the port live. | Avoids N calls on the project list. | Remove cache |
| A-020 | UI language: English first. All visible strings pass through `i18n.js` so Arabic and RTL can be added. RTL itself is out of scope unless the team asks. | Documents are mixed Arabic/English; presentation is English. | Add `ar.json`, `dir=rtl` |
| A-021 | Django templates (server-rendered shell) + vanilla ES-module JavaScript calling the JSON API. No bundler, no npm build. Vendored libraries: Mermaid, marked, DOMPurify. | Matches "static pages served by Django", simplest deploy. | Add Angular later using the same API |
| A-022 | PostgreSQL connection is configured by a single `DATABASE_URL` (or the discrete `DB_*` variables) in `.env`. Mohamed creates the database; the AI connects to it. | Mohamed's instruction. | None |
| A-023 | Django 5.2 LTS line, Python 3.12 or newer. Pin exact versions in `requirements/base.txt` on day 1 after checking the latest patch release. | LTS stability. The AI must verify the current LTS on install. | Pin another |
| A-024 | Gateway endpoints for decisions and artifacts exist in M1 even though the data is M2/M4's (browser talks only to M1). | A-003. | Remove proxies |
| A-025 | The project owner approves artifacts through `EngineeringPort.approve_artifact`. | Matches the existing owner-only API permission and the user's M4 implementation choice. | Confirmed: project owner |
| A-026 | The `current_stage` field in the team's early DB sketch is replaced by cached fields (A-019). | T-10: only M2 owns stage state. | None |
| A-027 | M1 does **not** store chat messages, stages, decisions or artifacts. | T-06. | None |
| A-028 | Rate limits: login 5/min per IP and email, register 10/hour per IP, uploads 20/hour per user, mentor messages 30/min per user. | Basic abuse protection. | Tune |
| A-029 | Time zone: store UTC, display in the browser's local time. `TIME_ZONE = "UTC"`, `USE_TZ = True`. | Standard. | None |
| A-030 | Password policy: Django validators (min length 10, not common, not numeric only, not similar to email). | Standard. | None |
| A-031 | Onboarding can be retaken; every attempt is kept; the profile reflects the latest completed attempt; XP is awarded only for the first completion. | Simple, auditable. | None |
| A-032 | Project collaborators and reviewers must already be registered users (added by email). No email invitations are sent. | No email service decided. | Add invites |
| A-033 | M3 performs text extraction for this build; M1 stores uploads without extracting them. | Keeps extraction out of M1's upload request. | Run M3 extraction in a background task |
| A-034 | Discovery is started by the project owner only; collaborators can chat in the workspace once the project is active. | Avoids conflicting briefs. | Allow collaborators |
| A-035 | `GET /projects` for instructors returns nothing; instructors use the `/instructor/` endpoints. | Privacy by default. | None |
| A-036 | The workspace requires `project.status == active` (brief confirmed). | Matches the Discovery stage coming first. | Allow earlier |
| A-037 | `OnboardingGateMiddleware` forces learners without completed onboarding to `/onboarding/`. | FR-01 needs the profile first. | Make optional |
| A-038 | XP, level and badge numbers in Section 14 are a first proposal for tuning. | Team gave none. | Edit the rules table |

<div class="pb"></div>

# 5. Architecture and stack

## 5.1 Chosen approach

**One Django project ("modular monolith") with one Django app per concern. Server-rendered HTML shell pages (Django templates), static CSS, ES-module vanilla JavaScript that calls a versioned JSON API built with Django REST Framework (DRF).** Why this is the best fit [ASSUMPTION A-021]:

- Matches Mohamed's choice (static pages served by Django) and needs no Node build.
- Django gives ready-made modules he likes: admin (manage users, instructors, assignments, achievements, questions), auth (password hashing, sessions, validators), ORM and migrations, forms, CSRF, messages, management commands, test client.
- Templates give a stable page shell, nav and CSRF/user bootstrap (`json_script`), while JS handles interactive parts (chat, stage map, decision cards, uploads). Each page is a small ES module, so a later Angular front end can reuse the same JSON API unchanged.
- DRF gives serializers, permissions, throttling, pagination and OpenAPI (drf-spectacular), which the team needs for contracts.

## 5.2 Layered design

```
Browser (templates + ES modules)
   |  JSON over /api/v1/  (session cookie + CSRF)
Views (DRF APIView/ViewSet, thin)        permissions + serializers
   |
Services (business logic)                accounts, onboarding, projects, gamification, progress, instructor, workspace gateways
   |                       \
Selectors / ORM (M1 tables)   ServiceRegistry -> Ports (MentorPort, KnowledgePort, EngineeringPort)
                                              -> M2 / M3 / M4 implementations (or M1 mocks)
Domain events: M2/M3/M4 -> EventSink (M1 PlatformEventSink) -> GamificationService, ProjectService cache
```

## 5.3 Packages (requirements)

`requirements/base.txt` (pin exact versions on day 1; versions below are minimum lines, verify latest compatible when installing):

| Package | Purpose |
|---|---|
| Django (5.2 LTS line) | Framework, admin, auth, ORM |
| djangorestframework | REST API |
| drf-spectacular | OpenAPI schema and Swagger UI |
| psycopg[binary] (v3) | PostgreSQL driver |
| django-environ | Read `.env` and `DATABASE_URL` |
| whitenoise | Serve static files in production |
| gunicorn | WSGI server |
| pypdf | M3-owned PDF text extraction |
| python-docx | M3-owned DOCX text extraction |
| django-filter | Query filters on list endpoints |
| django-cors-headers | Only if a separate frontend origin is used later (disabled by default) |

`requirements/dev.txt` (includes base): pytest, pytest-django, pytest-cov, factory-boy, faker, ruff, black, pre-commit, django-debug-toolbar (optional), freezegun, responses (only if HTTP clients are later added), playwright (optional E2E smoke tests).

Frontend vendored files (copy into `static/vendor/`, no CDN at runtime): Mermaid (diagram rendering), marked (markdown), DOMPurify (sanitise HTML). Record their versions and licences in `static/vendor/VERSIONS.md`.

System: Python 3.12 or newer, PostgreSQL 15 or newer (with the `pgvector` extension installed by M3 or M4; M1 does not need it).

## 5.4 Django approach summary

- Settings split: `config/settings/base.py`, `dev.py`, `prod.py`, `test.py`.
- `AUTH_USER_MODEL = "accounts.User"` set before the first migration.
- Apps are lightweight packages under `apps/` with `AppConfig.name = "apps.<name>"`.
- DRF defaults: `SessionAuthentication`, `IsAuthenticated`, custom exception handler, `PageNumberPagination` (page size 20, max 100), `DEFAULT_THROTTLE_RATES`, `drf_spectacular.openapi.AutoSchema`.
- Templates directory `templates/` at project level; static in `static/`; `STATICFILES_DIRS=[BASE_DIR/"static"]`.
- Management commands: `seed_demo`, `create_instructor`, `assign_instructor`, `export_openapi`.

<div class="pb"></div>

# 6. Team conventions proposed by M1 [PROPOSAL]

Because M1 starts first, these become the defaults. Other members: read, raise objections on day 1, then follow.

## 6.1 Repository and branches

- One monorepo. Top level: `config/`, `apps/`, `templates/`, `static/`, `docs/`, `requirements/`, `tests/`, `INTEGRATION.md`, `README.md`, `manage.py`, `.env.example`, `docker-compose.yml` (M4), `pyproject.toml`.
- Branches: `main` (always deployable), `develop` (integration), feature branches `feature/m1-<topic>`, `feature/m2-<topic>`, fixes `fix/<member>-<topic>`.
- Merge into `develop` by pull request with at least one review from a different member; squash merge; Conventional Commit title.
- Merge to `main` only on integration milestones (end of D2, D4, D6, D8, D10).
- Each member edits only their own `apps/<name>` folder. `apps/contracts` and `config/` changes need the affected member's review.

## 6.2 Naming and data

- Python: PEP 8, type hints on all public functions, `ruff` and `black`. Apps lowercase snake_case.
- App owners: `accounts`, `onboarding`, `projects`, `workspace`, `progress`, `gamification`, `instructor`, `core` = M1; `orchestration` = M2; `intelligence` = M3; `engineering` = M4; `contracts` = shared.
- DB: table names plural snake_case via explicit `db_table`; M2/M3/M4 prefix is not required because the team already listed their table names, but any new table must be unique and registered in `INTEGRATION.md` (DB ownership table).
- IDs: UUID v4 everywhere (A-006). Public IDs in URLs and JSON are UUID strings.
- JSON: `snake_case` keys, ISO 8601 UTC timestamps (`2026-11-29T14:03:12Z`), enum values lowercase snake_case, booleans real booleans, nulls explicit.
- Enums live only in `apps/contracts/enums.py`; extend there, never redefine.
- Money and files: none in M1.

## 6.3 API conventions

- Base `/api/v1/`. Resource nouns plural. Nested routes only for project-owned resources: `/projects/{id}/files`.
- Standard error body (Section 12.2). Standard pagination `?page=1&page_size=20` returning `{count, next, previous, results}`.
- Unsafe methods need CSRF header `X-CSRFToken`.
- Auth failure `401`; permission failure `403`; missing or hidden resource `404` (never reveal that another user's project exists); validation `400`; conflict `409`; throttled `429`.
- Idempotency: event handling is idempotent by `event_id`.
- Versioning: contract changes increment `CONTRACT_VERSION` in `apps/contracts/__init__.py`. Breaking changes need `BREAKING CHANGE:` in the commit and an INTEGRATION.md note.

## 6.4 Code layout rules

- Each app: `models.py`, `services.py`, `selectors.py`, `serializers.py`, `views.py`, `urls.py`, `permissions.py`, `admin.py`, `tests/`.
- Views never contain business logic; services never import `request`; ports take plain values.
- Cross-app imports: other apps may import `apps.contracts.*` and `apps.core.*` freely. Importing another member's `models.py` is forbidden except `accounts.User` and `projects.Project` as foreign-key targets (via `settings.AUTH_USER_MODEL` and the string `"projects.Project"`).

## 6.5 Testing and quality

- pytest + pytest-django; factories with factory-boy; minimum: unit tests for services, API tests for every endpoint, permission and isolation tests, contract tests for ports. Coverage target for M1 apps: 80 percent.
- `pre-commit`: ruff, black, trailing whitespace, no large files, no secrets.
- CI (M4): run `ruff`, `python manage.py check`, `python manage.py makemigrations --check`, `pytest`.

## 6.6 Documentation conventions

- Every member keeps a `README.md` section for their app and registers shared items in `INTEGRATION.md`.
- Decisions go to `docs/adr/NNNN-title.md` (short ADRs).
- TODO grammar from Section 1.5 is a team convention.

## 6.7 Logging and errors

- Python `logging` with JSON-friendly key=value lines; include `request_id` (middleware sets `X-Request-ID`). Never log passwords, tokens, file contents or full prompts.
- Raise domain exceptions (`apps.core.exceptions.DomainError` subclasses: `NotFound`, `PermissionDenied`, `ValidationFailed`, `Conflict`, `UpstreamUnavailable`); the exception handler converts them to the standard error body.

<div class="pb"></div>

# 7. Folder structure

```
archai/                              (monorepo root)
├── manage.py
├── README.md                        (M1 writes; whole team extends)
├── INTEGRATION.md                   (integration registry, Section 1.6)
├── pyproject.toml                   (ruff, black, pytest config)
├── .env.example
├── .pre-commit-config.yaml
├── requirements/ base.txt  dev.txt  prod.txt
├── config/
│   ├── settings/ base.py  dev.py  prod.py  test.py
│   ├── urls.py                      (root URL conf: pages + /api/v1/)
│   ├── asgi.py  wsgi.py
├── apps/
│   ├── contracts/                   TEAM-shared (drafted by M1, then frozen)
│   │   ├── __init__.py              CONTRACT_VERSION = "1.0.0"
│   │   ├── enums.py  dtos.py  ports.py  events.py  registry.py
│   │   └── tests/ test_mentor_port.py  test_knowledge_port.py  test_engineering_port.py  test_event_sink.py
│   ├── core/                        M1: base model, errors, pagination, middleware, health, utils
│   │   ├── models.py  exceptions.py  handlers.py  pagination.py  middleware.py  views.py  urls.py  utils.py
│   ├── accounts/                    M1: User, Profile, auth
│   │   ├── models.py  managers.py  services.py  serializers.py  views.py  urls.py  permissions.py  throttles.py  admin.py
│   │   ├── migrations/  tests/
│   ├── onboarding/                  M1: questions, attempts, scoring
│   │   ├── models.py  services.py  scoring.py  serializers.py  views.py  urls.py  admin.py  fixtures/onboarding_questions.json
│   ├── projects/                    M1: projects, members, files, discovery, brief
│   │   ├── models.py  services.py  selectors.py  serializers.py  views.py  urls.py  permissions.py  admin.py
│   ├── workspace/                   M1: gateways + mocks (the integration layer)
│   │   ├── services.py              WorkspaceService, MentorGateway, DecisionGateway, ArtifactGateway
│   │   ├── serializers.py  views.py  urls.py
│   │   └── mocks/ mentor.py  knowledge.py  engineering.py  models.py (MockMentorState)  fixtures/mentor_script.json  artifacts.json
│   ├── progress/                    M1: dashboard aggregation
│   │   ├── services.py  serializers.py  views.py  urls.py
│   ├── gamification/                M1: XP, badges, events
│   │   ├── models.py  rules.py  services.py  sink.py  serializers.py  views.py  urls.py  admin.py  fixtures/achievements.json
│   ├── instructor/                  M1: assignments, reports
│   │   ├── models.py  services.py  permissions.py  serializers.py  views.py  urls.py  admin.py
│   ├── orchestration/               M2 (real MentorPort and workflow)
│   ├── intelligence/                M3 knowledge-base materials; real service implementation not delivered
│   └── engineering/                 M4 (persistent artifact and export service)
├── templates/
│   ├── base.html  _nav.html  _footer.html  _toasts.html  403.html  404.html  500.html
│   ├── accounts/ login.html  register.html
│   ├── onboarding/ onboarding.html
│   ├── projects/ projects.html  project_new.html  discovery.html
│   ├── workspace/ workspace.html  dashboard.html
│   ├── me/ profile.html  achievements.html
│   └── instructor/ learners.html  project_report.html
├── static/
│   ├── css/ tokens.css  base.css  layout.css  components.css  pages/ workspace.css dashboard.css onboarding.css instructor.css
│   ├── js/
│   │   ├── core/ api.js  csrf.js  dom.js  store.js  toast.js  modal.js  a11y.js  i18n.js  errors.js  format.js  guard.js
│   │   ├── components/ stageMap.js  chat.js  decisionCard.js  artifactViewer.js  xpBar.js  badgeGrid.js  progressBar.js  fileUploader.js  wizard.js  dataTable.js  emptyState.js  skeleton.js
│   │   ├── pages/ login.js  register.js  onboarding.js  projects.js  projectNew.js  discovery.js  workspace.js  dashboard.js  profile.js  achievements.js  instructorLearners.js  instructorReport.js
│   │   └── i18n/ en.json  ar.json (stub)
│   ├── img/ logo.svg  badges/*.svg
│   └── vendor/ mermaid.min.js  marked.min.js  purify.min.js  VERSIONS.md
├── docs/ ARCHITECTURE.md  API.md  CONVENTIONS.md  ASSUMPTIONS_LOG.md  adr/  img/
└── tests/ e2e/ (optional Playwright smoke tests)
```

<div class="pb"></div>

# 8. Configuration and database connection

## 8.1 Environment variables (`.env.example`)

| Variable | Example | Meaning |
|---|---|---|
| `DJANGO_SETTINGS_MODULE` | `config.settings.dev` | Which settings file |
| `SECRET_KEY` | (random 50 chars) | Django secret, never committed |
| `DEBUG` | `True` | Dev only |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma separated |
| `CSRF_TRUSTED_ORIGINS` | `http://localhost:8000` | Needed behind proxies/https |
| `DATABASE_URL` | `postgres://archai_user:password@localhost:5432/archai` | Single connection string (preferred) [A-022] |
| `DB_NAME` `DB_USER` `DB_PASSWORD` `DB_HOST` `DB_PORT` | `archai` `archai_user` `...` `localhost` `5432` | Alternative discrete form if `DATABASE_URL` is not set |
| `DB_CONN_MAX_AGE` | `60` | Persistent connections (seconds) |
| `DB_SSLMODE` | `prefer` | Set to `require` on hosted DBs |
| `MEDIA_ROOT` | `./media` | Uploaded proposal files (outside static) |
| `MAX_UPLOAD_BYTES` | `10485760` | 10 MB (A-014) |
| `SERVICE_BACKENDS_MENTOR` | `mock` | `mock` or `real` (Section 11.6) |
| `SERVICE_BACKENDS_KNOWLEDGE` | `mock` | `mock` or `real` |
| `SERVICE_BACKENDS_ENGINEERING` | `mock` | `mock` or `real` |
| `SERVICE_TOKEN` | (random 40 chars) | Shared secret for `/api/v1/internal/*` (remote callers only) |
| `SESSION_COOKIE_SECURE` `CSRF_COOKIE_SECURE` | `False` dev, `True` prod | Cookie flags |
| `LOG_LEVEL` | `INFO` | Logging |
| `SEED_DEMO_PASSWORD` | `ChangeMe-Demo-123` | Only for `seed_demo` in dev |

## 8.2 What Mohamed provides and what the AI does

Mohamed creates the PostgreSQL database and user himself. The AI connects to it from his side by reading `DATABASE_URL` from `.env`. Expectations:

1. PostgreSQL 15 or newer, database name **`archai`** (assumption A-022; any name works if `DATABASE_URL` matches), a dedicated user with `CREATEDB` (needed by pytest-django to create the test database) and ownership of the database.
2. Extensions: none required by M1. M3 (or M4) will run `CREATE EXTENSION IF NOT EXISTS vector;` in a migration of their own app; M1 does not touch it. Because `CREATE EXTENSION` needs privileges, the team should decide who has them (TODO(TEAM): [INT-012]).
3. Encoding UTF-8; default timezone UTC; Django stores `timestamptz`.
4. Settings read: `DATABASES["default"] = env.db("DATABASE_URL")` with `CONN_MAX_AGE`, `ATOMIC_REQUESTS = False` (services use `transaction.atomic` explicitly), and `OPTIONS = {"sslmode": DB_SSLMODE}`.
5. A **separate test database** is created automatically by pytest-django (`test_archai`). Never run tests against the dev DB data.

Bring-up commands the AI must document in README:

```
createdb archai                       # Mohamed, once (or psql CREATE DATABASE)
python manage.py migrate
python manage.py loaddata apps/onboarding/fixtures/onboarding_questions.json apps/gamification/fixtures/achievements.json
python manage.py seed_demo            # demo learner, instructor, assignment
python manage.py createsuperuser
python manage.py runserver
```

## 8.3 Migrations notes

- Create `accounts` migrations first; `AUTH_USER_MODEL = "accounts.User"` must be set before the very first `migrate` on any database (changing later is painful). If a database already ran Django's default auth migrations, recreate it.
- Migration order: `contracts` has no models; `accounts` then `core`, `projects`, `onboarding`, `gamification`, `instructor`, `workspace` (mock state). Django resolves cross-app dependencies via FK references.
- Name migrations with `--name` and meaningful names. Never edit a migration that others already applied; add a new one. Squash only at integration milestones.
- Data migrations for seed data are avoided; use fixtures and `seed_demo`.
- `python manage.py makemigrations --check --dry-run` must pass in CI.
- Mock-only table `mock_mentor_state` lives in `apps/workspace` and is dropped (migration `remove_mock_state`) once M2 is real (Section 11.6).

## 8.4 DB ownership and how other members' tables are referenced

[TEAM] Each member owns their tables; nobody alters another member's schema; no cross-table reads in business logic.

| Table | Owner | Others may |
|---|---|---|
| `users`, `profiles`, `projects`, `project_members`, `project_files`, `achievements`, `user_achievements`, `xp_events`, `instructor_assignments`, `onboarding_questions`, `onboarding_attempts`, `mock_mentor_state` | **M1** | Reference `users.id` and `projects.id` by foreign key only |
| `project_stages`, `decisions`, `decision_options`, `stage_approvals`, `agent_runs`, `mentor_messages`, `workflow_checkpoints` (names from the team chat) | **M2** | M1 never reads them; M1 uses `MentorPort` |
| `knowledge_sources`, `knowledge_chunks`, `retrieval_logs`, `rubrics`, `assessments`, `competency_scores`, `evaluation_cases` | **M3** | M1 uses `KnowledgePort` |
| `artifacts`, `artifact_versions`, `workspaces`, `tool_runs`, `tasks`, `test_results`, `exports`, `audit_events` | **M4** | M1 uses `EngineeringPort` |

Rules for referencing M1 tables from other apps:

1. Foreign keys only to `settings.AUTH_USER_MODEL` and the string `"projects.Project"`.
2. Use `on_delete=models.CASCADE` for project-owned rows (stages, messages, artifacts) so archive/hard-delete of a project cleans up; use `PROTECT` for user references unless the owner says otherwise. M1 only soft-archives projects (`archived_at`), so cascade is a safety net.
3. Do not add columns to M1 tables. If M2/M3/M4 needs new project or user attributes, they store them in their own tables keyed by `project_id` or `user_id`, or request a field via an INT item.
4. Do not write SQL joins from M1 tables to other members' tables in selectors or reports; call ports.
5. Migrations of other members depend on `("projects", "0001_initial")` and `("accounts", "0001_initial")`. M1 must freeze those two initial migrations by end of D1 so others can depend on them [TEAM: contracts frozen D1-2].
6. Table prefix is not used; each owner registers any new table name in `INTEGRATION.md` (ownership table) to avoid collisions.

<div class="pb"></div>

# 9. Database design (Member 1 tables only)

All tables: PostgreSQL, created by Django migrations. All primary keys are `uuid` with a database-side default via Django (`default=uuid.uuid4`). All timestamps are `timestamptz` (UTC). Base columns `created_at timestamptz NOT NULL default now()` and `updated_at timestamptz NOT NULL` come from `BaseModel` where listed. Names marked **[TEAM]** were listed by the team; column details are **[ASSUMPTION]**.

<div class="tall">

![ERD of Member 1 tables. Purple dashed lines: other members' tables that reference users and projects (read-only references).](img/erd.png){.diagram}

</div>

## 9.1 `users` [TEAM table name] (model `accounts.User`)

| Column | Type | Constraints | Notes |
|---|---|---|---|
| id | uuid | PK | |
| password | varchar(128) | NOT NULL | Django hash (PBKDF2 or Argon2 if added) |
| last_login | timestamptz | NULL | |
| is_superuser | boolean | NOT NULL default false | Django admin |
| email | varchar(254) | NOT NULL, UNIQUE (case-insensitive via lower() unique index) | Login identifier |
| full_name | varchar(150) | NOT NULL default '' | |
| role | varchar(12) | NOT NULL, CHECK in (learner, instructor), default learner | |
| is_active | boolean | NOT NULL default true | |
| is_staff | boolean | NOT NULL default false | Django admin access |
| date_joined | timestamptz | NOT NULL | |

Indexes: `users_email_lower_uniq` UNIQUE on `lower(email)`; `users_role_idx` on `role`. Constraint: `users_role_check`.

## 9.2 `profiles` [TEAM] (model `accounts.Profile`)

| Column | Type | Constraints |
|---|---|---|
| id | uuid | PK |
| user_id | uuid | NOT NULL, UNIQUE, FK to users.id ON DELETE CASCADE |
| level | varchar(12) | NOT NULL default 'beginner', CHECK in (beginner, intermediate, advanced) |
| goals | text | NOT NULL default '' |
| skills_scores | jsonb | NOT NULL default '{}' (keys: architecture, database, backend, security, ai, devops; values 0..100) |
| onboarding_completed | boolean | NOT NULL default false |
| preferred_language | varchar(5) | NOT NULL default 'en', CHECK in (en, ar) |
| bio | text | NOT NULL default '' |
| total_xp | integer | NOT NULL default 0, CHECK >= 0 (cache of xp_events sum) |
| xp_level | integer | NOT NULL default 1, CHECK >= 1 |
| created_at / updated_at | timestamptz | NOT NULL |

Indexes: unique on `user_id`; `profiles_onboarding_idx` on `onboarding_completed`.

## 9.3 `onboarding_questions` [ASSUMPTION]

| Column | Type | Constraints |
|---|---|---|
| id | uuid | PK |
| area | varchar(30) | NOT NULL, CHECK in (architecture, database, backend, security, ai, devops) |
| text | text | NOT NULL |
| options | jsonb | NOT NULL (list of `{id, label}`, 2 to 5 items) |
| correct_option_id | varchar(20) | NOT NULL |
| weight | smallint | NOT NULL default 1, CHECK between 1 and 5 |
| "order" | integer | NOT NULL default 0 |
| is_active | boolean | NOT NULL default true |
| created_at / updated_at | timestamptz | NOT NULL |

Indexes: `(is_active, "order")`; `(area)`.

## 9.4 `onboarding_attempts` [ASSUMPTION]

| Column | Type | Constraints |
|---|---|---|
| id | uuid | PK |
| user_id | uuid | NOT NULL, FK users CASCADE |
| answers | jsonb | NOT NULL (`{question_id: option_id}`) |
| scores | jsonb | NOT NULL (`{area: 0..100}`) |
| level | varchar(12) | NOT NULL, CHECK as in profiles |
| started_at | timestamptz | NOT NULL |
| completed_at | timestamptz | NULL |

Index: `(user_id, completed_at DESC)`. Business rule: the latest completed attempt is the active one; retaking is allowed (A-031: keep history, update profile from latest).

## 9.5 `projects` [TEAM]

| Column | Type | Constraints |
|---|---|---|
| id | uuid | PK |
| owner_id | uuid | NOT NULL, FK users PROTECT |
| title | varchar(200) | NOT NULL |
| idea_text | text | NOT NULL default '' |
| brief | jsonb | NOT NULL default '{}' (`ProjectBriefDTO` shape) |
| brief_confirmed | boolean | NOT NULL default false |
| status | varchar(12) | NOT NULL default 'draft', CHECK in (draft, discovery, active, completed, archived) |
| cached_stage_key | varchar(30) | NULL (event-maintained cache, A-019) |
| cached_progress_pct | smallint | NOT NULL default 0, CHECK between 0 and 100 |
| archived_at | timestamptz | NULL |
| created_at / updated_at | timestamptz | NOT NULL |

Indexes: `(owner_id, status)`; `(updated_at DESC)`; partial index `WHERE archived_at IS NULL` on `(owner_id)`.

## 9.6 `project_members` [TEAM]

| Column | Type | Constraints |
|---|---|---|
| id | uuid | PK |
| project_id | uuid | NOT NULL, FK projects CASCADE |
| user_id | uuid | NOT NULL, FK users CASCADE |
| role | varchar(12) | NOT NULL, CHECK in (owner, collaborator, reviewer) |
| added_at | timestamptz | NOT NULL |

Constraints: UNIQUE `(project_id, user_id)`. Rule: every project has exactly one `owner` member row (created with the project). Index: `(user_id)`.

## 9.7 `project_files` [ASSUMPTION]

| M1 column / M3 handoff item | Type | Constraints / owner |
|---|---|---|
| id | uuid | PK |
| project_id | uuid | NOT NULL, FK projects CASCADE |
| uploaded_by_id | uuid | NOT NULL, FK users PROTECT |
| original_name | varchar(255) | NOT NULL |
| file | varchar(500) | NOT NULL (storage path under MEDIA_ROOT/projects/<project_id>/) |
| mime_type | varchar(100) | NOT NULL |
| size_bytes | integer | NOT NULL, CHECK > 0 |
| sha256 | char(64) | NOT NULL |
| extracted_text | text | NOT NULL, default empty; produced by M3 and persisted by M1 on its `project_files` row; supplied to MentorPort through INT-011 handoff |
| extraction_status | varchar(12) | NOT NULL, default `pending`, CHECK in (`pending`, `ok`, `failed`, `unsupported`); produced by M3 and persisted by M1 on its `project_files` row |
| created_at | timestamptz | NOT NULL |

Constraints: CHECK `size_bytes > 0`; CHECK `extraction_status` in (`pending`, `ok`, `failed`, `unsupported`). `sha256` is a plain `CharField`; UNIQUE `(project_id, sha256)` is not yet implemented. Index: `(project_id, created_at)`.

## 9.8 `achievements` [TEAM] (catalog)

| Column | Type | Constraints |
|---|---|---|
| id | uuid | PK |
| code | varchar(50) | NOT NULL, UNIQUE (for example `first_decision`) |
| name | varchar(100) | NOT NULL |
| description | text | NOT NULL |
| icon | varchar(50) | NOT NULL (static/img/badges/<icon>.svg) |
| xp_reward | integer | NOT NULL default 0, CHECK >= 0 |
| condition_type | varchar(12) | NOT NULL, CHECK in (event, threshold, milestone) |
| condition | jsonb | NOT NULL (shape depends on type, Section 14.3) |
| is_active | boolean | NOT NULL default true |
| created_at / updated_at | timestamptz | NOT NULL |

## 9.9 `user_achievements` [TEAM]

| Column | Type | Constraints |
|---|---|---|
| id | uuid | PK |
| user_id | uuid | NOT NULL, FK users CASCADE |
| achievement_id | uuid | NOT NULL, FK achievements PROTECT |
| project_id | uuid | NULL, FK projects SET NULL |
| earned_at | timestamptz | NOT NULL |

Constraints: UNIQUE `(user_id, achievement_id, project_id)` with `NULLS NOT DISTINCT` (PostgreSQL 15) or two partial unique indexes (one `WHERE project_id IS NULL` on `(user_id, achievement_id)`, one `WHERE project_id IS NOT NULL` on all three). Index: `(user_id, earned_at DESC)`.

## 9.10 `xp_events` [ASSUMPTION] (XP ledger)

| Column | Type | Constraints |
|---|---|---|
| id | uuid | PK |
| user_id | uuid | NOT NULL, FK users CASCADE |
| project_id | uuid | NULL, FK projects SET NULL |
| amount | integer | NOT NULL, CHECK <> 0 |
| reason | varchar(50) | NOT NULL (event type or code) |
| source_event_id | uuid | NULL (the `DomainEvent.event_id` that caused it) |
| created_at | timestamptz | NOT NULL |

Constraints: UNIQUE `(user_id, source_event_id, reason)` where `source_event_id IS NOT NULL` (idempotency). Indexes: `(user_id, created_at DESC)`; `(project_id)`. `profiles.total_xp` equals the sum of this ledger and is updated in the same transaction.

## 9.11 `instructor_assignments` [ASSUMPTION]

| Column | Type | Constraints |
|---|---|---|
| id | uuid | PK |
| instructor_id | uuid | NOT NULL, FK users CASCADE (role must be instructor, validated in `clean()`) |
| learner_id | uuid | NOT NULL, FK users CASCADE (role must be learner) |
| active | boolean | NOT NULL default true |
| assigned_at | timestamptz | NOT NULL |

Constraints: UNIQUE `(instructor_id, learner_id)`; CHECK `instructor_id <> learner_id`. Index: `(learner_id)`, `(instructor_id, active)`.

## 9.12 `mock_mentor_state` [ASSUMPTION, dev only]

| Column | Type | Constraints |
|---|---|---|
| project_id | uuid | PK, FK projects CASCADE |
| stage_index | smallint | NOT NULL default 0 |
| turn_count | smallint | NOT NULL default 0 |
| messages | jsonb | NOT NULL default '[]' |
| decisions | jsonb | NOT NULL default '[]' |
| mode | varchar(12) | NOT NULL default 'learn' |
| updated_at | timestamptz | NOT NULL |

Dropped when M2 is real (Section 11.6). It exists only so the mock can behave like a stateful M2.

## 9.13 Relations summary

- `users` 1:1 `profiles`; `users` 1:N `onboarding_attempts`, `projects` (owner), `project_members`, `project_files` (uploader), `user_achievements`, `xp_events`; `users` N:N `users` through `instructor_assignments`.
- `projects` 1:N `project_members`, `project_files`, `xp_events` (optional), `user_achievements` (optional); `projects` 1:1 `mock_mentor_state` (dev).
- `achievements` 1:N `user_achievements`.
- Other members: `project_stages`, `decisions`, `mentor_messages`, `artifacts`, `exports`, `competency_scores` and similar reference `projects.id` and `users.id` (purple dashed lines in the ERD).

## 9.14 Seed data (samples; full fixtures in Appendix A)

**Achievements** (`achievements.json`): `first_steps` (onboarding done, 20 XP), `project_starter` (first project created, 10), `brief_ready` (brief confirmed, 20), `first_decision` (first decision approved, 30), `retry_master` (a decision approved after at least one retry, 20), `architect` (architecture stage completed, 50), `db_designer` (database stage completed, 50), `quality_guardian` (QA/security stage completed, 50), `quarter_way` (25 percent milestone, 25), `half_way` (50 percent, 40), `almost_there` (75 percent, 60), `ship_it` (project completed, 150).

**Onboarding questions:** 12 questions (2 per area) with 3 or 4 options each (full list in Appendix A).

**Demo users (dev only, created by `seed_demo`):** `learner@example.com` (Learner Demo), `instructor@example.com` (Instructor Demo), instructor assigned to the learner, one sample project in `discovery`. Passwords come from `SEED_DEMO_PASSWORD`; never hardcode them in code.

<div class="pb"></div>

# 10. Class design

## 10.1 Class diagrams

The overview diagram shows every class of the system. Member 1's classes are blue, the shared contract is yellow, mocks are green, and the other members' parts appear as purple boundary boxes (only the interface they must implement). The diagram is vector inside the PDF: zoom in to read small text.

<div class="wide">

![Class diagram, whole system (M1 classes plus M2, M3, M4 boundaries).](img/class_overview.png){.diagram}

</div>

The next four diagrams show attributes and methods for each group of classes.

<div class="tall">

![Class diagram: accounts and onboarding.](img/class_accounts.png){.diagram}

</div>

<div class="tall">

![Class diagram: projects, files, discovery.](img/class_projects.png){.diagram}

</div>

<div class="tall">

![Class diagram: workspace gateway, ports, mocks.](img/class_workspace.png){.diagram}

</div>

<div class="tall">

![Class diagram: gamification, progress, instructor.](img/class_gamification.png){.diagram}

</div>

State diagrams (owned by M2 for transitions; M1 only displays them):

![Stage status states](img/state_stage.png){.diagram-small}

![Decision status states](img/state_decision.png){.diagram-small}

## 10.2 Shared contract: enums (`apps/contracts/enums.py`) [TEAM-shared, drafted by M1]

All are `str`-based `enum.Enum` (values are the strings shown). Team must freeze these on day 1 to 2 (INT-002).

| Enum | Values |
|---|---|
| `Role` | `learner`, `instructor` |
| `Level` | `beginner`, `intermediate`, `advanced` |
| `StageKey` | `discovery`, `requirements`, `architecture`, `database`, `ai_integration`, `backend_api`, `frontend_ux`, `qa_security`, `devops`, `final_review` (A-010) |
| `StageStatus` | `locked`, `current`, `in_review`, `completed` |
| `DecisionStatus` | `open`, `submitted`, `needs_revision`, `approved` |
| `MentoringMode` | `learn`, `pair`, `assist`, `review`, `recovery` |
| `ArtifactType` | `requirements_doc`, `architecture_diagram`, `adr`, `erd`, `db_schema`, `openapi_spec`, `test_plan`, `dockerfile`, `ci_template`, `readiness_report`, `scaffold`, `other` |
| `ArtifactStatus` | `draft`, `pending_approval`, `approved`, `superseded` |
| `ArtifactFormat` | `markdown`, `mermaid`, `json`, `sql`, `yaml`, `text`, `zip` |
| `ExportKind` | `zip`, `github` |
| `ExportStatus` | `pending`, `ready`, `failed` |
| `CompetencyArea` | `architecture`, `database`, `backend`, `security`, `ai`, `devops` |
| `EventType` | `project.created`, `brief.confirmed`, `stage.started`, `stage.completed`, `decision.submitted`, `decision.needs_revision`, `decision.approved`, `artifact.approved`, `export.created`, `project.completed` |
| `MessageRole` | `user`, `mentor`, `system` |

## 10.3 Shared contract: DTOs (`apps/contracts/dtos.py`)

All DTOs are `@dataclass(frozen=True, slots=True)` with a `to_dict()` method returning JSON-safe values (UUIDs as strings, datetimes ISO 8601 UTC). They never contain ORM objects.

| DTO | Fields (name: type) |
|---|---|
| `FileInput` | `file_id: UUID`, `name: str`, `mime_type: str`, `text: str` |
| `ProjectBriefDTO` | `problem: str`, `target_users: list[str]`, `scope: list[str]`, `assumptions: list[str]`, `open_questions: list[str]`, `source_file_ids: list[UUID]` |
| `DiscoveryResultDTO` | `status: str ("questions" or "brief_ready")`, `questions: list[str]`, `brief: ProjectBriefDTO or None`, `message: MentorMessageDTO or None` |
| `StageDTO` | `key: StageKey`, `title: str`, `order: int`, `status: StageStatus`, `description: str`, `entry_conditions: list[str]`, `exit_conditions: list[str]`, `completed_at: datetime or None` |
| `DecisionOptionDTO` | `id: str`, `label: str`, `pros: list[str]`, `cons: list[str]` |
| `DecisionDTO` | `id: UUID`, `project_id: UUID`, `stage_key: StageKey`, `question: str`, `options: list[DecisionOptionDTO]`, `status: DecisionStatus`, `selected_option_id: str or None`, `justification: str`, `feedback: str`, `attempts: int`, `created_at: datetime`, `decided_at: datetime or None` |
| `SourceRefDTO` | `source_id: str`, `title: str`, `url: str or None`, `version: str or None` |
| `MentorMessageDTO` | `id: UUID`, `role: MessageRole`, `content_md: str`, `stage_key: StageKey or None`, `mode: MentoringMode`, `created_at: datetime`, `sources: list[SourceRefDTO]`, `decision_id: UUID or None` |
| `MentorReplyDTO` | `message: MentorMessageDTO`, `stage_map_changed: bool`, `decision: DecisionDTO or None`, `suggested_next: list[str]` |
| `BlockerDTO` | `id: str`, `stage_key: StageKey`, `text: str`, `severity: str ("info", "warning", "blocking")` |
| `ArtifactDTO` | `id: UUID`, `project_id: UUID`, `type: ArtifactType`, `title: str`, `version: int`, `status: ArtifactStatus`, `format: ArtifactFormat`, `content: str`, `stage_key: StageKey or None`, `decision_ids: list[UUID]`, `created_at: datetime`, `approved_at: datetime or None` |
| `ExportDTO` | `id: UUID`, `project_id: UUID`, `kind: ExportKind`, `status: ExportStatus`, `download_url: str or None`, `repo_url: str or None`, `created_at: datetime` |
| `CompetencyDTO` | `area: CompetencyArea`, `score: int (0..100)`, `evidence_count: int`, `updated_at: datetime` |
| `AgentContributionDTO` | `total_runs: int`, `ai_messages: int`, `learner_messages: int`, `ai_share_pct: int`, `runs_by_agent: dict[str,int]`, `tokens_used: int or None` |
| `DomainEvent` | `event_id: UUID`, `type: EventType`, `occurred_at: datetime`, `user_id: UUID`, `project_id: UUID or None`, `stage_key: StageKey or None`, `payload: dict` |

## 10.4 Shared contract: ports (`apps/contracts/ports.py`)

Python `typing.Protocol` classes. A member's service satisfies a port by providing the same method names and signatures (structural typing, no inheritance needed). All raise `apps.core.exceptions.DomainError` subclasses on failure. All are synchronous.

**`MentorPort`** (M2 implements) [INT-001]

| Method | Responsibility |
|---|---|
| `start_discovery(user_id, project_id, idea_text, files: list[FileInput]) -> DiscoveryResultDTO` | Begin or continue project discovery; return questions or the brief |
| `send_message(user_id, project_id, text, mode: MentoringMode or None) -> MentorReplyDTO` | One mentor turn. May change stages, may attach a decision card |
| `list_messages(user_id, project_id, before: UUID or None, limit: int) -> list[MentorMessageDTO]` | History, newest last, paged by `before` |
| `set_mode(user_id, project_id, mode: MentoringMode) -> MentoringMode` | Change mentoring mode |
| `get_mode(project_id) -> MentoringMode` | Return the project's current mentoring mode |
| `get_stage_map(project_id) -> list[StageDTO]` | Ordered stages with statuses |
| `list_decisions(project_id, stage_key: StageKey or None) -> list[DecisionDTO]` | Decision cards (with justification and feedback) |
| `get_decision(project_id, decision_id) -> DecisionDTO` | One decision |
| `submit_decision(user_id, project_id, decision_id, option_id, justification) -> DecisionDTO` | Learner submits; M2 (with M3) evaluates and may approve; publishes events |
| `get_blockers(project_id) -> list[BlockerDTO]` | Current blockers |
| `get_agent_contribution(project_id) -> AgentContributionDTO` | AI versus learner contribution (FR-20) |

**`KnowledgePort`** (M3 implements) [INT-003]

| Method | Responsibility |
|---|---|
| `get_competency(user_id, project_id: UUID or None) -> list[CompetencyDTO]` | Competency scores for the learner (FR-19 data shown in M1) |
| `get_sources_for_message(project_id, message_id) -> list[SourceRefDTO]` | Optional: citations if M2 does not attach them |

**`EngineeringPort`** (M4 implements) [INT-004]

| Method | Responsibility |
|---|---|
| `list_artifacts(project_id, stage_key: StageKey or None) -> list[ArtifactDTO]` | Artifacts with status |
| `get_artifact(project_id, artifact_id) -> ArtifactDTO` | One artifact incl. content |
| `approve_artifact(user_id, project_id, artifact_id) -> ArtifactDTO` | Mark approved; only the project owner may approve (A-025) |
| `request_export(user_id, project_id, kind: ExportKind) -> ExportDTO` | Start ZIP or GitHub export (FR-21, FR-22) |
| `get_export(project_id, export_id) -> ExportDTO` | Poll export status |

**`EventSink`** (M1 implements; M2, M3, M4 call) [INT-005]

| Method | Responsibility |
|---|---|
| `publish(event: DomainEvent) -> None` | Idempotent by `event_id`; never raises to the caller for business reasons (logs and swallows duplicates) |

**`ServiceRegistry`** (`apps/contracts/registry.py`, M1 implements) [INT-006]

| Member | Responsibility |
|---|---|
| `mentor() -> MentorPort`, `knowledge() -> KnowledgePort`, `engineering() -> EngineeringPort`, `event_sink() -> EventSink` | Resolve implementation from `settings.SERVICE_BACKENDS` (`mock` or `real`) using dotted paths and cache the instance |
| `SERVICE_BACKENDS` mapping | `{"mentor": {"mock": "apps.contracts.mocks.mentor.MockMentor", "real": "apps.orchestration.services.MentorService"}, "knowledge": {"mock": "apps.contracts.mocks.knowledge.MockKnowledge", "real": "apps.intelligence.services.KnowledgeService"}, "engineering": {"mock": "apps.contracts.mocks.engineering.MockEngineering", "real": "apps.engineering.services.EngineeringService"}}` (M2 and M4 real services are implemented; M3 real service is not delivered) |

## 10.5 Core classes (`apps/core`)

| Class / function | Attributes | Methods and responsibility |
|---|---|---|
| `BaseModel` (abstract) | `id: UUIDField(pk, default=uuid4)`, `created_at: DateTimeField(auto_now_add)`, `updated_at: DateTimeField(auto_now)` | Common base for models |
| `DomainError(Exception)` and subclasses `NotFound`, `PermissionDenied`, `ValidationFailed`, `Conflict`, `UpstreamUnavailable` | `code: str`, `message: str`, `details: dict`, `status_code: int` | Raised by services and ports; converted to HTTP |
| `api_exception_handler(exc, context) -> Response` | | Builds the standard error body, logs with `request_id` |
| `StandardPagination(PageNumberPagination)` | `page_size=20`, `page_size_query_param="page_size"`, `max_page_size=100` | Returns `{count, next, previous, results}` |
| `RequestIDMiddleware` | | Reads or sets `X-Request-ID`, puts it in logging context and response header |
| `HealthView` | | `GET /api/v1/health` returns DB check, contract version, active backends |
| `utils` | | `utcnow()`, `sha256_file(f)`, `truncate(text, n)` |

## 10.6 `apps.accounts`

**`User(AbstractBaseUser, PermissionsMixin, BaseModel)`**, table `users`

- Attributes: `email: EmailField(unique, max 254)`, `full_name: CharField(150)`, `role: CharField(choices=Role)`, `is_active: bool`, `is_staff: bool`, `date_joined: datetime`. `USERNAME_FIELD="email"`, `REQUIRED_FIELDS=["full_name"]`, `objects=UserManager()`.
- Methods: `is_learner -> bool` (property), `is_instructor -> bool` (property), `get_short_name() -> str`, `__str__() -> str`.
- Responsibility: identity and role.

**`UserManager(BaseUserManager)`**: `create_user(email, password, **extra) -> User` (normalises email to lowercase, hashes password), `create_superuser(email, password, **extra) -> User` (is_staff and is_superuser true), `create_instructor(email, password, **extra) -> User` (role instructor).

**`Profile(BaseModel)`**, table `profiles`: attributes in Section 9.2. Methods: `apply_assessment(scores: dict, level: Level) -> None`; `set_xp(total: int, level: int) -> None` (called only by `GamificationService`). A `post_save` signal on `User` creates the `Profile` (in `accounts/signals.py`, registered in `AppConfig.ready`).

**`AuthService`** (`accounts/services.py`): `register(email, password, full_name) -> User` (validates password via Django validators, creates user and profile, role is always learner), `login(request, email, password) -> User` (authenticate, `django.contrib.auth.login`, rotates session), `logout(request) -> None`, `change_password(user, old_password, new_password) -> None`, `update_me(user, full_name) -> User`, `update_profile(user, **fields) -> Profile`. Raises `ValidationFailed` or `PermissionDenied`.

**Serializers:** `RegisterSerializer(email, password, password_confirm, full_name)`, `LoginSerializer(email, password)`, `UserSerializer(id, email, full_name, role, onboarding_completed, total_xp, xp_level, date_joined)`, `ProfileSerializer(level, goals, skills_scores, onboarding_completed, preferred_language, bio, total_xp, xp_level)`, `ChangePasswordSerializer(old_password, new_password)`.

**Permissions (`accounts/permissions.py`):** `IsLearner`, `IsInstructor` (role check; also `is_active`), `IsServiceCaller` (checks `Authorization: Service <SERVICE_TOKEN>` with constant-time compare; used only on `/internal/` routes).

**Throttles:** `LoginRateThrottle(AnonRateThrottle, scope="login")`, `RegisterRateThrottle(scope="register")`.

**Views:** `CsrfView` (sets cookie), `RegisterView`, `LoginView`, `LogoutView`, `MeView` (GET, PATCH), `ChangePasswordView`, `ProfileView` (GET, PATCH).

**Admin:** `UserAdmin` (list email, role, active; filter by role; action "make instructor"), `ProfileAdmin`.

## 10.7 `apps.onboarding`

- **`OnboardingQuestion(BaseModel)`** (table `onboarding_questions`): attributes in 9.3. Method `public_dict() -> dict` strips `correct_option_id`.
- **`OnboardingAttempt(BaseModel)`** (table `onboarding_attempts`): attributes in 9.4.
- **`OnboardingService`**: `get_questions(user) -> list[dict]` (active, ordered, no answers), `submit(user, answers: dict[str,str]) -> OnboardingResult` (validates all question ids, computes scores via `scoring.compute_scores`, derives level via `scoring.level_from_scores`, saves attempt, updates profile, awards `onboarding.completed` XP through `GamificationService` once), `get_result(user) -> OnboardingResult or None`.
- **`scoring.py`**: `compute_scores(questions, answers) -> dict[area, int]` (score per area = round(100 * earned weight / total weight in that area), 0 if the area has no questions), `level_from_scores(scores) -> Level` (average below 40 beginner, 40 to 69 intermediate, 70 or more advanced), `weakest_areas(scores, n=2) -> list[str]`.
- **`OnboardingResult`** dataclass: `level`, `scores`, `weakest_areas`, `xp_awarded`, `new_achievements`.
- **Views:** `QuestionsView`, `SubmitView`, `ResultView`. Admin: `OnboardingQuestionAdmin` (edit questions without code).

## 10.8 `apps.projects`

- **`Project(BaseModel)`** (table `projects`): attributes in 9.5. Methods: `is_member(user) -> bool`, `role_of(user) -> str or None`, `archive() -> None` (sets status archived and `archived_at`), `__str__`.
- **`ProjectMember(BaseModel)`** (table `project_members`): attributes in 9.6.
- **`ProjectFile(BaseModel)`** (table `project_files`): original-upload metadata and M3-produced extracted text/status persisted by M1, as in 9.7. Methods: `delete_file() -> None` removes the stored file; `text_preview(n=300) -> str` returns the first `n` characters of `extracted_text`.
- **`ProjectService`** (`projects/services.py`): `create(user, title, idea_text="") -> Project` (atomic: project + owner member; emits local `project.created` XP event), `update(project, user, **fields) -> Project` (owner only), `archive(project, user) -> None`, `add_member(project, user, email, role) -> ProjectMember` (owner only; target must exist, A-032: collaborators must already be registered), `remove_member(project, user, member_user_id) -> None` (owner cannot remove self), `apply_stage_cache(project_id, stage_key, pct) -> None` (called by `PlatformEventSink` only).
- **`selectors.py`**: `projects_for_user(user, status=None) -> QuerySet[Project]`, `get_project_for_user(user, project_id) -> Project` (raises `NotFound` when user is not a member, including instructors who are not assigned), `get_project_for_instructor(instructor, project_id) -> Project`.
- **`FileService`**: constants `ALLOWED_MIME_TYPES = {"application/pdf", DOCX mime, "text/plain", "text/markdown"}`, `ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}`, `MAX_BYTES`, `MAX_FILES_PER_PROJECT`; methods `validate(upload) -> None` (checks extension, size, magic bytes for PDF and DOCX zip signature, filename sanitising), `save(project, user, upload) -> ProjectFile` (hash, dedupe, store under `projects/<project_id>/<uuid>_<safe_name>`), `delete(file, user) -> None`, `open_for_download(file, user)`. M3 owns extraction and supplies extracted text to MentorPort without direct access to M1's database tables (INT-011).
- **M3-owned `TextExtractor`** (in `apps.intelligence`, abstract strategy): `supports(extension: str) -> bool`, `extract(path) -> str`. Concrete: `PdfExtractor` (pypdf), `DocxExtractor` (python-docx), `TextFileExtractor` (utf-8 with errors replaced). A factory `get_extractor(ext)`.
- **`DiscoveryService`**: `start(project, user, idea_text, file_ids) -> DiscoveryResultDTO` (passes M3-supplied `FileInput.text` to `registry.mentor().start_discovery(...)`; M1 does not extract text or read it from its database tables; stores brief via `BriefService`, sets `status="discovery"`); `refresh(project, user) -> DiscoveryResultDTO` (re-run with updated files).
- **`BriefService`**: `get(project) -> ProjectBriefDTO or None`, `save_from_mentor(project, brief: ProjectBriefDTO) -> None`, `update(project, user, brief_fields) -> ProjectBriefDTO` (learner edits before confirming), `confirm(project, user) -> Project` (requires non-empty brief; sets `brief_confirmed=True`, `status="active"`; awards XP `brief.confirmed`; publishes a local `brief.confirmed` event to the sink).
- **Permissions:** `IsProjectMember` (object permission: user is a member), `IsProjectOwner`.
- **Views:** `ProjectListCreateView`, `ProjectDetailView`, `MemberListCreateView`, `MemberDeleteView`, `FileListCreateView`, `FileDeleteView`, `FileDownloadView`, `DiscoveryStartView`, `BriefView` (GET, PATCH), `BriefConfirmView`.

## 10.9 `apps.workspace` (gateway and mocks)

- **`WorkspaceService`**: `get_workspace(user, project_id) -> WorkspaceView` (dataclass: `project`, `stages: list[StageDTO]`, `current_stage: StageDTO or None`, `mode: MentoringMode`, `open_decisions: int`, `blockers: int`, `artifact_count: int`, `unread_hint: bool`). It makes three port calls (stage map, blockers, artifacts) and degrades gracefully: if a port raises `UpstreamUnavailable`, that part is returned empty with `"degraded": ["artifacts"]` so the page still renders.
- **`MentorGateway`**: `send(user, project, text, mode) -> MentorReplyDTO` (validates 1 to 4000 characters, checks project is `active`, calls the port), `history(user, project, before, limit) -> list[MentorMessageDTO]`, `set_mode(user, project, mode) -> MentoringMode`.
- **`DecisionGateway`**: `list(user, project, stage_key) -> list[DecisionDTO]`, `get(user, project, decision_id) -> DecisionDTO`, `submit(user, project, decision_id, option_id, justification) -> DecisionDTO` (validates `len(justification.strip()) >= 40` (A-017) and that `option_id` exists in the decision's options; M1 does not decide approval).
- **`ArtifactGateway`**: `list(user, project, stage_key) -> list[ArtifactDTO]`, `get(user, project, artifact_id) -> ArtifactDTO`, `approve(user, project, artifact_id) -> ArtifactDTO`, `export(user, project, kind) -> ExportDTO`, `export_status(user, project, export_id) -> ExportDTO`.
- **`MockMentor`** (implements `MentorPort`): driven by `mocks/fixtures/mentor_script.json` and the table `mock_mentor_state`; behaviour spec in Section 15.
- **`MockKnowledge`**: `get_competency` returns demo scores derived deterministically from the profile's `skills_scores`.
- **`MockEngineering`**: returns fixture artifacts (markdown requirements doc, Mermaid architecture diagram, SQL schema) for completed stages; `approve_artifact` flips status in memory; `request_export` returns a fake `ExportDTO(status="ready", download_url="/static/mock/export.zip")`.
- **`MockMentorState`** (model, dev only): Section 9.12.
- **Views:** `WorkspaceView`, `StageListView`, `MentorMessagesView`, `MentorModeView`, `DecisionListView`, `DecisionDetailView`, `DecisionSubmitView`, `ArtifactListView`, `ArtifactDetailView`, `ArtifactApproveView`, `ExportCreateView`, `ExportDetailView`.

## 10.10 `apps.progress`

- **`ProgressService`**: `project_progress(user, project) -> ProjectProgress` (calls `mentor.get_stage_map`, `list_decisions`, `get_blockers`; asks `GamificationService.summary(user)`; computes `percent_complete = round(100 * completed stages / total stages)`; lists stages by status), `user_dashboard(user) -> UserDashboard` (for each active project: title, status, `cached_stage_key`, `cached_progress_pct`; plus XP summary, latest achievements, onboarding status), `percent_complete(stages) -> int`.
- **Dataclasses:** `ProjectProgress(project_id, percent_complete, stages, decisions_summary, blockers, xp, level, achievements_recent, degraded)`, `UserDashboard(projects, xp, level, next_level_xp, achievements_recent, onboarding_completed)`.
- **Views:** `ProjectProgressView`, `MyDashboardView`.

## 10.11 `apps.gamification`

- **`Achievement`**, **`UserAchievement`**, **`XPEvent`**: Sections 9.8 to 9.10.
- **`rules.py`**: `XP_TABLE: dict[str,int]`, `LEVEL_THRESHOLDS: list[int]`, `BADGE_RULES` (loaded from the `achievements` table, `condition` JSON), `xp_for(event) -> int`, `level_for(total_xp) -> int`, `next_level_xp(total_xp) -> int`.
- **`GamificationService`**: `handle_event(event: DomainEvent) -> list[Achievement]` (idempotent; awards XP from `XP_TABLE`, evaluates badges, evaluates milestone percentages), `award_xp(user, amount, reason, project=None, source_event_id=None) -> XPEvent or None` (returns None on duplicate; updates `profiles.total_xp` and `xp_level` in one transaction with `select_for_update` on the profile row), `evaluate_badges(user, project) -> list[UserAchievement]`, `summary(user) -> XPSummary(total_xp, level, xp_into_level, xp_for_next, recent_events)`, `list_achievements(user) -> list[dict]` (catalog with `earned` flag and `earned_at`).
- **`PlatformEventSink`** (implements `EventSink`): `publish(event) -> None`: persists nothing itself; calls `GamificationService.handle_event`, then, for `stage.started`, `stage.completed`, `project.completed`, calls `ProjectService.apply_stage_cache` (using the stage map from the port only when `payload` lacks `progress_pct`).
- **`InternalEventsView`**: `POST /api/v1/internal/events/`, permission `IsServiceCaller`, body is a `DomainEvent` JSON, returns 202. For remote callers only; in-process callers use the sink directly.
- **Views:** `XPView`, `AchievementsView`, `AchievementCatalogView`.

## 10.12 `apps.instructor`

- **`InstructorAssignment`** (table `instructor_assignments`): Section 9.11. `clean()` validates roles.
- **`InstructorReportService`**: `list_learners(instructor, search=None) -> list[LearnerSummary]` (assigned and active learners with project count, average progress from cache, last activity, XP), `learner_projects(instructor, learner_id) -> list[ProjectSummary]`, `project_report(instructor, project_id) -> InstructorReport` (progress via `ProgressService`, decisions with justifications and feedback via `mentor.list_decisions`, competency via `knowledge.get_competency`, AI contribution via `mentor.get_agent_contribution`; each part may be `null` with a `degraded` flag if its port fails).
- **Permissions:** `IsAssignedInstructor` (object-level: active assignment between this instructor and the project owner).
- **Views:** `InstructorLearnersView`, `InstructorLearnerProjectsView`, `InstructorProjectReportView`. Admin: `InstructorAssignmentAdmin` with bulk assign action.

## 10.13 Class interaction rules (summary)

1. View to service to selectors/models. Never view to model for writes.
2. Services call other apps' services only inside M1 (for example onboarding calls gamification). Services of different apps may import each other's `services` module but not each other's `views`.
3. Any call to M2/M3/M4 goes through `registry.<port>()` in the gateway services (`workspace`), `DiscoveryService`, `ProgressService`, `InstructorReportService`. Nowhere else.
4. M2/M4 call M1 only through `registry.event_sink().publish(...)`; M2 persists and drains workflow event envelopes after commit.
<div class="pb"></div>

# 11. Interactions between M1 and the other members

## 11.1 Interaction map

| Direction | Mechanism | Contract | M1 file | Other member must |
|---|---|---|---|---|
| M1 to M2 | `MentorPort` calls | Section 10.4 | `workspace/services.py`, `projects/services.py`, `progress/services.py`, `instructor/services.py` | Implement all 10 methods in `apps/orchestration/services.py` (TODO(M2) INT-001) |
| M2 to M1 | `EventSink.publish(DomainEvent)` | Section 10.3 and 11.3 | `gamification/sink.py` | Publish events listed in 11.3 |
| M1 to M3 | `KnowledgePort` calls | Section 10.4 | `instructor/services.py`, optional chat citations | Implement `get_competency` (TODO(M3) INT-003) |
| M1 to M4 | `EngineeringPort` calls | Section 10.4 | `workspace/services.py` (ArtifactGateway) | Implemented by `apps.engineering.services.EngineeringService`; GitHub export awaits authorization (INT-004) |
| M2 to M3 | Their own business | not M1's | none | n/a |
| M2/M3/M4 to M1 data | FK to `users.id`, `projects.id` only | Section 8.4 | `accounts`, `projects` migrations | Depend on frozen initial migrations (INT-007) |
| Shared | `SERVICE_BACKENDS` settings and registry | Section 11.6 | `contracts/registry.py` | Register their dotted path (INT-006) |
| M3 to M2 | M3-owned extraction handoff | `FileInput.text` in `MentorPort.start_discovery` | N/A (M3 provides) | Supply extracted text without direct access to M1 database tables (INT-011) |

## 11.2 Identity and auth across members [ASSUMPTION A-004, A-005]

- The browser authenticates with a Django session. M1 views resolve `request.user`.
- Ports receive `user_id: UUID` and `project_id: UUID`. M1 has already checked that the user may access the project (`IsProjectMember` for learners, `IsAssignedInstructor` for instructors reading reports) **before** calling a port. Other members must still treat `user_id` as authoritative and must not accept arbitrary user ids from the browser.
- If M2 later exposes its own HTTP endpoints, they must use the same session authentication (`SessionAuthentication`) and the same permission classes imported from `apps.accounts.permissions` and `apps.projects.permissions`. No second login system.
- Service-to-service HTTP (only if the team ever splits processes): header `Authorization: Service <SERVICE_TOKEN>` plus `X-On-Behalf-Of: <user_id>`.
- TODO(TEAM): [INT-008] confirm session auth and UUID ids; confirm only M1 owns login.

## 11.3 Domain events (M2 to M1) [INT-005]

Event JSON (also the `DomainEvent` dataclass):

```json
{
  "event_id": "5f4b1c3e-3b1e-4a69-9a7c-0f5d5a1b9c11",
  "type": "decision.approved",
  "occurred_at": "2026-11-29T14:03:12Z",
  "user_id": "c1f0...",
  "project_id": "8a22...",
  "stage_key": "database",
  "payload": {"decision_id": "d7a1...", "attempts": 2, "progress_pct": 40, "current_stage_key": "ai_integration"}
}
```

| Event type | Who publishes | When | Payload keys used by M1 | M1 reaction |
|---|---|---|---|---|
| `stage.started` | M2 | A stage becomes current | `progress_pct`, `stage_key` | Update `cached_stage_key` and pct |
| `decision.submitted` | M2 | After learner submits | `decision_id` | None (log) |
| `decision.needs_revision` | M2 | Evaluation says retry | `decision_id`, `attempts` | Track attempts for `retry_master` |
| `decision.approved` | M2 | Decision passes | `decision_id`, `attempts` | XP 30 (+10 first try bonus); badges |
| `stage.completed` | M2 | Stage approved | `progress_pct`, `current_stage_key` | XP 100; stage badges; milestones; update cache |
| `artifact.approved` | M4 or M2 | Artifact approved | `artifact_id`, `type` | XP 40 |
| `export.created` | M4 | Export ready | `kind` | XP 20 (once per kind) |
| `project.completed` | M2 | Final review done | none | XP 200; badge `ship_it`; set project status `completed` |
| `project.created`, `brief.confirmed` | M1 itself | Local actions | none | XP and badges |

Rules: `event_id` is a UUID chosen by the publisher, unique per fact (retries reuse it). M1 deduplicates on `(user_id, source_event_id, reason)`. Publishing must happen after the publisher's own transaction commits (`transaction.on_commit`). If `progress_pct` is missing, M1 recomputes from `get_stage_map`.

## 11.4 What each member must supply (checklist for them)

**M2:** class implementing `MentorPort`; unique stage/decision/mode enums frozen with M1; events in 11.3; the `DecisionDTO` shape with `options[].pros/cons`; `needs_revision` feedback text for learners; `stage_map_changed` signal in replies; `get_agent_contribution` numbers; decision of who creates decision cards (M2) and when; message sources (citations) inside `MentorMessageDTO.sources` or via M3.

**M3:** class implementing `KnowledgePort.get_competency`; area names equal to `CompetencyArea`; how scores update (events or on demand); optional `get_sources_for_message`; shared rubric definitions with M2 (not M1's concern).

**M4:** class implementing `EngineeringPort`; artifact JSON per `ArtifactDTO` incl. `format` (`mermaid` for diagrams, `markdown`, `sql`); approval semantics; export endpoints and `download_url`; decide file storage (A-012) and deployment provider; Docker, `.env.example` completeness, static files and media serving in production (WhiteNoise for static, authenticated download view for media); CI running `makemigrations --check`, `ruff`, `pytest`.

**Current implementation:** `apps.engineering.EngineeringService` persists stage-gated requirements, architecture, and database artifacts; owner approval and ZIP-export events are sent through `EventSink` after commit. ZIPs contain approved text artifacts only and download through an authenticated project-member route. Generated content is static and is never executed. The Dockerfile, local PostgreSQL Compose stack, and CI workflow are in place; provider-specific deployment remains open. GitHub export remains unavailable until GitHub authorization and the user-consent flow are configured. Sandbox execution is intentionally out of scope.

## 11.5 Message flows

See the sequence diagrams below.

![Sequence 1: register, login, onboarding](img/seq_auth.png){.seq}

![Sequence 2: create project, upload, discovery](img/seq_discovery.png){.seq}

![Sequence 3: mentor chat turn](img/seq_mentor.png){.seq}

![Sequence 4: decision approved, stage completed, XP and badge](img/seq_decision.png){.seq}

![Sequence 5: dashboard aggregation](img/seq_dashboard.png){.seq}

![Sequence 6: instructor report](img/seq_instructor.png){.seq}

## 11.6 Mock to real switch (planned for day 7)

1. Each owner implements their port class in their own app and runs the shared contract tests in `apps/contracts/tests/` against it: `pytest apps/contracts/tests -k mentor --backend=real` (a pytest option defined in `apps/contracts/conftest.py` that selects the backend).
2. The owner sets `SERVICE_BACKENDS_<NAME>=real` in `.env` (and `INTEGRATION.md` status becomes `verified`).
3. M1 code does not change. If a contract test fails, the owner fixes their class or opens a contract change (BREAKING CHANGE rule).
4. When all three are real and stable, M1 removes `apps/workspace/mocks/` runtime usage by deleting the `mock` entries from the registry and dropping `mock_mentor_state` via migration (keep fixtures for tests: tests may still use mocks explicitly).
5. Mixed mode is allowed: M2 real while M3 and M4 mock, per variable.

![Sequence 7: mock to real switch](img/seq_switch.png){.seq}

## 11.7 Alternative if the team insists on separate HTTP services [ASSUMPTION A-002]

Keep the same port methods. Implement `HttpMentorClient(MentorPort)` in `apps/workspace/clients/` that calls `POST {MENTOR_BASE_URL}/...` with `Authorization: Service <SERVICE_TOKEN>`, timeouts (5 s connect, 30 s read), retries on idempotent reads only, and maps HTTP errors to `UpstreamUnavailable`. Register it as the `real` backend. Nothing else in M1 changes. Not recommended for the 10-day plan.

## 11.8 Failure handling

- Any port call is wrapped by a gateway that catches `UpstreamUnavailable` and unexpected exceptions, logs with `request_id`, and returns `503 {"error": {"code": "upstream_unavailable", "message": "Mentor service is not available right now"}}` for write actions, or a degraded response for aggregate reads (`"degraded": ["artifacts"]`).
- In-process Gemini generation requests use a 60-second timeout and one SDK retry. The M2 adapter surfaces a bounded provider error detail with its API key redacted; other in-process port calls have no external LLM request.
- The UI shows an inline retry button, never a blank panel.
<div class="pb"></div>

# 12. API reference

Base URL `/api/v1/`. All endpoints are JSON unless noted. All endpoint definitions are **[ASSUMPTION]** (the team chats name no endpoints) and become contract once the team freezes them on day 1 to 2 (INT-009). The OpenAPI schema generated by drf-spectacular at `/api/v1/schema/` (Swagger at `/api/v1/docs/`) must match this section; any difference is a bug.

## 12.1 Conventions

- **Auth:** session cookie. Browser flow: `GET /auth/csrf` (sets `csrftoken` cookie), then send header `X-CSRFToken: <cookie value>` on every POST, PATCH, PUT, DELETE. Anonymous endpoints are marked **public**. Roles: **learner**, **instructor**, **member** (user is a member of the project), **owner** (project owner), **assigned instructor**, **service** (internal token).
- **Content types:** `application/json`; file upload uses `multipart/form-data`.
- **Timestamps:** ISO 8601 UTC. **IDs:** UUID strings.
- **Pagination** on list endpoints that say "paged": query `page`, `page_size`; response `{ "count": 42, "next": "...", "previous": null, "results": [ ... ] }`.
- **Hiding:** if the caller may not know a resource exists (another user's project), respond `404 not_found`, not `403`.

## 12.2 Error format (all errors)

```json
{
  "error": {
    "code": "validation_failed",
    "message": "One or more fields are invalid.",
    "details": {"email": ["Enter a valid email address."]},
    "request_id": "b1c2d3e4"
  }
}
```

| HTTP | `code` | When |
|---|---|---|
| 400 | `validation_failed` | Bad input; `details` maps field names to message lists |
| 401 | `not_authenticated` | No valid session |
| 403 | `permission_denied` | Authenticated but wrong role, or CSRF failure (`csrf_failed`) |
| 404 | `not_found` | Missing or hidden resource |
| 405 | `method_not_allowed` | |
| 409 | `conflict` | Duplicate (email exists, duplicate file, member already added) |
| 413 | `file_too_large` | Upload over limit |
| 415 | `unsupported_file_type` | Upload type not allowed |
| 429 | `throttled` | Rate limit; header `Retry-After` |
| 502/503 | `upstream_unavailable` | Mentor/knowledge/engineering port failed |
| 500 | `server_error` | Unexpected; body has `request_id` only |

## 12.3 Common JSON objects

**User**
```json
{"id": "uuid", "email": "sara@example.com", "full_name": "Sara A.", "role": "learner",
 "onboarding_completed": true, "total_xp": 120, "xp_level": 2, "date_joined": "2026-11-29T10:00:00Z"}
```
**Profile**
```json
{"level": "intermediate", "goals": "Build an AI support bot", "skills_scores": {"architecture": 60, "database": 30, "backend": 80, "security": 50, "ai": 70, "devops": 40},
 "onboarding_completed": true, "preferred_language": "en", "bio": "", "total_xp": 120, "xp_level": 2}
```
**Project** (list item and detail)
```json
{"id": "uuid", "title": "Shop Support Bot", "idea_text": "...", "status": "active", "brief_confirmed": true,
 "cached_stage_key": "requirements", "cached_progress_pct": 10, "role": "owner",
 "owner": {"id": "uuid", "full_name": "Sara A."}, "created_at": "...", "updated_at": "..."}
```
**Brief** (`ProjectBriefDTO`)
```json
{"problem": "...", "target_users": ["shop owners"], "scope": ["answer FAQs"], "assumptions": ["English only"], "open_questions": ["Which channels?"], "source_file_ids": ["uuid"]}
```
**File**
```json
{"id": "uuid", "original_name": "proposal.pdf", "mime_type": "application/pdf", "size_bytes": 182233, "extraction_status": "ok", "text_preview": "Extracted text preview...", "created_at": "...", "download_url": "/api/v1/projects/<id>/files/<fid>/download"}
```
**Stage** (`StageDTO`)
```json
{"key": "requirements", "title": "Requirements", "order": 2, "status": "current", "description": "...", "entry_conditions": ["Brief confirmed"], "exit_conditions": ["All requirement decisions approved"], "completed_at": null}
```
**Decision** (`DecisionDTO`)
```json
{"id": "uuid", "project_id": "uuid", "stage_key": "database", "question": "Which database?",
 "options": [{"id": "pg", "label": "PostgreSQL", "pros": ["relational"], "cons": ["more setup"]}, {"id": "mongo", "label": "MongoDB", "pros": [], "cons": []}],
 "status": "needs_revision", "selected_option_id": "pg", "justification": "...", "feedback": "Explain why relations matter.", "attempts": 1, "created_at": "...", "decided_at": null}
```
**MentorMessage**
```json
{"id": "uuid", "role": "mentor", "content_md": "**Who are the users?**", "stage_key": "discovery", "mode": "learn", "created_at": "...", "sources": [{"source_id": "kb-12", "title": "SQL vs NoSQL", "url": null, "version": "1"}], "decision_id": null}
```
**Artifact** (`ArtifactDTO`) and **Export** (`ExportDTO`) follow Section 10.3 field for field.
**XPSummary**
```json
{"total_xp": 120, "level": 2, "xp_into_level": 20, "xp_for_next": 200, "recent_events": [{"amount": 30, "reason": "decision.approved", "created_at": "..."}]}
```
**Achievement**
```json
{"code": "first_decision", "name": "First Decision", "description": "...", "icon": "first_decision", "xp_reward": 30, "earned": true, "earned_at": "...", "project_id": null}
```

## 12.4 Auth endpoints

### E-01 GET /auth/csrf
Public. Sets the `csrftoken` cookie. **200** `{"detail": "ok"}`. Errors: none.

### E-02 POST /auth/register
Public. Throttle `register` (10/hour/IP). Always creates a `learner`; any `role` in the body is ignored.
Request:
```json
{"email": "sara@example.com", "password": "S3cure-pass-42", "password_confirm": "S3cure-pass-42", "full_name": "Sara A."}
```
**201** `{"user": <User>}` and a session cookie (user is logged in).
Errors: 400 `validation_failed` (invalid email, weak password via validators, mismatch); 409 `conflict` (email exists, case-insensitive; response must not leak more than "already registered"); 429.

### E-03 POST /auth/login
Public. Throttle `login` (5/min per IP and per email). Request `{"email": "...", "password": "..."}`. **200** `{"user": <User>, "next": "/onboarding/"}` where `next` is `/onboarding/` if onboarding is not completed and the user is a learner, `/instructor/` for instructors, else `/projects/`. Errors: 400 for missing fields; 401 `invalid_credentials` (same message for unknown email and wrong password); 403 `account_disabled`; 429.

### E-04 POST /auth/logout
Authenticated. **204**. Clears session.

### E-05 GET /auth/me
Authenticated. **200** `{"user": <User>, "profile": <Profile>}`. 401 otherwise.

### E-06 PATCH /auth/me
Authenticated. Request `{"full_name": "New Name"}` (only `full_name` editable). **200** `{"user": <User>}`. 400.

### E-07 POST /auth/change-password
Authenticated. Request `{"old_password": "...", "new_password": "..."}`. **204**; session stays valid (`update_session_auth_hash`). Errors: 400 (wrong old password, weak new password).

## 12.5 Profile and onboarding endpoints

### E-08 GET /profile
Authenticated. **200** `<Profile>`.

### E-09 PATCH /profile
Authenticated. Editable: `goals`, `bio`, `preferred_language`. (`level`, `skills_scores`, XP fields are read-only here.) **200** `<Profile>`. 400.

### E-10 GET /onboarding/questions
Learner. **200**
```json
{"version": 1, "questions": [{"id": "uuid", "area": "database", "text": "Which statement about a primary key is true?", "options": [{"id": "a", "label": "..."}, {"id": "b", "label": "..."}]}], "profile_fields": ["level_self_report", "goals"]}
```
`correct_option_id` is never returned. 403 for instructors.

### E-11 POST /onboarding/submit
Learner. Request:
```json
{"goals": "Build an AI support bot", "self_level": "intermediate", "answers": {"<question_id>": "b", "<question_id>": "a"}}
```
Every active question must be answered. **200**
```json
{"level": "intermediate", "scores": {"architecture": 60, "database": 30, "backend": 80, "security": 50, "ai": 70, "devops": 40}, "weakest_areas": ["database", "devops"], "xp_awarded": 50, "new_achievements": ["first_steps"], "next": "/projects/"}
```
Errors: 400 (unknown question id, unknown option id, missing answers); 403. Retaking is allowed; XP is awarded only for the first completion.

### E-12 GET /onboarding/result
Learner. **200** latest result (same shape as E-11 without `xp_awarded`), or **404** `not_found` if never completed.

## 12.6 Project endpoints

### E-13 GET /projects
Authenticated. Paged. Query: `status` (one of the project statuses, default excludes `archived`), `search`, `ordering` (`-updated_at` default). Returns projects where the caller is a member. **200** paged `<Project>`.

### E-14 POST /projects
Learner. Request `{"title": "Shop Support Bot", "idea_text": "optional"}`. Title 3 to 200 chars. Requires onboarding completed (else 403 `onboarding_required`). **201** `<Project>` (status `draft`, caller is owner member). Awards XP `project.created` (first project only).

### E-15 GET /projects/{id}
Member. **200** `<Project>`. 404 if not a member.

### E-16 PATCH /projects/{id}
Owner. Editable: `title`, `idea_text`. **200** `<Project>`. 403 for non-owner members; 404 for non-members.

### E-17 DELETE /projects/{id}
Owner. Soft archive. **204**. Sets `status=archived`.

### E-18 GET /projects/{id}/members
Member. **200** `[{"user": {"id","full_name","email"}, "role": "owner", "added_at": "..."}]`.

### E-19 POST /projects/{id}/members
Owner. Request `{"email": "friend@example.com", "role": "collaborator"}` (`collaborator` or `reviewer`). **201** member object. Errors: 404 `not_found` if no registered user has that email (A-032); 409 already a member; 400 bad role.

### E-20 DELETE /projects/{id}/members/{user_id}
Owner. **204**. 400 if removing the owner.

## 12.7 File, discovery and brief endpoints (FR-03)

### E-21 GET /projects/{id}/files
Member. **200** `[<File>]`.

### E-22 POST /projects/{id}/files
Member (owner or collaborator). `multipart/form-data` field `file`. Validation: extension in `.pdf .docx .txt .md`, size at most `MAX_UPLOAD_BYTES`, content signature matches extension, at most 10 files per project, unique content hash per project. Throttle: 20/hour per user. **201** `<File>` (original-upload metadata only; M3 owns text extraction under A-013 and A-033). Errors: 400; 409 duplicate; 413 `file_too_large`; 415 `unsupported_file_type`.

### E-23 DELETE /projects/{id}/files/{file_id}
Owner or uploader. **204**.

### E-24 GET /projects/{id}/files/{file_id}/download
Member. Streams the file with `Content-Disposition: attachment`, `X-Content-Type-Options: nosniff`. Never served as a public static URL.

### E-25 POST /projects/{id}/discovery/start
Owner. Request `{"idea_text": "...", "file_ids": ["uuid", "uuid"]}` (files must belong to the project; `idea_text` required, 20 to 5000 chars). Calls `MentorPort.start_discovery`. **200**
```json
{"status": "questions", "questions": ["Who are the main users?"], "brief": null, "message": <MentorMessage>}
```
or `"status": "brief_ready"` with `"brief": <Brief>`. Sets project `status=discovery`. Errors: 400; 403; 503 `upstream_unavailable`.

### E-26 GET /projects/{id}/brief
Member. **200** `{"brief": <Brief or null>, "confirmed": false}`.

### E-27 PATCH /projects/{id}/brief
Owner. Editable fields of `<Brief>` (learner corrections before confirmation). **200** `{"brief": <Brief>, "confirmed": false}`. 409 if already confirmed.

### E-28 POST /projects/{id}/brief/confirm
Owner. Requires a brief with non-empty `problem` and `scope`. **200** `{"project": <Project>, "xp_awarded": 20, "new_achievements": ["brief_ready"]}`. Sets `status=active`, `brief_confirmed=true`; the workspace unlocks. 400 if the brief is empty; 409 if already confirmed.

## 12.8 Workspace endpoints (gateway to M2, M3, M4)

All require **member** of an `active` project (status `active`; `draft` or `discovery` projects return 409 `project_not_active` with a hint to finish discovery). M1 validates and forwards; M2/M3/M4 produce the data.

### E-29 GET /projects/{id}/workspace
**200**
```json
{"project": <Project>, "stages": [<Stage>], "current_stage": <Stage>, "mode": "learn", "open_decisions": 1, "blockers": 0, "artifact_count": 2, "degraded": []}
```
`degraded` lists parts that failed (`"stages"`, `"artifacts"`, `"blockers"`).

### E-30 GET /projects/{id}/stages
**200** `{"stages": [<Stage>]}` from `MentorPort.get_stage_map`. Used to refresh the stage map after each mentor turn.

### E-31 GET /projects/{id}/mentor/messages
Query `before` (message id), `limit` (default 30, max 100). **200** `{"messages": [<MentorMessage>], "has_more": true}` (oldest first within the page).

### E-32 POST /projects/{id}/mentor/messages
Request `{"text": "I want to use MongoDB", "mode": "learn"}` (`mode` optional). `text` 1 to 4000 characters, trimmed. Throttle 30/min per user. **200**
```json
{"reply": <MentorMessage>, "user_message": <MentorMessage>, "stage_map_changed": false, "decision": null, "suggested_next": ["Compare options"], "xp_awarded": 0, "new_achievements": []}
```
`decision` is a `<Decision>` when M2 attaches a decision card. Errors: 400; 409 `project_not_active`; 429; 503.

### E-33 POST /projects/{id}/mentor/mode
Request `{"mode": "pair"}`. **200** `{"mode": "pair"}`. 400 invalid mode (`learn pair assist review recovery`).

### E-34 GET /projects/{id}/decisions
Query `stage_key`, `status`. **200** `{"decisions": [<Decision>]}`.

### E-35 GET /projects/{id}/decisions/{decision_id}
**200** `<Decision>`. 404.

### E-36 POST /projects/{id}/decisions/{decision_id}/submit
Request `{"option_id": "pg", "justification": "Because our data is relational and..."}`. M1 validation: `option_id` must be in the decision's options; justification trimmed length at least 40 and at most 4000 (A-017). Allowed only when the decision status is `open` or `needs_revision` (else 409 `decision_closed`). **200**
```json
{"decision": <Decision>, "stage_map_changed": true, "xp_awarded": 30, "new_achievements": ["first_decision"]}
```
`xp_awarded` and `new_achievements` reflect what the event sink recorded during this call (M1 compares XP before and after). Errors: 400; 404; 409; 503.

### E-37 GET /projects/{id}/artifacts
Query `stage_key`. **200** `{"artifacts": [<Artifact without content>]}` (list omits `content`).

### E-38 GET /projects/{id}/artifacts/{artifact_id}
**200** `<Artifact>` with `content`. Content for `format: "markdown"` is rendered client side after sanitising; `mermaid` is rendered with Mermaid in strict security mode.

### E-39 POST /projects/{id}/artifacts/{artifact_id}/approve
Owner. **200** `<Artifact>`. 409 if already approved.

### E-40 POST /projects/{id}/exports
Owner. Request `{"kind": "zip"}` (`zip` or `github`). **202** `<Export>`. ZIP exports contain approved artifacts and include an authenticated `download_url`; GitHub export returns 503 until authorization is configured.

### E-41 GET /projects/{id}/exports/{export_id}
**200** `<Export>`; the UI polls every 3 s until `ready` or `failed`.

### E-54 GET /projects/{id}/exports/{export_id}/download
Project member. Streams the ready ZIP as an attachment. Non-members and unknown exports return 404; an export not yet ready returns 409.

## 12.9 Progress (FR-17) endpoints

### E-42 GET /projects/{id}/progress
Member (learner), or assigned instructor (read-only). **200**
```json
{"project_id": "uuid", "percent_complete": 30,
 "stages": [<Stage>],
 "decisions_summary": {"total": 6, "approved": 3, "submitted": 1, "needs_revision": 1, "open": 1},
 "recent_decisions": [<Decision>],
 "blockers": [{"id": "b1", "stage_key": "database", "text": "Decision pending justification", "severity": "blocking"}],
 "xp": <XPSummary>, "achievements_recent": [<Achievement>], "degraded": []}
```

### E-43 GET /me/dashboard
Learner. **200**
```json
{"onboarding_completed": true, "xp": <XPSummary>, "projects": [{"id": "uuid", "title": "...", "status": "active", "cached_stage_key": "requirements", "cached_progress_pct": 10, "updated_at": "..."}], "achievements_recent": [<Achievement>]}
```
Uses cached fields only (no port calls) so it is fast.

## 12.10 Gamification (FR-18) endpoints

### E-44 GET /me/xp
Authenticated. **200** `<XPSummary>`.

### E-45 GET /me/achievements
Authenticated. **200** `{"earned": [<Achievement>], "locked": [<Achievement>], "total_earned": 3}`.

### E-46 GET /achievements
Authenticated. Full active catalog. **200** `{"achievements": [<Achievement>]}`.

### E-47 POST /internal/events
**Service** only (header `Authorization: Service <SERVICE_TOKEN>`; not callable from browsers; CSRF exempt for this route only; IP allow-list optional). Body is a `DomainEvent`. **202** `{"status": "accepted", "duplicate": false}`. 400 malformed; 401/403 bad token. In-process callers should use `registry.event_sink().publish(...)` instead.

## 12.11 Instructor (FR-20) endpoints

All require role **instructor**; learners get 403.

### E-48 GET /instructor/learners
Paged. Query `search`, `ordering`. Only assigned and active learners. **200** results:
```json
{"learner": {"id": "uuid", "full_name": "Sara A.", "email": "..."}, "level": "intermediate", "project_count": 2, "avg_progress_pct": 35, "total_xp": 220, "last_activity": "..."}
```

### E-49 GET /instructor/learners/{learner_id}/projects
**200** `{"learner": {...}, "projects": [<Project>]}`. 404 if the learner is not assigned.

### E-50 GET /instructor/projects/{project_id}/report
Assigned instructor. **200**
```json
{"project": <Project>, "learner": {"id": "uuid", "full_name": "Sara A.", "level": "intermediate"},
 "progress": {"percent_complete": 30, "stages": [<Stage>], "blockers": []},
 "decisions": [<Decision with justification and feedback>],
 "competency": [{"area": "database", "score": 45, "evidence_count": 3, "updated_at": "..."}],
 "ai_contribution": {"total_runs": 18, "ai_messages": 22, "learner_messages": 15, "ai_share_pct": 59, "runs_by_agent": {"requirements": 5}, "tokens_used": null},
 "degraded": []}
```
Each of `decisions`, `competency`, `ai_contribution` may be `null` with its name in `degraded` if a port fails. Errors: 403 (instructor not assigned shows 404 per hiding rule).

## 12.12 Platform endpoints

- **E-51 GET /health** (public): `{"status": "ok", "db": "ok", "contract_version": "1.0.0", "backends": {"mentor": "mock", "knowledge": "mock", "engineering": "mock"}}`.
- **E-52 GET /schema/** OpenAPI document (public in dev, staff-only in prod).
- **E-53 GET /docs/** Swagger UI (same visibility).

## 12.13 Endpoint permission matrix

| Endpoint group | Anonymous | Learner | Instructor | Member | Owner | Assigned instructor | Service |
|---|---|---|---|---|---|---|---|
| E-01 to E-03 | yes | yes | yes | n/a | n/a | n/a | n/a |
| E-04 to E-09 | no | yes | yes | n/a | n/a | n/a | n/a |
| E-10 to E-12 | no | yes | no | n/a | n/a | n/a | n/a |
| E-13, E-14 | no | yes | no (E-13 shows none) | n/a | n/a | n/a | n/a |
| E-15, E-18, E-21, E-24, E-26 | no | member | no | yes | yes | no | no |
| E-16, E-17, E-19, E-20, E-25, E-27, E-28, E-39, E-40 | no | owner | no | no | yes | no | no |
| E-22, E-23 | no | member (delete: owner or uploader) | no | yes | yes | no | no |
| E-29 to E-38, E-41 | no | member | no | yes | yes | no | no |
| E-42 | no | member | assigned (read) | yes | yes | yes | no |
| E-43 to E-46 | no | yes | E-44 to E-46 yes | n/a | n/a | n/a | n/a |
| E-47 | no | no | no | no | no | no | yes |
| E-48 to E-50 | no | no | yes | no | no | yes | no |
| E-51 | yes | yes | yes | yes | yes | yes | yes |

## 12.14 HTML page routes (served by Django views, not part of the JSON API)

All page views extend `base.html`, require login where marked, and embed bootstrap data with `{{ data|json_script:"bootstrap" }}` (user, csrf cookie name, API base, feature flags, i18n strings). They do **not** render business data server-side; JS fetches it.

| URL | Template | Access | JS module |
|---|---|---|---|
| `/` | redirect | any | none (redirect to `/login/`, `/onboarding/`, `/projects/` or `/instructor/`) |
| `/login/` | `accounts/login.html` | public | `pages/login.js` |
| `/register/` | `accounts/register.html` | public | `pages/register.js` |
| `/onboarding/` | `onboarding/onboarding.html` | learner | `pages/onboarding.js` |
| `/projects/` | `projects/projects.html` | learner | `pages/projects.js` |
| `/projects/new/` | `projects/project_new.html` | learner | `pages/projectNew.js` |
| `/projects/<uuid>/discovery/` | `projects/discovery.html` | member | `pages/discovery.js` |
| `/projects/<uuid>/workspace/` | `workspace/workspace.html` | member | `pages/workspace.js` |
| `/projects/<uuid>/dashboard/` | `workspace/dashboard.html` | member | `pages/dashboard.js` |
| `/me/` | `me/profile.html` | any logged in | `pages/profile.js` |
| `/me/achievements/` | `me/achievements.html` | any logged in | `pages/achievements.js` |
| `/instructor/` | `instructor/learners.html` | instructor | `pages/instructorLearners.js` |
| `/instructor/projects/<uuid>/` | `instructor/project_report.html` | assigned instructor | `pages/instructorReport.js` |
| `/admin/` | Django admin | staff | none |
| `/403/`, `/404/`, `/500/` | error templates | any | none |

Page guards: a `LoginRequiredMixin` redirects anonymous users to `/login/?next=...`; a `RoleRequiredMixin(roles=...)` returns the 403 page; learners with `onboarding_completed=false` are redirected to `/onboarding/` by a middleware `OnboardingGateMiddleware` (exempting auth, static, API and onboarding routes).
<div class="pb"></div>

# 13. Frontend design (templates, static, vanilla JavaScript)

## 13.1 Approach [ASSUMPTION A-021]

- Server-rendered shell with Django templates (`base.html`, nav, footer, messages, bootstrap JSON). Each page loads one ES module: `<script type="module" src="{% static 'js/pages/workspace.js' %}"></script>`.
- No bundler. Native ES modules, `fetch`, `async/await`, CSS custom properties, CSS grid and flexbox.
- Browser talks only to `/api/v1/`. CSRF token is read from the `csrftoken` cookie and sent as `X-CSRFToken`.
- Security: build DOM with `textContent` and `createElement` (helper `h()`); never `innerHTML` with API data. Markdown from the mentor is rendered with `marked` then sanitised with DOMPurify (`USE_PROFILES: {html: true}`, forbid `style`, `iframe`, `script`, `on*`). Mermaid runs with `securityLevel: "strict"`.
- Progressive enhancement is not required; JavaScript is needed. A `<noscript>` message explains this.

## 13.2 Templates

| Template | Content |
|---|---|
| `base.html` | `<html lang>`, meta viewport, skip link, `_nav.html`, `<main id="main" tabindex="-1">`, `{% block content %}`, toasts live region, `{{ bootstrap|json_script:"bootstrap" }}`, CSS links, block for page script |
| `_nav.html` | Logo, links by role (learner: Projects, Dashboard, Achievements; instructor: Learners), user menu (Profile, Logout), XP chip |
| `accounts/login.html`, `register.html` | Forms with labels, inline error areas (`aria-live="polite"`) |
| `onboarding/onboarding.html` | Wizard container with steps |
| `projects/projects.html` | Project cards grid, "New project" button, empty state |
| `projects/project_new.html` | Title and idea form |
| `projects/discovery.html` | Idea textarea, file uploader, questions list, brief panel, confirm button |
| `workspace/workspace.html` | Three-region layout: stage map, chat, side panel with tabs (Decisions, Artifacts) |
| `workspace/dashboard.html` | Progress ring, stage list, decisions summary, blockers, XP, badges |
| `me/profile.html`, `me/achievements.html` | Profile form, skills bars, badges grid |
| `instructor/learners.html`, `project_report.html` | Table, filters, report sections |
| `403.html`, `404.html`, `500.html` | Friendly error pages with link home |

## 13.3 CSS design system (`static/css`)

- `tokens.css`: CSS variables. Light theme default; dark theme via `prefers-color-scheme` optional. Colors: `--color-bg`, `--color-surface`, `--color-text`, `--color-muted`, `--color-primary`, `--color-primary-contrast`, `--color-success`, `--color-warning`, `--color-danger`, `--color-border`, stage colors for `locked`, `current`, `in_review`, `completed`. Spacing scale `--space-1..8` (4px base), radius `--radius-sm/md/lg`, shadows, font stack (system UI), type scale `--font-sm..xl`, `--focus-ring`.
- `base.css`: reset, typography, links, forms, focus-visible ring, visually-hidden class, reduced-motion media query.
- `layout.css`: app shell, container, grid helpers, responsive breakpoints: mobile under 640 px, tablet 640 to 1023 px, desktop 1024 px and up.
- `components.css`: button (primary, secondary, danger, ghost, loading state), input, select, textarea, field with error, card, badge, chip, tabs, modal, toast, table, progress bar and ring, skeleton, empty state, stepper, stage item, chat bubble, decision card, artifact tab, tooltip.
- Page CSS: `workspace.css` (grid: `grid-template-columns: 260px 1fr 360px` on desktop; stacked with tab bar on mobile), `dashboard.css`, `onboarding.css`, `instructor.css`.
- Contrast: all text at least WCAG AA 4.5:1; large text 3:1; focus ring 3:1.

## 13.4 JavaScript modules

### core (`static/js/core`)

| Module | Exports | Responsibility |
|---|---|---|
| `api.js` | `api.get(path, params)`, `api.post(path, body)`, `api.patch`, `api.del`, `api.upload(path, formData, onProgress)` | `fetch` wrapper: base `/api/v1`, JSON, CSRF header, `credentials: "same-origin"`, parse error body into `ApiError(code, message, details, status)`, redirect to `/login/?next=` on 401, retry once on network failure for GET |
| `csrf.js` | `getCsrfToken()`, `ensureCsrf()` | Read cookie; call `/auth/csrf` if missing |
| `dom.js` | `h(tag, attrs, ...children)`, `qs`, `qsa`, `clear(el)`, `on(el, evt, fn)`, `show/hide` | Safe DOM building |
| `store.js` | `createStore(initial)` with `get()`, `set(patch)`, `subscribe(fn)` | Tiny observable state per page |
| `toast.js` | `toast(message, {type, timeout})` | Announces via `role="status"` region; XP and badge toasts |
| `modal.js` | `openModal({title, body, actions})`, `confirmDialog(msg)` | Accessible dialog with focus trap |
| `a11y.js` | `trapFocus(el)`, `announce(msg)`, `setPageTitle(t)`, `focusMain()` | Live region and focus management |
| `i18n.js` | `t(key, vars)`, `loadLocale(lang)` | Reads `i18n/en.json` (and `ar.json` stub); `dir` switch hook |
| `errors.js` | `ApiError`, `showFieldErrors(form, details)`, `renderError(el, err, retryFn)` | Consistent error UI |
| `format.js` | `formatDate(iso)`, `formatPct(n)`, `pluralize`, `truncate` | Display helpers |
| `guard.js` | `requireRole(role)` | Client-side convenience only (server enforces) |

### components (`static/js/components`)

| Module | Public functions | Behaviour |
|---|---|---|
| `wizard.js` | `createWizard(container, steps, onFinish)` | Stepper with back/next, per-step validation, progress indicator, keyboard friendly |
| `fileUploader.js` | `createFileUploader(el, {projectId, onChange})` | Drag-drop and button, client checks (type, size), progress bar, list with delete, error per file, calls `api.upload` |
| `stageMap.js` | `renderStageMap(el, stages, {onSelect})`, `updateStageMap(stages)` | Vertical list; status icon plus text (not color only); locked stages show `exit_conditions` of the previous stage in a tooltip; `aria-current="step"` on current |
| `chat.js` | `createChat(el, {projectId, onReply})` with `load()`, `send(text)`, `appendMessage(msg)`, `setMode(mode)` | Message list (`role="log"`), typing indicator, markdown rendering, citations list under mentor messages, optimistic user message, retry on failure, "load earlier" button, mode selector |
| `decisionCard.js` | `renderDecisionCard(el, decision, {onSubmit})` | Options as radio group with pros/cons, justification textarea with character counter (min 40), submit button, status badge, feedback panel for `needs_revision`, read-only view for `approved` |
| `artifactViewer.js` | `renderArtifactList(el, artifacts)`, `openArtifact(id)` | List by stage; viewer renders markdown, Mermaid (strict), SQL/JSON in `<pre><code>`; shows version, status badge, Approve button (owner) and Export button |
| `xpBar.js` | `renderXpBar(el, xpSummary)` | Level, progress to next level, `aria-valuenow` |
| `badgeGrid.js` | `renderBadgeGrid(el, achievements)` | Earned and locked badges, tooltip, accessible names |
| `progressBar.js` | `renderProgress(el, pct, label)` | Linear and ring variants |
| `dataTable.js` | `renderTable(el, columns, rows, {onSort})` | Accessible table, sortable headers |
| `emptyState.js` | `renderEmpty(el, {title, text, actionLabel, onAction})` | Friendly empty state |
| `skeleton.js` | `showSkeleton(el, kind)`, `hideSkeleton(el)` | Loading placeholders |

### pages (`static/js/pages`)

| Module | Flow |
|---|---|
| `login.js` | Submit form to E-03, field errors, redirect to `next`, show throttling message |
| `register.js` | Client-side password strength hint, submit E-02, redirect `/onboarding/` |
| `onboarding.js` | Wizard: step 1 profile and goals, step 2 self-reported level, step 3 skills quiz (one area per screen, progress), step 4 result with scores bars, weakest areas, XP toast; submits E-11 |
| `projects.js` | Loads E-13, status filter, search, cards with progress cached pct, buttons Open workspace / Dashboard / Resume discovery; archive with confirm |
| `projectNew.js` | Title and idea, validation, E-14, redirect to discovery |
| `discovery.js` | Idea text, file uploader (E-21 to E-24), "Start discovery" (E-25) with spinner, shows questions and the Project Brief; editable brief fields (E-27); confirm (E-28) then redirect to workspace |
| `workspace.js` | Loads E-29; mounts `stageMap`, `chat`, decision and artifact panels; after each mentor reply, if `stage_map_changed` re-fetch E-30; if `decision` open it in the Decisions tab and show a badge on the tab; handle XP and badge toasts; polling none (no streaming in v1) |
| `dashboard.js` | Loads E-42; progress ring, stage list, decisions summary, blockers list with link to the stage, XP bar, recent badges; refresh button |
| `profile.js` | Profile form (E-08/E-09), change password (E-07), skills bars, retake onboarding link |
| `achievements.js` | Loads E-45 and E-44; badge grid, XP history |
| `instructorLearners.js` | Loads E-48; search, sortable table, link to learner projects |
| `instructorReport.js` | Loads E-50; sections: progress, decisions with justifications (expandable), competency bars, AI contribution chart (simple CSS bars), degraded notices |

## 13.5 UX states required on every data view

Loading (skeleton), empty (empty state with next action), error (message plus Retry), success, partial/degraded (banner "Some data is unavailable"), and offline (fetch failure message). Buttons that submit show a spinner and are disabled while pending to prevent double submit.

## 13.6 Responsive and accessibility requirements [TEAM: required; details ASSUMPTION]

- Responsive: mobile-first; workspace collapses to a tab bar (Stage map, Chat, Decisions, Artifacts); tables become stacked cards under 640 px; touch targets at least 44 px; no horizontal scroll at 320 px width.
- Accessibility (target WCAG 2.1 AA): semantic landmarks (`header`, `nav`, `main`, `aside`), one `h1` per page, labelled form controls, `aria-describedby` for errors, `role="log"` and `aria-live="polite"` for chat, focus moves to the new decision card or modal heading, focus trap in modals, visible focus ring, keyboard operation of every control (including stage map and tabs with arrow keys), status not conveyed by color alone, `prefers-reduced-motion` respected, alt text and accessible names for badges and charts, page titles that change per page, `lang` attribute set.
- Verify with Lighthouse (accessibility score at least 90) and axe on every page, plus a manual keyboard-only pass.

## 13.7 i18n [ASSUMPTION A-020]

All user-visible strings come from `static/js/i18n/en.json` through `t("key")`; Django template text uses `{% trans %}` where practical. `ar.json` is a stub. When `preferred_language=ar`, `<html dir="rtl" lang="ar">` and CSS uses logical properties (`margin-inline-start`) so RTL works later.

<div class="pb"></div>

# 14. Gamification specification (FR-18) [ASSUMPTION A-018, A-038]

## 14.1 XP table

| Reason (event or action) | XP | Rule |
|---|---|---|
| `onboarding.completed` | 50 | First completion only |
| `project.created` | 20 | First project only; later projects 5 |
| `brief.confirmed` | 20 | Per project |
| `decision.approved` | 30 | Per decision; +10 bonus if `attempts == 1` |
| `stage.completed` | 100 | Per stage per project |
| `artifact.approved` | 40 | Per artifact |
| `export.created` | 20 | Once per kind per project |
| `project.completed` | 200 | Once per project |
| Badge `xp_reward` | see catalog | Added when a badge is earned (reason `badge:<code>`) |

## 14.2 Levels

`LEVEL_THRESHOLDS = [0, 100, 250, 500, 850, 1300, 1900, 2600, 3500, 4600]` (level 1 starts at 0 XP, level 2 at 100, and so on; levels beyond 10 add 1200 XP each). `xp_into_level` and `xp_for_next` come from these.

## 14.3 Badges and conditions (`achievements.condition` JSON)

| Code | Type | Condition |
|---|---|---|
| `first_steps` | event | `{"event": "onboarding.completed"}` |
| `project_starter` | event | `{"event": "project.created", "count": 1}` |
| `brief_ready` | event | `{"event": "brief.confirmed", "count": 1}` |
| `first_decision` | event | `{"event": "decision.approved", "count": 1}` |
| `retry_master` | event | `{"event": "decision.approved", "min_attempts": 2}` |
| `architect` | event | `{"event": "stage.completed", "stage_key": "architecture"}` |
| `db_designer` | event | `{"event": "stage.completed", "stage_key": "database"}` |
| `quality_guardian` | event | `{"event": "stage.completed", "stage_key": "qa_security"}` |
| `quarter_way` | milestone | `{"progress_pct": 25}` |
| `half_way` | milestone | `{"progress_pct": 50}` |
| `almost_there` | milestone | `{"progress_pct": 75}` |
| `ship_it` | event | `{"event": "project.completed"}` |

Milestones use the percent computed by M1 from the stage map (or `payload.progress_pct`). Threshold type is reserved (for example total XP).

## 14.4 Rules

1. Idempotent: the same `event_id` never awards twice (unique constraint plus in-transaction check).
2. All writes happen in one transaction with a row lock on the user's profile so concurrent events do not lose XP.
3. `profiles.total_xp` equals the sum of the ledger; a management command `rebuild_xp` recomputes it.
4. UI shows toasts: "+30 XP", "Badge earned: First Decision".
5. Negative XP is not used.

<div class="pb"></div>

# 15. Mock mentor specification (D1 deliverable)

The mock lets M1 build and demo everything before M2 exists, and doubles as the executable example of the `MentorPort` contract.

## 15.1 Behaviour

State per project lives in `mock_mentor_state`. `stage_index` points into the 10 stages of A-010; stages before the index are `completed`, the index is `current`, later ones `locked`.

1. `start_discovery`: returns 3 canned questions on the first call, and on a second call (or if files contain text) returns a `brief` built from the idea text (first 200 chars as `problem`, three generic `scope` items, `open_questions` empty).
2. `send_message`: increments `turn_count`; replies with the next scripted line for the current stage (`fixtures/mentor_script.json`). After 2 user turns in a stage it attaches a `DecisionDTO` (id deterministic from project and stage) with two options with pros and cons, status `open`.
3. `submit_decision`: if `len(justification.strip()) < 40` return `needs_revision` with feedback "Explain the trade-off in more detail" and `attempts += 1`; otherwise `approved`. On approval: mark stage completed, advance `stage_index`, reset `turn_count`, set the next stage `current`, and publish events `decision.approved` then `stage.completed` (with `progress_pct`) through `registry.event_sink()`; when the last stage completes also `project.completed`.
4. `get_stage_map`: always 10 stages with computed statuses; `entry_conditions` and `exit_conditions` are short strings from the script.
5. `list_messages`: returns the stored messages (ids deterministic), paged by `before`.
6. `get_blockers`: if a decision is `needs_revision`, returns one blocker "Decision needs a stronger justification"; otherwise empty.
7. `get_agent_contribution`: counts messages by role in state; `ai_share_pct = round(100 * ai / (ai + learner))`.
8. `set_mode`: stores the mode; replies change tone label only.

## 15.2 Fixture shape (`mentor_script.json`)

```json
{
  "stages": {
    "discovery": {"title": "Discovery", "lines": ["Tell me who will use this product.", "What problem hurts most today?"],
                  "decision": null},
    "requirements": {"title": "Requirements", "lines": ["Let us list what the system must do.", "Which requirement is the riskiest?"],
                     "decision": {"question": "Which requirement is the MVP core?", "options": [{"id": "a", "label": "Answer FAQs", "pros": ["simple"], "cons": ["limited"]}, {"id": "b", "label": "Order tracking", "pros": ["valuable"], "cons": ["needs integration"]}]}}
  }
}
```
(All 10 stages included in the real file.)

## 15.3 Contract tests

`apps/contracts/tests/test_mentor_port.py` runs the same scenario against any backend: start discovery; send two messages; expect a decision; submit weak then strong justification; expect events published (spy sink), stage advanced, DTO field types valid. The mock passes it on day 1; M2's class must pass it on day 7.
<div class="pb"></div>

# 16. Testing strategy

## 16.1 Tools

`pytest`, `pytest-django`, `factory_boy`, `pytest-cov`, `responses` or `requests-mock` (HTTP backend), `playwright` (E2E, optional), `axe` via Playwright or Lighthouse CI. Target: at least 80 percent line coverage on `accounts`, `projects`, `gamification`, `contracts`, `workspace` services; every endpoint has at least one success and one failure test.

## 16.2 Test modules and key cases

| Module | Key cases |
|---|---|
| `accounts/tests/test_auth.py` | Register ok; duplicate email 409; weak password 400; login ok and bad credentials 401 with same message for unknown email; throttle after 5 failures returns 429; logout; `GET /auth/me`; CSRF required on POST |
| `accounts/tests/test_onboarding.py` | Questions list hides `correct_option`; submit scores per area; level assignment rules; XP only on first completion; retake keeps attempts; unknown question id 400 |
| `accounts/tests/test_profile.py` | Update profile; cannot change role or email; change password |
| `projects/tests/test_projects.py` | Create; list only mine plus shared; archive; non-member 404; instructor cannot list; cached stage fields |
| `projects/tests/test_members.py` | Owner adds registered email; unknown email 404; duplicate 409; cannot remove owner; non-owner 403 |
| `projects/tests/test_files.py` | Allowed types; size limit; MIME sniff; path traversal names; original-file storage/download; delete rules; storage path under `MEDIA_ROOT` |
| `projects/tests/test_discovery.py` | Start (mock) returns questions; answers; brief edit; confirm sets `active` and emits `brief.confirmed`; double confirm 409; port failure gives 503 and project stays `discovery` |
| `workspace/tests/test_gateway.py` | Every endpoint validates membership before calling a port; port exceptions map to 503; `degraded` list; message length limit; throttle |
| `workspace/tests/test_decisions.py` | Justification under 40 characters 400; closed decision 409; approval returns XP and badges; needs_revision flow |
| `gamification/tests/test_events.py` | Each XP rule; idempotency by `event_id`; concurrency (two events in threads); unknown type ignored and logged |
| `gamification/tests/test_achievements.py` | Each of the 12 badges; no double award; milestones; `rebuild_xp` |
| `gamification/tests/test_levels.py` | Threshold boundaries |
| `instructor/tests/test_instructor.py` | Role required; assigned only; hidden learners 404; degraded fields |
| `contracts/tests/test_mentor_port.py` | Shared contract scenario (Section 15.3) |
| `contracts/tests/test_knowledge_port.py`, `test_engineering_port.py` | Same style for ports 2 and 3 |
| `contracts/tests/test_dto_schema.py` | DTOs serialize and validate; enum values equal the frozen list |
| `core/tests/test_permissions.py` | Matrix from 12.13 as a parametrized test, one row per cell |
| `core/tests/test_isolation.py` | User A can never read or write User B's projects, files, decisions, artifacts, exports |
| `core/tests/test_security.py` | XSS payloads in titles and chat stored and returned as text; security headers; no secrets in responses |
| `e2e/test_journey.py` | Register, onboard, create project, upload, discovery, confirm, chat, decision, stage advances, dashboard, instructor view |

## 16.3 Contract tests with a backend switch

`conftest.py` adds `--backend=mock|real|http` (default `mock`). The contract tests build the registry for that backend. In CI, `mock` always runs; `real` runs once the other members' classes exist. This is how the team checks the mock-to-real switch.

## 16.4 Frontend tests

- Manual smoke checklist per page (Section 18, group M).
- Optional Playwright E2E at 1280 px and 375 px widths.
- Accessibility: axe on each page (no serious violations), Lighthouse accessibility at least 90, keyboard-only pass.
- Browser support: current Chrome, Firefox, Edge, Safari.

## 16.5 Cross-review

Before the end of D8 each member runs M1's journey on their own machine from the README only; M1 runs one flow per other member. Findings go to `ASSUMPTIONS_LOG.md` or issues.

<div class="pb"></div>

# 17. Day-by-day plan D1 to D10 [TEAM: 10-day plan, sub-tasks ASSUMPTION]

| Day | Work (M1) | Done when |
|---|---|---|
| **D1** | Team call: settle 19.1 items (Django, auth, enums). Create repo layout (Section 7), virtualenv, settings, `.env.example`, `custom User`, base template and CSS tokens, `contracts` app with enums, DTOs, ports; mock registry skeleton; write `README.md`, `INTEGRATION.md`, `CONVENTIONS.md` | `runserver` works; migrations apply; INT-001..INT-009 registered |
| **D2** | Register, login, logout, `me`; profile; mock mentor, mock knowledge, mock engineering; `EventSink`; design system components; **freeze contracts v1.0.0 and initial migrations** | Contracts frozen, other members notified; mocks running |
| **D3** | Onboarding questions seed and quiz endpoints, onboarding page; projects CRUD and members; projects page | Learner can register, onboard, create a project |
| **D4** | File upload and M3-owned extraction handoff; discovery endpoints and page; brief confirm; workspace shell with stage map and chat using mock | First journey works with test data |
| **D5** | Decisions gateway and card UI; artifacts list and viewer; mentor mode; exports stub | Decision approval advances the stage |
| **D6** | Gamification engine, XP, badges, achievements pages; progress and dashboard endpoints and page | XP toasts and badges appear |
| **D7** | Instructor endpoints and pages; switch registry to real M2/M3/M4 classes where ready; contract tests on real | Real backends pass contract tests (or listed blockers) |
| **D8** | Wire everything; UX states, responsive, accessibility pass; permission and isolation tests; coverage | End-to-end journey works on real backends |
| **D9** | Bug fixes from cross-review; performance (query counts); security checklist; seed demo data | No open P1 bugs |
| **D10** | Full user-flow test with the team; demo script; final docs; tag release | Demo done; `README.md` accurate |

Slack rule: if a dependency from another member is late, stay on the mock and record it in `INTEGRATION.md` as blocked; never wait idle.

<div class="pb"></div>

# 18. Master checklist (tick in order)

**A. Setup**
- [ ] A1 Create repo and virtualenv; install `requirements/dev.txt`
- [ ] A2 Create `config/settings` (base, dev, prod), `.env.example`, load env
- [ ] A3 Connect to PostgreSQL via `DATABASE_URL` and run `migrate`
- [ ] A4 Create apps with the Section 7 layout; `AUTH_USER_MODEL` set before the first migration
- [ ] A5 Write `README.md`, `CONVENTIONS.md`, `INTEGRATION.md`, `ASSUMPTIONS_LOG.md`
- [ ] A6 Pre-commit (ruff, black), CI test job

**B. Contracts**
- [ ] B1 Enums (Section 10.2) in `apps/contracts/enums.py`
- [ ] B2 DTOs, ports, errors, `DomainEvent`
- [ ] B3 Service registry and `SERVICE_BACKENDS`
- [ ] B4 Mocks for MentorPort, KnowledgePort, EngineeringPort, EventSink
- [ ] B5 Contract tests pass on the mocks
- [ ] B6 Freeze v1.0.0; tag; notify the team

**C. Accounts and auth (FR-01)**
- [ ] C1 User model, manager, roles
- [ ] C2 Register, login, logout, me, csrf, change password
- [ ] C3 Throttling, password validators
- [ ] C4 Admin registration for all M1 models
- [ ] C5 Tests

**D. Onboarding and profile**
- [ ] D1 Seed 12 questions (Appendix A)
- [ ] D2 Questions, submit, result endpoints; scoring and level
- [ ] D3 Profile get and update
- [ ] D4 Onboarding page and profile page
- [ ] D5 Tests

**E. Projects (FR-02)**
- [ ] E1 Project and member models, permissions
- [ ] E2 CRUD, archive, members endpoints
- [ ] E3 Projects pages
- [ ] E4 Tests

**F. Files and discovery (FR-03)**
- [ ] F1 Upload, list, delete with validation (M1); text extraction is M3-owned
- [ ] F2 Discovery start, answers, brief edit and confirm
- [ ] F3 Discovery page
- [ ] F4 Tests

**G. Workspace (FR-04 to FR-08 gateway)**
- [ ] G1 Workspace, stages, messages, mode endpoints
- [ ] G2 Decisions list, detail, submit
- [ ] G3 Artifacts list, detail, approve; exports
- [ ] G4 Workspace page: stage map, chat, decision card, artifacts
- [ ] G5 Tests

**H. Progress and dashboard (FR-17)**
- [ ] H1 Progress and dashboard endpoints
- [ ] H2 Dashboard page
- [ ] H3 Tests

**I. Gamification (FR-18)**
- [ ] I1 Models, seed achievements
- [ ] I2 Event handler (idempotent), XP, levels, badges
- [ ] I3 `POST /internal/events`, `rebuild_xp`
- [ ] I4 XP, achievements endpoints and pages, toasts
- [ ] I5 Tests

**J. Instructor (FR-20)**
- [ ] J1 Endpoints and role checks
- [ ] J2 Pages
- [ ] J3 Tests

**K. Frontend foundation**
- [ ] K1 Tokens, base, components CSS
- [ ] K2 Core JS modules
- [ ] K3 Component modules
- [ ] K4 i18n file, error pages, nav

**L. Quality**
- [ ] L1 Permission matrix and isolation tests
- [ ] L2 Security headers, CSRF, XSS review
- [ ] L3 Query count check (`assertNumQueries`) on list endpoints
- [ ] L4 OpenAPI at `/schema/` is complete

**M. UX and accessibility**
- [ ] M1 Loading, empty, error states on every page
- [ ] M2 Responsive at 320, 768, 1280 px
- [ ] M3 Keyboard pass, axe, Lighthouse

**N. Integration**
- [ ] N1 Every `TODO(member)` has an `INTEGRATION.md` entry
- [ ] N2 Switch each port to real, run contract tests
- [ ] N3 Fix mismatches; record in `ASSUMPTIONS_LOG.md`

**O. Demo and docs**
- [ ] O1 `seed_demo` creates demo learner, instructor, project
- [ ] O2 Demo script in `README.md`
- [ ] O3 Final cross-test with the whole team

**P. Release**
- [ ] P1 Tag, clean `git status`, migrations committed
- [ ] P2 Update `README.md`, `API.md`, `ARCHITECTURE.md`
- [ ] P3 Report open items to the team

<div class="pb"></div>

# 19. Team coordination

## 19.1 Open decisions for the team's first call (D1)

1. Confirm Django for all four members (Mohamed reports the team agreed; M2 to M4 must confirm in writing).
2. Auth model: Django session cookie for browsers (A-004) and `Service` token for service calls.
3. Freeze the enums in Section 10.2 and the DTOs.
4. Event contract (`DomainEvent`, event types).
5. File storage: local `MEDIA_ROOT` in dev; object storage later (A-012).
6. Can the database user run `CREATE EXTENSION vector`? (M3 needs pgvector.)
7. Artifact approval is project-owner-only (A-025; confirmed).
8. Deployment provider.

## 19.2 Pre-registered integration items (for `INTEGRATION.md`)

| ID | Item | Direction | Needs from |
|---|---|---|---|
| INT-001 | `MentorPort` implementation | M1 needs, M2 provides | M2 |
| INT-002 | Enum values and DTOs freeze | all | M2, M3, M4 approve |
| INT-003 | `KnowledgePort` (RAG search, sources) | M1 needs, M3 provides | M3 |
| INT-004 | `EngineeringPort`, artifact approval owner, exports | M1 needs, M4 provides | M4 |
| INT-005 | `EventSink` (domain events to gamification) | M2, M4 publish, M1 consumes | M2, M4 |
| INT-006 | `ServiceRegistry` and `SERVICE_BACKENDS` switch | M1 provides | all use |
| INT-007 | Frozen initial migrations, table ownership | M1 provides | M2 to M4 |
| INT-008 | Auth and identity (user id, session, service token) | M1 provides | all use |
| INT-009 | API contract freeze (`/api/v1`) | M1 provides | all review |
| INT-010 | Shared settings and `.env` variable names | M1 provides | all approve |
| INT-011 | Original-file storage and M3-owned extraction handoff | M1 stores/serves original uploads; M3 extracts and supplies text to MentorPort | M3 |
| INT-012 | pgvector extension privileges and DB roles | database owner | M3 |

## 19.3 What the team must read first

See Section 1.7. In short: `ARCHITECTURE.md`, `CONVENTIONS.md`, `INTEGRATION.md`, `apps/contracts` (enums, DTOs, ports), the auth section of `API.md`, the DB ownership table (Section 8.4), and the mock-to-real switch steps (Section 11.7).

<div class="pb"></div>

# 20. Risks and open questions

| Risk or question | Impact | Mitigation |
|---|---|---|
| Other members have not confirmed Django | Rework | Confirm on D1; ports isolate their code |
| Contract changes after D2 | Breakage | Versioned contract, `BREAKING CHANGE` rule |
| Acceptance Criteria (10 items) text was not available when this document was written | Possible missed requirement | M1 reviews the team's official list and adds rows to Section 18 |
| Mentor latency or failure | Poor UX | Timeouts, 503 mapping, retry button, degraded flags |
| Package versions and the Django LTS line not verified | Install errors | Verify at install; pin in `requirements/base.txt` |
| pgvector unavailable | M3 blocked | Decide hosting DB with extension support |
| Artifact approval ownership unclear | Duplicate or missing logic | INT-004 |
| Scope creep in UI | Delay | MVP list in Section 3 |
| Two documents list different member roles (the team's split vs the official plan) | Confusion | This document follows the team's split chat: M1 is Platform and Learner Experience |
<div class="pb"></div>

# Appendix A. Seed data

## A.1 Onboarding questions (12, two per area)

`correct_option` is stored server side only. Fields per row: `code`, `area`, `text`, `options` (id and label), `correct_option`, `weight` (all 1).

| Code | Area | Question | Options (a, b, c, d) | Correct |
|---|---|---|---|---|
| ARCH-1 | architecture | Which style splits an app into independently deployed services? | a Monolith, b Microservices, c Layered monolith, d Script | b |
| ARCH-2 | architecture | What does a load balancer mainly do? | a Stores data, b Compiles code, c Spreads requests across servers, d Encrypts disks | c |
| DB-1 | database | Which key uniquely identifies a row? | a Foreign key, b Primary key, c Index, d View | b |
| DB-2 | database | What is the main purpose of an index? | a Faster reads, b Smaller backups, c Encrypt data, d Remove duplicates | a |
| BE-1 | backend | Which HTTP method is normally used to create a resource? | a GET, b POST, c DELETE, d HEAD | b |
| BE-2 | backend | What does status code 404 mean? | a Server crashed, b Unauthorized, c Not found, d Created | c |
| SEC-1 | security | What should you store instead of a plain password? | a Encoded text, b A salted hash, c The first letters, d Nothing | b |
| SEC-2 | security | SQL injection is prevented best by | a Parameterized queries, b Longer URLs, c Bigger servers, d Comments | a |
| AI-1 | ai | What is RAG? | a A database lock, b Retrieval-augmented generation, c A CSS tool, d A protocol | b |
| AI-2 | ai | What is an embedding? | a A vector representing meaning, b A file format, c A password, d A web page | a |
| OPS-1 | devops | What does CI do? | a Runs automated builds and tests on each change, b Designs logos, c Hosts email, d Edits databases | a |
| OPS-2 | devops | What is a container image? | a A photo, b A packaged app and its dependencies, c A log file, d A database | b |

Scoring: per area score = correct answers out of 2, as percent (0, 50, 100). Overall percent = correct out of 12. Level: under 40 percent `beginner`, 40 to 74 `intermediate`, 75 and above `advanced`. `weakest_areas` = areas with the lowest score (ties allowed).

## A.2 Achievements (`fixtures/achievements.json`)

```json
[
 {"code": "first_steps", "name": "First Steps", "description": "Complete onboarding", "xp_reward": 20, "condition_type": "event", "condition": {"event": "onboarding.completed"}},
 {"code": "project_starter", "name": "Project Starter", "description": "Create your first project", "xp_reward": 10, "condition_type": "event", "condition": {"event": "project.created", "count": 1}},
 {"code": "brief_ready", "name": "Brief Ready", "description": "Confirm a project brief", "xp_reward": 20, "condition_type": "event", "condition": {"event": "brief.confirmed", "count": 1}},
 {"code": "first_decision", "name": "First Decision", "description": "Get a decision approved", "xp_reward": 30, "condition_type": "event", "condition": {"event": "decision.approved", "count": 1}},
 {"code": "retry_master", "name": "Retry Master", "description": "Improve a decision after feedback", "xp_reward": 20, "condition_type": "event", "condition": {"event": "decision.approved", "min_attempts": 2}},
 {"code": "architect", "name": "Architect", "description": "Complete the architecture stage", "xp_reward": 50, "condition_type": "event", "condition": {"event": "stage.completed", "stage_key": "architecture"}},
 {"code": "db_designer", "name": "DB Designer", "description": "Complete the database stage", "xp_reward": 50, "condition_type": "event", "condition": {"event": "stage.completed", "stage_key": "database"}},
 {"code": "quality_guardian", "name": "Quality Guardian", "description": "Complete QA and security", "xp_reward": 50, "condition_type": "event", "condition": {"event": "stage.completed", "stage_key": "qa_security"}},
 {"code": "quarter_way", "name": "Quarter Way", "description": "Reach 25 percent", "xp_reward": 25, "condition_type": "milestone", "condition": {"progress_pct": 25}},
 {"code": "half_way", "name": "Half Way", "description": "Reach 50 percent", "xp_reward": 40, "condition_type": "milestone", "condition": {"progress_pct": 50}},
 {"code": "almost_there", "name": "Almost There", "description": "Reach 75 percent", "xp_reward": 60, "condition_type": "milestone", "condition": {"progress_pct": 75}},
 {"code": "ship_it", "name": "Ship It", "description": "Complete a project", "xp_reward": 150, "condition_type": "event", "condition": {"event": "project.completed"}}
]
```

## A.3 `seed_demo` command

Creates: `learner@example.com` (learner, onboarding done, intermediate), `instructor@example.com` (instructor, assigned to the learner), `admin@example.com` (staff), one demo project "Support Chatbot" at stage `requirements` with a confirmed brief, two sample decisions, and some XP. Passwords come from the `DEMO_PASSWORD` env var, never hard-coded. Command is refused when `DEBUG=False` unless `--force`.

# Appendix B. Configuration snippets

## B.1 `.env.example`

```
DJANGO_SETTINGS_MODULE=config.settings.dev
SECRET_KEY=change-me
DEBUG=1
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=postgres://USER:PASSWORD@localhost:5432/DBNAME
SERVICE_TOKEN=change-me-long-random
SERVICE_BACKENDS=mentor=mock,knowledge=mock,engineering=mock
MEDIA_ROOT=./media
MAX_UPLOAD_MB=10
CSRF_TRUSTED_ORIGINS=http://localhost:8000
DEMO_PASSWORD=change-me
```

## B.2 `requirements/base.txt` (verify versions at install time)

```
Django>=5.2,<5.3
djangorestframework>=3.15
drf-spectacular>=0.27
psycopg[binary]>=3.2
dj-database-url>=2.2
django-environ>=0.11
django-cors-headers>=4.4
whitenoise>=6.7
pypdf>=5.0
python-docx>=1.1
python-magic>=0.4
gunicorn>=22
```
`requirements/dev.txt`: `-r base.txt`, `pytest`, `pytest-django`, `pytest-cov`, `factory_boy`, `requests-mock`, `ruff`, `black`, `pre-commit`, `playwright` (optional), `django-debug-toolbar`.

## B.3 Settings highlights

```python
AUTH_USER_MODEL = "accounts.User"
DATABASES = {"default": dj_database_url.config(env="DATABASE_URL", conn_max_age=60)}
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.SessionAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "EXCEPTION_HANDLER": "apps.core.errors.api_exception_handler",
    "DEFAULT_THROTTLE_CLASSES": ["rest_framework.throttling.UserRateThrottle", "rest_framework.throttling.AnonRateThrottle"],
    "DEFAULT_THROTTLE_RATES": {"user": "300/min", "anon": "60/min", "login": "5/min", "mentor": "30/min"},
    "DEFAULT_PAGINATION_CLASS": "apps.core.pagination.StandardPagination",
}
SERVICE_BACKENDS = parse_backends(env("SERVICE_BACKENDS", default="mentor=mock,knowledge=mock,engineering=mock"))
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_HTTPONLY = False   # JS must read it
MEDIA_ROOT = env("MEDIA_ROOT", default=BASE_DIR / "media")
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024
```

# Appendix C. Starter documents

## C.1 `INTEGRATION.md` skeleton

```
# INTEGRATION
Status legend: OPEN, ACCEPTED, DONE, BLOCKED
| ID | Title | Owner (provides) | Needs approval from | Status | Where in code | Notes |
| INT-001 | MentorPort | M2 | M2 | OPEN | apps/contracts/ports.py | ... |
(one section per item: what M1 provides, what the other member must do, how to test, mock-to-real steps)
```

## C.2 `ASSUMPTIONS_LOG.md` seed

One row per assumption A-001..A-038 with columns: ID, assumption, date, status (assumed, confirmed by team, changed), who confirmed. Update the status when the team decides.

# Appendix D. Glossary

| Term | Meaning |
|---|---|
| M1 to M4 | The four team members; M1 is Platform and Learner Experience |
| Port | A Python interface (abstract class) that M1 calls and another member implements |
| DTO | Data transfer object: a typed record passed through a port |
| Mock | M1's fake implementation of a port for development |
| Stage | One of 10 steps of the mentoring journey |
| Decision card | A choice with options and a required justification |
| Artifact | A document produced for a project (requirements, ERD, API spec) |
| XP | Experience points |
| INT-nnn | An item in `INTEGRATION.md` |
| [TEAM] / [ASSUMPTION] | Decided by the team vs proposed by M1 |
