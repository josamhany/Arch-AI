"""Project and membership API tests."""

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from rest_framework.test import APIClient

from apps.projects.models import Project, ProjectMember

pytestmark = pytest.mark.django_db


def test_project_create_list_and_nonmember_isolation():
    user_model = get_user_model()
    owner = user_model.objects.create_user(
        "owner@example.test",
        "ArchAI-Secure-Password-42!",
    )
    owner.profile.onboarding_completed = True
    owner.profile.save(update_fields=["onboarding_completed"])
    outsider = user_model.objects.create_user(
        "outsider@example.test",
        "ArchAI-Secure-Password-42!",
    )
    client = APIClient()
    client.force_authenticate(owner)

    created = client.post(
        "/api/v1/projects",
        {"title": "Support Bot", "idea_text": "Help customers"},
        format="json",
    )
    assert created.status_code == 201
    project_id = created.data["id"]
    project = Project.objects.get(pk=project_id)
    assert project.owner_id == owner.pk
    assert ProjectMember.objects.get(project=project, user=owner).role == "owner"
    assert client.get("/api/v1/projects").data["results"][0]["id"] == project_id

    other_client = APIClient()
    other_client.force_authenticate(outsider)
    assert other_client.get(f"/api/v1/projects/{project_id}").status_code == 404


def test_registered_member_can_be_added_and_removed_by_owner():
    user_model = get_user_model()
    owner = user_model.objects.create_user(
        "owner2@example.test",
        "ArchAI-Secure-Password-42!",
    )
    owner.profile.onboarding_completed = True
    owner.profile.save(update_fields=["onboarding_completed"])
    collaborator = user_model.objects.create_user(
        "collaborator@example.test",
        "ArchAI-Secure-Password-42!",
    )
    client = APIClient()
    client.force_authenticate(owner)
    response = client.post(
        "/api/v1/projects",
        {"title": "Support Bot"},
        format="json",
    )
    project_id = response.data["id"]

    added = client.post(
        f"/api/v1/projects/{project_id}/members",
        {"email": collaborator.email, "role": "collaborator"},
        format="json",
    )
    assert added.status_code == 201
    assert added.data["user"]["id"] == str(collaborator.pk)
    removed = client.delete(f"/api/v1/projects/{project_id}/members/{collaborator.pk}")
    assert removed.status_code == 204


def test_projects_page_exposes_accessible_owner_member_management():
    owner = get_user_model().objects.create_user(
        "members-page@example.test",
        "ArchAI-Secure-Password-42!",
    )
    owner.profile.onboarding_completed = True
    owner.profile.save(update_fields=["onboarding_completed"])
    client = Client()
    client.force_login(owner)

    response = client.get("/projects/")

    assert response.status_code == 200
    assert (
        b"Project owners can add or remove collaborators and reviewers"
        in response.content
    )
    assert b"data-projects-list" in response.content
    assert b"js/pages/projects.js" in response.content
