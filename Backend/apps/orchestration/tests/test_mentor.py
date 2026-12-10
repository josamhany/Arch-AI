from concurrent.futures import ThreadPoolExecutor
from unittest import SkipTest, skipUnless
from unittest.mock import Mock, patch
from uuid import uuid4

from django.apps import apps
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import connection, connections, transaction
from django.test import TransactionTestCase, override_settings

from apps.contracts.dtos import DecisionOptionDTO, DiscoveryResultDTO, ProjectBriefDTO
from apps.contracts.enums import MentoringMode, StageKey
from apps.contracts.ports import (
    KnowledgePort,
    MentorPort,
    PortUnavailable,
    PortValidationError,
)
from apps.contracts.registry import ServiceRegistry
from apps.core.exceptions import Conflict, NotFound, PermissionDenied
from apps.gamification.models import XPEvent
from apps.gamification.services import PlatformEventSink
from apps.projects.models import Project

if not apps.is_installed("apps.orchestration"):
    raise SkipTest("M2 test settings required")

from ..events import drain_project
from ..models import (
    AgentRun,
    Decision,
    DecisionOption,
    MentorMessage,
    StageApproval,
    WorkflowCheckpoint,
)
from ..providers import Assessment, Card, Turn, authorize_tool_start
from ..services import MentorService


class Generator:
    def discover(self, idea, files, previous):
        if not previous:
            return DiscoveryResultDTO("questions", ["Who are the users?"], None, None)
        return DiscoveryResultDTO(
            "brief_ready",
            [],
            ProjectBriefDTO(idea, ["shops"], ["orders"], [], [], []),
            None,
        )

    def generate(self, instructions, context, text):
        opts = [
            DecisionOptionDTO(key, key, ["benefit"], ["cost"])
            for key in ["faq", "orders"]
        ]
        self.context = context
        return Turn(
            "Compare release scope.",
            Card("Which MVP?", opts) if context.history else None,
            tokens_used=12,
        )


class Evaluator:
    def evaluate(self, request):
        passed = request.decision.justification == "Approved fixture reasoning"
        return Assessment(
            request.attempt_id,
            uuid4(),
            request.rubric_version,
            passed,
            "Accepted" if passed else "Explain the trade-off.",
        )


class Sink:
    def __init__(self):
        self.events = []

    def publish(self, event):
        self.events.append(event)


class MentorTests(TransactionTestCase):
    def setUp(self):
        user = get_user_model().objects.create_user("mentor@example.test")
        self.u = user.pk
        self.p = Project.objects.create(owner=user, title="s").pk
        self.other = Project.objects.create(owner=user, title="t").pk
        self.gen = Generator()
        self.s = MentorService(generation=self.gen, evaluation=Evaluator())
        self.brief = ProjectBriefDTO("Final edited problem", [], ["FAQ"], [], [], [])
        self.sink = Sink()
        self.registry = ServiceRegistry({"mentor": "real"}, event_sink=self.sink)
        self.enterContext(patch("apps.contracts.registry.registry", self.registry))

    def confirm(self):
        self.s.accept_confirmed_brief(
            confirmation_id=uuid4(), project_id=self.p, user_id=self.u, brief=self.brief
        )

    def card(self):
        self.confirm()
        self.s.set_mode(self.u, self.p, MentoringMode.PAIR)
        self.assertIsNone(
            self.s.send_message(self.u, self.p, "First turn", None).decision
        )
        return self.s.send_message(self.u, self.p, "Second turn", None).decision

    def submit(self, card, reason):
        return self.s.submit_decision(self.u, self.p, card.id, "faq", reason)

    def test_registry_discovery_and_first_slice(self):
        self.assertIsInstance(self.registry.mentor(), MentorPort)
        self.assertEqual(
            self.s.start_discovery(self.u, self.p, "Idea", []).status, "questions"
        )
        self.assertEqual(
            self.s.start_discovery(self.u, self.p, "Shop FAQ", []).brief.problem,
            "Shop FAQ",
        )
        self.assertEqual(self.s.get_stage_map(self.p)[0].status.value, "current")
        with self.assertRaises(Conflict):
            self.s.send_message(self.u, self.p, "Premature", None)
        card = self.card()
        self.assertEqual(self.gen.context.stage, StageKey.REQUIREMENTS)
        self.assertEqual(self.gen.context.brief, self.brief)
        self.assertEqual(self.gen.context.mode, MentoringMode.PAIR)
        self.assertEqual(self.s.list_decisions(self.p, StageKey.REQUIREMENTS), [card])
        self.assertEqual(self.s.get_decision(self.p, card.id), card)
        self.assertEqual(self.s.list_decisions(self.p, StageKey.ARCHITECTURE), [])
        weak = self.submit(card, "weak")
        self.assertEqual(
            (weak.attempts, weak.status.value, weak.feedback),
            (1, "needs_revision", "Explain the trade-off."),
        )
        with self.assertRaises(Conflict):
            self.submit(card, "weak")
        self.assertEqual(len(self.s.get_blockers(self.p)), 1)
        approved = self.submit(card, "Approved fixture reasoning")
        self.assertEqual((approved.attempts, approved.status.value), (2, "approved"))
        with self.assertRaises(Conflict):
            self.submit(card, "Approved fixture reasoning")
        with self.assertRaises(Conflict):
            self.s.submit_decision(
                self.u, self.p, card.id, "orders", "Change selection"
            )
        fresh = MentorService()
        self.assertEqual(fresh.get_blockers(self.p), [])
        self.assertEqual(fresh.get_stage_map(self.p)[2].status.value, "current")
        self.assertEqual(fresh.get_decision(self.p, card.id), approved)
        history = fresh.list_messages(self.u, self.p, None, 101)
        self.assertEqual([m.role.value for m in history], ["user", "mentor"] * 2)
        self.assertEqual(history[-1].decision_id, card.id)
        stats = fresh.get_agent_contribution(self.p)
        self.assertEqual(stats.runs_by_agent, {"discovery": 2, "requirements": 2})
        self.assertEqual(
            (stats.ai_messages, stats.learner_messages, stats.ai_share_pct), (2, 2, 50)
        )
        self.assertEqual(
            [e.type.value for e in self.sink.events],
            [
                "stage.started",
                "stage.completed",
                "stage.started",
                "decision.submitted",
                "decision.needs_revision",
                "decision.submitted",
                "decision.approved",
                "stage.completed",
                "stage.started",
            ],
        )
        with self.assertRaises(PortUnavailable):
            self.s.send_message(self.u, self.p, "Architecture request", None)

    def test_decision_card_and_usage_are_persisted_from_generation_provider(self):
        card = self.card()
        stored = Decision.objects.get(pk=card.id)
        options = list(
            DecisionOption.objects.filter(decision=stored).order_by("position")
        )
        message = MentorMessage.objects.get(decision=stored, role="mentor")

        self.assertEqual(stored.question, "Which MVP?")
        self.assertEqual(
            [
                (option.key, option.label, option.pros, option.cons)
                for option in options
            ],
            [
                ("faq", "faq", ["benefit"], ["cost"]),
                ("orders", "orders", ["benefit"], ["cost"]),
            ],
        )
        self.assertEqual(message.run.agent_key, "requirements")
        self.assertEqual(message.run.tokens_used, 12)

    def test_pagination_and_isolation(self):
        card = self.card()
        MentorMessage.objects.bulk_create(
            [
                MentorMessage(
                    project_id=self.p,
                    sequence=i,
                    role="system",
                    mode="learn",
                    content_md=str(i),
                )
                for i in range(5, 111)
            ]
        )
        page = self.s.list_messages(self.u, self.p, None, 101)
        self.assertEqual(
            (len(page), page[0].content_md, page[-1].content_md), (101, "10", "110")
        )
        older = self.s.list_messages(self.u, self.p, page[0].id, 101)
        self.assertEqual((len(older), older[-1].content_md), (9, "9"))
        with self.assertRaises(NotFound):
            self.s.list_messages(self.u, self.other, page[0].id, 101)
        with self.assertRaises(NotFound):
            self.s.submit_decision(self.u, self.other, card.id, "faq", "weak")
        with self.assertRaises(PortValidationError):
            self.s.submit_decision(self.u, self.p, card.id, "foreign", "weak")
        self.assertEqual(self.s.get_decision(self.p, card.id).attempts, 0)

    @override_settings(M2_EVALUATION_PROVIDER="", M2_GENERATION_PROVIDER="")
    def test_unavailable_providers_and_restart(self):
        card = self.card()
        with self.assertRaises(PortUnavailable):
            MentorService().submit_decision(
                self.u, self.p, card.id, "faq", "Approved fixture reasoning"
            )
        self.assertEqual(self.s.get_decision(self.p, card.id).status.value, "submitted")
        self.assertEqual(self.s.get_stage_map(self.p)[2].status.value, "locked")
        with self.assertRaises(PortUnavailable):
            MentorService().send_message(self.u, self.p, "Test", None)
        with (
            patch.object(self.gen, "generate", side_effect=TimeoutError),
            self.assertRaises(PortUnavailable),
        ):
            self.s.send_message(self.u, self.p, "Test", None)
        self.assertTrue(AgentRun.objects.filter(status="failed").exists())
        self.assertEqual(len(self.s.list_messages(self.u, self.p, None, 101)), 4)
        with self.assertRaises(PermissionDenied):
            authorize_tool_start(project_id=self.p, user_id=self.u, tool_key="build")
        with override_settings(M2_EVALUATION_PROVIDER=__name__ + ".Evaluator"):
            call_command("recover_orchestration")
        approved = MentorService().get_decision(self.p, card.id)
        self.assertEqual((approved.status.value, approved.attempts), ("approved", 1))

    def test_pending_recovery_retains_assessment_sources(self):
        from apps.contracts.dtos import SourceRefDTO

        card = self.card()
        with (
            override_settings(M2_EVALUATION_PROVIDER=""),
            self.assertRaises(PortUnavailable),
        ):
            MentorService().submit_decision(self.u, self.p, card.id, "faq", "Reason")
        ref = SourceRefDTO("fixture", "Fixture reference", None, "1")
        assessment_id = uuid4()

        def evaluate(request):
            return Assessment(
                request.attempt_id,
                assessment_id,
                request.rubric_version,
                True,
                "Accepted",
                [ref],
            )

        with (
            override_settings(M2_EVALUATION_PROVIDER=__name__ + ".Evaluator"),
            patch.object(Evaluator, "evaluate", side_effect=evaluate),
        ):
            call_command("recover_orchestration")
            call_command("recover_orchestration")
        retained = WorkflowCheckpoint.objects.get(
            decision_id=card.id, kind="attempt_evaluated"
        )
        self.assertEqual(retained.data["sources"], [ref.to_dict()])
        self.assertEqual(retained.data["assessment_id"], str(assessment_id))

    def test_mismatched_assessment_leaves_stage_locked(self):
        card = self.card()
        assessment = Assessment(uuid4(), uuid4(), "1", True, "Accepted")
        with (
            patch.object(self.s.evaluation, "evaluate", return_value=assessment),
            self.assertRaises(PortUnavailable),
        ):
            self.submit(card, "Same attempt")
        self.assertEqual(self.s.get_decision(self.p, card.id).attempts, 1)
        self.assertEqual(self.s.get_stage_map(self.p)[2].status.value, "locked")
        self.assertFalse(
            StageApproval.objects.filter(stage__key="requirements").exists()
        )

    def test_malformed_assessment_leaves_stage_locked(self):
        card = self.card()
        assessment = Assessment(uuid4(), uuid4(), "1", "false", "Incorrect type")
        with (
            patch.object(self.s.evaluation, "evaluate", return_value=assessment),
            self.assertRaises(PortUnavailable),
        ):
            self.submit(card, "Same attempt")
        self.assertEqual(self.s.get_decision(self.p, card.id).attempts, 1)
        self.assertEqual(self.s.get_stage_map(self.p)[2].status.value, "locked")
        self.assertFalse(
            StageApproval.objects.filter(stage__key="requirements").exists()
        )

    @override_settings(
        M2_GENERATION_PROVIDER=__name__ + ".Generator",
        M2_EVALUATION_PROVIDER=__name__ + ".Evaluator",
    )
    def test_platform_sink_receives_approved_stage_once(self):
        with patch.object(
            self.registry, "event_sink", return_value=PlatformEventSink()
        ):
            self.s = self.registry.mentor()
            self.submit(self.card(), "Approved fixture reasoning")
            project = Project.objects.get(pk=self.p)
            self.assertEqual(
                (project.cached_stage_key, project.cached_progress_pct),
                ("architecture", 20),
            )
            ledger = XPEvent.objects.filter(project_id=self.p)
            self.assertEqual(ledger.filter(reason="decision.approved").count(), 1)
            count = ledger.count()
            drain_project(self.p)
            self.assertEqual(ledger.count(), count)

    def test_tool_authorization_checks_actor_and_approved_prerequisites(self):
        from ..authorization import ToolAuthorization

        actor = Mock(return_value=True)
        policy = ToolAuthorization({"fixture": ["requirements"]}, actor)
        args = dict(project_id=self.p, user_id=self.u, tool_key="fixture")
        card = self.card()
        with self.assertRaises(PermissionDenied):
            policy.authorize(**args)
        self.submit(card, "Approved fixture reasoning")
        for changes in ({"project_id": self.other}, {"tool_key": "unknown"}):
            with self.assertRaises(PermissionDenied):
                policy.authorize(**(args | changes))
        actor.return_value = False
        with self.assertRaises(PermissionDenied):
            policy.authorize(**args)
        actor.return_value = True
        receipt = WorkflowCheckpoint.objects.get(pk=policy.authorize(**args))
        self.assertEqual(receipt.actor_id, self.u)
        self.assertEqual(
            receipt.data["approvals"]["requirements"],
            str(
                StageApproval.objects.get(
                    stage__project_id=self.p, stage__key="requirements"
                ).pk
            ),
        )

    def test_m3_source_refresh_context_and_outage(self):
        from apps.contracts.dtos import SourceRefDTO
        from apps.workspace.services import WorkspaceService

        self.card()
        project = Project.objects.get(pk=self.p)
        project.status = "active"
        user = get_user_model().objects.get(pk=self.u)
        with patch("apps.workspace.services.registry", self.registry):
            history = WorkspaceService.messages(user, project, None, 101)
            self.assertEqual(
                WorkspaceService.stages(project), self.s.get_stage_map(self.p)
            )
            self.assertEqual(
                WorkspaceService.decisions(project, None),
                self.s.list_decisions(self.p, None),
            )
            self.assertEqual(WorkspaceService.blockers(project), [])
        self.assertEqual(MentorService().get_mode(self.p), MentoringMode.PAIR)
        ref = SourceRefDTO("fixture-source", "Fixture source", None, "v1")
        self.s.knowledge = Mock(spec=KnowledgePort)
        self.s.knowledge.search.return_value = []
        self.s.knowledge.get_sources_for_message.return_value = [ref]
        self.s.send_message(self.u, self.p, "Discuss the evidence", None)
        self.s.knowledge.get_sources_for_message.assert_called_once_with(
            self.p, history[-1].id
        )
        self.assertEqual(self.gen.context.history[-1].sources, [ref])
        self.s.knowledge.get_sources_for_message.side_effect = TimeoutError
        with self.assertRaises(PortUnavailable):
            self.s.refresh_message_sources(self.p, history[-1].id)
        with self.assertRaises(NotFound):
            self.s.refresh_message_sources(self.other, history[-1].id)
        self.assertEqual(
            MentorService().list_messages(self.u, self.p, None, 101)[-3].sources, [ref]
        )

    def test_event_commit_rollback_and_failed_delivery_replay(self):
        with self.assertRaises(RuntimeError), transaction.atomic():
            self.confirm()
            self.assertEqual(self.sink.events, [])
            raise RuntimeError
        self.assertFalse(WorkflowCheckpoint.objects.exists())
        with (
            patch.object(self.sink, "publish", side_effect=OSError),
            self.assertLogs("django.db.backends.base", level="ERROR"),
        ):
            self.confirm()
        pending = WorkflowCheckpoint.objects.get(kind="brief_confirmed")
        self.assertEqual(pending.delivered_count, 0)
        drain_project(self.p)
        drain_project(self.p)
        self.assertEqual(
            [str(e.event_id) for e in self.sink.events],
            [e["event_id"] for e in pending.events],
        )

    def test_partial_delivery_resumes_before_later_checkpoints(self):
        publish = self.sink.publish

        def fail_after_first(event):
            if self.sink.events:
                raise OSError("sink unavailable")
            publish(event)

        with (
            patch.object(self.sink, "publish", side_effect=fail_after_first),
            self.assertLogs("django.db.backends.base", level="ERROR"),
        ):
            self.submit(self.card(), "Approved fixture reasoning")
        self.assertEqual(len(self.sink.events), 1)
        self.assertEqual(
            WorkflowCheckpoint.objects.get(kind="brief_confirmed").delivered_count, 1
        )
        call_command("recover_orchestration")
        expected = [
            event["event_id"]
            for batch in WorkflowCheckpoint.objects.filter(project_id=self.p).order_by(
                "version"
            )
            for event in batch.events
        ]
        self.assertEqual([str(e.event_id) for e in self.sink.events], expected)

    def test_stale_turn_and_replacement_card_are_rejected(self):
        card = self.card()
        generate = self.gen.generate

        def change_mode(*args):
            self.s.set_mode(self.u, self.p, MentoringMode.REVIEW)
            return generate(*args)

        with (
            patch.object(self.gen, "generate", side_effect=change_mode),
            self.assertRaises(Conflict),
        ):
            self.s.send_message(self.u, self.p, "Compare", None)
        alternative = Turn(
            "Changing the question", Card("Different MVP?", card.options)
        )
        with (
            patch.object(self.gen, "generate", return_value=alternative),
            self.assertRaises(PortUnavailable),
        ):
            self.s.send_message(self.u, self.p, "Compare", None)
        self.assertEqual(self.s.get_decision(self.p, card.id), card)
        self.assertEqual(len(self.s.list_messages(self.u, self.p, None, 101)), 4)

    @skipUnless(connection.vendor == "postgresql", "requires PostgreSQL row locks")
    def test_concurrent_approval(self):
        card = self.card()
        evaluator = Evaluator()
        evaluation = Mock(side_effect=evaluator.evaluate)

        def submit():
            try:
                try:
                    return self.submit(card, "Approved fixture reasoning")
                except Conflict as exc:
                    return exc
            finally:
                connections.close_all()

        with (
            patch.object(
                self.s.evaluation,
                "evaluate",
                evaluation,
            ),
            ThreadPoolExecutor(max_workers=2) as pool,
        ):
            results = [pool.submit(submit) for _ in range(2)]
            results = [result.result(timeout=20) for result in results]
        self.assertEqual(sum(isinstance(result, Conflict) for result in results), 1)
        approved = [result for result in results if not isinstance(result, Conflict)]
        self.assertEqual((len(approved), approved[0].status.value), (1, "approved"))
        self.assertEqual(evaluation.call_count, 1)
        self.assertEqual(
            StageApproval.objects.filter(
                stage__project_id=self.p, stage__key="requirements"
            ).count(),
            1,
        )
        self.assertEqual(
            [e.type.value for e in self.sink.events].count("decision.approved"), 1
        )
