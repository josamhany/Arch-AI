"""Business logic for account registration, authentication, and profiles."""

from django.contrib.auth import authenticate, login
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction

from apps.contracts.enums import Role
from apps.core.exceptions import (
    AccountDisabled,
    Conflict,
    InvalidCredentials,
    ValidationFailed,
)

from .models import Profile, User

REGISTERED_EMAIL_MESSAGE = "Email is already registered."
INVALID_CREDENTIALS_MESSAGE = "Email or password is incorrect."


class AuthService:
    """Implement session-based user and profile operations."""

    @staticmethod
    def register(email: str, password: str, full_name: str) -> User:
        """Validate and create a learner account and its profile."""
        normalized_email = email.strip().lower()
        candidate = User(email=normalized_email, full_name=full_name)
        try:
            validate_password(password, user=candidate)
        except DjangoValidationError as exc:
            raise ValidationFailed(
                "One or more fields are invalid.",
                {"password": exc.messages},
            ) from exc

        try:
            with transaction.atomic():
                return User.objects.create_user(
                    email=normalized_email,
                    password=password,
                    full_name=full_name.strip(),
                    role=Role.LEARNER.value,
                )
        except IntegrityError as exc:
            if User.objects.filter(email__iexact=normalized_email).exists():
                raise Conflict(
                    REGISTERED_EMAIL_MESSAGE,
                    {"email": [REGISTERED_EMAIL_MESSAGE]},
                ) from exc
            raise

    @staticmethod
    def login(request, email: str, password: str) -> User:
        """Authenticate an email/password pair and establish a session."""
        normalized_email = email.strip().lower()
        user = authenticate(
            request,
            username=normalized_email,
            password=password,
        )
        if user is None:
            candidate = User.objects.filter(email__iexact=normalized_email).first()
            if candidate is not None and candidate.check_password(password):
                if not candidate.is_active:
                    raise AccountDisabled("This account is disabled.")
            raise InvalidCredentials(INVALID_CREDENTIALS_MESSAGE)
        login(request, user)
        return user

    @staticmethod
    def logout(request) -> None:
        """Clear the current Django session."""
        from django.contrib.auth import logout

        logout(request)

    @staticmethod
    def change_password(user: User, old_password: str, new_password: str) -> None:
        """Change a user's password after verifying the current password."""
        if not user.check_password(old_password):
            raise ValidationFailed(
                "One or more fields are invalid.",
                {"old_password": ["The current password is incorrect."]},
            )
        try:
            validate_password(new_password, user=user)
        except DjangoValidationError as exc:
            raise ValidationFailed(
                "One or more fields are invalid.",
                {"new_password": exc.messages},
            ) from exc
        user.set_password(new_password)
        user.save(update_fields=["password"])

    @staticmethod
    def update_me(user: User, full_name: str) -> User:
        """Update only a user's display name."""
        user.full_name = full_name.strip()
        user.save(update_fields=["full_name"])
        return user

    @staticmethod
    def update_profile(user: User, **fields) -> Profile:
        """Update the public profile fields allowed by E-09."""
        allowed_fields = {"goals", "bio", "preferred_language"}
        unexpected = set(fields) - allowed_fields
        if unexpected:
            raise ValidationFailed(
                "One or more fields are invalid.",
                {key: ["This field may not be changed."] for key in unexpected},
            )
        language = fields.get("preferred_language")
        if language is not None and language not in {"en", "ar"}:
            raise ValidationFailed(
                "One or more fields are invalid.",
                {"preferred_language": ["Select a valid choice."]},
            )
        profile = user.profile
        for field, value in fields.items():
            setattr(profile, field, value)
        if fields:
            profile.save(update_fields=[*fields, "updated_at"])
        return profile
