from unittest import TestCase

from apps.contracts.enums import StageStatus
from apps.core.exceptions import Conflict

from ..stages import GUIDANCE, STAGES, validate_advance


class StageRuleTests(TestCase):
    def test_catalogue_order_and_guidance(self):
        self.assertEqual(
            [key.value for key in STAGES],
            [
                "discovery",
                "requirements",
                "architecture",
                "database",
                "ai_integration",
                "backend_api",
                "frontend_ux",
                "qa_security",
                "devops",
                "final_review",
            ],
        )
        self.assertEqual(set(GUIDANCE), set(STAGES))

    def test_only_current_to_immediate_locked_successor(self):
        for position, key in enumerate(STAGES):
            for target in STAGES:
                for status in StageStatus:
                    for target_status in StageStatus:
                        args = (key, status, target, target_status)
                        if (
                            status == StageStatus.CURRENT
                            and target_status == StageStatus.LOCKED
                            and position + 1 < len(STAGES)
                            and target == STAGES[position + 1]
                        ):
                            validate_advance(*args)
                        else:
                            with self.subTest(args=args), self.assertRaises(Conflict):
                                validate_advance(*args)
