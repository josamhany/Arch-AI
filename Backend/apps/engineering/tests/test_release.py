"""Verified release-record adapter and management command tests."""

import io
import json
from uuid import uuid4

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.utils import timezone

from apps.contracts.dtos import DecisionDTO
from apps.contracts.enums import DecisionStatus, StageKey
from apps.contracts.ports import PortUnavailable
from apps.engineering.management.commands.verify_release import Command
from apps.engineering.models import ReleaseRecord
from apps.engineering.services import EngineeringService
from apps.projects.models import Project

pytestmark = pytest.mark.django_db

COMMIT = "a" * 40


def project():
    owner = get_user_model().objects.create_user(
        f"release-{uuid4()}@example.test",
        "Release-Secure-Password-42!",
    )
    return Project.objects.create(owner=owner, title="Release project")


class ApprovedDevOpsMentor:
    def __init__(self, decision):
        self.decision = decision
        now = timezone.now()
        self.final_review = DecisionDTO(
            id=uuid4(),
            project_id=decision.project_id,
            stage_key=StageKey.FINAL_REVIEW,
            question="Is the verified release ready?",
            options=[],
            status=DecisionStatus.OPEN,
            selected_option_id=None,
            justification="",
            feedback="",
            attempts=0,
            created_at=now,
            decided_at=None,
        )

    def list_decisions(self, project_id, stage_key):
        assert stage_key == StageKey.DEVOPS
        return [self.decision]

    def open_final_review(self, project_id):
        return self.final_review


def approved_decision(project_id):
    return DecisionDTO(
        id=uuid4(),
        project_id=project_id,
        stage_key=StageKey.DEVOPS,
        question="Which deployment?",
        options=[],
        status=DecisionStatus.APPROVED,
        selected_option_id="managed",
        justification="Use a managed service.",
        feedback="Approved",
        attempts=1,
        created_at=timezone.now(),
        decided_at=timezone.now(),
    )


def test_missing_or_mismatched_release_evidence_is_unavailable():
    item = project()
    decision_id = uuid4()
    service = EngineeringService()

    with pytest.raises(PortUnavailable, match="No verified release record"):
        service.verified_release(item.pk, decision_id)

    ReleaseRecord.objects.create(
        project=item,
        devops_decision_id=decision_id,
        deployment_ref="https://example.test/health",
        verification_ref="HTTP 200",
        commit_sha=COMMIT,
        verified_at=timezone.now(),
    )
    with pytest.raises(PortUnavailable, match="No verified release record"):
        service.verified_release(item.pk, uuid4())
    with pytest.raises(PortUnavailable, match="No verified release record"):
        service.verified_release(uuid4(), decision_id)


def test_verify_release_requires_matching_health_and_records_evidence(monkeypatch):
    item = project()
    decision = approved_decision(item.pk)
    mentor = ApprovedDevOpsMentor(decision)
    monkeypatch.setattr(
        "apps.contracts.registry.registry.mentor",
        lambda: mentor,
    )

    class Response:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

        def read(self, size):
            return json.dumps({"status": "ok", "commit": COMMIT}).encode()

    requests = []

    def fake_urlopen(request, timeout):
        requests.append((request, timeout))
        return Response()

    monkeypatch.setattr(
        "apps.engineering.management.commands.verify_release.urlopen",
        fake_urlopen,
    )
    url = "https://example.test/api/v1/health"

    call_command(
        "verify_release",
        "--project",
        str(item.pk),
        "--url",
        url,
        "--commit",
        COMMIT,
        stdout=io.StringIO(),
    )

    call_command(
        "verify_release",
        "--project",
        str(item.pk),
        "--url",
        url,
        "--commit",
        COMMIT,
        stdout=io.StringIO(),
    )

    assert len(requests) == 2
    assert requests[0][0].full_url == url
    assert requests[0][1] == 10
    evidence = EngineeringService().verified_release(item.pk, decision.id)
    assert evidence.project_id == item.pk
    assert evidence.devops_decision_id == decision.id
    assert evidence.deployment_ref == url
    assert f"commit {COMMIT}" in evidence.verification_ref
    assert ReleaseRecord.objects.count() == 1


def test_verify_release_rejects_mismatched_health_commit(monkeypatch):
    item = project()
    decision = approved_decision(item.pk)
    mentor = ApprovedDevOpsMentor(decision)
    monkeypatch.setattr(
        "apps.contracts.registry.registry.mentor",
        lambda: mentor,
    )
    monkeypatch.setattr(
        Command,
        "_fetch_health",
        staticmethod(lambda url: {"status": "ok", "commit": "b" * 40}),
    )

    with pytest.raises(CommandError, match="commit mismatch"):
        call_command(
            "verify_release",
            "--project",
            str(item.pk),
            "--url",
            "https://example.test/health",
            "--commit",
            COMMIT,
        )
    assert not ReleaseRecord.objects.exists()
