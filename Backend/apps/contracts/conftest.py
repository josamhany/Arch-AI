"""Backend selection for shared contract tests."""

from uuid import uuid4

import pytest

from apps.contracts.dtos import ProjectBriefDTO
from apps.contracts.enums import StageKey
from apps.contracts.registry import ServiceRegistry
from apps.orchestration.services import MentorService
from apps.projects.models import Project, ProjectMember

from .mocks.events import MockEventSink


@pytest.fixture
def contract_user(db):
    from django.contrib.auth import get_user_model

    return get_user_model().objects.create_user(
        "contract-learner@example.test",
        "Contract-Secure-Password-42!",
    )


@pytest.fixture
def contract_project(contract_user, db):
    project = Project.objects.create(owner=contract_user, title="Contract project")
    ProjectMember.objects.create(project=project, user=contract_user, role="owner")
    return project


@pytest.fixture
def contract_brief():
    return ProjectBriefDTO(
        problem="Shop owners need customer support automation.",
        target_users=["Shop owners", "Online customers"],
        scope=["Answer shop FAQs", "Track order status"],
        assumptions=["PostgreSQL is available"],
        open_questions=[],
        source_file_ids=[],
    )


@pytest.fixture
def confirmed_contract_project(
    contract_project,
    contract_user,
    contract_brief,
    db,
):
    MentorService().accept_confirmed_brief(
        confirmation_id=uuid4(),
        user_id=contract_user.pk,
        project_id=contract_project.pk,
        brief=contract_brief,
    )
    return contract_project


@pytest.fixture
def current_contract_stage(confirmed_contract_project):
    from apps.orchestration.models import ProjectStage

    return ProjectStage.objects.get(
        project_id=confirmed_contract_project.pk,
        key=StageKey.REQUIREMENTS.value,
        status="current",
    )


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register the backend selector used by every contract test."""
    parser.addoption(
        "--backend",
        action="store",
        choices=("mock", "real", "http"),
        default="mock",
        help="Select the member port backend for contract tests.",
    )


@pytest.fixture
def contract_backend(request: pytest.FixtureRequest) -> str:
    """Return the backend selected on the pytest command line."""
    return request.config.getoption("--backend")


@pytest.fixture
def service_registry(
    contract_backend: str,
    monkeypatch: pytest.MonkeyPatch,
    db,
) -> ServiceRegistry:
    """Create an isolated registry and spy-capable event sink per test."""
    backends = {
        "mentor": contract_backend,
        "knowledge": contract_backend,
        "engineering": contract_backend,
    }
    if contract_backend == "real":
        from .tests.providers import ContractGenerationProvider

        monkeypatch.setattr(
            MentorService,
            "_generator",
            lambda self: ContractGenerationProvider(),
        )
    monkeypatch.setattr("django.conf.settings.SERVICE_BACKENDS", backends)
    if contract_backend == "real":
        from apps.gamification.services import PlatformEventSink

        event_sink = PlatformEventSink()
    else:
        event_sink = MockEventSink()
    registry = ServiceRegistry(
        backend_overrides=backends,
        event_sink=event_sink,
    )
    monkeypatch.setattr("apps.contracts.registry.registry", registry)
    return registry
