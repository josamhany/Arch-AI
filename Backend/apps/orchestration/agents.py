from typing import Protocol

from apps.contracts.enums import StageKey
from apps.contracts.ports import PortUnavailable

from .providers import Context, GenerationProvider, Turn, invoke


class Specialist(Protocol):
    def respond(
        self, provider: GenerationProvider, context: Context, text: str
    ) -> Turn: ...


class RequirementsSpecialist:
    def respond(
        self, provider: GenerationProvider, context: Context, text: str
    ) -> Turn:
        instructions = (
            "Help the learner choose an MVP scope grounded in their confirmed brief. "
            "Clarify the users, constraints and acceptance criteria for this choice. "
            "Adapt to the learner's mentoring mode. When ready for a decision, "
            "return an MVP scope card with distinct options and concrete trade-offs. "
            "If a card already exists, coach the learner on those exact options. "
            "Leave selection, justification and revision to the learner."
        )
        turn = invoke(provider.generate, Turn, instructions, context, text)
        if not turn.content_md.strip() or (
            turn.tokens_used is not None and turn.tokens_used < 0
        ):
            raise PortUnavailable("Invalid specialist reply.")
        if turn.card is not None:
            options = turn.card.options
            for existing in context.decisions:
                if existing.stage_key == context.stage and (
                    turn.card.question != existing.question
                    or options != existing.options
                ):
                    raise PortUnavailable(
                        "The specialist changed an existing decision card."
                    )
            if (
                not turn.card.question.strip()
                or len(options) < 2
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


class TechLead:
    def __init__(self):
        self.specialists: dict[StageKey, Specialist] = {
            StageKey.REQUIREMENTS: RequirementsSpecialist()
        }

    def route(self, stage: StageKey) -> Specialist:
        if stage not in self.specialists:
            raise PortUnavailable(f"No specialist is configured for {stage.value}.")
        return self.specialists[stage]
