# Architecture

ArchAI is a Django modular monolith with one PostgreSQL database. Django
templates provide the page shell; browser behavior uses static CSS and vanilla
ES modules. The JSON API is versioned under `/api/v1/`, uses same-origin Django
sessions and CSRF, and is built with Django REST Framework.

## Layers

```text
Browser (templates + static JavaScript)
  -> thin views / serializers (permissions and validation)
  -> app services (business behavior) and selectors (read queries)
  -> M1-owned Django models
  -> ServiceRegistry -> contracts ports -> M2 / M3 / M4 or mocks

M2/M3/M4 domain events -> M1 EventSink -> project progress cache and gamification
```

Views do not own business logic; services do not accept request objects. M1
does not query tables owned by another member. Shared Python Protocols and
immutable DTOs isolate in-process member integrations.

## App ownership

- M1: `accounts`, `onboarding`, `projects`, `workspace`, `progress`,
  `gamification`, `instructor`, and `core`.
- Shared: `contracts`, drafted by M1 and frozen by the team.
- M2: `orchestration` implements the real `MentorPort`, confirmed-brief
  workflow, decisions, and durable event delivery.
- M3: `intelligence` is still README-only in this checkout; its real
  `KnowledgePort` and decision evaluator are not registered implementations.
- M4: `engineering` owns persistent artifacts and exports, with static
  generation and ZIP delivery implemented; GitHub authorization and deployment
  remain open.

## Data boundaries

M1 owns users, profiles, onboarding records, projects, project members/files,
achievements, XP, and instructor assignments. Other members own their workflow,
knowledge, and engineering tables. They may reference M1 user/project IDs by
foreign key but do not alter M1 schemas. Stage and decision state remains owned
by M2; M1 may cache progress only from events.

## Configuration and runtime

Settings are split into `base.py`, `dev.py`, `prod.py`, and `test.py`.
`DATABASE_URL` configures PostgreSQL for application runtime; pytest uses an
isolated SQLite test database. Secrets and per-environment values are supplied
through `.env`, which is not committed.

The PDF-only diagrams referenced by the source specification were not present
in this workspace, so this document records their boundaries in text rather
than recreating them.
