"""Workspace pass-through and project-isolation tests."""

import pytest
from django.contrib.auth import get_user_model

# pyrefly: ignore[missing-import]
from rest_framework.test import APIClient

from apps.projects.models import Project, ProjectMember

pytestmark = pytest.mark.django_db


def test_mock_workspace_sends_messages_and_returns_mock_decision():
    user = get_user_model().objects.create_user(
        "workspace@example.test",
        "ArchAI-Secure-Password-42!",
    )
    project = Project.objects.create(
        owner=user,
        title="Workspace project",
        status="active",
    )
    ProjectMember.objects.create(project=project, user=user, role="owner")
    client = APIClient()
    client.force_authenticate(user)
    discovery_url = f"/api/v1/projects/{project.pk}/discovery/start"
    messages_url = f"/api/v1/projects/{project.pk}/mentor/messages"
    idea = "A support tool for small shop owners"
    first_discovery = client.post(
        discovery_url,
        {"idea_text": idea},
        format="json",
    )
    second_discovery = client.post(
        discovery_url,
        {"idea_text": idea},
        format="json",
    )
    confirmed = client.post(f"/api/v1/projects/{project.pk}/brief/confirm")
    first = client.post(
        messages_url,
        {"text": "The project is a support tool"},
        format="json",
    )
    second = client.post(
        messages_url,
        {"text": "It should help shop owners"},
        format="json",
    )

    assert first_discovery.status_code == 200
    assert second_discovery.status_code == 200
    assert confirmed.status_code == 200
    assert first.status_code == 200
    assert second.status_code == 200
    assert second.data["decision"]["status"] == "open"
    assert second.data["user_message"]["role"] == "user"
    stages = client.get(f"/api/v1/projects/{project.pk}/stages")
    assert stages.status_code == 200
    stage_statuses = {stage["key"]: stage["status"] for stage in stages.data["stages"]}
    assert stage_statuses[second.data["decision"]["stage_key"]] == "current"


def test_workspace_hides_nonmember_and_requires_active_project():
    owner = get_user_model().objects.create_user(
        "activeowner@example.test",
        "ArchAI-Secure-Password-42!",
    )
    outsider = get_user_model().objects.create_user(
        "activeoutsider@example.test",
        "ArchAI-Secure-Password-42!",
    )
    project = Project.objects.create(owner=owner, title="Draft project")
    ProjectMember.objects.create(project=project, user=owner, role="owner")
    owner_client = APIClient()
    owner_client.force_authenticate(owner)
    outsider_client = APIClient()
    outsider_client.force_authenticate(outsider)

    inactive = owner_client.get(f"/api/v1/projects/{project.pk}/workspace")
    hidden = outsider_client.get(f"/api/v1/projects/{project.pk}/workspace")

    assert inactive.status_code == 409
    assert inactive.data["error"]["code"] == "project_not_active"
    assert hidden.status_code == 404


def test_workspace_decision_artifact_and_export_calls_are_port_proxies():
    user = get_user_model().objects.create_user(
        "workspaceports@example.test",
        "ArchAI-Secure-Password-42!",
    )
    project = Project.objects.create(owner=user, title="Port project")
    ProjectMember.objects.create(project=project, user=user, role="owner")
    client = APIClient()
    client.force_authenticate(user)
    discovery_url = f"/api/v1/projects/{project.pk}/discovery/start"
    idea = "A support tool for small shop owners"
    client.post(discovery_url, {"idea_text": idea}, format="json")
    client.post(discovery_url, {"idea_text": idea}, format="json")
    assert (
        client.post(f"/api/v1/projects/{project.pk}/brief/confirm").status_code == 200
    )
    messages_url = f"/api/v1/projects/{project.pk}/mentor/messages"
    client.post(messages_url, {"text": "A first detail"}, format="json")
    message = client.post(messages_url, {"text": "A second detail"}, format="json")
    decision_id = message.data["decision"]["id"]
    project_url = f"/api/v1/projects/{project.pk}"

    workspace = client.get(f"{project_url}/workspace")
    history = client.get(f"{project_url}/mentor/messages")
    mode = client.post(
        f"{project_url}/mentor/mode",
        {"mode": "pair"},
        format="json",
    )
    decisions = client.get(f"{project_url}/decisions")
    detail = client.get(f"{project_url}/decisions/{decision_id}")
    rejected = client.post(
        f"{project_url}/decisions/{decision_id}/submit",
        {"option_id": "a", "justification": "short"},
        format="json",
    )
    approved = client.post(
        f"{project_url}/decisions/{decision_id}/submit",
        {
            "option_id": "a",
            "justification": (
                "This option fits the product goals and keeps the first release "
                "focused."
            ),
        },
        format="json",
    )
    repeated = client.post(
        f"{project_url}/decisions/{decision_id}/submit",
        {
            "option_id": "a",
            "justification": (
                "This option fits the product goals and keeps the first release "
                "focused."
            ),
        },
        format="json",
    )
    artifacts = client.get(f"{project_url}/artifacts")

    assert workspace.status_code == 200
    assert workspace.data["mode"] == "learn"
    assert history.status_code == 200
    assert history.data["messages"]
    assert mode.data["mode"] == "pair"
    assert client.get(f"{project_url}/workspace").data["mode"] == "pair"
    assert decisions.data["decisions"][0]["id"] == decision_id
    assert detail.data["status"] == "open"
    assert rejected.status_code == 400
    assert rejected.data["error"]["code"] == "validation_failed"
    assert approved.status_code == 200
    assert approved.data["decision"]["status"] == "approved"
    assert approved.data["stage_map_changed"] is True
    assert repeated.status_code == 409
    assert repeated.data["error"]["code"] == "conflict"
    assert artifacts.status_code == 200
    assert artifacts.data["artifacts"]
    artifact_id = artifacts.data["artifacts"][0]["id"]
    assert "content" not in artifacts.data["artifacts"][0]
    artifact = client.get(f"{project_url}/artifacts/{artifact_id}")
    approved_artifact = client.post(f"{project_url}/artifacts/{artifact_id}/approve")
    assert artifact.status_code == 200
    assert artifact.data["content"]
    assert approved_artifact.status_code == 200
    assert approved_artifact.data["status"] == "approved"

    export = client.post(
        f"{project_url}/exports",
        {"kind": "zip"},
        format="json",
    )
    polled = client.get(f"{project_url}/exports/{export.data['id']}")
    assert export.status_code == 202
    assert export.data["status"] == "ready"
    assert polled.status_code == 200
    assert polled.data["id"] == export.data["id"]
