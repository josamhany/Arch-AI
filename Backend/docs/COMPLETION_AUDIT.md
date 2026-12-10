# ArchAI Completion Audit

## Baseline and source note

This is the baseline audit at `4ede045`, before application-code changes on
`feature/backend-completion-audit`. A separate official 41-page ArchAI project
document was not found in the repository or attachments. The supplied
`file_SPEC.md` is a 1,984-line Part C specification matching the repository
specification in length; it is not a separate FR/BUG/TC document. The audit
therefore uses the fallback sources named in the request: `Backend/docs/SPEC.md`
sections 2.3-2.4, 10, 13.6, 16, and 18; `Backend/INTEGRATION.md`;
`HANDOFF.md` sections 7-8; M3 responsibilities/integration requirements; and
`Backend/apps/orchestration/INTEGRATION_HANDOFF.md`.

The fallback source contains the 22 FR identifiers in the member-ownership
split, but section 2.4 defines only the five M1-owned FRs in detail. It has no
formal `TC-xx` or `BUG-xx` rows. The 20 Section 16.2 test-plan rows are tracked
below by source row, without inventing official TC identifiers. BUG-02 has no
definition in the supplied materials; BUG-03 is the collaborator-management
UI gap specified in the request.

## Commands executed before implementation

| Command | Result |
|---|---|
| `cd Backend && .venv/bin/python -m pytest -q` | `215 passed, 124 warnings, 1646 subtests passed in 12.80s` |
| `DJANGO_SETTINGS_MODULE=config.settings.test .venv/bin/python -c "...connection.vendor..."` | `database_vendor=postgresql server_version=180007` (PostgreSQL 18.7, not the baseline's claimed PostgreSQL 16) |
| `cd Backend && .venv/bin/python -m pytest -q apps/contracts/tests --backend=real` | `4 failed, 13 passed in 0.53s`; failures: Engineering/Mentor DB access disallowed by fixtures, missing `apps.intelligence.services.KnowledgeService`, and mock-only registry assertion |
| `cd Backend && .venv/bin/python manage.py check` | `System check identified no issues (0 silenced).` |
| `cd Backend && .venv/bin/python manage.py makemigrations --check --dry-run` | `No changes detected` |
| `cd Backend && .venv/bin/ruff check .` | `All checks passed!` |
| isolated SQLite `migrate` then `seed_demo` with mock, twice | Both runs printed `Demo data ready: ... (project: Support Chatbot)` |
| isolated SQLite `seed_demo` with `mentor=real` | Exit 1: `CommandError: seed_demo requires SERVICE_BACKENDS mentor=mock ...` |
| Full all-real journey | Not run at baseline: there is no real KnowledgeService, evaluator or release provider, and no existing all-real E2E harness. No live LLM/provider calls were made. |

Seed commands used `DATABASE_URL=sqlite:////tmp/archai-seed-baseline.sqlite3`,
`DJANGO_SETTINGS_MODULE=config.settings.dev`, and a throwaway password. The
temporary database was removed after the run. The PostgreSQL test server was
18.7, not PostgreSQL 16.

## Functional requirements (ownership IDs from SPEC sections 2.3-2.4)

| ID | Status | Baseline evidence (path; command/output or code read) |
|---|---|---|
| FR-01 | done | `Backend/apps/accounts/`, `Backend/apps/onboarding/`; `pytest -q` -> `215 passed` |
| FR-02 | done | `Backend/apps/projects/`; `pytest -q` -> `215 passed` |
| FR-03 | partial | `Backend/apps/projects/services.py` (`FileService.save` sets pending; discovery sends empty text); see `pytest -q` |
| FR-04 | done | `Backend/apps/orchestration/`, `Backend/apps/workspace/`; `pytest -q` -> `215 passed` |
| FR-05 | done | `Backend/apps/orchestration/`; `pytest -q` -> `215 passed` |
| FR-06 | done | `Backend/apps/orchestration/`; `pytest -q` -> `215 passed` |
| FR-07 | done | `Backend/apps/intelligence/services.py` implements `KnowledgeService`; `pytest apps/intelligence/tests apps/contracts/tests/test_knowledge_port.py` |
| FR-08 | done | `Backend/apps/orchestration/`; `pytest -q` -> `215 passed` |
| FR-09 | partial | `Backend/apps/engineering/`; local artifacts exist, but no real verification/release evidence; tests -> `215 passed` |
| FR-10 | done | `Backend/apps/orchestration/`; `pytest -q` -> `215 passed` |
| FR-11 | partial | `Backend/apps/intelligence/evaluation.py` provides a deterministic, network-free rubric; it is not model-based evaluation |
| FR-12 | done | `Backend/apps/orchestration/`; `pytest -q` -> `215 passed` |
| FR-13 | partial | `Backend/apps/engineering/`; artifacts are Gemini-generated; generated-code execution/tooling remains incomplete; `pytest -q` |
| FR-14 | partial | `Backend/apps/engineering/`; deployment/release verification absent; `pytest -q` |
| FR-15 | partial | `Backend/apps/engineering/`; exports exist, GitHub authorization does not; `pytest -q` |
| FR-16 | partial | `Backend/apps/engineering/`; no configured deployment provider; `pytest -q` |
| FR-17 | done | `Backend/apps/progress/`, `Backend/apps/workspace/`; `pytest -q` -> `215 passed` |
| FR-18 | done | `Backend/apps/gamification/`; `pytest -q` -> `215 passed` |
| FR-19 | partial | `Backend/apps/intelligence/services.py` implements competency evidence through the real KnowledgePort; confirm parity against the feature inventory |
| FR-20 | partial | `Backend/apps/instructor/`; report routes exist, but real competency unavailable; `pytest -q` |
| FR-21 | partial | `Backend/apps/engineering/`; ZIP path exists, GitHub export awaits auth; `pytest -q` |
| FR-22 | partial | `Backend/apps/engineering/`; GitHub publishing unavailable pending auth/consent; code/docs read |

## Integration requirements (Backend/INTEGRATION.md INT-001..012)

| ID | Status | Baseline evidence (path; command/output or code read) |
|---|---|---|
| INT-001 | done | `Backend/apps/orchestration/services.py`; `pytest -q` -> `215 passed` |
| INT-002 | partial | `Backend/apps/contracts/`; `INTEGRATION.md` labels contract draft/open |
| INT-003 | missing | `Backend/apps/intelligence/README.md` only for application code; real contract test raises missing `KnowledgeService` |
| INT-004 | partial | `Backend/apps/engineering/`; service tests pass in `pytest -q`, GitHub auth still unavailable |
| INT-005 | done | `Backend/apps/orchestration/events.py`, `Backend/apps/engineering/`; `pytest -q` -> `215 passed` |
| INT-006 | done | `Backend/apps/contracts/registry.py`; `pytest -q` -> `215 passed` |
| INT-007 | partial | M1/M2/M4 migrations exist; `makemigrations --check --dry-run` -> `No changes detected`; M3 migrations absent |
| INT-008 | done | `Backend/apps/accounts/`, `Backend/apps/core/`; `pytest -q` -> `215 passed` |
| INT-009 | partial | `Backend/docs/API.md`, `Backend/config/urls.py`; API spec is draft and no full end-to-end contract run |
| INT-010 | partial | `Backend/.env.example`, settings; evaluation/release provider defaults absent |
| INT-011 | missing | `Backend/apps/projects/services.py` sets extraction pending and constructs `FileInput(text="")` |
| INT-012 | partial | `Backend/config/settings/`, M3 knowledge materials; pgvector privileges/configuration remain a deployment decision |

## Bug identifiers named by the request

| ID | Status | Baseline evidence (path; command/output or code read) |
|---|---|---|
| BUG-02 | missing | No BUG-02 definition in repository or supplied attachment (`rg 'BUG-[0-9]+'`); needs the authoritative description before closure can be claimed |
| BUG-03 | missing | `Backend/apps/projects/urls.py` and views expose members API, but `templates/` and `static/js/` have no member-management UI (`rg 'members'`); no UI view test |

## Section 16.2 test-plan rows

The source assigns no TC identifiers; these audit-local row labels identify the
test-plan rows only and are not official `TC-xx` identifiers.

| Source row | Status | Baseline evidence (path; command/output or code read) |
|---|---|---|
| S16.2-01 accounts/auth | done | `Backend/apps/accounts/tests/test_auth.py`; `pytest -q` -> `215 passed` |
| S16.2-02 onboarding | done | `Backend/apps/onboarding/tests/`; `pytest -q` -> `215 passed` |
| S16.2-03 profile | done | `Backend/apps/accounts/tests/test_profile.py`; `pytest -q` -> `215 passed` |
| S16.2-04 projects | done | `Backend/apps/projects/tests/test_projects.py`; `pytest -q` -> `215 passed` |
| S16.2-05 project members | partial | `Backend/apps/projects/tests/`; API tests exist, but collaborator UI absent |
| S16.2-06 files | partial | `Backend/apps/projects/tests/test_files.py`; `pytest -q` passes, but extraction not implemented |
| S16.2-07 discovery | partial | `Backend/apps/projects/tests/test_discovery.py`; `pytest -q` passes, but input text is empty |
| S16.2-08 workspace gateway | partial | `Backend/apps/workspace/tests/`; mocks pass; real contract run shows DB fixture failures |
| S16.2-09 decisions | partial | `Backend/apps/orchestration/tests/`, `Backend/apps/workspace/tests/`; no configured default evaluator |
| S16.2-10 gamification events | done | `Backend/apps/gamification/tests/`; `pytest -q` -> `215 passed` |
| S16.2-11 achievements | done | `Backend/apps/gamification/tests/`; `pytest -q` -> `215 passed` |
| S16.2-12 levels | done | `Backend/apps/gamification/tests/`; `pytest -q` -> `215 passed` |
| S16.2-13 instructor | partial | `Backend/apps/instructor/tests/test_instructor.py`; suite passes, real competency unavailable |
| S16.2-14 MentorPort | partial | `Backend/apps/contracts/tests/test_mentor_port.py`; real mode fails DB-access fixture |
| S16.2-15 KnowledgePort | missing | `Backend/apps/contracts/tests/test_knowledge_port.py`; real mode fails missing import |
| S16.2-16 EngineeringPort | partial | `Backend/apps/contracts/tests/test_engineering_port.py`; real mode fails DB-access fixture |
| S16.2-17 DTO schema | done | `Backend/apps/contracts/tests/test_dto_schema.py`; `pytest -q` -> `215 passed` |
| S16.2-18 permission matrix | done | `Backend/apps/core/tests/test_permissions.py`; `pytest -q` -> `215 passed` |
| S16.2-19 isolation/security | partial | `Backend/apps/core/tests/`; suite passes, but full security/accessibility scope not covered |
| S16.2-20 E2E journey | missing | No real all-backend E2E harness exists; no all-real run at baseline |

## Section 18 master checklist (A1-P3)

| ID | Status | Baseline evidence (path; command/output or code read) |
|---|---|---|
| A1 | done | `Backend/.venv/`, `Backend/requirements/dev.txt`; environment configured |
| A2 | done | `Backend/config/settings/`; `manage.py check` -> no issues |
| A3 | done | migrations exist; `makemigrations --check --dry-run` -> no changes |
| A4 | done | `Backend/apps/`, `Backend/config/settings/base.py`; code read |
| A5 | partial | Backend docs exist; root `README.md` absent (`glob *.md`) |
| A6 | partial | `.github/workflows/backend.yml` uses SQLite; Ruff is not pinned |
| B1 | done | `Backend/apps/contracts/enums.py`; `pytest -q` -> 215 passed |
| B2 | done | `Backend/apps/contracts/dtos.py`, `ports.py`; code read |
| B3 | done | `Backend/apps/contracts/registry.py`; tests pass in mock mode |
| B4 | done | `Backend/apps/contracts/mocks/`; `pytest -q` -> 215 passed |
| B5 | done | contract suite on mock via `pytest -q` -> 215 passed |
| B6 | partial | `Backend/INTEGRATION.md` labels contracts draft/open |
| C1 | done | `Backend/apps/accounts/models.py`; `pytest -q` -> 215 passed |
| C2 | done | `Backend/apps/accounts/`; `pytest -q` -> 215 passed |
| C3 | done | `Backend/apps/accounts/`; `pytest -q` -> 215 passed |
| C4 | done | `Backend/apps/accounts/admin.py`; code read |
| C5 | done | `Backend/apps/accounts/tests/`; `pytest -q` -> 215 passed |
| D1 | done | `Backend/apps/onboarding/fixtures/`; `seed_demo` reports 12 questions |
| D2 | done | `Backend/apps/onboarding/`; `pytest -q` -> 215 passed |
| D3 | done | `Backend/apps/accounts/`; `pytest -q` -> 215 passed |
| D4 | done | `Backend/templates/onboarding/`, profile templates; code read |
| D5 | done | `Backend/apps/onboarding/tests/`; `pytest -q` -> 215 passed |
| E1 | done | `Backend/apps/projects/models.py`; code read |
| E2 | done | `Backend/apps/projects/urls.py`, `services.py`; `pytest -q` -> 215 passed |
| E3 | partial | `Backend/templates/projects/projects.html`, `Backend/static/js/pages/projects.js`; no member panel |
| E4 | done | `Backend/apps/projects/tests/`; `pytest -q` -> 215 passed |
| F1 | partial | `Backend/apps/projects/services.py`; uploaded files remain `pending` |
| F2 | partial | `Backend/apps/projects/services.py`; discovery `FileInput.text` empty |
| F3 | partial | `Backend/templates/projects/`; discovery page exists, extraction context absent |
| F4 | partial | `Backend/apps/projects/tests/`; tests pass but do not establish non-empty extracted text |
| G1 | done | `Backend/apps/workspace/`, `Backend/apps/orchestration/`; `pytest -q` -> 215 passed |
| G2 | partial | `Backend/apps/workspace/services.py` guard exists; default real evaluator absent |
| G3 | partial | `Backend/apps/engineering/`; ZIP/artifacts exist; release/GitHub incomplete |
| G4 | partial | `Backend/templates/workspace/`; workspace present, full real path not proven |
| G5 | partial | `Backend/apps/workspace/tests/`; mocks pass, real contract fixture fails |
| H1 | done | `Backend/apps/progress/`; `pytest -q` -> 215 passed |
| H2 | done | `Backend/templates/workspace/dashboard.html`; code read |
| H3 | done | `Backend/apps/progress/tests/`; `pytest -q` -> 215 passed |
| I1 | done | `Backend/apps/gamification/models.py`; `seed_demo` seeds 12 achievements |
| I2 | done | `Backend/apps/gamification/`; `pytest -q` -> 215 passed |
| I3 | done | `Backend/apps/gamification/`; tests and management command code read |
| I4 | done | `Backend/apps/gamification/`, templates/static; code read |
| I5 | done | `Backend/apps/gamification/tests/`; `pytest -q` -> 215 passed |
| J1 | partial | `Backend/apps/instructor/`; report uses unavailable real competency provider |
| J2 | done | `Backend/templates/instructor/`; code read |
| J3 | partial | `Backend/apps/instructor/tests/`; tests pass, no real knowledge backend |
| K1 | done | `Backend/static/css/`; code read |
| K2 | done | `Backend/static/js/core/`; code read |
| K3 | done | `Backend/static/js/components/`; code read |
| K4 | partial | `Backend/static/js/`, templates; full i18n/error-page checklist not verified |
| L1 | done | `Backend/apps/core/tests/test_permissions.py`; full suite passes |
| L2 | partial | `Backend/apps/core/tests/`; baseline suite passes, full NFR security review not run |
| L3 | missing | No query-count test evidence found in baseline Section 16 suites |
| L4 | partial | `Backend/config/urls.py`, `Backend/docs/API.md`; schema endpoint exists, completeness not verified |
| M1 | partial | UI states exist in templates/JS; no full page-by-page audit executed |
| M2 | partial | responsive styles exist; automated 320/768/1280 evidence absent |
| M3 | missing | No axe/Lighthouse/keyboard Playwright suite or result |
| N1 | partial | `Backend/INTEGRATION.md` exists; outstanding TODO markers remain |
| N2 | missing | `pytest apps/contracts/tests --backend=real` -> 4 failed, 13 passed |
| N3 | partial | `Backend/docs/ASSUMPTIONS_LOG.md`; open integration rows remain |
| O1 | done | isolated mock `seed_demo` twice prints `Demo data ready: ...` |
| O2 | partial | `Backend/README.md` has setup/run steps; no complete scripted demo journey |
| O3 | missing | no all-real journey; M3 evaluator/release/knowledge absent |
| P1 | missing | no release tag; code is on feature branch; no release checklist completion |
| P2 | partial | README/API/architecture exist but documented gaps remain |
| P3 | partial | this audit identifies open items; official docs/BUG-02 definition absent |

## Baseline open blockers

1. The M3 backend app and M3-owned file extraction are not implemented.
2. Real MentorPort contract tests lack database-enabled fixtures; the Knowledge
   and Engineering shared contract tests also need real-database fixtures.
3. Default M2 evaluation and M2 release-evidence adapters are not configured.
4. The official 41-page project document and BUG-02 definition are unavailable.
5. Real seed behavior, real full-journey acceptance, CI against PostgreSQL, the
   collaborator UI, ERD render, test plan, bug register, and accessibility
   evidence remain outstanding.

## Evidence classification

**Verified by running:** the commands and exact output lines listed above.

**Read-only baseline findings:** missing M3 Python app files, empty discovery
text, absent evaluator/release provider configuration, absent collaborator UI,
missing root README/test plan/bug register/ERD render, and absent official
41-page document. These are source-tree inspections, not behavior claims.
