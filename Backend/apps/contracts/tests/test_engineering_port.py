"""Shared behavior tests for EngineeringPort implementations."""

from uuid import uuid4

from apps.contracts.dtos import FileInput
from apps.contracts.enums import ArtifactStatus, ExportKind, ExportStatus, StageKey
from apps.contracts.ports import EngineeringPort


def test_engineering_port_lists_completed_artifacts_and_exports(
    service_registry,
) -> None:
    user_id = uuid4()
    project_id = uuid4()
    mentor = service_registry.mentor()
    mentor.start_discovery(
        user_id,
        project_id,
        "A customer support product.",
        [FileInput(uuid4(), "idea.txt", "text/plain", "Support idea.")],
    )
    mentor.send_message(user_id, project_id, "First turn", None)
    decision = mentor.send_message(user_id, project_id, "Second turn", None).decision
    assert decision is not None
    mentor.submit_decision(
        user_id,
        project_id,
        decision.id,
        decision.options[0].id,
        "This choice supports the required workflow while keeping the MVP focused.",
    )

    engineering = service_registry.engineering()
    assert isinstance(engineering, EngineeringPort)
    artifacts = engineering.list_artifacts(project_id, StageKey.REQUIREMENTS)
    assert len(artifacts) == 1
    artifact = engineering.get_artifact(project_id, artifacts[0].id)
    approved = engineering.approve_artifact(user_id, project_id, artifact.id)
    assert approved.status == ArtifactStatus.APPROVED

    export = engineering.request_export(user_id, project_id, ExportKind.ZIP)
    assert export.status == ExportStatus.READY
    assert engineering.get_export(project_id, export.id) == export
