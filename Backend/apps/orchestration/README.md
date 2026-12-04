# M2 orchestration

Phase 1 persists an owner-confirmed brief, approval evidence, and ten ordered
stages. The receiver uses the caller's database transaction. An exact replay of
the same project, actor, confirmation ID and brief succeeds without another
write. A conflicting replay raises the shared domain `Conflict`.

M1 integration requires adding `apps.orchestration.apps.OrchestrationConfig`
to `INSTALLED_APPS`. The shared registry needs a separate receiver accessor
with this approved call signature:

```python
accept_confirmed_brief(
    *, confirmation_id: UUID, user_id: UUID, project_id: UUID, brief: ProjectBriefDTO
) -> None
```

The real target is `apps.orchestration.services.ConfirmedBriefReceiver`.
M1 calls it with the final saved brief in the same transaction as project
activation. The registry's real mentor target is
`apps.orchestration.services.MentorService`.

`selectors.get_stage_map` and `selectors.get_confirmed_brief` are
project-scoped reads. Before confirmation, the initial map is computed without
creating rows. Confirmation completes Discovery and opens Requirements.
`StageEngine.complete_requirements` accepts an already approved MVP decision
from that stage, records approval, and opens Architecture. Each transition
stores its ordered event envelopes in its checkpoint. Delivery through the
registry event sink starts after commit and resumes at the first undelivered
envelope. Run `python manage.py recover_orchestration` after a provider or
sink outage to resume submitted attempts and replay pending envelopes.

Configure `M2_GENERATION_PROVIDER` and `M2_EVALUATION_PROVIDER` as dotted
paths to zero-argument adapter factories through Django settings or environment
variables. Their private interfaces are in `providers.py`. Generation supplies
discovery questions or a proposed brief, and specialist replies with optional
MVP decision cards. The evaluator must return the same assessment for a
retried attempt ID and echo the requested rubric version. An unavailable
evaluator leaves the attempt submitted and Architecture locked. Engineering
tool authorization is closed pending agreement with M4.

From `Backend`, use an isolated test database with the project dependencies:

```text
python manage.py check --settings=apps.orchestration.tests.settings
python manage.py makemigrations orchestration --check --dry-run --settings=apps.orchestration.tests.settings
python manage.py test apps.orchestration.tests --settings=apps.orchestration.tests.settings
```

The test settings extend the existing test configuration and register M2 for
that process. PostgreSQL exercises concurrent confirmation and decision approval.
