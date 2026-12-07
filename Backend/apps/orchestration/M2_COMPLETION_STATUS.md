# M2 internal completion status

**Internal readiness:** The real zero-argument MentorService and all ten existing MentorPort methods run against the M2 tables. Live team integration still depends on M1, M3 and M4. Phase 5 used offline generation and an isolated PostgreSQL cluster.

| Area | Implemented and tested in M2 | External status |
| --- | --- | --- |
| M1 workspace | Edited-brief receipt, atomic rollback and replay, ten-stage map, scoped decisions and history, 101-item pagination, durable mode, blockers and contribution counts. Real registry construction and gateway forwarding exercised. | M1 must register the app, wire the confirmed brief in the activation transaction and read the persisted mode in its workspace response. |
| Generation | Discovery and eight specialist routes; all five modes; scoped context, preserved decisions and bounded Gemini requests. Final Review uses persisted readiness evidence. | No live Gemini call in this milestone. Prior live Discovery succeeded; prior Requirements structured request returned HTTP 503. |
| M3 | Existing per-message source lookup with durable reference snapshots; validated grading, revision and retry; persisted assessment IDs, rubric versions and source references; recoverable pending attempts. | The intelligence directory is a placeholder. A real source service and idempotent evaluation adapter are needed. |
| M4 | Deterministic actor and stage approval checks, project isolation, persisted authorization receipts, denial on missing policy and no execution. A test-only rule exercised the positive path. | The engineering directory is a placeholder. Tool mappings, actor policy, M4 dispatch wiring and release-evidence lookup need team agreement. |
| Final Review | All ten stages exercised through terminal completion. Matching project and DevOps evidence, prior approvals, learner release choice and positive M3 assessment gate completion. Deferral, rollback, replay, restart and M1's terminal project cache are tested. | A coordinated M4 callback must invoke the readiness check using verified deployment and verification references. |
| Event delivery | State changes and stable ordered envelopes share one transaction. Publishing follows commit; delivery recovery resumes at the first unacknowledged envelope. | M1's existing local sink consumes the envelopes. Operators must invoke recovery after an unresolved outage. |

## Verification

- **36 M2 tests passed** on PostgreSQL with the candidate app registered, including the previous 32 regression cases.
- **22 shared/gateway regression tests passed** under default platform test settings across apps/contracts/tests, apps/projects/tests/test_discovery.py and apps/workspace/tests. Six warnings identified the absent collected staticfiles directory.
- Django system checks passed, migration drift was empty, and Ruff lint and format checks passed. The seven-table schema is unchanged.
- The shared registry test currently expects a missing real mentor. Its default-settings pass does not establish that expectation after app registration. M1 must update the fixture when enabling M2.

The handoff includes the internal interface signatures, proposed shared operations, required production settings and remaining cross-member acceptance cases. [Integration handoff](INTEGRATION_HANDOFF.md)
