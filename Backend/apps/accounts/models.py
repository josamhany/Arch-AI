"""Custom user and learner profile models."""

from typing import Any

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models
from django.db.models import Q
from django.db.models.functions import Lower
from django.utils import timezone

from apps.contracts.enums import CompetencyArea, Level, Role
from apps.core.models import BaseModel


class UserManager(BaseUserManager["User"]):
    """Create users with normalized, case-insensitive email identifiers."""

    use_in_migrations = True

    def _create_user(
        self,
        email: str,
        password: str | None,
        **extra_fields: Any,
    ) -> "User":
        if not email or not email.strip():
            raise ValueError("An email address is required.")
        normalized_email = self.normalize_email(email).strip().lower()
        user = self.model(email=normalized_email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_user(
        self,
        email: str,
        password: str | None = None,
        **extra_fields: Any,
    ) -> "User":
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("role", Role.LEARNER.value)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(
        self,
        email: str,
        password: str,
        **extra_fields: Any,
    ) -> "User":
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        if not extra_fields["is_staff"]:
            raise ValueError("A superuser must have is_staff=True.")
        if not extra_fields["is_superuser"]:
            raise ValueError("A superuser must have is_superuser=True.")
        return self._create_user(email, password, **extra_fields)

    def create_instructor(
        self,
        email: str,
        password: str,
        **extra_fields: Any,
    ) -> "User":
        extra_fields["role"] = Role.INSTRUCTOR.value
        return self.create_user(email, password, **extra_fields)

    def get_by_natural_key(self, username: str) -> "User":
        return self.get(email__iexact=username)


class User(AbstractBaseUser, PermissionsMixin, BaseModel):
    """Email-authenticated user with learner or instructor role."""

    email = models.EmailField(max_length=254, unique=True)
    full_name = models.CharField(max_length=150, blank=True, default="")
    role = models.CharField(
        max_length=12,
        choices=[(item.value, item.value.title()) for item in Role],
        default=Role.LEARNER.value,
    )
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        db_table = "users"
        constraints = [
            models.UniqueConstraint(
                Lower("email"),
                name="users_email_lower_uniq",
            ),
            models.CheckConstraint(
                condition=Q(role__in=[item.value for item in Role]),
                name="users_role_check",
            ),
        ]
        indexes = [models.Index(fields=["role"], name="users_role_idx")]

    @property
    def is_learner(self) -> bool:
        """Return whether this account is a learner."""
        return self.role == Role.LEARNER.value

    @property
    def is_instructor(self) -> bool:
        """Return whether this account is an instructor."""
        return self.role == Role.INSTRUCTOR.value

    def get_short_name(self) -> str:
        """Return the preferred short display name."""
        return self.full_name

    def __str__(self) -> str:
        return self.email


class Profile(BaseModel):
    """Learner preferences, onboarding results, and XP cache."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    level = models.CharField(
        max_length=12,
        choices=[(item.value, item.value.title()) for item in Level],
        default=Level.BEGINNER.value,
    )
    goals = models.TextField(blank=True, default="")
    skills_scores = models.JSONField(default=dict)
    onboarding_completed = models.BooleanField(default=False)
    preferred_language = models.CharField(
        max_length=5,
        choices=(("en", "English"), ("ar", "Arabic")),
        default="en",
    )
    bio = models.TextField(blank=True, default="")
    total_xp = models.IntegerField(default=0)
    xp_level = models.IntegerField(default=1)

    class Meta:
        db_table = "profiles"
        constraints = [
            models.CheckConstraint(
                condition=Q(level__in=[item.value for item in Level]),
                name="profiles_level_check",
            ),
            models.CheckConstraint(
                condition=Q(preferred_language__in=["en", "ar"]),
                name="profiles_language_check",
            ),
            models.CheckConstraint(
                condition=Q(total_xp__gte=0),
                name="profiles_total_xp_check",
            ),
            models.CheckConstraint(
                condition=Q(xp_level__gte=1),
                name="profiles_xp_level_check",
            ),
        ]
        indexes = [
            models.Index(
                fields=["onboarding_completed"],
                name="profiles_onboarding_idx",
            )
        ]

    def apply_assessment(
        self,
        scores: dict[str, int],
        level: Level | str,
    ) -> None:
        """Persist validated onboarding scores and mark onboarding complete."""
        valid_areas = {area.value for area in CompetencyArea}
        if any(
            area not in valid_areas or type(score) is not int or not 0 <= score <= 100
            for area, score in scores.items()
        ):
            raise ValueError(
                "Assessment scores must use known areas and 0..100 values."
            )
        level_value = level.value if isinstance(level, Level) else level
        if level_value not in {item.value for item in Level}:
            raise ValueError("Invalid learner level.")
        self.skills_scores = dict(scores)
        self.level = level_value
        self.onboarding_completed = True
        self.save(
            update_fields=[
                "skills_scores",
                "level",
                "onboarding_completed",
                "updated_at",
            ]
        )

    def set_xp(self, total: int, level: int) -> None:
        """Update cached XP values, validating database invariants."""
        if type(total) is not int or total < 0:
            raise ValueError("total XP must be a non-negative integer.")
        if type(level) is not int or level < 1:
            raise ValueError("XP level must be a positive integer.")
        self.total_xp = total
        self.xp_level = level
        self.save(update_fields=["total_xp", "xp_level", "updated_at"])

    def __str__(self) -> str:
        return f"Profile for {self.user.email}"
