"""Onboarding question and result endpoints."""

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.exceptions import NotFound
from apps.core.permissions import IsLearner

from .serializers import OnboardingSubmitSerializer
from .services import OnboardingService


class QuestionsView(APIView):
    """Return the active public question set."""

    permission_classes = [IsAuthenticated, IsLearner]

    def get(self, request) -> Response:
        return Response(
            {
                "version": 1,
                "questions": OnboardingService.get_questions(),
                "profile_fields": ["level_self_report", "goals"],
            }
        )


class SubmitView(APIView):
    """Submit and save an onboarding attempt."""

    permission_classes = [IsAuthenticated, IsLearner]

    def post(self, request) -> Response:
        serializer = OnboardingSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = OnboardingService.submit(
            request.user,
            serializer.validated_data["answers"],
            serializer.validated_data["goals"],
        )
        return Response(
            {
                "level": result.level,
                "scores": result.scores,
                "weakest_areas": result.weakest_areas,
                "xp_awarded": result.xp_awarded,
                "new_achievements": result.new_achievements,
                "next": "/projects/",
            },
            status=status.HTTP_200_OK,
        )


class ResultView(APIView):
    """Return the latest completed onboarding result."""

    permission_classes = [IsAuthenticated, IsLearner]

    def get(self, request) -> Response:
        attempt = OnboardingService.latest(request.user)
        if attempt is None:
            raise NotFound("Onboarding result was not found.")
        return Response(OnboardingService.result_payload(attempt))
