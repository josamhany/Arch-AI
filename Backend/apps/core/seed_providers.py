"""Network-free generation used only to create deterministic demo data."""

from apps.contracts.dtos import DecisionOptionDTO, DiscoveryResultDTO, ProjectBriefDTO
from apps.orchestration.providers import Card, Turn


class SeedGenerationProvider:
    """Return a fixed discovery brief and one requirements decision card."""

    def discover(self, idea, files, history):
        return DiscoveryResultDTO(
            status="brief_ready",
            questions=[],
            brief=ProjectBriefDTO(
                problem=idea,
                target_users=["Online shop owners", "Online shoppers"],
                scope=[
                    "Answer product and shipping FAQs",
                    "Look up order status safely",
                    "Escalate complex tickets to human agents",
                ],
                assumptions=["English-first interface", "PostgreSQL primary database"],
                open_questions=[],
                source_file_ids=[item.file_id for item in files],
            ),
            message=None,
        )

    def generate(self, instructions, context, text):
        if len(context.history) < 2:
            return Turn("Tell me more about the customer support workflow.")
        return Turn(
            "Compare these requirements priorities.",
            Card(
                "Which capability should the first release prioritize?",
                [
                    DecisionOptionDTO(
                        "order_status",
                        "Prioritize order status",
                        ["Resolve a frequent support request"],
                        ["Defer less common capabilities"],
                    ),
                    DecisionOptionDTO(
                        "all_features",
                        "Deliver all capabilities",
                        ["Cover a broader workflow"],
                        ["Increase initial delivery risk"],
                    ),
                ],
            ),
        )
