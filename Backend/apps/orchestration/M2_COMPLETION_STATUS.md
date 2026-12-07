# M2 internal completion status

**Internal readiness:** The real zero-argument MentorService implements all 11 MentorPort methods against the M2 tables. M1's confirmation and workspace wiring is integrated. Real decision verdicts still depend on M3's absent evaluator.

| Area | Implemented and tested in M2 | External status |
| --- | --- | --- |
| M1 workspace | Edited-brief receipt, atomic rollback and replay, ten-stage map, scoped decisions and history, 101-item pagination, durable mode, blockers and contribution counts. Real registry construction and gateway forwarding exercised. | Integrated. |
| Generation | Discovery and eight specialist routes; all five modes; scoped context, preserved decisions and bounded Gemini requests. Requests use a 60-second timeout, one retry, and expose a bounded provider message with API-key redaction. | Automated tests mock SDK transport; live Gemini calls are not run by this integration workflow. |
| M3 | M2 supports per-message source lookup and a private evaluation-provider adapter. | `apps/intelligence` contains only README; real knowledge/source retrieval and decision evaluation are not available. |
| M4 | Persistent artifacts, owner approvals, private ZIP export and post-commit events are implemented and covered by service tests. | GitHub authorization remains blocked; deployment and tool dispatch need agreement/configuration. |
| Final Review | All ten stages exercised through terminal completion. Matching project and DevOps evidence, prior approvals, learner release choice and positive M3 assessment gate completion. Deferral, rollback, replay, restart and M1's terminal project cache are tested. | A coordinated M4 callback must invoke the readiness check using verified deployment and verification references. |
| Event delivery | State changes and stable ordered envelopes share one transaction. Publishing follows commit; delivery recovery resumes at the first unacknowledged envelope. | M1's existing local sink consumes the envelopes. Operators must invoke recovery after an unresolved outage. |

## Verification

- M2 service tests use deterministic providers and verify the ten-stage workflow, event recovery, decision evaluation, and PostgreSQL concurrency behavior.
- The shared KnowledgePort real contract currently fails because `apps.intelligence.services.KnowledgeService` is absent.
- `pytest -q`: 215 passed, 124 warnings, and 1,646 subtests passed. The warnings are Django's existing missing-`staticfiles/` warning.
- `manage.py check` found no issues, migration drift was empty, and `ruff check .` passed. Black passes on changed Python files; the repository-wide check still reports eight untouched files.
- The all-real E2E is blocked on M3's KnowledgePort and evaluation provider; no live Gemini API call is made by this integration run.

The handoff includes the internal interface signatures, proposed shared operations, required production settings and remaining cross-member acceptance cases. [Integration handoff](INTEGRATION_HANDOFF.md)
