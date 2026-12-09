"""Platform health and OpenAPI endpoints."""

from django.conf import settings
from django.db import DatabaseError, connection
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthView(APIView):
    """Report database connectivity, contracts, and selected service backends."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request) -> Response:
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        except DatabaseError:
            return Response(
                {
                    "status": "error",
                    "db": "error",
                    "contract_version": "1.0.0",
                    "commit": settings.COMMIT_SHA,
                    "backends": settings.SERVICE_BACKENDS,
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response(
            {
                "status": "ok",
                "db": "ok",
                "contract_version": "1.0.0",
                "commit": settings.COMMIT_SHA,
                "backends": settings.SERVICE_BACKENDS,
            }
        )
