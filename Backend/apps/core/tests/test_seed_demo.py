import os
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings


class SeedDemoTests(TestCase):
    @override_settings(
        DEBUG=True,
        SERVICE_BACKENDS={
            "mentor": "real",
            "knowledge": "mock",
            "engineering": "mock",
        },
    )
    def test_seed_demo_requires_mock_mentor_before_writing_data(self):
        with (
            patch.dict(os.environ, {"DEMO_PASSWORD": "test-only"}),
            self.assertRaisesMessage(
                CommandError,
                "requires SERVICE_BACKENDS mentor=mock",
            ),
        ):
            call_command("seed_demo")

        self.assertFalse(
            get_user_model().objects.filter(email="learner@example.com").exists()
        )
