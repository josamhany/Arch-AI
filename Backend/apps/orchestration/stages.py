"""Ordered stage catalogue and rules for moving the workflow forward."""

from apps.contracts.enums import StageKey, StageStatus
from apps.core.exceptions import Conflict

STAGES = tuple(StageKey)
# Title, description, entry condition and exit condition exposed by StageDTO.
GUIDANCE = {
    StageKey.DISCOVERY: (
        "Discovery",
        "Understand the product idea and its intended users.",
        "A project idea has been provided.",
        "The project brief is confirmed.",
    ),
    StageKey.REQUIREMENTS: (
        "Requirements",
        "Identify and prioritize the product requirements.",
        "The project brief is confirmed.",
        "The MVP requirements are justified.",
    ),
    StageKey.ARCHITECTURE: (
        "Architecture",
        "Choose the system structure and its boundaries.",
        "MVP requirements are justified.",
        "The architecture trade-off is justified.",
    ),
    StageKey.DATABASE: (
        "Database",
        "Select persistence technology and data boundaries.",
        "The main system components are identified.",
        "The persistence trade-off is justified.",
    ),
    StageKey.AI_INTEGRATION: (
        "AI Integration",
        "Define how AI capabilities connect to the product.",
        "Core data entities are understood.",
        "The AI integration trade-off is justified.",
    ),
    StageKey.BACKEND_API: (
        "Backend/API",
        "Define backend responsibilities and API behavior.",
        "AI and data boundaries are defined.",
        "The backend/API trade-off is justified.",
    ),
    StageKey.FRONTEND_UX: (
        "Frontend/UX",
        "Plan the user interface and interaction flow.",
        "The API responsibilities are clear.",
        "The first user flow is justified.",
    ),
    StageKey.QA_SECURITY: (
        "QA/Security",
        "Identify validation, testing, and security controls.",
        "The key user flow is mapped.",
        "The test and security trade-off is justified.",
    ),
    StageKey.DEVOPS: (
        "DevOps",
        "Plan deployment, monitoring, and operational readiness.",
        "Quality and security controls are defined.",
        "The deployment trade-off is justified.",
    ),
    StageKey.FINAL_REVIEW: (
        "Final Review",
        "Review evidence that the project is ready to deliver.",
        "Deployment and verification are complete.",
        "The release readiness decision is justified.",
    ),
}


def decision_card_key(stage: StageKey) -> str:
    if stage not in STAGES[1:-1]:
        raise Conflict("This stage has no specialist decision.")
    return "mvp_scope" if stage == StageKey.REQUIREMENTS else stage.value


def validate_advance(
    current: StageKey, status: StageStatus, target: StageKey, target_status: StageStatus
) -> None:
    """Only an active stage can unlock its immediate locked successor."""
    position = STAGES.index(current)
    if status != StageStatus.CURRENT or target_status != StageStatus.LOCKED:
        raise Conflict("Expected a current stage and a locked successor.")
    if STAGES[position + 1 : position + 2] != (target,):
        raise Conflict("Stages must advance in catalogue order.")
