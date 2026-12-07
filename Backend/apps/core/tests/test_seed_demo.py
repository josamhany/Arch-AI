"""The offline demo seed works and is idempotent with both mentor adapters."""

import os
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, override_settings

from apps.contracts.enums import DecisionStatus, StageKey, StageStatus
from apps.orchestration.services import MentorService
from apps.projects.models import Project


class SeedDemoTests(TestCase):
    @override_settings(
        DEBUG=True,
        SERVICE_BACKENDS={
            "mentor": "mock",
            "knowledge": "mock",
            "engineering": "mock",
        },
    )
    def test_seed_demo_mock_is_idempotent(self):
        with patch.dict(os.environ, {"DEMO_PASSWORD": "test-only"}):
            call_command("seed_demo")
            call_command("seed_demo")

        assert Project.objects.filter(title="Support Chatbot").count() == 1

    @override_settings(
        DEBUG=True,
        SERVICE_BACKENDS={
            "mentor": "real",
            "knowledge": "mock",
            "engineering": "mock",
        },
    )
    def test_seed_demo_real_drives_discovery_confirmation_and_approval(self):
        with patch.dict(os.environ, {"DEMO_PASSWORD": "test-only"}):
            call_command("seed_demo")
            call_command("seed_demo")

        learner = get_user_model().objects.get(email="learner@example.com")
        project = Project.objects.get(owner=learner, title="Support Chatbot")
        decisions = MentorService().list_decisions(
            project.pk,
            StageKey.REQUIREMENTS,
        )
        stages = MentorService().get_stage_map(project.pk)

        assert len(decisions) == 1
        assert decisions[0].status == DecisionStatus.APPROVED
        assert stages[0].status == StageStatus.COMPLETED
        assert stages[1].status == StageStatus.COMPLETED
        assert stages[2].status == StageStatus.CURRENT
        assert Project.objects.filter(title="Support Chatbot").count() == 1
