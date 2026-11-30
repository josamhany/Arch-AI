# Team conventions

These conventions are from section 6 of the project specification.

## Repository and branches

- Work in the monorepo. Use `main` for deployable code, `develop` for
  integration, `feature/m1-<topic>` / `feature/m2-<topic>` branches for features,
  and `fix/<member>-<topic>` for fixes.
- Merge by reviewed pull request, squash merge, with a Conventional Commit
  title. Merge to `main` only at integration milestones.
- Members edit their own app folders. Changes to `apps/contracts` and `config/`
  need review from affected members.

## Naming and data

- Python uses PEP 8, type hints on public functions, Ruff, and Black.
- Database tables use plural snake_case and explicit `db_table` names. Register
  new shared table names in `INTEGRATION.md`.
- IDs are UUID v4. JSON keys are snake_case; timestamps are ISO 8601 UTC;
  enum values are lowercase snake_case; booleans are JSON booleans.
- Shared enums live only in `apps/contracts/enums.py`.

## API conventions

- API base is `/api/v1/`; resource names are plural.
- Errors use the standard format in section 12.2 of `docs/SPEC.md`.
- Pagination uses `?page=1&page_size=20` and
  `{count, next, previous, results}`.
- Unsafe browser requests require `X-CSRFToken`.
- Use 401 for unauthenticated requests, 403 for denied access, 404 for absent
  or hidden resources, 400 for validation, 409 for conflicts, and 429 for
  throttling.
- Event handling is idempotent by `event_id`. Breaking contract changes require
  a contract version increment and an integration note.

## Code layout

- Apps follow the models/services/selectors/serializers/views/urls/permissions/
  admin/tests structure where relevant.
- Views are thin; services do not import `request`.
- Cross-app imports may use `apps.contracts` and `apps.core`; imports of another
  member's models are not allowed, other than the approved user/project FK
  references.

## Testing and quality

- Use pytest and pytest-django. Add service, API, permission, isolation, and
  port-contract tests for implemented features.
- CI should run Ruff, Django checks, migration checks, and pytest.
- Coverage goal is 80% for M1 apps.

## Documentation and logging

- Keep app READMEs and `INTEGRATION.md` current. Record decisions as short ADRs
  in `docs/adr/`.
- Mark integration work with the required `TODO(member): [INT-nnn]` syntax.
- Use Python logging with request IDs; never log passwords, tokens, file
  contents, or full prompts.
- Domain exceptions are mapped to the common API error response.
