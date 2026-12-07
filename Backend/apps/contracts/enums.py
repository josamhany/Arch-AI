"""Shared enum values for the M1-M4 contracts."""

from enum import Enum


# TODO(TEAM): [INT-002] Freeze these values with M2, M3, and M4; they are used by
# all shared DTOs and member services, with mock examples in apps/contracts/mocks/.
class Role(str, Enum):
    LEARNER = "learner"
    INSTRUCTOR = "instructor"


class Level(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class StageKey(str, Enum):
    DISCOVERY = "discovery"
    REQUIREMENTS = "requirements"
    ARCHITECTURE = "architecture"
    DATABASE = "database"
    AI_INTEGRATION = "ai_integration"
    BACKEND_API = "backend_api"
    FRONTEND_UX = "frontend_ux"
    QA_SECURITY = "qa_security"
    DEVOPS = "devops"
    FINAL_REVIEW = "final_review"


class StageStatus(str, Enum):
    LOCKED = "locked"
    CURRENT = "current"
    IN_REVIEW = "in_review"
    COMPLETED = "completed"


class DecisionStatus(str, Enum):
    OPEN = "open"
    SUBMITTED = "submitted"
    NEEDS_REVISION = "needs_revision"
    APPROVED = "approved"


class MentoringMode(str, Enum):
    LEARN = "learn"
    PAIR = "pair"
    ASSIST = "assist"
    REVIEW = "review"
    RECOVERY = "recovery"


class ArtifactType(str, Enum):
    REQUIREMENTS_DOC = "requirements_doc"
    ARCHITECTURE_DIAGRAM = "architecture_diagram"
    ADR = "adr"
    ERD = "erd"
    DB_SCHEMA = "db_schema"
    OPENAPI_SPEC = "openapi_spec"
    TEST_PLAN = "test_plan"
    DOCKERFILE = "dockerfile"
    CI_TEMPLATE = "ci_template"
    READINESS_REPORT = "readiness_report"
    SCAFFOLD = "scaffold"
    OTHER = "other"


class ArtifactStatus(str, Enum):
    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    SUPERSEDED = "superseded"


class ArtifactFormat(str, Enum):
    MARKDOWN = "markdown"
    MERMAID = "mermaid"
    JSON = "json"
    SQL = "sql"
    YAML = "yaml"
    TEXT = "text"
    ZIP = "zip"


class ExportKind(str, Enum):
    ZIP = "zip"
    GITHUB = "github"


class ExportStatus(str, Enum):
    PENDING = "pending"
    READY = "ready"
    FAILED = "failed"


class CompetencyArea(str, Enum):
    ARCHITECTURE = "architecture"
    DATABASE = "database"
    BACKEND = "backend"
    SECURITY = "security"
    AI = "ai"
    DEVOPS = "devops"


class EventType(str, Enum):
    PROJECT_CREATED = "project.created"
    BRIEF_CONFIRMED = "brief.confirmed"
    STAGE_STARTED = "stage.started"
    STAGE_COMPLETED = "stage.completed"
    DECISION_SUBMITTED = "decision.submitted"
    DECISION_NEEDS_REVISION = "decision.needs_revision"
    DECISION_APPROVED = "decision.approved"
    ARTIFACT_APPROVED = "artifact.approved"
    EXPORT_CREATED = "export.created"
    PROJECT_COMPLETED = "project.completed"


class MessageRole(str, Enum):
    USER = "user"
    MENTOR = "mentor"
    SYSTEM = "system"


class KnowledgeDomain(str, Enum):
    D01 = "D01"
    D02 = "D02"
    D03 = "D03"
    D04 = "D04"
    D05 = "D05"
    D06 = "D06"
    D07 = "D07"
    D08 = "D08"
    D09 = "D09"


class KnowledgeLanguage(str, Enum):
    AR = "ar"
    EN = "en"


class RetrievalMethod(str, Enum):
    SEMANTIC = "semantic"
    KEYWORD = "keyword"
    BOTH = "both"


class ExtractionStatus(str, Enum):
    OK = "ok"
    FAILED = "failed"
    UNSUPPORTED = "unsupported"
