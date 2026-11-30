"""Onboarding use cases."""

from dataclasses import dataclass

from django.db import transaction
from django.utils import timezone

from apps.core.exceptions import ValidationFailed

from .models import OnboardingAttempt, OnboardingQuestion
from .scoring import compute_scores, level_from_scores, weakest_areas


@dataclass(frozen=True, slots=True)
class OnboardingResult:
    """Computed onboarding result returned by the API."""

    level: str
    scores: dict[str, int]
    weakest_areas: list[str]
    xp_awarded: int
    new_achievements: list[str]


class OnboardingService:
    """Load the assessment, score attempts, and update the learner profile."""

    @staticmethod
    def get_questions() -> list[dict]:
        """Return active questions in display order without answer keys."""
        return [
            question.public_dict()
            for question in OnboardingQuestion.objects.filter(is_active=True).order_by(
                "order"
            )
        ]

    @staticmethod
    @transaction.atomic
    def submit(
        user,
        answers: dict[str, str],
        goals: str,
    ) -> OnboardingResult:
        """Save one attempt and make it the learner's current assessment."""
        questions = list(
            OnboardingQuestion.objects.filter(is_active=True).order_by("order")
        )
        question_map = {str(question.pk): question for question in questions}
        unknown = set(answers) - set(question_map)
        missing = set(question_map) - set(answers)
        if unknown or missing:
            raise ValidationFailed(
                "Answers must include every active question.",
                {
                    "answers": [
                        *(["Unknown question id."] if unknown else []),
                        *(
                            ["Every active question must be answered."]
                            if missing
                            else []
                        ),
                    ]
                },
            )
        for question_id, option_id in answers.items():
            valid_options = {
                option["id"] for option in question_map[question_id].options
            }
            if option_id not in valid_options:
                raise ValidationFailed(
                    "An answer contains an unknown option id.",
                    {"answers": ["Unknown option id."]},
                )

        scores = compute_scores(questions, answers)
        level = level_from_scores(scores)
        completed_at = timezone.now()
        OnboardingAttempt.objects.create(
            user=user,
            answers=answers,
            scores=scores,
            level=level.value,
            started_at=completed_at,
            completed_at=completed_at,
        )
        profile = user.profile
        was_complete = profile.onboarding_completed
        profile.goals = goals
        profile.save(update_fields=["goals", "updated_at"])
        profile.apply_assessment(scores, level)

        xp_awarded = 0
        new_achievements: list[str] = []
        if not was_complete:
            from apps.gamification.services import GamificationService

            xp_awarded, new_achievements = GamificationService.handle_onboarding(user)

        return OnboardingResult(
            level=level.value,
            scores=scores,
            weakest_areas=weakest_areas(scores),
            xp_awarded=xp_awarded,
            new_achievements=new_achievements,
        )

    @staticmethod
    def latest(user) -> OnboardingAttempt | None:
        """Return the user's latest completed attempt."""
        return (
            OnboardingAttempt.objects.filter(
                user=user,
                completed_at__isnull=False,
            )
            .order_by("-completed_at", "-id")
            .first()
        )

    @staticmethod
    def result_payload(attempt: OnboardingAttempt) -> dict:
        """Serialize a saved attempt in the result endpoint's response shape."""
        return {
            "level": attempt.level,
            "scores": attempt.scores,
            "weakest_areas": weakest_areas(attempt.scores),
            "new_achievements": [],
            "next": "/projects/",
        }
