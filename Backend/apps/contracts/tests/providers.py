"""Network-free generation used by shared real-backend contract tests."""

from apps.contracts.dtos import (
    DecisionOptionDTO,
    DiscoveryResultDTO,
    ProjectBriefDTO,
)
from apps.orchestration.providers import Card, Turn


class ContractGenerationProvider:
    def discover(self, idea, files, history):
        return DiscoveryResultDTO(
            status="brief_ready",
            questions=[],
            brief=ProjectBriefDTO(
                problem=idea,
                target_users=["Shop owners"],
                scope=["Answer shop FAQs", "Track order status"],
                assumptions=[],
                open_questions=[],
                source_file_ids=[item.file_id for item in files],
            ),
            message=None,
        )

    def generate(self, instructions, context, text):
        if len(context.history) < 2:
            return Turn("Tell me the customer support requirements.")
        return Turn(
            "Compare the scope alternatives.",
            Card(
                "Which requirements should be prioritized?",
                [
                    DecisionOptionDTO(
                        "focused",
                        "Keep scope focused",
                        ["Ship a useful first release"],
                        ["Defer less common features"],
                    ),
                    DecisionOptionDTO(
                        "broad",
                        "Include every feature",
                        ["Cover more requests"],
                        ["Increase delivery risk"],
                    ),
                ],
            ),
        )
