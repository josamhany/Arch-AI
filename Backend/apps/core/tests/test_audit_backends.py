"""Read-only backend and provenance audit command tests."""

from io import StringIO

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import override_settings

from apps.contracts.enums import ArtifactFormat, ArtifactType
from apps.engineering.models import ArtifactRecord
from apps.projects.models import Project

pytestmark = pytest.mark.django_db


def test_audit_reports_mock_ports_in_test_settings():
    output = StringIO()

    call_command("audit_backends", stdout=output)

    report = output.getvalue()
    assert "mentor: apps.contracts.mocks.mentor.MockMentor" in report
    assert "knowledge: apps.contracts.mocks.knowledge.MockKnowledge" in report
    assert "engineering: apps.contracts.mocks.engineering.MockEngineering" in report


def test_audit_reports_real_port_classes():
    output = StringIO()
    with override_settings(
        SERVICE_BACKENDS={
            "mentor": "real",
            "knowledge": "real",
            "engineering": "real",
        }
    ):
        call_command("audit_backends", stdout=output)

    report = output.getvalue()
    assert "mentor: apps.orchestration.services.MentorService" in report
    assert "knowledge: apps.intelligence.services.KnowledgeService" in report
    assert "engineering: apps.engineering.services.EngineeringService" in report


def test_audit_reports_recorded_artifact_provider_and_clean_verdict():
    owner = get_user_model().objects.create_user(
        "audit-artifact@example.test",
        "ArchAI-Secure-Password-42!",
    )
    project = Project.objects.create(
        owner=owner,
        title="Audit project",
        idea_text="Project-specific idea",
        brief={"problem": "A unique audit problem."},
        status="active",
        brief_confirmed=True,
    )
    ArtifactRecord.objects.create(
        project=project,
        artifact_type=ArtifactType.REQUIREMENTS_DOC.value,
        title="Requirements",
        version=1,
        status="draft",
        format=ArtifactFormat.MARKDOWN.value,
        content="# Project-specific requirements",
        generation_provider=(
            "apps.engineering.providers.GeminiArtifactGenerationProvider"
        ),
    )
    output = StringIO()

    call_command("audit_backends", stdout=output)

    report = output.getvalue()
    assert "origin=provider=apps.engineering.providers." in report
    assert (
        "artifact provenance verdict: fixture_signatures=0 static_templates=0 "
        "offline_seed=0 recorded_providers=1 unknown=0; "
        "no fixture or static-template signature detected"
    ) in report


def test_check_backends_rejects_mocks_under_test_settings():
    with pytest.raises(CommandError, match="Mock backends"):
        call_command("check_backends")


def test_check_backends_requires_key_and_resolves_real_classes(monkeypatch):
    real_backends = {
        "mentor": "real",
        "knowledge": "real",
        "engineering": "real",
    }
    with override_settings(SERVICE_BACKENDS=real_backends):
        monkeypatch.setenv("GEMINI_API_KEY", "")
        with pytest.raises(CommandError, match="GEMINI_API_KEY"):
            call_command("check_backends")

        monkeypatch.setenv("GEMINI_API_KEY", "test-only")
        output = StringIO()
        call_command("check_backends", stdout=output)

    report = output.getvalue()
    assert "mentor: apps.orchestration.services.MentorService" in report
    assert "knowledge: apps.intelligence.services.KnowledgeService" in report
    assert "engineering: apps.engineering.services.EngineeringService" in report
