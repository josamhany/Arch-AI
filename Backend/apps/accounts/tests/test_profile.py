"""Profile endpoint and admin tests."""

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

User = get_user_model()
REGISTER_URL = "/api/v1/auth/register"


def test_profile_get_and_patch_only_allow_editable_fields() -> None:
    client = APIClient()
    payload = {
        "email": "profile@example.test",
        "password": "ArchAI-Secure-Password-42!",
        "password_confirm": "ArchAI-Secure-Password-42!",
        "full_name": "Profile User",
    }
    client.post(REGISTER_URL, payload, format="json")

    profile = client.get("/api/v1/profile")
    updated = client.patch(
        "/api/v1/profile",
        {
            "goals": "Build an AI support bot",
            "bio": "Learning Django.",
            "preferred_language": "ar",
        },
        format="json",
    )
    readonly = client.patch(
        "/api/v1/profile",
        {"total_xp": 999},
        format="json",
    )
    unknown = client.patch(
        "/api/v1/profile",
        {"role": "instructor"},
        format="json",
    )

    assert profile.status_code == 200
    assert set(profile.data) == {
        "level",
        "goals",
        "skills_scores",
        "onboarding_completed",
        "preferred_language",
        "bio",
        "total_xp",
        "xp_level",
    }
    assert updated.status_code == 200
    assert updated.data["goals"] == "Build an AI support bot"
    assert updated.data["preferred_language"] == "ar"
    assert readonly.status_code == 400
    assert "total_xp" in readonly.data["error"]["details"]
    assert unknown.status_code == 400
    assert User.objects.get(email="profile@example.test").role == "learner"


def test_me_patch_edits_only_full_name() -> None:
    client = APIClient()
    client.post(
        REGISTER_URL,
        {
            "email": "me@example.test",
            "password": "ArchAI-Secure-Password-42!",
            "password_confirm": "ArchAI-Secure-Password-42!",
            "full_name": "Before Name",
        },
        format="json",
    )
    changed = client.patch(
        "/api/v1/auth/me",
        {"full_name": "After Name"},
        format="json",
    )
    forbidden = client.patch(
        "/api/v1/auth/me",
        {"role": "instructor"},
        format="json",
    )

    assert changed.status_code == 200
    assert changed.data["user"]["full_name"] == "After Name"
    assert forbidden.status_code == 400
    assert User.objects.get(email="me@example.test").role == "learner"


def test_django_admin_is_available_to_a_superuser() -> None:
    admin_user = User.objects.create_superuser(
        "admin@example.test",
        "ArchAI-Admin-Password-42!",
        full_name="Admin User",
    )
    client = Client()
    client.force_login(admin_user)

    assert client.get("/admin/").status_code == 200
    assert client.get("/admin/accounts/user/").status_code == 200
    assert client.get("/admin/accounts/user/add/").status_code == 200
