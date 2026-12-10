# ArchAI (Model2Product AI) — Member 1 Handoff Guide

## 1. What This Project Is

ArchAI is a stage-gated AI tech-lead mentoring platform (DEPI graduation project, 4-member team).
This repository implements **Member 1 (M1): Platform and Learner Experience** using Django, Django REST Framework, PostgreSQL, and vanilla ES-module JavaScript served by Django templates.
Instead of letting learners jump straight to code, ArchAI guides them from an initial idea and proposal upload through a confirmed Project Brief into a 10-stage workspace with justified architectural decisions, artifacts, XP/badges, and instructor oversight.
All AI mentoring, RAG/knowledge, and engineering artifact generation belong to Members 2, 3, and 4 and are consumed through typed Python Protocols (`apps/contracts/ports.py`), with each service selecting its registered real or mock backend.
M2 (`orchestration`) and M4 (`engineering`) have real registered port
implementations. M3 (`intelligence`) is still README-only in this checkout;
its KnowledgePort and evaluation adapter are required before all-real mode.
Switch only implemented backends to `real`, and restart the process after
changing `SERVICE_BACKENDS` because the registry caches services for its
process lifetime.

---

## 2. Setup, Seed, Run, and Test

Run all commands from `Backend/`:

```bash
cd Backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements/dev.txt
cp .env.example .env   # Configure DATABASE_URL, SECRET_KEY, DEMO_PASSWORD
```

Set `GEMINI_API_KEY` in `.env` to enable real M2 generation. Keep the key
private and never commit `.env`. `seed_demo` requires `mentor=mock`.

Ensure PostgreSQL is running and the database in `DATABASE_URL` exists (`createdb archai` or `depiproject`), then:

```bash
# Migrate database
python manage.py migrate

# Seed 12 onboarding questions, 12 achievements, demo users, and "Support Chatbot" project
# (Reads DEMO_PASSWORD or SEED_DEMO_PASSWORD from environment; refused if DEBUG=False unless --force)
set -a && source .env && set +a
python manage.py seed_demo

# Run development server
python manage.py runserver
```

Demo accounts created by `seed_demo` (password = `DEMO_PASSWORD`):
- Learner: `learner@example.com` (onboarding completed, project *Support Chatbot* active)
- Instructor: `instructor@example.com` (assigned to `learner@example.com`)
- Admin: `admin@example.com` (`is_staff=True`, `is_superuser=True`)

Verification commands:

```bash
pytest                                      # Full suite (215 passed)
python manage.py check                      # Django system check
python manage.py makemigrations --check --dry-run
ruff check .                                # Linter
```

Additional CLI commands in `apps/core/management/commands/`:
- `python manage.py create_instructor --email <email> --full-name "<name>"`
- `python manage.py assign_instructor --instructor <email> --learner <email>`
- `python manage.py export_openapi --output docs/openapi.json`
- `python manage.py rebuild_xp` (recomputes `profiles.total_xp` and `xp_level` from `xp_events`)

---

## 3. Architecture Map

```text
Backend/
├── config/
│   ├── settings/           # base.py, dev.py, prod.py, test.py (reads .env via django-environ)
│   └── urls.py             # HTML page routes, /api/v1/health, /api/v1/schema/, /api/v1/docs/, /api/v1/*
├── apps/
│   ├── contracts/          # Shared team contract: enums.py, dtos.py, ports.py, events.py, registry.py, mocks/
│   ├── core/               # BaseModel (UUID PKs), exceptions, API error envelope, pagination, middleware, pages.py, CLI commands
│   ├── accounts/           # Custom User (email login), Profile, session auth, login/register throttles
│   ├── onboarding/         # 12-question skill quiz, scoring, attempt history, seed_onboarding
│   ├── projects/           # Project, ProjectMember, ProjectFile (upload/download), DiscoveryService, BriefService
│   ├── workspace/          # Pass-through gateways for MentorPort & EngineeringPort + MockMentorState
│   ├── progress/           # Live project progress (ports) & DB-only learner dashboard (/me/dashboard)
│   ├── gamification/       # XP ledger, levels, 12 badges, PlatformEventSink, /internal/events
│   ├── instructor/         # InstructorAssignment, learner list, project report (graceful port degradation)
│   ├── orchestration/      # Real MentorPort and ten-stage workflow (M2)
│   ├── intelligence/       # Knowledge retrieval, embeddings, competency, and deterministic evaluation (M3)
│   └── engineering/        # Persistent artifacts and ZIP exports (M4)
├── templates/              # Django HTML shells (landing, auth, onboarding, projects, discovery, workspace, dashboard, me, instructor, 403/404/500)
├── static/
│   ├── css/                # Design system: tokens.css (dark/light), base.css, layout.css, components.css, pages.css
│   └── js/                 # Vanilla ES modules: core/ (api, dom, markdown, modal, toast, theme, shell), components/ (charts, errors, skeleton, emptyState), pages/
├── docs/                   # SPEC.md, PROMPTS.md, API.md, ARCHITECTURE.md, ASSUMPTIONS_LOG.md, CONVENTIONS.md
├── INTEGRATION.md          # INT-001..INT-012 registry for M2/M3/M4 hand-off
└── README.md               # Quick-start & URL map
```

---

## 4. Feature Status Table

| Feature / Area | Status | Notes / Owner |
|---|---|---|
| Auth, sessions, CSRF, login/register throttles, profile | **Built** | `apps/accounts` (M1) |
| Onboarding 12-question quiz, scoring, retakes | **Built** | `apps/onboarding` (M1) |
| Projects CRUD, members, soft-archive, private file upload/download | **Built** | `apps/projects` (M1); text extraction deferred per A-013/A-033 |
| Discovery & Project Brief edit/confirm | **Real M2 / Mock selectable** | `MentorService` starts discovery; confirmation opens the ten-stage workflow |
| Workspace (Stage Map, Mentor Chat, Decisions, Artifacts, Exports) | **Real M2/M4 / Mock selectable** | M2 provides workflow and decisions; M4 provides persistent artifacts and ZIP export |
| Progress & Learner Dashboard (`/me/dashboard`, `/projects/{id}/progress`) | **Built (hybrid)** | `/me/dashboard` is M1 DB-only; project progress uses `MentorPort` |
| Gamification (XP ledger, levels, 12 badges, `PlatformEventSink`, `/internal/events`) | **Built** | `apps/gamification` (M1) |
| Instructor Dashboard & Project Report | **Built (hybrid)** | Assignments in M1; competency remains on the KnowledgePort mock until M3 is delivered; AI share uses the selected MentorPort |
| Real AI Tech Lead and Stage Engine | **Built (M2)** | `apps/orchestration` provides discovery, mentoring, ten stages, decisions, and recoverable events |
| Decision Evaluator and Knowledge Base | **Blocked (M3)** | `apps/intelligence` has no implementation files in this checkout; real decisions cannot be evaluated and knowledge stays mocked |
| Engineering artifacts and exports | **Built (M4)** | Persistent Gemini-generated artifacts, versioned regeneration, owner approval, private ZIP downloads/events; GitHub publishing and deployment remain blocked |

---

## 5. API Endpoints (`/api/v1/`)

All errors follow `{"error": {"code", "message", "details", "request_id"}}`. Unsafe browser requests require `X-CSRFToken`.

| Method & Path | Purpose | Auth / Role |
|---|---|---|
| `GET /health` | DB check, contract version, active backends | Public |
| `GET /schema/`, `GET /docs/` | OpenAPI JSON & Swagger UI | Public in dev; Staff in prod |
| `GET /auth/csrf` | Set `csrftoken` cookie | Public |
| `POST /auth/register` | Register learner + start session (10/hr IP throttle) | Public |
| `POST /auth/login` | Email/password login + `next` path (5/min IP & email throttle) | Public |
| `POST /auth/logout` | End session | Authenticated |
| `GET/PATCH /auth/me` | Read user/profile; edit `full_name` | Authenticated |
| `POST /auth/change-password` | Update password, keep session valid | Authenticated |
| `GET/PATCH /profile` | Read profile; edit `goals`, `bio`, `preferred_language` | Authenticated |
| `GET /onboarding/questions` | Active 12 questions (without correct answers) | Learner |
| `POST /onboarding/submit` | Submit quiz, save attempt, update level/scores, award XP once | Learner |
| `GET /onboarding/result` | Latest onboarding attempt result | Learner |
| `GET/POST /projects` | List member projects / create project (requires onboarding) | Learner (Instructors get empty list) |
| `GET/PATCH/DELETE /projects/{id}` | Project detail / owner edit / owner soft-archive | Member / Owner |
| `GET/POST /projects/{id}/members` | List / add registered collaborator or reviewer | Member / Owner |
| `DELETE /projects/{id}/members/{user_id}` | Remove non-owner member | Owner |
| `GET/POST /projects/{id}/files` | List / upload private file (`.pdf,.docx,.txt,.md`, max 10 MB) | Member |
| `DELETE /projects/{id}/files/{file_id}` | Delete uploaded file | Owner or Uploader |
| `GET /projects/{id}/files/{file_id}/download` | Authenticated attachment download | Member |
| `POST /projects/{id}/discovery/start` | Send idea + file metadata to `MentorPort.start_discovery` | Owner |
| `GET/PATCH /projects/{id}/brief` | Read / edit Project Brief before confirmation | Member / Owner |
| `POST /projects/{id}/brief/confirm` | Confirm brief, unlock workspace (`status=active`), award XP | Owner |
| `GET /projects/{id}/workspace` | Aggregate stage map, mode, counts (degrades gracefully) | Member (`active` project) |
| `GET /projects/{id}/stages` | Live stage map from `MentorPort` | Member (`active` project) |
| `GET/POST /projects/{id}/mentor/messages` | Paged history (`before`, `limit`) / send mentor turn | Member (`active` project) |
| `POST /projects/{id}/mentor/mode` | Switch mode (`learn`, `pair`, `assist`, `review`, `recovery`) | Member (`active` project) |
| `GET /projects/{id}/decisions`, `GET .../decisions/{did}` | List / read decision cards from `MentorPort` | Member (`active` project) |
| `POST /projects/{id}/decisions/{did}/submit` | Submit option & justification; returns XP & badges delta | Member (`active` project) |
| `GET /projects/{id}/artifacts`, `GET .../artifacts/{aid}` | List artifacts (no content) / get artifact with content | Member (`active` project) |
| `POST /projects/{id}/artifacts/{aid}/approve` | Proxy artifact approval to `EngineeringPort` | Owner (`active` project) |
| `POST /projects/{id}/exports`, `GET .../exports/{eid}` | Start ZIP/GitHub export (202) / poll status | Owner (`active` project) |
| `GET /projects/{id}/exports/{eid}/download` | Download ready ZIP export | Project member |
| `GET /projects/{id}/progress` | Live stage/decision/blocker/XP progress (degrades gracefully) | Member or Assigned Instructor |
| `GET /me/dashboard` | Cached projects, XP, recent badges (zero port calls) | Learner |
| `GET /me/xp`, `GET /me/achievements`, `GET /achievements` | XP summary, earned/locked badges, full catalog | Authenticated |
| `POST /internal/events` | Remote `DomainEvent` ingestion into `PlatformEventSink` | `Authorization: Service <SERVICE_TOKEN>` |
| `GET /instructor/learners` | Paged assigned learners with cached metrics | Instructor |
| `GET /instructor/learners/{id}/projects` | Projects of an assigned learner (404 if unassigned) | Instructor |
| `GET /instructor/projects/{id}/report` | Full report (progress, decisions, competency, AI share, `degraded`) | Assigned Instructor |

---

## 6. Data Models & Relationships (M1-Owned Tables)

All primary keys are UUID v4 (`BaseModel`).

- `accounts.User` (`users`): Email-based auth (`USERNAME_FIELD="email"`), `role` (`learner` | `instructor`).
- `accounts.Profile` (`profiles`): `OneToOne(User)` — `level`, `goals`, `skills_scores` (JSON), `onboarding_completed`, `preferred_language`, `bio`, `total_xp`, `xp_level`. Auto-created via `post_save` signal.
- `onboarding.OnboardingQuestion` (`onboarding_questions`): `area`, `text`, `options` (JSON), `correct_option_id`, `weight`, `order`, `is_active`.
- `onboarding.OnboardingAttempt` (`onboarding_attempts`): `FK(User)` — `answers` (JSON), `scores` (JSON), `computed_level`, `completed_at`.
- `projects.Project` (`projects`): `FK(User, owner)` — `title`, `idea_text`, `brief` (JSON), `brief_confirmed`, `status` (`draft|discovery|active|completed|archived`), `cached_stage_key`, `cached_progress_pct`, `archived_at`.
- `projects.ProjectMember` (`project_members`): `FK(Project)`, `FK(User)`, unique `(project, user)`, `role` (`owner|collaborator|reviewer`).
- `projects.ProjectFile` (`project_files`): `FK(Project)`, `FK(User, uploaded_by)`, `file` (under `MEDIA_ROOT`), `mime_type`, `size_bytes`, `sha256`, `extracted_text`, `extraction_status`.
- `gamification.Achievement` (`achievements`): `code` (unique), `name`, `description`, `icon`, `xp_reward`, `condition_type` (`event|threshold|milestone`), `condition` (JSON).
- `gamification.UserAchievement` (`user_achievements`): `FK(User)`, `FK(Achievement)`, nullable `FK(Project)`, `earned_at`.
- `gamification.XPEvent` (`xp_events`): `FK(User)`, nullable `FK(Project)`, `amount`, `reason`, `source_event_id` (unique per `(user, source_event_id, reason)` for idempotency).
- `instructor.InstructorAssignment` (`instructor_assignments`): `FK(User, instructor)`, `FK(User, learner)`, `active`, unique `(instructor, learner)`.
- `workspace.MockMentorState` (`mock_mentor_state`): Dev-only mock state per `Project` (`stage_index`, `turn_count`, `mode`, `messages`, `decisions`, `discovery_calls`).

---

## 7. Key Decisions, Constraints & M1 Scope Cuts

- **Ports & Mocks Only:** M1 never queries M2/M3/M4 tables or edits `apps/orchestration`, `apps/intelligence`, or `apps/engineering`. All cross-member calls go through `ServiceRegistry` (`apps/contracts/registry.py`).
- **404 Hiding Rule:** Non-members and unassigned instructors always receive `404 not_found` rather than `403` to prevent resource enumeration.
- **No Frontend Build Step:** Plain Django templates + CSS custom properties + vanilla ES modules (`static/js/`). Never use `innerHTML` with API data; markdown is rendered via DOM nodes in `static/js/core/markdown.js`.
- **M1 Scope Cuts / Overridden Assumptions (logged in `Backend/docs/ASSUMPTIONS_LOG.md`):**
  - `A-013`, `A-033`: Synchronous PDF/DOCX text extraction deferred to M3; M1 stores and serves original uploads (`extraction_status` stays `pending`).
  - `A-014`: 10-file-per-project cap omitted in this build (extension `.pdf/.docx/.txt/.md` and 10 MB limit remain enforced).
  - `A-017`: 40-character minimum justification threshold is shown as a UI counter, not hard-blocked by M1 backend (M2/M3 own rubric evaluation).
  - `A-028`: Login (`5/min`) and register (`10/hr`) throttles are active; upload and mentor-message throttles are omitted in this build.
  - `A-039`: `OnboardingQuestion` has no `code` column; `seed_onboarding` matches Appendix A.1 questions by fixed `order`.

---

## 8. Known Issues, Shortcuts & TODOs (Ordered by Priority)

1. **[High] M3 implementation (`INT-003`):** `apps/intelligence` is README-only; the real KnowledgePort and M2 decision evaluator are unavailable.
2. **[Medium] File Text Extraction (`A-013`/`A-033`, `INT-011`):** `FileService` stores files without extracting text (`extracted_text=""`); M3 or M1 must enable extraction if M2 requires `FileInput.text` on real discovery.
3. **[Medium] Collaborator Management UI:** Endpoints `E-18`–`E-20` (add/remove project members) are built and tested in the API, but there is no UI modal for managing collaborators yet (owner-only workflow in UI).
4. **[Low] `collectstatic` Warning in Tests:** Running `pytest` emits a harmless Django warning that `Backend/staticfiles/` does not exist until `python manage.py collectstatic` is run for production.

---

## 9. Suggested Next Steps

1. Coordinate with **M3** using [Backend/INTEGRATION.md](Backend/INTEGRATION.md) to provide the real `KnowledgeService` and decision evaluator.
2. Set `mentor=real` and/or `engineering=real` only where configured; keep `knowledge=mock` until M3 is delivered and verified.
3. Add a "Manage Members" modal on the Projects/Workspace UI if collaborator workflows are needed for the final demo.
4. Run `python manage.py collectstatic` before deploying with Gunicorn/WhiteNoise (`config.settings.prod`).
