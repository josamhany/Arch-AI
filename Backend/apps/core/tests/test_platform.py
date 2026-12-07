"""Platform health and API schema tests."""

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db


def test_health_reports_database_and_selected_backends():
    response = APIClient().get("/api/v1/health")

    assert response.status_code == 200
    assert response.data == {
        "status": "ok",
        "db": "ok",
        "contract_version": "1.0.0",
        "commit": "unknown",
        "backends": {
            "mentor": "mock",
            "knowledge": "mock",
            "engineering": "mock",
        },
    }


def test_openapi_and_swagger_are_available_only_to_staff_in_test_settings():
    anonymous = APIClient()
    assert anonymous.get("/api/v1/schema/").status_code in {401, 403}
    assert anonymous.get("/api/v1/docs/").status_code in {401, 403}

    staff = get_user_model().objects.create_user(
        "schema-staff@example.test",
        "ArchAI-Secure-Password-42!",
    )
    staff.is_staff = True
    staff.save(update_fields=["is_staff"])
    client = APIClient()
    client.force_authenticate(staff)

    schema = client.get("/api/v1/schema/")
    docs = client.get("/api/v1/docs/")

    assert schema.status_code == 200
    assert "/api/v1/projects" in schema.data["paths"]
    assert docs.status_code == 200


def test_onboarding_gate_redirects_incomplete_learner_only_on_project_pages():
    learner = get_user_model().objects.create_user(
        "gate-learner@example.test",
        "ArchAI-Secure-Password-42!",
    )
    client = Client()
    client.force_login(learner)

    guarded = client.get("/projects/")
    onboarding = client.get("/onboarding/")

    assert guarded.status_code == 302
    assert guarded["Location"] == "/onboarding/"
    assert onboarding.status_code == 200
