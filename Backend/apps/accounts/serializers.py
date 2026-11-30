"""Strict request and response serializers for account endpoints."""

from collections.abc import Mapping

from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from .models import Profile, User


class StrictFieldsMixin:
    """Reject undeclared request keys instead of silently ignoring them."""

    def to_internal_value(self, data):
        if isinstance(data, Mapping):
            unknown = set(data) - set(self.fields)
            if unknown:
                raise ValidationError(
                    {key: ["Unknown field."] for key in sorted(unknown)}
                )
            readonly = {
                key for key in data if key in self.fields and self.fields[key].read_only
            }
            if readonly:
                raise ValidationError(
                    {key: ["This field is read-only."] for key in sorted(readonly)}
                )
        return super().to_internal_value(data)


class StrictSerializer(StrictFieldsMixin, serializers.Serializer):
    """Serializer base with strict input key validation."""


class RegisterSerializer(StrictSerializer):
    """Validate the public registration payload."""

    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    password_confirm = serializers.CharField(write_only=True, trim_whitespace=False)
    full_name = serializers.CharField(max_length=150, allow_blank=False)
    role = serializers.JSONField(write_only=True, required=False)

    def validate_email(self, value: str) -> str:
        return value.strip().lower()

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise ValidationError({"password_confirm": ["Passwords do not match."]})
        return attrs


class LoginSerializer(StrictSerializer):
    """Validate an email/password login payload."""

    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate_email(self, value: str) -> str:
        return value.strip().lower()


class ChangePasswordSerializer(StrictSerializer):
    """Validate the current and replacement passwords."""

    old_password = serializers.CharField(write_only=True, trim_whitespace=False)
    new_password = serializers.CharField(write_only=True, trim_whitespace=False)


class MeUpdateSerializer(StrictSerializer):
    """Allow only the display name to be edited through /auth/me."""

    full_name = serializers.CharField(max_length=150, allow_blank=False)


class UserSerializer(serializers.ModelSerializer):
    """Expose the safe, shared user response shape."""

    onboarding_completed = serializers.BooleanField(
        source="profile.onboarding_completed",
        read_only=True,
    )
    total_xp = serializers.IntegerField(source="profile.total_xp", read_only=True)
    xp_level = serializers.IntegerField(source="profile.xp_level", read_only=True)

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "full_name",
            "role",
            "onboarding_completed",
            "total_xp",
            "xp_level",
            "date_joined",
        )
        read_only_fields = fields


class ProfileSerializer(StrictFieldsMixin, serializers.ModelSerializer):
    """Expose profile data while keeping assessment and XP fields read-only."""

    class Meta:
        model = Profile
        fields = (
            "level",
            "goals",
            "skills_scores",
            "onboarding_completed",
            "preferred_language",
            "bio",
            "total_xp",
            "xp_level",
        )
        read_only_fields = (
            "level",
            "skills_scores",
            "onboarding_completed",
            "total_xp",
            "xp_level",
        )
