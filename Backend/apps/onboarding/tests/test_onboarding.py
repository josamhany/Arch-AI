"""Onboarding API tests."""

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from rest_framework.test import APIClient

from apps.onboarding.models import OnboardingAttempt, OnboardingQuestion

pytestmark = pytest.mark.django_db


def test_questions_hide_answers_and_all_correct_attempt_is_advanced():
    call_command("seed_onboarding")
    call_command("seed_achievements")
    user = get_user_model().objects.create_user(
        "onboard@example.test",
        "ArchAI-Secure-Password-42!",
    )
    client = APIClient()
    client.force_authenticate(user)

    questions = client.get("/api/v1/onboarding/questions")
    assert questions.status_code == 200
    assert len(questions.data["questions"]) == 12
    assert all(
        "correct_option_id" not in question for question in questions.data["questions"]
    )
    answers = {
        str(question.pk): question.correct_option_id
        for question in OnboardingQuestion.objects.filter(is_active=True)
    }

    first = client.post(
        "/api/v1/onboarding/submit",
        {
            "goals": "Build an AI support bot",
            "self_level": "beginner",
            "answers": answers,
        },
        format="json",
    )
    second = client.post(
        "/api/v1/onboarding/submit",
        {
            "goals": "Build a project",
            "self_level": "advanced",
            "answers": {question_id: "invalid" for question_id in answers},
        },
        format="json",
    )

    assert first.status_code == 200
    assert first.data["level"] == "advanced"
    assert first.data["xp_awarded"] == 50
    assert first.data["new_achievements"] == ["first_steps"]
    assert second.status_code == 400
    assert OnboardingAttempt.objects.filter(user=user).count() == 1
    assert user.profile.goals == "Build an AI support bot"


def test_retake_saves_a_second_attempt_and_updates_latest_result():
    call_command("seed_onboarding")
    user = get_user_model().objects.create_user(
        "retake@example.test",
        "ArchAI-Secure-Password-42!",
    )
    client = APIClient()
    client.force_authenticate(user)
    answers = {
        str(question.pk): question.correct_option_id
        for question in OnboardingQuestion.objects.filter(is_active=True)
    }
    payload = {
        "goals": "Learn backend development",
        "self_level": "intermediate",
        "answers": answers,
    }

    first = client.post("/api/v1/onboarding/submit", payload, format="json")
    second = client.post("/api/v1/onboarding/submit", payload, format="json")
    assert first.status_code == 200
    assert second.status_code == 200
    result = client.get("/api/v1/onboarding/result")

    assert OnboardingAttempt.objects.filter(user=user).count() == 2
    assert result.status_code == 200
    assert result.data["level"] == "advanced"
    assert "xp_awarded" not in result.data
