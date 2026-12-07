"""Shared behavior tests for KnowledgePort implementations."""

from uuid import uuid4

from apps.contracts.enums import CompetencyArea
from apps.contracts.mocks.knowledge import MockKnowledge
from apps.contracts.ports import KnowledgePort


def test_knowledge_port_returns_contract_scores(
    service_registry,
    contract_backend,
    contract_user,
    confirmed_contract_project,
) -> None:
    user_id = contract_user.pk
    knowledge = service_registry.knowledge()
    assert isinstance(knowledge, KnowledgePort)
    if isinstance(knowledge, MockKnowledge):
        knowledge.set_profile_scores(
            user_id,
            {
                "architecture": 80,
                "database": 60,
                "backend": 90,
                "security": 70,
                "ai": 50,
                "devops": 40,
            },
        )

    project_id = (
        confirmed_contract_project.pk if contract_backend == "real" else None
    )
    scores = knowledge.get_competency(user_id, project_id)
    assert [score.area for score in scores] == list(CompetencyArea)
    if contract_backend == "mock":
        assert [score.score for score in scores] == [80, 60, 90, 70, 50, 40]
    else:
        assert all(score.score == 0 and score.evidence_count == 0 for score in scores)


def test_mock_knowledge_rejects_invalid_scores() -> None:
    import pytest

    from apps.contracts.mocks.knowledge import MockKnowledge
    from apps.contracts.ports import PortValidationError

    knowledge = MockKnowledge()
    with pytest.raises(PortValidationError):
        knowledge.set_profile_scores(uuid4(), {"database": 101})
