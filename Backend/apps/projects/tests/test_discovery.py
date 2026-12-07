"""Discovery gateway and brief tests."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.contracts.dtos import DiscoveryResultDTO
from apps.projects.models import Project, ProjectFile, ProjectMember
from apps.projects.services import DiscoveryService

pytestmark = pytest.mark.django_db


def test_discovery_uses_mock_questions_then_stores_mock_brief():
    user = get_user_model().objects.create_user(
        "discovery@example.test",
        "ArchAI-Secure-Password-42!",
    )
    project = Project.objects.create(owner=user, title="Discovery project")
    ProjectMember.objects.create(project=project, user=user, role="owner")
    client = APIClient()
    client.force_authenticate(user)
    payload = {"idea_text": "A support bot for independent shop owners"}

    questions = client.post(
        f"/api/v1/projects/{project.pk}/discovery/start",
        payload,
        format="json",
    )
    brief = client.post(
        f"/api/v1/projects/{project.pk}/discovery/start",
        payload,
        format="json",
    )

    assert questions.status_code == 200
    assert questions.data["status"] == "questions"
    assert len(questions.data["questions"]) == 3
    assert brief.data["status"] == "brief_ready"
    assert brief.data["brief"]["problem"] == payload["idea_text"]
    project.refresh_from_db()
    assert project.status == "discovery"


def test_discovery_forwards_stored_extracted_file_text(monkeypatch):
    user = get_user_model().objects.create_user(
        "extracted-discovery@example.test",
        "ArchAI-Secure-Password-42!",
    )
    project = Project.objects.create(owner=user, title="Extracted discovery")
    file = ProjectFile.objects.create(
        project=project,
        uploaded_by=user,
        original_name="proposal.txt",
        file="projects/proposal.txt",
        mime_type="text/plain",
        size_bytes=32,
        sha256="a" * 64,
        extracted_text="The stored extracted proposal.",
        extraction_status="ok",
    )

    class CapturingMentor:
        received_files = None

        def start_discovery(self, user_id, project_id, idea_text, files):
            self.received_files = files
            return DiscoveryResultDTO(
                "questions",
                ["What is the first goal?"],
                None,
                None,
            )

    mentor = CapturingMentor()
    monkeypatch.setattr(
        "apps.projects.services.registry.mentor",
        lambda: mentor,
    )

    DiscoveryService.start(
        project,
        user,
        "A project idea",
        [str(file.pk)],
    )

    assert mentor.received_files[0].text == "The stored extracted proposal."


def test_brief_confirmation_activates_project_and_rejects_repeat():
    user = get_user_model().objects.create_user(
        "brief@example.test",
        "ArchAI-Secure-Password-42!",
    )
    project = Project.objects.create(
        owner=user,
        title="Brief project",
        brief={"problem": "A problem", "scope": ["A first feature"]},
    )
    ProjectMember.objects.create(project=project, user=user, role="owner")
    client = APIClient()
    client.force_authenticate(user)

    confirmed = client.post(f"/api/v1/projects/{project.pk}/brief/confirm")
    repeated = client.post(f"/api/v1/projects/{project.pk}/brief/confirm")

    assert confirmed.status_code == 200
    project.refresh_from_db()
    assert project.status == "active"
    assert project.brief_confirmed is True
    assert repeated.status_code == 409
