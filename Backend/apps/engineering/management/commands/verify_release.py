"""Verify a deployed health endpoint and record release evidence."""

import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from uuid import UUID

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.contracts.enums import DecisionStatus, StageKey
from apps.contracts.registry import registry
from apps.core.exceptions import DomainError
from apps.engineering.models import ReleaseRecord


class Command(BaseCommand):
    help = "Verify health and commit SHA, then persist DevOps release evidence."

    def add_arguments(self, parser) -> None:
        parser.add_argument("--project", required=True, type=UUID)
        parser.add_argument("--url", required=True)
        parser.add_argument("--commit", required=True)

    def handle(self, *args, **options) -> None:
        project_id = options["project"]
        health_url = options["url"]
        commit_sha = options["commit"].strip().lower()
        parsed_url = urlparse(health_url)
        if (
            parsed_url.scheme not in {"http", "https"}
            or not parsed_url.hostname
            or parsed_url.username
            or parsed_url.password
            or parsed_url.query
            or parsed_url.fragment
        ):
            raise CommandError(
                "--url must be an HTTP(S) health URL without credentials, "
                "query parameters, or a fragment."
            )
        if not re.fullmatch(r"[0-9a-f]{7,64}", commit_sha):
            raise CommandError("--commit must be a hexadecimal Git SHA.")

        payload = self._fetch_health(health_url)
        actual_commit = payload.get("commit")
        if payload.get("status") != "ok":
            raise CommandError("The health endpoint did not report status=ok.")
        if not isinstance(actual_commit, str) or actual_commit.lower() != commit_sha:
            raise CommandError(
                f"Health commit mismatch: expected {commit_sha}, got "
                f"{actual_commit!r}."
            )

        try:
            decisions = registry.mentor().list_decisions(
                project_id,
                StageKey.DEVOPS,
            )
        except DomainError as exc:
            raise CommandError(f"Could not load the DevOps decision: {exc}") from exc
        approved = [
            decision
            for decision in decisions
            if decision.status == DecisionStatus.APPROVED
        ]
        if len(approved) != 1:
            raise CommandError(
                "Exactly one approved DevOps decision is required to verify release."
            )
        decision = approved[0]
        verification_ref = (
            f"GET {health_url} returned HTTP 200 with commit {commit_sha}."
        )
        record, created = ReleaseRecord.objects.get_or_create(
            project_id=project_id,
            devops_decision_id=decision.id,
            defaults={
                "deployment_ref": health_url,
                "verification_ref": verification_ref,
                "commit_sha": commit_sha,
                "verified_at": timezone.now(),
            },
        )
        if not created and (
            record.deployment_ref != health_url
            or record.commit_sha != commit_sha
            or record.verification_ref != verification_ref
        ):
            raise CommandError(
                "A different release verification is already recorded for this "
                "DevOps decision."
            )
        try:
            final_review = registry.mentor().open_final_review(project_id)
        except DomainError as exc:
            raise CommandError(
                f"Release verified, but Final Review could not be opened: {exc}"
            ) from exc
        self.stdout.write(
            self.style.SUCCESS(
                f"Verified release for project {project_id}, decision "
                f"{decision.id}, commit {commit_sha}."
            )
        )
        self.stdout.write(
            f"Final Review decision opened: {final_review.id}."
        )

    @staticmethod
    def _fetch_health(health_url: str) -> dict:
        request = Request(health_url, headers={"Accept": "application/json"})
        try:
            with urlopen(request, timeout=10) as response:
                status_code = response.status
                body = response.read(65_537)
        except HTTPError as exc:
            body = exc.read(4096).decode("utf-8", errors="replace")
            raise CommandError(
                f"Health endpoint returned HTTP {exc.code}: {body}"
            ) from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise CommandError(f"Health request failed: {exc}") from exc
        if status_code != 200:
            raise CommandError(f"Health endpoint returned HTTP {status_code}.")
        if len(body) > 65_536:
            raise CommandError("Health response exceeded the size limit.")
        try:
            data = json.loads(body)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise CommandError("Health endpoint returned invalid JSON.") from exc
        if not isinstance(data, dict):
            raise CommandError("Health endpoint response must be a JSON object.")
        return data
