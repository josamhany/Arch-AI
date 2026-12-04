from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Barrier
from unittest import SkipTest, skipUnless
from uuid import uuid4

from django.apps import apps
from django.contrib.auth import get_user_model
from django.db import IntegrityError, connection, connections, transaction
from django.test import TestCase, TransactionTestCase
from django.utils import timezone

from apps.contracts.dtos import ProjectBriefDTO
from apps.contracts.enums import StageKey, StageStatus
from apps.contracts.ports import PortValidationError
from apps.core.exceptions import Conflict, NotFound
from apps.projects.models import Project
from apps.projects.services import BriefService

# The platform's default settings do not register this app until M1 integration.
if not apps.is_installed("apps.orchestration"):
    raise SkipTest("Use apps.orchestration.tests.settings to run M2 ORM tests.")

from ..models import (
    Decision,
    DecisionOption,
    ProjectStage,
    StageApproval,
    WorkflowCheckpoint,
)
from ..selectors import get_confirmed_brief, get_stage_map
from ..services import ConfirmedBriefReceiver
from ..workflow import StageEngine


def confirmation(project, user):
    return dict(
        user_id=user.pk,
        project_id=project.pk,
        confirmation_id=uuid4(),
        brief=ProjectBriefDTO(
            "Edited problem", ["Shop staff"], ["Edited scope"], [], [], [uuid4()]
        ),
    )


class ConfirmationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user("learner@example.test")
        cls.project = Project.objects.create(
            owner=cls.user, title="Shop", brief={"problem": "Draft"}
        )
        cls.other = Project.objects.create(owner=cls.user, title="Other project")

    def setUp(self):
        self.args = confirmation(self.project, self.user)

    def receive(self, **updates):
        ConfirmedBriefReceiver().accept_confirmed_brief(**(self.args | updates))

    def test_initial_map_is_read_only(self):
        stages = get_stage_map(self.project.pk)
        self.assertEqual([s.key for s in stages], list(StageKey))
        self.assertEqual([s.order for s in stages], list(range(1, 11)))
        self.assertEqual(
            [s.status for s in stages], [StageStatus.CURRENT] + [StageStatus.LOCKED] * 9
        )
        self.assertFalse(ProjectStage.objects.exists())

    def test_advance_before_confirmation_does_not_initialize_workflow(self):
        with self.assertRaises(Conflict):
            StageEngine.complete_requirements(
                project_id=self.project.pk, decision_id=uuid4()
            )
        self.assertFalse(ProjectStage.objects.exists())
        self.assertIsNone(get_confirmed_brief(self.project.pk))

    def test_edited_snapshot_persists_across_receiver_reconstruction_and_replay(self):
        self.receive()
        before = list(WorkflowCheckpoint.objects.values())
        self.assertEqual(
            [event["type"] for event in before[0]["events"]],
            ["stage.completed", "stage.started"],
        )
        self.receive()
        self.assertEqual(list(WorkflowCheckpoint.objects.values()), before)
        self.assertEqual(get_confirmed_brief(self.project.pk), self.args["brief"])
        self.assertEqual(ProjectStage.objects.count(), 10)
        self.assertEqual(StageApproval.objects.count(), 1)
        stages = get_stage_map(self.project.pk)
        self.assertEqual(
            [s.status for s in stages],
            [StageStatus.COMPLETED, StageStatus.CURRENT] + [StageStatus.LOCKED] * 8,
        )
        self.assertIsNotNone(stages[0].completed_at)
        self.project.refresh_from_db()
        self.assertEqual(self.project.brief, {"problem": "Draft"})

    def test_conflicting_confirmation_does_not_replace_snapshot(self):
        self.receive()
        for change in (
            {"brief": replace(self.args["brief"], problem="Different")},
            {"confirmation_id": uuid4()},
        ):
            with self.assertRaises(Conflict):
                self.receive(**change)
        self.assertEqual(get_confirmed_brief(self.project.pk), self.args["brief"])
        self.assertEqual(WorkflowCheckpoint.objects.count(), 1)

    def test_database_rejects_two_current_stages(self):
        self.receive()
        with self.assertRaises(IntegrityError), transaction.atomic():
            ProjectStage.objects.filter(
                project=self.project, key=StageKey.ARCHITECTURE.value
            ).update(status=StageStatus.CURRENT.value, started_at=timezone.now())
        self.assertEqual(get_stage_map(self.project.pk)[2].status, StageStatus.LOCKED)

    def test_invalid_brief_rolls_back(self):
        for brief in (
            replace(self.args["brief"], problem="  "),
            replace(self.args["brief"], scope=[]),
        ):
            with self.assertRaises(PortValidationError):
                self.receive(brief=brief)
        self.assertFalse(ProjectStage.objects.exists())

    def test_rollback_with_callers_transaction(self):
        with self.assertRaises(RuntimeError), transaction.atomic():
            BriefService.update(self.project, self.args["brief"].to_dict())
            BriefService.confirm(self.project, self.user)
            self.receive()
            raise RuntimeError("simulated M1 rollback")
        self.project.refresh_from_db()
        self.assertFalse(self.project.brief_confirmed)
        self.assertEqual(self.project.brief, {"problem": "Draft"})
        for model in (ProjectStage, StageApproval, WorkflowCheckpoint):
            self.assertFalse(model.objects.exists())
        self.receive()
        self.assertEqual(ProjectStage.objects.count(), 10)

    def test_approval_requires_scoped_approved_mvp_and_advances_only_once(self):
        self.receive()
        stage = ProjectStage.objects.get(project=self.project, key="requirements")
        decision = Decision.objects.create(
            stage=stage, card_key="mvp_scope", question="Which scope?"
        )
        advance = StageEngine.complete_requirements
        with self.assertRaises(Conflict):
            advance(project_id=self.project.pk, decision_id=decision.pk)
        self.assertIsNone(get_confirmed_brief(self.other.pk))
        ConfirmedBriefReceiver().accept_confirmed_brief(
            **confirmation(self.other, self.user)
        )
        with self.assertRaises(NotFound):
            advance(project_id=self.other.pk, decision_id=decision.pk)
        DecisionOption.objects.create(
            decision=decision, key="faq", label="FAQ", position=1
        )
        DecisionOption.objects.create(
            decision=decision, key="orders", label="Order tracking", position=2
        )
        decision.status = "approved"
        decision.attempts = 2
        decision.justification = "The learner has justified the narrower release scope."
        decision.selected_option_key = "faq"
        decision.submitted_by = self.user
        decision.decided_at = timezone.now()
        decision.save()
        advance(project_id=self.project.pk, decision_id=decision.pk)
        advance(project_id=self.project.pk, decision_id=decision.pk)
        self.receive()
        stages = get_stage_map(self.project.pk)
        self.assertEqual(
            [s.status for s in stages[:3]],
            [StageStatus.COMPLETED, StageStatus.COMPLETED, StageStatus.CURRENT],
        )
        self.assertEqual(
            WorkflowCheckpoint.objects.filter(project=self.project).count(), 2
        )
        self.assertEqual(get_stage_map(self.other.pk)[1].status, StageStatus.CURRENT)


@skipUnless(connection.vendor == "postgresql", "Requires PostgreSQL row locking")
class ConcurrentConfirmationTests(TransactionTestCase):
    def test_simultaneous_replay(self):
        user = get_user_model().objects.create_user("race@example.test")
        project = Project.objects.create(owner=user, title="Concurrent confirmation")
        args = confirmation(project, user)
        barrier = Barrier(2)

        def receive():
            try:
                barrier.wait(timeout=10)
                ConfirmedBriefReceiver().accept_confirmed_brief(**args)
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(receive) for _ in range(2)]
            for future in futures:
                future.result(timeout=20)
        self.assertEqual(ProjectStage.objects.count(), 10)
        self.assertEqual(StageApproval.objects.count(), 1)
        self.assertEqual(WorkflowCheckpoint.objects.count(), 1)
