"""The offline demo seed is marked and cannot impersonate real mentoring."""

import os
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from apps.orchestration.models import WorkflowCheckpoint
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
        checkpoint = WorkflowCheckpoint.objects.get(kind="seeded_offline")
        assert checkpoint.data == {
            "provider": "MockMentor",
            "decision_ids": [],
            "artifact_ids": [],
        }
        output = StringIO()
        call_command("audit_backends", stdout=output)
        assert "seeded_offline=yes" in output.getvalue()

    @override_settings(
        DEBUG=True,
        SERVICE_BACKENDS={
            "mentor": "real",
            "knowledge": "mock",
            "engineering": "mock",
        },
    )
    def test_seed_demo_refuses_to_write_offline_data_with_real_mentor(self):
        with patch.dict(os.environ, {"DEMO_PASSWORD": "test-only"}):
            with self.assertRaisesMessage(CommandError, "refuses mentor=real"):
                call_command("seed_demo")

        assert not Project.objects.filter(title="Support Chatbot").exists()
        assert not WorkflowCheckpoint.objects.filter(kind="seeded_offline").exists()
