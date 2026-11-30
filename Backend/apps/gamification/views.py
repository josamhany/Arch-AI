"""Gamification API endpoints."""

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.contracts.dtos import DomainEvent
from apps.contracts.registry import registry
from apps.core.exceptions import ValidationFailed
from apps.core.permissions import IsServiceCaller

from .models import XPEvent
from .services import GamificationService


class XPView(APIView):
    """Return the authenticated user's XP summary."""

    permission_classes = [IsAuthenticated]

    def get(self, request) -> Response:
        return Response(GamificationService.summary(request.user))


class AchievementsView(APIView):
    """Return earned and locked achievements."""

    permission_classes = [IsAuthenticated]

    def get(self, request) -> Response:
        achievements = GamificationService.list_achievements(request.user)
        earned = [item for item in achievements if item["earned"]]
        locked = [item for item in achievements if not item["earned"]]
        return Response(
            {
                "earned": earned,
                "locked": locked,
                "total_earned": len(earned),
            }
        )


class AchievementCatalogView(APIView):
    """Return the active achievement catalog."""

    permission_classes = [IsAuthenticated]

    def get(self, request) -> Response:
        return Response(
            {"achievements": GamificationService.list_achievements(request.user)}
        )


class InternalEventsView(APIView):
    """Accept events from authenticated member services."""

    authentication_classes = []
    permission_classes = [IsServiceCaller]

    def post(self, request) -> Response:
        try:
            event = DomainEvent.from_dict(request.data)
        except (TypeError, ValueError) as exc:
            raise ValidationFailed(
                "The domain event is malformed.",
                {"event": [str(exc)]},
            ) from exc
        duplicate = XPEvent.objects.filter(
            user_id=event.user_id,
            source_event_id=event.event_id,
        ).exists()
        registry.event_sink().publish(event)
        return Response({"status": "accepted", "duplicate": duplicate}, status=202)
