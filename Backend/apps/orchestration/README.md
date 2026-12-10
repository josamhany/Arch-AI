# M2 orchestration

[Integration handoff](INTEGRATION_HANDOFF.md) | [Internal completion status](M2_COMPLETION_STATUS.md)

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

The real mentor uses the Gemini Developer API for discovery and all eight stages
with specialist mentors. Set `GEMINI_API_KEY` in the backend process environment.
Each generation request has a 60-second timeout and one SDK retry. Gemini error
messages are surfaced in a bounded, API-key-redacted `PortUnavailable` detail.
The default model is `gemini-3.5-flash-lite`. Override it with `M2_GEMINI_MODEL` and set
`M2_GEMINI_MAX_OUTPUT_TOKENS` to change the 4096-token output limit. The
adapter requests low thinking on supported Gemini 3 text models. Responses
are validated against the mentor DTOs before the conversation is saved.

Decision attempts are persisted before evaluation. A real verdict requires an
`M2_EVALUATION_PROVIDER` supplied by M3; it is not available in this checkout.
Until configured, real decision submissions remain pending and return
`PortUnavailable`; the recovery command can resume them once the evaluator is
available. Repeating an already processed submission returns HTTP 409.

`M2_GENERATION_PROVIDER` can select another generation adapter explicitly.
Configure `M2_EVALUATION_PROVIDER` separately for M3 rubric evaluation. Both
settings accept a dotted path to a zero-argument factory. The private
interfaces are in `providers.py`. The evaluator must return the same assessment for a
retried attempt ID and echo the requested rubric version. An unavailable
evaluator leaves the attempt submitted and the next stage locked. Engineering
tool authorization is closed pending agreement with M4.

From `Backend`, use an isolated test database with the project dependencies:

```text
python manage.py check --settings=apps.orchestration.tests.settings
python manage.py makemigrations orchestration --check --dry-run --settings=apps.orchestration.tests.settings
python manage.py test apps.orchestration.tests --settings=apps.orchestration.tests.settings
```

The test settings extend the existing test configuration and register M2 for
that process. PostgreSQL exercises concurrent confirmation and decision approval.

The Tech Lead selects the current stage's specialist. Each specialist receives
the confirmed brief, decisions and up to 16 recent messages. The Gemini adapter
drops older history first to meet a 64,000-byte JSON input budget and rejects
oversized essential context. The output limit is configurable up to 8,192 tokens.

M3 receives the stage on the decision snapshot and the requested rubric version
(default `1`, optionally set using `M2_<STAGE>_RUBRIC_VERSION` in Django
settings). An accepted assessment of the current stage decision advances to
the immediate successor through QA/Security. Approval of a DevOps deployment
plan leaves Final Review locked pending evidence of deployment and verification.
