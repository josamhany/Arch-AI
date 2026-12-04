from dataclasses import dataclass

from apps.contracts.enums import MentoringMode, StageKey
from apps.contracts.ports import PortUnavailable

from .providers import Context, GenerationProvider, Turn, invoke
from .stages import GUIDANCE

MODE_GUIDANCE = {
    MentoringMode.LEARN: "Ask a guiding question and explain the underlying concept.",
    MentoringMode.PAIR: "Work through an example together and invite a choice.",
    MentoringMode.ASSIST: "Suggest a practical next step and explain its cost.",
    MentoringMode.REVIEW: "Critique the proposal against the stage criterion.",
    MentoringMode.RECOVERY: "Identify the blocker and suggest one corrective step.",
}

SPECIALIST_TASKS = {
    StageKey.REQUIREMENTS: (
        "Choose an MVP scope. Clarify users, constraints and acceptance "
        "criteria; compare release scopes."
    ),
    StageKey.ARCHITECTURE: (
        "Identify system components and boundaries. Compare designs against "
        "the approved scope and operational complexity."
    ),
    StageKey.DATABASE: (
        "Identify core entities and access patterns. Compare persistence "
        "choices on consistency, query needs and change cost."
    ),
    StageKey.AI_INTEGRATION: (
        "Define model inputs, outputs and fallback behavior. Compare AI "
        "integration choices on privacy, latency and reliability."
    ),
    StageKey.BACKEND_API: (
        "Map service responsibilities and API contracts. Compare interface "
        "choices on validation, failure handling and compatibility."
    ),
    StageKey.FRONTEND_UX: (
        "Map the first user journey. Compare flows on accessibility, error "
        "recovery and task completion."
    ),
    StageKey.QA_SECURITY: (
        "Prioritize failure cases and defensive controls. Compare "
        "verification strategies on risk coverage and maintenance."
    ),
    StageKey.DEVOPS: (
        "Compare deployment strategies on release risk, observability and "
        "rollback. Distinguish planned checks from verified results."
    ),
}


@dataclass(frozen=True)
class Specialist:
    stage: StageKey

    def respond(
        self, provider: GenerationProvider, context: Context, text: str
    ) -> Turn:
        if context.stage != self.stage:
            raise PortUnavailable("The specialist does not own this stage.")
        title, _, _, exit_condition = GUIDANCE[self.stage]
        instructions = " ".join(
            (
                f"You are the {title} Specialist.",
                SPECIALIST_TASKS[self.stage],
                f"Decision criterion: {exit_condition}",
                MODE_GUIDANCE[context.mode],
                "Ground advice in the confirmed brief and preserve approved decisions. "
                "When ready, return a decision card with distinct alternatives, "
                "each with project-specific benefits and costs. Otherwise ask for "
                "clarification. "
                "Reuse an existing stage card exactly. Leave selection and "
                "justification to the learner. "
                "Do not grade, authorize execution, or claim sources, artifacts "
                "or results without evidence.",
            )
        )
        turn = invoke(provider.generate, Turn, instructions, context, text)
        return validate_turn(turn, context)


def validate_turn(turn: Turn, context: Context) -> Turn:
    if not turn.content_md.strip() or (
        turn.tokens_used is not None and turn.tokens_used < 0
    ):
        raise PortUnavailable("Invalid specialist reply.")
    if turn.card is not None:
        options = turn.card.options
        for existing in context.decisions:
            if (
                existing.stage_key != context.stage
                and existing.question == turn.card.question
                and existing.options == options
            ):
                raise PortUnavailable("The specialist repeated a previous stage card.")
            if existing.stage_key == context.stage and (
                turn.card.question != existing.question or options != existing.options
            ):
                raise PortUnavailable(
                    "The specialist changed an existing decision card."
                )
        if (
            not turn.card.question.strip()
            or len(options) < 2
            or len({o.label.strip().casefold() for o in options}) != len(options)
            or len({o.id for o in options}) != len(options)
        ):
            raise PortUnavailable("Invalid decision card.")
        for option in options:
            if (
                not option.id.strip()
                or len(option.id) > 64
                or not option.label.strip()
                or len(option.label) > 255
                or not option.pros
                or not option.cons
                or not all(s.strip() for s in option.pros + option.cons)
            ):
                raise PortUnavailable("Invalid decision option.")
    return turn


class RequirementsSpecialist(Specialist):
    def __init__(self):
        super().__init__(StageKey.REQUIREMENTS)


class TechLead:
    def __init__(self):
        self.specialists: dict[StageKey, Specialist] = {
            stage: (
                RequirementsSpecialist()
                if stage == StageKey.REQUIREMENTS
                else Specialist(stage)
            )
            for stage in SPECIALIST_TASKS
        }

    def route(self, stage: StageKey) -> Specialist:
        if stage not in self.specialists:
            raise PortUnavailable(f"No specialist is configured for {stage.value}.")
        return self.specialists[stage]
