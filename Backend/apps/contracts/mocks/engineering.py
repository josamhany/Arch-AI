"""Deterministic fixture-backed engineering port mock."""

import json
from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from uuid import NAMESPACE_URL, UUID, uuid5

from apps.core.exceptions import NotFound

from ..dtos import ArtifactDTO, ExportDTO, StageDTO
from ..enums import (
    ArtifactFormat,
    ArtifactStatus,
    ArtifactType,
    ExportKind,
    ExportStatus,
    StageKey,
    StageStatus,
)


class MockEngineering:
    """Return fixture artifacts and immediate exports for mock workflows."""

    def __init__(
        self,
        stage_provider: Callable[[UUID], list[StageDTO]] | None = None,
        fixture_path: Path | None = None,
    ) -> None:
        self._stage_provider = stage_provider or self._load_stages
        self._fixture_path = fixture_path or (
            Path(__file__).parent / "fixtures/artifacts.json"
        )
        self._artifacts: dict[UUID, dict[UUID, ArtifactDTO]] = {}
        self._exports: dict[UUID, dict[UUID, ExportDTO]] = {}

    def list_artifacts(
        self,
        project_id: UUID,
        stage_key: StageKey | None,
    ) -> list[ArtifactDTO]:
        """List fixture artifacts for completed stages only."""
        completed_stages = {
            stage.key
            for stage in self._stage_provider(project_id)
            if stage.status == StageStatus.COMPLETED
        }
        artifacts = self._project_artifacts(project_id).values()
        return [
            artifact
            for artifact in artifacts
            if artifact.stage_key in completed_stages
            and (stage_key is None or artifact.stage_key == stage_key)
        ]

    def get_artifact(self, project_id: UUID, artifact_id: UUID) -> ArtifactDTO:
        """Return one project artifact or raise a not-found error."""
        artifact = self._project_artifacts(project_id).get(artifact_id)
        if artifact is None:
            raise NotFound("Artifact was not found.")
        return artifact

    def approve_artifact(
        self,
        user_id: UUID,
        project_id: UUID,
        artifact_id: UUID,
    ) -> ArtifactDTO:
        """Mark a fixture artifact approved in the mock's in-memory state."""
        # TODO(M4): [INT-004] Provide EngineeringService.approve_artifact in
        # apps/engineering/services.py; used by M1's artifact gateway, with the
        # mock behavior in apps/contracts/mocks/engineering.py.
        artifact = self.get_artifact(project_id, artifact_id)
        if artifact.status == ArtifactStatus.APPROVED:
            return artifact
        updated = replace(
            artifact,
            status=ArtifactStatus.APPROVED,
            approved_at=datetime.now(UTC),
        )
        self._artifacts[project_id][artifact_id] = updated
        return updated

    def request_export(
        self,
        user_id: UUID,
        project_id: UUID,
        kind: ExportKind,
    ) -> ExportDTO:
        """Return a ready mock export with a deterministic download identifier."""
        # TODO(M4): [INT-004] Provide EngineeringService.request_export in
        # apps/engineering/services.py; used by M1's export gateway, with the
        # mock behavior in apps/contracts/mocks/engineering.py.
        export_id = uuid5(
            NAMESPACE_URL,
            f"archai-mock-export:{project_id}:{kind.value}",
        )
        export = ExportDTO(
            id=export_id,
            project_id=project_id,
            kind=kind,
            status=ExportStatus.READY,
            download_url="/static/mock/export.zip",
            repo_url=None,
            created_at=datetime.now(UTC),
        )
        self._exports.setdefault(project_id, {})[export_id] = export
        return export

    def get_export(self, project_id: UUID, export_id: UUID) -> ExportDTO:
        """Return the requested mock export or raise a not-found error."""
        export = self._exports.get(project_id, {}).get(export_id)
        if export is None:
            raise NotFound("Export was not found.")
        return export

    def _project_artifacts(self, project_id: UUID) -> dict[UUID, ArtifactDTO]:
        if project_id not in self._artifacts:
            fixture = json.loads(self._fixture_path.read_text(encoding="utf-8"))
            created_at = datetime.now(UTC)
            self._artifacts[project_id] = {
                uuid5(
                    NAMESPACE_URL,
                    f"archai-mock-artifact:{project_id}:{item['type']}",
                ): ArtifactDTO(
                    id=uuid5(
                        NAMESPACE_URL,
                        f"archai-mock-artifact:{project_id}:{item['type']}",
                    ),
                    project_id=project_id,
                    type=ArtifactType(item["type"]),
                    title=item["title"],
                    version=1,
                    status=ArtifactStatus.DRAFT,
                    format=ArtifactFormat(item["format"]),
                    content=item["content"],
                    stage_key=StageKey(item["stage_key"]),
                    decision_ids=[],
                    created_at=created_at,
                    approved_at=None,
                )
                for item in fixture["artifacts"]
            }
        return self._artifacts[project_id]

    @staticmethod
    def _load_stages(project_id: UUID) -> list[StageDTO]:
        from ..registry import registry

        return registry.mentor().get_stage_map(project_id)
