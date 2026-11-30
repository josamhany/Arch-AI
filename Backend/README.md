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
supplied by the database owner. Do not commit `.env`.

```sh
createdb archai
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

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

When M2, M3, or M4 implementations are ready, switch individual backends to `real`
and verify with `pytest apps/contracts/tests --backend=real`. See [INTEGRATION.md](INTEGRATION.md).

## Project map

- `config/`: environment-specific Django settings (`base.py`, `dev.py`, `prod.py`, `test.py`) and root URLs.
- `apps/`: Member 1 apps (`contracts`, `core`, `accounts`, `onboarding`, `projects`, `workspace`, `progress`, `gamification`, `instructor`) and README-only placeholders for Members 2–4.
- `templates/` & `static/`: Django HTML templates, CSS design system (`tokens.css`, `base.css`, `layout.css`, `components.css`, `pages.css`), and vanilla ES-module JS.
- `requirements/`: base, development, and production dependencies.
- `docs/`: architecture, API, conventions, assumptions, prompts, and full spec.

## Current build status

Steps 0 to 16 are complete: M1 backend, contract mocks, full responsive dark/light UI,
demo seeding (`seed_demo`), and automated tests are implemented and verified. Step 17
(switching `SERVICE_BACKENDS` to `real` M2/M3/M4 classes) awaits team integration.
