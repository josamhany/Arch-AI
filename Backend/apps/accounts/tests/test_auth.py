"""Authentication and session endpoint tests."""

import pytest
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import Client
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

User = get_user_model()
REGISTER_URL = "/api/v1/auth/register"
LOGIN_URL = "/api/v1/auth/login"
ME_URL = "/api/v1/auth/me"


def register_payload(**overrides) -> dict[str, str]:
    payload = {
        "email": "learner@example.test",
        "password": "ArchAI-Secure-Password-42!",
        "password_confirm": "ArchAI-Secure-Password-42!",
        "full_name": "Test Learner",
    }
    payload.update(overrides)
    return payload


def test_register_creates_learner_profile_and_session() -> None:
    client = APIClient()
    response = client.post(
        REGISTER_URL,
        register_payload(email="LEARNER@Example.test", role="instructor"),
        format="json",
        HTTP_X_REQUEST_ID="registration-test",
    )

    assert response.status_code == 201
    assert response["X-Request-ID"] == "registration-test"
    user = User.objects.get(email="learner@example.test")
    assert user.role == "learner"
    assert user.profile.onboarding_completed is False
    assert response.data["user"]["email"] == user.email
    assert "password" not in response.data["user"]
    assert client.get(ME_URL).status_code == 200


def test_registration_is_case_insensitive_and_password_validated() -> None:
    client = APIClient()
    client.post(REGISTER_URL, register_payload(), format="json")
    duplicate = client.post(
        REGISTER_URL,
        register_payload(
            email="LEARNER@EXAMPLE.TEST",
            full_name="Someone Else",
        ),
        format="json",
    )
    invalid_password = client.post(
        REGISTER_URL,
        register_payload(
            email="other@example.test",
            password="123",
            password_confirm="123",
        ),
        format="json",
    )

    assert duplicate.status_code == 409
    assert duplicate.data["error"]["code"] == "conflict"
    assert duplicate.data["error"]["message"] == "Email is already registered."
    assert invalid_password.status_code == 400
    assert "password" in invalid_password.data["error"]["details"]
    assert User.objects.filter(email="other@example.test").exists() is False


def test_register_rejects_mismatched_passwords() -> None:
    response = APIClient().post(
        REGISTER_URL,
        register_payload(password_confirm="different"),
        format="json",
    )

    assert response.status_code == 400
    assert response.data["error"]["details"]["password_confirm"] == [
        "Passwords do not match."
    ]


def test_login_next_paths_and_equal_invalid_credentials_responses() -> None:
    learner = User.objects.create_user(
        "learner@example.test",
        "ArchAI-Secure-Password-42!",
        full_name="Test Learner",
    )
    client = APIClient()
    login_response = client.post(
        LOGIN_URL,
        {"email": "LEARNER@EXAMPLE.TEST", "password": "ArchAI-Secure-Password-42!"},
        format="json",
    )
    assert login_response.status_code == 200
    assert login_response.data["next"] == "/onboarding/"

    learner.profile.onboarding_completed = True
    learner.profile.save(update_fields=["onboarding_completed"])
    projects_response = APIClient().post(
        LOGIN_URL,
        {"email": learner.email, "password": "ArchAI-Secure-Password-42!"},
        format="json",
    )
    assert projects_response.status_code == 200
    assert projects_response.data["next"] == "/projects/"

    instructor = User.objects.create_instructor(
        "instructor@example.test",
        "ArchAI-Secure-Password-42!",
        full_name="Test Instructor",
    )
    instructor_response = APIClient().post(
        LOGIN_URL,
        {"email": instructor.email, "password": "ArchAI-Secure-Password-42!"},
        format="json",
    )
    assert instructor_response.status_code == 200
    assert instructor_response.data["next"] == "/instructor/"

    unknown = APIClient().post(
        LOGIN_URL,
        {"email": "unknown@example.test", "password": "Wrong-password-42!"},
        format="json",
    )
    wrong = APIClient().post(
        LOGIN_URL,
        {"email": learner.email, "password": "Wrong-password-42!"},
        format="json",
    )
    assert unknown.status_code == wrong.status_code == 401
    assert (
        unknown.data["error"]["code"]
        == wrong.data["error"]["code"]
        == ("invalid_credentials")
    )
    assert unknown.data["error"]["message"] == wrong.data["error"]["message"]


def test_disabled_account_has_distinct_response_only_for_correct_password() -> None:
    User.objects.create_user(
        "disabled@example.test",
        "ArchAI-Secure-Password-42!",
        full_name="Disabled User",
        is_active=False,
    )
    correct = APIClient().post(
        LOGIN_URL,
        {"email": "disabled@example.test", "password": "ArchAI-Secure-Password-42!"},
        format="json",
    )
    incorrect = APIClient().post(
        LOGIN_URL,
        {"email": "disabled@example.test", "password": "Wrong-password-42!"},
        format="json",
    )

    assert correct.status_code == 403
    assert correct.data["error"]["code"] == "account_disabled"
    assert incorrect.status_code == 401
    assert incorrect.data["error"]["code"] == "invalid_credentials"


def test_logout_clears_session_and_unauthenticated_calls_return_401() -> None:
    user = User.objects.create_user(
        "session@example.test",
        "ArchAI-Secure-Password-42!",
        full_name="Session User",
    )
    client = APIClient()
    client.force_login(user)

    before_logout = client.get(ME_URL)
    logout_response = client.post("/api/v1/auth/logout", {}, format="json")
    after_logout = client.get(ME_URL)

    assert before_logout.status_code == 200
    assert logout_response.status_code == 204
    assert after_logout.status_code == 401
    assert after_logout.data["error"]["code"] == "not_authenticated"


def test_login_is_throttled_by_ip_and_email() -> None:
    cache.clear()
    payload = {"email": "limit@example.test", "password": "Wrong-password-42!"}
    client = APIClient()
    responses = [client.post(LOGIN_URL, payload, format="json") for _ in range(5)]
    blocked = client.post(LOGIN_URL, payload, format="json")
    assert all(response.status_code == 401 for response in responses)
    assert blocked.status_code == 429
    assert blocked.data["error"]["code"] == "throttled"
    assert "Retry-After" in blocked

    cache.clear()
    for index in range(5):
        response = APIClient().post(
            LOGIN_URL,
            payload,
            format="json",
            REMOTE_ADDR=f"192.0.2.{index + 1}",
        )
        assert response.status_code == 401
    email_blocked = APIClient().post(
        LOGIN_URL,
        payload,
        format="json",
        REMOTE_ADDR="198.51.100.1",
    )
    assert email_blocked.status_code == 429


def test_registration_is_throttled_by_ip() -> None:
    cache.clear()
    client = APIClient()
    for index in range(10):
        response = client.post(
            REGISTER_URL,
            register_payload(
                email=f"learner{index}@example.test",
            ),
            format="json",
        )
        assert response.status_code == 201
    blocked = client.post(
        REGISTER_URL,
        register_payload(email="learner10@example.test"),
        format="json",
    )

    assert blocked.status_code == 429
    assert blocked.data["error"]["code"] == "throttled"


def test_csrf_cookie_is_set_and_missing_token_is_rejected() -> None:
    client = Client(enforce_csrf_checks=True)
    csrf_response = client.get("/api/v1/auth/csrf")
    assert csrf_response.status_code == 200
    csrf_token = csrf_response.cookies["csrftoken"].value

    denied = client.post(
        REGISTER_URL,
        register_payload(),
        content_type="application/json",
    )
    allowed = client.post(
        REGISTER_URL,
        register_payload(),
        content_type="application/json",
        HTTP_X_CSRFTOKEN=csrf_token,
    )

    assert denied.status_code == 403
    assert denied.json()["error"]["code"] == "csrf_failed"
    assert allowed.status_code == 201


def test_change_password_keeps_session_valid() -> None:
    client = APIClient()
    client.post(REGISTER_URL, register_payload(), format="json")
    changed = client.post(
        "/api/v1/auth/change-password",
        {
            "old_password": "ArchAI-Secure-Password-42!",
            "new_password": "Changed-Password-73!Secure",
        },
        format="json",
    )

    assert changed.status_code == 204
    assert client.get(ME_URL).status_code == 200
    assert User.objects.get(email="learner@example.test").check_password(
        "Changed-Password-73!Secure"
    )
    weak = client.post(
        "/api/v1/auth/change-password",
        {"old_password": "wrong", "new_password": "123"},
        format="json",
    )
    assert weak.status_code == 400
