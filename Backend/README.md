# ArchAI (Model2Product AI)

ArchAI is a stage-gated AI tech-lead learning platform. This repository contains
the Django backend and server-rendered platform for **Member 1 (Platform and
Learner Experience)**. The stack is Django, Django REST Framework, PostgreSQL,
Django templates, and vanilla ES-module JavaScript (no bundler or frontend framework).

## Team hand-off: read first

> **New developer takeover?** Start with [../HANDOFF.md](../HANDOFF.md) at the repository root for a complete self-contained overview of setup, architecture, endpoints, data models, scope cuts, and next steps.

1. [docs/CONVENTIONS.md](docs/CONVENTIONS.md) for naming, IDs, errors, pagination,
   commits, and branches.
2. `apps/contracts/` for the shared enums, DTOs, ports, and event contract.
3. This app uses Django session authentication, `request.user`, and UUID user
   IDs. Port calls receive `user_id` and `project_id`, never a request object.
4. See [docs/SPEC.md](docs/SPEC.md) section 8.4 for table ownership.
5. Port implementations are registered through `SERVICE_BACKENDS` and must
   satisfy the shared contract tests.
6. Publish cross-member domain events through the shared `EventSink` contract.
7. Mock-to-real switching is documented in [docs/SPEC.md](docs/SPEC.md) section 11.6; M1 owns the
   configuration switch.
8. Track assumptions in [docs/ASSUMPTIONS_LOG.md](docs/ASSUMPTIONS_LOG.md) and
   open decisions in [INTEGRATION.md](INTEGRATION.md).
9. Search integration markers with `grep -rn "TODO(M" apps`.

## Requirements

- Python 3.12 or newer
- PostgreSQL 15 or newer
- Virtualenv and pip

## Setup & Demo Run

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements/dev.txt
cp .env.example .env
```

Edit `.env` with a secret key, `DEMO_PASSWORD`, and the PostgreSQL credentials
supplied by the database owner. Set `GEMINI_API_KEY` to enable real M2 mentor
and M4 artifact generation.
Do not commit `.env` or any API key.

```sh
createdb archai
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

`seed_demo` uses the stateful mock mentor and refuses to run when
`SERVICE_BACKENDS` selects `mentor=real`. Temporarily switch mentor to mock and
restart the command process to seed demo data.

`seed_demo` idempotently seeds the 12 onboarding questions, 12 achievements,
and creates demo accounts using `DEMO_PASSWORD` from `.env` (refused when `DEBUG=False` unless `--force`):

- **Learner:** `learner@example.com` (onboarding complete, *Support Chatbot* project in `requirements` stage)
- **Instructor:** `instructor@example.com` (assigned to `learner@example.com`)
- **Admin:** `admin@example.com` (staff/superuser for `/admin/`)

## URL Map

- `/` — Landing page (or role-based redirect when signed in)
- `/login/`, `/register/` — Session authentication
- `/onboarding/` — 12-question skill assessment wizard
- `/projects/`, `/projects/new/` — Learner project list & creation
- `/projects/<uuid>/discovery/` — Proposal upload & Project Brief confirmation
- `/projects/<uuid>/workspace/` — Stage Map, Mentor Chat, Decision Cards, Artifact Viewer & Export
- `/projects/<uuid>/dashboard/` — Project progress ring, stage list & blockers
- `/me/` — Learner dashboard (XP, level, projects, recent badges)
- `/me/achievements/` — Badges catalog & XP ledger
- `/me/profile/` — Profile settings, skill bars & password change
- `/instructor/`, `/instructor/projects/<uuid>/` — Instructor learner list & project report
- `/api/v1/docs/` — Swagger UI (`/api/v1/schema/` for OpenAPI JSON)
- `/api/v1/health` — Database & active backend health check

## Tests and checks

```sh
pytest
python manage.py check
python manage.py makemigrations --check --dry-run
ruff check .
black --check .
```

Never point tests at developer data; `pytest-django` creates an isolated test
database (`test_*`) from the configured `DATABASE_URL`.

## Backend selection (Mock to Real)

Set `SERVICE_BACKENDS` in `.env`, for example:

```env
SERVICE_BACKENDS=mentor=mock,knowledge=mock,engineering=mock
```

M2's `MentorService`, M3's `KnowledgeService` and deterministic evaluator, and
M4's `EngineeringService` are available as real backends. Switch only an
implemented backend to `real`, then restart the process: `ServiceRegistry`
caches each resolved service for that process lifetime. `seed_demo` refuses
`mentor=real` because it uses offline data. See [INTEGRATION.md](INTEGRATION.md).

## Project map

- `config/`: environment-specific Django settings (`base.py`, `dev.py`, `prod.py`, `test.py`) and root URLs.
- `apps/`: Member 1 platform apps, shared `contracts`, M2's `orchestration`,
  M3's README-only `intelligence` placeholder, and M4's `engineering`
  artifact/export service.
- `templates/` & `static/`: Django HTML templates, CSS design system (`tokens.css`, `base.css`, `layout.css`, `components.css`, `pages.css`), and vanilla ES-module JS.
- `requirements/`: base, development, and production dependencies.
- `docs/`: architecture, API, conventions, assumptions, prompts, and full spec.

## Current build status

M1 backend and UI are implemented. M2 provides a real `MentorPort` with
confirmed-brief workflow creation, ten stages, decision-attempt persistence, and
recoverable event delivery. Decision verdicts use M3's deterministic,
network-free rubric. M3 also provides knowledge retrieval and guarded Gemini
embeddings. M4 provides a real, persistent `EngineeringPort` with configurable
Gemini-generated artifacts, versioned regeneration, owner approval, ZIP
exports, authenticated downloads, and post-commit events. GitHub authorization
and a deployment provider also remain pending.

For local development, copy `Backend/.env.example` to `Backend/.env` and run
`docker compose --env-file Backend/.env up --build` from the repository root.
The Compose stack uses development settings and sample credentials; do not use
it for production.

## M4

### Backend completion update

- Added `MentorPort.get_mode(project_id)` and implemented it in `MockMentor`.
- Updated the workspace endpoint to report the selected mentoring mode instead of
  always returning `learn`. If the mentor backend is unavailable, the endpoint
  retains the `learn` fallback and includes `mode` in its `degraded` response.
- Added contract, workspace, and degradation regression tests, and documented the
  port addition in `docs/SPEC.md` and `INTEGRATION.md`.
- Implemented persistent, stage-gated M4 artifacts, owner-only approvals, private
  approved-artifact ZIP exports, authenticated downloads, and post-commit
  `artifact.approved` / `export.created` events. Export XP is limited to once per
  kind per project.
- Added a non-root production Docker image and root GitHub Actions workflow for
  backend tests, checks, migrations, lint, and image builds.
- GitHub publishing remains blocked until authorization is configured; generated
  code is never executed, and no deployment provider is configured.


| Task | Status | Result |
|---|---|---|
| EngineeringPort service and persistence | Done | Stage-gated requirements, architecture, and database artifacts are persisted by `EngineeringService`. |
| Artifact approval and events | Done | Only the project owner may approve; `artifact.approved` and `export.created` publish after commit. Export XP is awarded once per kind per project. |
| Private artifact exports | Done | ZIPs include approved text artifacts only, enforce content/archive size limits, and download through an authenticated project-member route. |
| GitHub publishing | Blocked | Requires GitHub authorization and a user-consent flow; requests return an explicit unavailable response until configured. |
| Scaffolds, generated tests, and sandbox execution | Deferred | Artifacts are model-generated documents; generated code is not executed and no sandbox is provided. |
| Docker and CI delivery | Done | Non-root production image, local PostgreSQL Compose stack with migrations, and GitHub Actions checks/build. |
| Cloud deployment | Pending | No deployment provider has been selected or configured. |

### Verification

- `pytest -q`: **215 passed**.
- `python manage.py check`: **no issues**.
- `python manage.py makemigrations --check --dry-run`: **no changes detected**.
- `ruff check .`: **passed**.
- Targeted Black check for changed Python files: **passed**.
- Docker image build and container `/api/v1/health` smoke test: **passed**.
- Docker Compose PostgreSQL startup, migrations, and `/api/v1/health` smoke test:
  **passed**.

The mock EngineeringPort remains the default; set `engineering=real` in
`SERVICE_BACKENDS` to use the M4 service.
