"""Django admin configuration for users and profiles."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.contrib.auth.forms import UserChangeForm as DjangoUserChangeForm
from django.contrib.auth.forms import UserCreationForm as DjangoUserCreationForm

from .models import Profile, User


class UserCreationForm(DjangoUserCreationForm):
    """Admin form for creating email-based users."""

    class Meta(DjangoUserCreationForm.Meta):
        model = User
        fields = ("email", "full_name", "role")


class UserChangeForm(DjangoUserChangeForm):
    """Admin form for editing email-based users."""

    class Meta(DjangoUserChangeForm.Meta):
        model = User
        fields = "__all__"


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    """Manage custom users without username fields."""

    add_form = UserCreationForm
    form = UserChangeForm
    ordering = ("email",)
    list_display = ("email", "full_name", "role", "is_active", "is_staff")
    list_filter = ("role", "is_active", "is_staff")
    search_fields = ("email", "full_name")
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal information", {"fields": ("full_name", "role")}),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "full_name", "role", "password1", "password2"),
            },
        ),
    )
    filter_horizontal = ("groups", "user_permissions")
    readonly_fields = ("date_joined", "last_login")


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    """Inspect profile, onboarding, and XP state."""

    list_display = ("user", "level", "onboarding_completed", "total_xp", "xp_level")
    list_filter = ("level", "onboarding_completed", "preferred_language")
    search_fields = ("user__email", "user__full_name")
    readonly_fields = ("created_at", "updated_at")
