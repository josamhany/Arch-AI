from dataclasses import replace
from unittest import TestCase, skipUnless
from unittest.mock import Mock, patch
from uuid import uuid4

from django.apps import apps
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase as DatabaseTestCase
from django.test import override_settings

from apps.contracts.dtos import DecisionOptionDTO, ProjectBriefDTO, ReleaseEvidenceDTO
from apps.contracts.enums import MentoringMode, StageKey
from apps.contracts.ports import PortUnavailable
from apps.core.exceptions import Conflict
from apps.projects.models import Project

from ..agents import MODE_GUIDANCE, TechLead
from ..providers import Card, Context, Turn
from ..stages import GUIDANCE, STAGES
from .test_mentor import Evaluator


def reply(stage):
    return Turn(
        "Compare these plans.",
        Card(
            f"Which {stage.value} plan?",
            [
                DecisionOptionDTO(
                    "small",
                    "Incremental release",
                    ["Earlier feedback"],
                    ["More coordination"],
                ),
                DecisionOptionDTO(
                    "full", "Single release", ["One launch"], ["Slower feedback"]
                ),
            ],
        ),
    )


class RoutingTests(TestCase):
    def test_all_specialists_and_modes(self):
        lead = TechLead()
        for stage in STAGES[1:-1]:
            for mode in MentoringMode:
                with self.subTest(stage=stage, mode=mode):
                    provider = Mock()
                    provider.generate.return_value = reply(stage)
                    context = Context(uuid4(), uuid4(), stage, mode, None, [], [])
                    result = lead.route(stage).respond(provider, context, "Compare")
                    instructions, received, _ = provider.generate.call_args.args
                    self.assertIn(GUIDANCE[stage][3], instructions)
                    self.assertIn(MODE_GUIDANCE[mode], instructions)
                    self.assertEqual(received, context)
                    self.assertEqual(result, reply(stage))
                    with self.assertRaises(PortUnavailable):
                        lead.route(stage).respond(
                            provider,
                            replace(context, stage=StageKey.DISCOVERY),
                            "Compare",
                        )
        for stage in (StageKey.DISCOVERY, StageKey.FINAL_REVIEW):
            with self.assertRaises(PortUnavailable):
                lead.route(stage)

    def test_rejects_duplicate_alternatives_for_each_specialist(self):
        lead = TechLead()
        for stage in STAGES[1:-1]:
            with self.subTest(stage=stage):
                valid = reply(stage)
                option = valid.card.options[0]
                ambiguous = Card(
                    valid.card.question, [option, replace(option, id="alias")]
                )
                provider = Mock()
                provider.generate.return_value = replace(valid, card=ambiguous)
                context = Context(
                    uuid4(), uuid4(), stage, MentoringMode.REVIEW, None, [], []
                )
                with self.assertRaises(PortUnavailable):
                    lead.route(stage).respond(provider, context, "Compare")


@skipUnless(apps.is_installed("apps.orchestration"), "requires M2 test settings")
class SpecialistWorkflowTests(DatabaseTestCase):
    def test_approval_chain_and_final_review_evidence_gate(self):
        from ..models import Decision, DecisionOption, ProjectStage
        from ..services import MentorService
        from ..workflow import StageEngine

        user = get_user_model().objects.create_user("specialists@example.test")
        project = Project.objects.create(owner=user, title="Synthetic")
        provider = Mock()
        provider.generate.side_effect = lambda instructions, context, text: reply(
            context.stage
        )
        service = MentorService(generation=provider, evaluation=Evaluator())
        brief = ProjectBriefDTO("Shared project", [], ["Scope"], [], [], [])
        service.accept_confirmed_brief(
            project_id=project.pk, user_id=user.pk, confirmation_id=uuid4(), brief=brief
        )
        locked = ProjectStage.objects.get(project=project, key="architecture")
        stray = Decision.objects.create(
            stage=locked, card_key="architecture", question="Locked?"
        )

        DecisionOption.objects.create(
            decision=stray, key="small", position=1, label="First"
        )
        with self.assertRaises(Conflict):
            service.submit_decision(user.pk, project.pk, stray.pk, "small", "Reason")
        stray.delete()
        previous = []
        for stage in STAGES[1:-1]:
            card = service.send_message(user.pk, project.pk, "Compare", None).decision
            context = provider.generate.call_args.args[1]
            self.assertEqual(context.brief, brief)
            self.assertEqual(context.decisions, previous)
            self.assertEqual(card.stage_key, stage)
            if stage == StageKey.ARCHITECTURE:
                with (
                    patch.object(
                        service.evaluation,
                        "evaluate",
                        side_effect=PortUnavailable("Rubric unavailable"),
                    ),
                    self.assertRaises(PortUnavailable),
                ):
                    service.submit_decision(
                        user.pk,
                        project.pk,
                        card.id,
                        "small",
                        "Approved fixture reasoning",
                    )
                self.assertEqual(
                    service.get_stage_map(project.pk)[3].status.value, "locked"
                )
                with override_settings(
                    M2_EVALUATION_PROVIDER=(
                        "apps.orchestration.tests.test_mentor.Evaluator"
                    )
                ):
                    call_command("recover_orchestration")
                approved = service.get_decision(project.pk, card.id)
            else:
                with override_settings(
                    **{f"M2_{stage.value.upper()}_RUBRIC_VERSION": "1"}
                ):
                    approved = service.submit_decision(
                        user.pk,
                        project.pk,
                        card.id,
                        "small",
                        "Approved fixture reasoning",
                    )
            self.assertEqual(approved.status.value, "approved")
            previous.append(approved)
        self.assertEqual(service.list_decisions(project.pk, None), previous)
        self.assertEqual(service.get_stage_map(project.pk)[-1].status.value, "locked")
        self.assertIn("verification", service.get_blockers(project.pk)[0].text)
        with self.assertRaises(Conflict):
            StageEngine.complete_specialist(
                project_id=project.pk, decision_id=approved.id, stage=StageKey.DEVOPS
            )

    def test_verified_final_review_rollback_recovery_and_terminal_events(self):
        from django.db import transaction

        from apps.contracts.registry import ServiceRegistry

        from ..events import drain_project
        from ..models import WorkflowCheckpoint
        from ..services import MentorService
        from .test_mentor import Sink

        user = get_user_model().objects.create_user("review@example.test")
        project = Project.objects.create(owner=user, title="Review")
        provider = Mock()
        provider.generate.side_effect = lambda instructions, context, text: reply(
            context.stage
        )
        service = MentorService(generation=provider, evaluation=Evaluator())
        service.accept_confirmed_brief(
            confirmation_id=uuid4(),
            project_id=project.pk,
            user_id=user.pk,
            brief=ProjectBriefDTO("Release", [], ["Scope"], [], [], []),
        )
        with self.assertRaises(Conflict):
            service.open_final_review(project.pk)
        for stage in STAGES[1:-1]:
            card = service.send_message(user.pk, project.pk, "Compare", None).decision
            self.assertEqual(card.stage_key, stage)
            service.submit_decision(
                user.pk, project.pk, card.id, "small", "Approved fixture reasoning"
            )
        with self.assertRaises(PortUnavailable):
            service.open_final_review(project.pk)
        m4 = Mock()
        m4.verified_release.return_value = ReleaseEvidenceDTO(
            uuid4(), card.id, "dep", "ver"
        )
        review_service = MentorService(
            generation=provider,
            evaluation=Evaluator(),
            release_provider=m4,
        )
        with self.assertRaises(PortUnavailable):
            review_service.open_final_review(project.pk)
        m4.verified_release.return_value = ReleaseEvidenceDTO(
            project.pk, card.id, "dep", "ver"
        )
        final = review_service.open_final_review(project.pk)
        self.assertEqual(review_service.open_final_review(project.pk), final)
        result = service.send_message(user.pk, project.pk, "Show evidence", None)
        self.assertIn("dep", result.message.content_md)
        self.assertEqual(result.decision, final)

        def submit(option):
            return service.submit_decision(
                user.pk, project.pk, final.id, option, "Approved fixture reasoning"
            )

        self.assertEqual(submit("defer").status.value, "needs_revision")
        with self.assertRaises(RuntimeError), transaction.atomic():
            submit("release")
            raise RuntimeError
        self.assertEqual(
            MentorService().get_stage_map(project.pk)[-1].status.value, "current"
        )
        self.assertFalse(
            WorkflowCheckpoint.objects.filter(kind="project_completed").exists()
        )
        self.assertEqual(submit("release").status.value, "approved")
        with self.assertRaises(Conflict):
            submit("release")
        self.assertTrue(
            all(
                row.status.value == "completed"
                for row in MentorService().get_stage_map(project.pk)
            )
        )
        from apps.gamification.services import PlatformEventSink

        sink = Sink()
        original = sink.publish

        def publish(event):
            PlatformEventSink().publish(event)
            original(event)

        sink.publish = publish
        with patch(
            "apps.contracts.registry.registry", ServiceRegistry(event_sink=sink)
        ):
            drain_project(project.pk)
            drain_project(project.pk)
        self.assertEqual(
            [e.type.value for e in sink.events][-3:],
            ["decision.approved", "stage.completed", "project.completed"],
        )
        self.assertEqual(len(sink.events), len({e.event_id for e in sink.events}))
        project.refresh_from_db()
        self.assertEqual(
            (project.status, project.cached_progress_pct), ("completed", 100)
        )
