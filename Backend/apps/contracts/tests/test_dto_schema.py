"""Shared DTO validation and serialization contract tests."""

import json
from dataclasses import FrozenInstanceError
from datetime import UTC, datetime
from uuid import uuid4

import pytest

from apps.contracts.dtos import (
    AgentContributionDTO,
    ArtifactDTO,
    BlockerDTO,
    CompetencyDTO,
    DecisionDTO,
    DecisionOptionDTO,
    DiscoveryResultDTO,
    DomainEvent,
    ExportDTO,
    ExtractionResultDTO,
    FileInput,
    MentorMessageDTO,
    MentorReplyDTO,
    ProjectBriefDTO,
    ReleaseEvidenceDTO,
    SourceRefDTO,
    StageDTO,
)
from apps.contracts.enums import (
    ArtifactFormat,
    ArtifactStatus,
    ArtifactType,
    CompetencyArea,
    DecisionStatus,
    EventType,
    ExportKind,
    ExportStatus,
    ExtractionStatus,
    Level,
    MentoringMode,
    MessageRole,
    Role,
    StageKey,
    StageStatus,
)


def test_enum_values_match_the_shared_specification() -> None:
    assert [item.value for item in Role] == ["learner", "instructor"]
    assert [item.value for item in Level] == ["beginner", "intermediate", "advanced"]
    assert [item.value for item in StageKey] == [
        "discovery",
        "requirements",
        "architecture",
        "database",
        "ai_integration",
        "backend_api",
        "frontend_ux",
        "qa_security",
        "devops",
        "final_review",
    ]
    assert [item.value for item in StageStatus] == [
        "locked",
        "current",
        "in_review",
        "completed",
    ]
    assert [item.value for item in DecisionStatus] == [
        "open",
        "submitted",
        "needs_revision",
        "approved",
    ]
    assert [item.value for item in MentoringMode] == [
        "learn",
        "pair",
        "assist",
        "review",
        "recovery",
    ]
    assert [item.value for item in ArtifactType] == [
        "requirements_doc",
        "architecture_diagram",
        "adr",
        "erd",
        "db_schema",
        "openapi_spec",
        "test_plan",
        "dockerfile",
        "ci_template",
        "readiness_report",
        "scaffold",
        "other",
    ]
    assert [item.value for item in ArtifactStatus] == [
        "draft",
        "pending_approval",
        "approved",
        "superseded",
    ]
    assert [item.value for item in ArtifactFormat] == [
        "markdown",
        "mermaid",
        "json",
        "sql",
        "yaml",
        "text",
        "zip",
    ]
    assert [item.value for item in ExportKind] == ["zip", "github"]
    assert [item.value for item in ExportStatus] == ["pending", "ready", "failed"]
    assert [item.value for item in CompetencyArea] == [
        "architecture",
        "database",
        "backend",
        "security",
        "ai",
        "devops",
    ]
    assert [item.value for item in EventType] == [
        "project.created",
        "brief.confirmed",
        "stage.started",
        "stage.completed",
        "decision.submitted",
        "decision.needs_revision",
        "decision.approved",
        "artifact.approved",
        "export.created",
        "project.completed",
    ]
    assert [item.value for item in MessageRole] == ["user", "mentor", "system"]
    assert [item.value for item in ExtractionStatus] == [
        "ok",
        "failed",
        "unsupported",
    ]


def test_every_dto_round_trips_as_json() -> None:
    now = datetime(2026, 11, 29, 17, 0, tzinfo=UTC)
    user_id = uuid4()
    project_id = uuid4()
    message_id = uuid4()
    decision_id = uuid4()
    file_id = uuid4()
    option = DecisionOptionDTO("pg", "PostgreSQL", ["constraints"], ["schema work"])
    decision = DecisionDTO(
        id=decision_id,
        project_id=project_id,
        stage_key=StageKey.DATABASE,
        question="Which database should store the data?",
        options=[option],
        status=DecisionStatus.NEEDS_REVISION,
        selected_option_id="pg",
        justification="",
        feedback="Explain the trade-off in more detail",
        attempts=1,
        created_at=now,
        decided_at=None,
    )
    message = MentorMessageDTO(
        id=message_id,
        role=MessageRole.MENTOR,
        content_md="Compare the options.",
        stage_key=StageKey.DATABASE,
        mode=MentoringMode.LEARN,
        created_at=now,
        sources=[SourceRefDTO("src-1", "Database guide", None, "1")],
        decision_id=decision_id,
    )
    brief = ProjectBriefDTO(
        problem="A customer support workflow.",
        target_users=["Shop owners"],
        scope=["Answer common questions"],
        assumptions=[],
        open_questions=[],
        source_file_ids=[file_id],
    )
    samples = [
        FileInput(file_id, "proposal.txt", "text/plain", "Proposal text"),
        ExtractionResultDTO(ExtractionStatus.OK, "Proposal text"),
        brief,
        DiscoveryResultDTO("brief_ready", [], brief, message),
        StageDTO(
            StageKey.DATABASE,
            "Database",
            4,
            StageStatus.CURRENT,
            "Select persistence technology.",
            ["Architecture is set."],
            ["Trade-off is justified."],
            None,
        ),
        option,
        decision,
        SourceRefDTO("src-2", "API docs", "https://example.test", "v1"),
        message,
        MentorReplyDTO(message, True, decision, ["Review the feedback"]),
        BlockerDTO("b1", StageKey.DATABASE, "Decision needs revision", "blocking"),
        ArtifactDTO(
            uuid4(),
            project_id,
            ArtifactType.ERD,
            "Data model",
            1,
            ArtifactStatus.DRAFT,
            ArtifactFormat.MERMAID,
            "erDiagram",
            StageKey.DATABASE,
            [decision_id],
            now,
            None,
        ),
        ExportDTO(
            uuid4(),
            project_id,
            ExportKind.ZIP,
            ExportStatus.READY,
            "/download/export.zip",
            None,
            now,
        ),
        ReleaseEvidenceDTO(
            project_id,
            uuid4(),
            "https://example.test/deployment",
            "GET /health returned HTTP 200",
        ),
        CompetencyDTO(CompetencyArea.DATABASE, 75, 2, now),
        AgentContributionDTO(4, 3, 5, 38, {"mentor": 3}, None),
        DomainEvent(
            uuid4(),
            EventType.DECISION_APPROVED,
            now,
            user_id,
            project_id,
            StageKey.DATABASE,
            {"decision_id": str(decision_id), "attempts": 2},
        ),
    ]
    for dto in samples:
        encoded = json.loads(json.dumps(dto.to_dict()))
        assert type(dto).from_dict(encoded) == dto


def test_dto_from_dict_rejects_missing_extra_and_invalid_fields() -> None:
    stage_data = {
        "key": "database",
        "title": "Database",
        "order": 4,
        "status": "current",
        "description": "Choose a database.",
        "entry_conditions": [],
        "exit_conditions": [],
        "completed_at": None,
    }

    with pytest.raises(ValueError, match="missing"):
        StageDTO.from_dict(
            {key: value for key, value in stage_data.items() if key != "title"}
        )
    with pytest.raises(ValueError, match="extra"):
        StageDTO.from_dict({**stage_data, "unexpected": True})
    with pytest.raises(ValueError, match="StageStatus"):
        StageDTO.from_dict({**stage_data, "status": "invalid"})
    with pytest.raises(TypeError, match="int"):
        StageDTO.from_dict({**stage_data, "order": True})
    with pytest.raises(TypeError, match="string field names"):
        StageDTO.from_dict({**stage_data, 1: "not a JSON field"})


def test_dtos_are_immutable_and_slotted() -> None:
    dto = FileInput(uuid4(), "idea.txt", "text/plain", "Project idea.")

    with pytest.raises(FrozenInstanceError):
        dto.name = "changed.txt"
    assert not hasattr(dto, "__dict__")


def test_dto_serialization_rejects_non_json_values() -> None:
    event = DomainEvent(
        uuid4(),
        EventType.PROJECT_CREATED,
        datetime.now(UTC),
        uuid4(),
        None,
        None,
        {"invalid": object()},
    )

    with pytest.raises(TypeError, match="Cannot serialize object"):
        event.to_dict()
