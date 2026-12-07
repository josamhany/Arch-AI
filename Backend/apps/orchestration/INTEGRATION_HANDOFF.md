# ArchAI orchestration integration handoff

Paths below start at Backend. M2 owns the seven orchestration tables, workflow transitions, message history, decision attempts, authorization checks and ordered event delivery. The additional Python interfaces below are internal to M2. Publication in apps/contracts requires team approval.

## M1 — platform wiring

**Implemented and tested.** ServiceRegistry resolves the zero-argument apps.orchestration.services.MentorService. It implements all ten MentorPort methods. M1 authenticates the actor, checks access to the project and validates uploaded file ownership before calling the port. M2 scopes decisions, option lookups and message cursors to the project. list_messages returns oldest-first within each page and supports M1's 101-row lookahead.

**Required M1 changes.**

1. Add `apps.orchestration.apps.OrchestrationConfig` to `INSTALLED_APPS`, deploy the existing orchestration migration, and select `mentor=real` in `SERVICE_BACKENDS`. For example, an isolated M1 development environment may use `mentor=real,knowledge=mock,engineering=mock`. For deployment, select the actual approved adapters. If using the three `SERVICE_BACKENDS_*` environment variables, set all three together. The registry already contains the correct class path.
2. Provide a separate confirmed-brief receiver accessor. Its real target is `apps.orchestration.services.ConfirmedBriefReceiver`. In `apps/projects/services.py`, lock and reload the project inside `BriefService.confirm`, authenticate the owner and use the final saved brief. After constructing the existing confirmation event, call the receiver **inside the activation transaction**. Register M1's event publication on commit. Use one confirmation ID for replays of the same confirmation.

```python
receiver.accept_confirmed_brief(
    confirmation_id=event.event_id,
    user_id=user.pk,
    project_id=project.pk,
    brief=ProjectBriefDTO.from_dict(project.brief),
)
```

3. Replace the literal `"learn"` in `apps/workspace/views.py::WorkspaceView` with a dedicated mode-reader accessor calling `MentorService.get_mode(project_id: UUID) -> MentoringMode`. Keep the ten shared MentorPort signatures intact. Decide the completed-project read policy in M1. Its active-project guard currently restricts workspace calls after completion.
4. Update the missing-real-service registry test to select a deliberately missing target when M2 is registered. Shared real-backend fixtures must create real users and projects, confirm the edited brief and select deterministic test adapters. The historical mock scenario skips confirmation and expects fewer events.

**Acceptance at the gateway.** Confirm an edited brief and inspect Requirements. Force activation rollback and verify both M1 activation and M2 stage creation roll back. Replay confirmation and verify no duplicate events. Send a message, set Pair, reload the workspace and read that mode. Page more than 100 messages, try a cursor and decision ID from another project, and check contribution counts and revision blockers. After final approval, consume decision.approved, stage.completed, project.completed in order. Verify 100% progress, completed project status and a single XP award after replay.

## M3 — knowledge and assessment

**Confirmed contract.** KnowledgePort has `get_competency(user_id, project_id | None)` and `get_sources_for_message(project_id, message_id) -> list[SourceRefDTO]`. The latter addresses an existing message. It supplies references, not source document contents or rubric assessments.

**Implemented.** Inject `knowledge=` into MentorService for tests or select the real knowledge registry backend. `MentorService.refresh_message_sources(project_id, message_id) -> MentorMessageDTO` validates project and mentor-message identity before lookup, validates the returned DTOs and persists the references. A subsequent specialist turn refreshes the most recent mentor message in context when knowledge is enabled. Earlier source snapshots survive retrieval failure. Generation receives the recorded references. Competency lookup remains available through the existing port to its consumers.

**Proposed shared operation.** Add a separate evaluation capability matching `apps/orchestration/providers.py::EvaluationProvider.evaluate(request: EvaluationRequest) -> Assessment`. An adapter is sufficient until shared types are approved. Configure `M2_EVALUATION_PROVIDER` as a dotted zero-argument factory, in Django settings or environment. M2 owns the attempt ID, actor, confirmed brief, submitted DecisionDTO, rubric version and optional verified release snapshot. M3 owns the rubric and returns the matching attempt ID, assessment UUID, rubric version, strict boolean verdict, learner feedback and optional SourceRefDTO list. Return the same assessment for repeated calls with the same attempt ID, including concurrent calls. Raise PortUnavailable when grading or its evidence is unavailable. An unconfigured evaluator leaves the decision submitted.

M2 persists the request before evaluation and commits its result alongside the transition. The recovery command is `python manage.py recover_orchestration`. The per-stage Django setting `M2_<STAGE>_RUBRIC_VERSION` selects the requested rubric version, default `1`. Pre-generation document search would require a separate agreed query operation if needed.

**Acceptance with M3.** Supply a real cited mentor message. Verify project isolation, persistence and outage behavior. Grade a weak attempt, accept its revision, then retry concurrently and after restart. Verify the assessment ID, rubric version and source references in the evaluated checkpoint. Reject mismatched attempt IDs, malformed verdicts and stale rubric versions.

## M4 — tool authorization and release evidence

**Implemented boundary.** Call `apps.orchestration.authorization.ToolAuthorization().authorize(*, project_id, user_id, tool_key) -> UUID` immediately before dispatch. M4 supplies authenticated identities. M1 or another trusted platform component supplies the actor permission policy. Success returns the checkpoint UUID recording the actor, tool and approval IDs. PermissionDenied stops dispatch. The receipt records a point-in-time check and must not serve as a reusable bearer credential. For queued work, recheck at execution. M4 owns its own execution idempotency.

The Django setting `M2_TOOL_STAGE_RULES` maps each agreed tool key to a nonempty list of prerequisite StageKey values. `M2_TOOL_ACTOR_POLICY` is a callable or dotted callable accepting keyword arguments `project_id, user_id, tool_key`. Only an explicit True permits the actor. Both settings are empty by default. M2 checks an active workflow and completed, project-scoped StageApproval records. **No production tool mapping has been agreed.**

**Proposed M4 evidence operation.** Supply a zero-argument factory through `M2_RELEASE_PROVIDER` returning the private `final_review.ReleaseProvider`. Its method is `verified_release(project_id: UUID, devops_decision_id: UUID) -> ReleaseEvidence`. Return a successful, independently verified deployment and verification reference for the same immutable deployed release, project and approved plan. Return PortUnavailable until both are trusted. References must be durable identifiers safe to display to the learner. Artifact approval and export creation alone do not establish either fact. The existing EngineeringPort has no such lookup.

M4 or a trusted platform callback calls `FinalReview().open(project_id) -> DecisionDTO` when verified evidence is available. M2 fetches evidence from the configured provider, checks preceding approvals, binds the receipt to the DevOps decision, opens Final Review and creates one readiness card. The learner can defer or justify release through the normal MentorPort. M3 evaluates the final submission with the stored evidence. M2 closes the terminal stage only for an approved release choice. M4 owns exports; M2 does not initiate one.

**Acceptance with M4.** Deny unknown tools, unauthorized actors, missing prerequisites and cross-project evidence. Use an agreed non-production policy to demonstrate a valid approval receipt without dispatch. Replay the evidence callback and check the same readiness card. Defer, retry and approve. Roll back the final transaction, reconstruct the service, then retry and drain events twice. Verify one terminal outcome and zero successor stage starts.

## Verification and operations

Run `python manage.py check`, `python manage.py makemigrations orchestration --check --dry-run` and `python manage.py test apps.orchestration.tests` from Backend with `DJANGO_SETTINGS_MODULE=apps.orchestration.tests.settings` and an isolated PostgreSQL database. Real generation uses `GEMINI_API_KEY`, optional `M2_GEMINI_MODEL` and `M2_GEMINI_MAX_OUTPUT_TOKENS`. Automated tests inject providers or mock SDK transport. Use the recovery command after evaluator or event-sink outages. Terminal events and their delivery offsets are stored in existing workflow checkpoints.
