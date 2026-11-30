"""Thin session-authenticated account API views."""

from django.contrib.auth import login as auth_login
from django.contrib.auth import update_session_auth_hash
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import (
    ChangePasswordSerializer,
    LoginSerializer,
    MeUpdateSerializer,
    ProfileSerializer,
    RegisterSerializer,
    UserSerializer,
)
from .services import AuthService
from .throttles import (
    LoginEmailRateThrottle,
    LoginRateThrottle,
    RegisterRateThrottle,
)


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfView(APIView):
    """Set the CSRF cookie required for unsafe browser requests."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request) -> Response:
        return Response({"detail": "ok"})


@method_decorator(csrf_protect, name="dispatch")
class RegisterView(APIView):
    """Create and sign in a learner account."""

    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [RegisterRateThrottle]

    def post(self, request) -> Response:
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = AuthService.register(
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
            full_name=serializer.validated_data["full_name"],
        )
        auth_login(
            request,
            user,
            backend="django.contrib.auth.backends.ModelBackend",
        )
        return Response(
            {"user": UserSerializer(user).data},
            status=status.HTTP_201_CREATED,
        )


@method_decorator(csrf_protect, name="dispatch")
class LoginView(APIView):
    """Authenticate by email and establish a session."""

    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [LoginRateThrottle, LoginEmailRateThrottle]

    def post(self, request) -> Response:
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = AuthService.login(
            request,
            serializer.validated_data["email"],
            serializer.validated_data["password"],
        )
        if user.is_instructor:
            next_path = "/instructor/"
        elif not user.profile.onboarding_completed:
            next_path = "/onboarding/"
        else:
            next_path = "/projects/"
        return Response(
            {"user": UserSerializer(user).data, "next": next_path},
            status=status.HTTP_200_OK,
        )


class LogoutView(APIView):
    """End the authenticated session."""

    permission_classes = [IsAuthenticated]

    def post(self, request) -> Response:
        AuthService.logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    """Read the current user and update the user's display name."""

    permission_classes = [IsAuthenticated]

    def get(self, request) -> Response:
        return Response(
            {
                "user": UserSerializer(request.user).data,
                "profile": ProfileSerializer(request.user.profile).data,
            }
        )

    def patch(self, request) -> Response:
        serializer = MeUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = AuthService.update_me(
            request.user,
            serializer.validated_data["full_name"],
        )
        return Response({"user": UserSerializer(user).data})


class ChangePasswordView(APIView):
    """Change a password without invalidating the current session."""

    permission_classes = [IsAuthenticated]

    def post(self, request) -> Response:
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        AuthService.change_password(
            request.user,
            serializer.validated_data["old_password"],
            serializer.validated_data["new_password"],
        )
        update_session_auth_hash(request, request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProfileView(APIView):
    """Read and edit the current user's allowed profile fields."""

    permission_classes = [IsAuthenticated]

    def get(self, request) -> Response:
        return Response(ProfileSerializer(request.user.profile).data)

    def patch(self, request) -> Response:
        serializer = ProfileSerializer(
            request.user.profile,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        profile = AuthService.update_profile(
            request.user,
            **serializer.validated_data,
        )
        return Response(ProfileSerializer(profile).data)
