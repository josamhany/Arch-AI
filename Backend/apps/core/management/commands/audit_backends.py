"""Report resolved backends and persisted decision/artifact provenance."""

from django.core.management.base import BaseCommand

from apps.contracts.registry import SERVICE_BACKENDS, ServiceRegistry
from apps.engineering.models import ArtifactRecord
from apps.engineering.services import is_legacy_static_template
from apps.orchestration.models import (
    AgentRun,
    Decision,
    DecisionOption,
    MentorMessage,
    WorkflowCheckpoint,
)
from apps.projects.models import Project

FIXTURE_QUESTIONS = {
    "Which requirement is the MVP core?",
    "Which architecture should guide the first release?",
    "Which database should store the application data?",
    "How should the product access its language model?",
    "How should the API be structured for the first release?",
    "Which interface approach fits the first release?",
    "Which quality gate should run on every change?",
    "How should the first release be deployed?",
    "Is the product ready for its first release?",
}
FIXTURE_ARTIFACTS = {
    "# Requirements\n\nThis fixture represents the approved product requirements.",
    "flowchart LR\n  learner --> platform\n  platform --> services",
    "CREATE TABLE example_records (id UUID PRIMARY KEY);",
}


class Command(BaseCommand):
    help = "Read-only report of configured service classes and stored provenance."

    def handle(self, *args, **options) -> None:
        resolver = ServiceRegistry()
        resolved = {name: resolver._resolve(name) for name in SERVICE_BACKENDS}
        self.stdout.write("Resolved port classes:")
        for name, service in resolved.items():
            self.stdout.write(
                f"  {name}: {type(service).__module__}.{type(service).__name__}"
            )

        projects = Project.objects.order_by("created_at")
        if not projects.exists():
            self.stdout.write("No projects found.")
        for project in projects:
            checkpoint = (
                WorkflowCheckpoint.objects.filter(
                    project=project,
                    kind="seeded_offline",
                )
                .order_by("-version")
                .first()
            )
            seed_data = checkpoint.data if checkpoint else {}
            seeded_decisions = set(seed_data.get("decision_ids", []))
            seeded_artifacts = set(seed_data.get("artifact_ids", []))
            self.stdout.write(
                f"\nProject {project.pk} ({project.title}) "
                f"seeded_offline={'yes' if checkpoint else 'no'}:"
            )
            decision_origins = []
            artifact_origins = []
            for name, service in resolved.items():
                self.stdout.write(
                    f"  {name}: {type(service).__module__}.{type(service).__name__}"
                )

            decisions = (
                Decision.objects.filter(stage__project=project)
                .select_related("stage")
                .order_by("created_at")
            )
            for decision in decisions:
                options = list(
                    DecisionOption.objects.filter(decision=decision).order_by(
                        "position"
                    )
                )
                message = (
                    MentorMessage.objects.filter(decision=decision, role="mentor")
                    .select_related("run")
                    .order_by("-sequence")
                    .first()
                )
                run = message.run if message else None
                origin = self._decision_origin(
                    decision, options, run, str(decision.pk) in seeded_decisions
                )
                decision_origins.append(origin)
                option_keys = [option.key for option in options]
                self.stdout.write(
                    f"  Decision card_key={decision.card_key!r} "
                    f"question={decision.question!r} "
                    f"option_keys={option_keys!r} attempts={decision.attempts} "
                    f"origin={origin}"
                )
                self.stdout.write(
                    "    options="
                    + repr(
                        [
                            {
                                "key": option.key,
                                "label": option.label,
                                "pros": option.pros,
                                "cons": option.cons,
                            }
                            for option in options
                        ]
                    )
                )
                self.stdout.write(
                    "    associated_run="
                    + (
                        f"{run.agent_key} status={run.status} "
                        f"tokens_used={run.tokens_used}"
                        if run
                        else "none"
                    )
                )

            for run in AgentRun.objects.filter(project=project).order_by("started_at"):
                self.stdout.write(
                    f"  AgentRun agent_key={run.agent_key!r} status={run.status!r} "
                    f"tokens_used={run.tokens_used!r}"
                )

            artifacts = ArtifactRecord.objects.filter(project=project).order_by(
                "artifact_type", "version"
            )
            for artifact in artifacts:
                origin = self._artifact_origin(
                    artifact, str(artifact.pk) in seeded_artifacts
                )
                artifact_origins.append(origin)
                self.stdout.write(
                    f"  Artifact type={artifact.artifact_type!r} "
                    f"version={artifact.version} status={artifact.status!r} "
                    f"origin={origin}"
                )
                self.stdout.write(f"    content[:200]={artifact.content[:200]!r}")

            decision_counts = {
                "fixture_signatures": decision_origins.count(
                    "mock mentor fixture signature"
                ),
                "offline_seed": decision_origins.count("offline seed provider"),
                "provider_usage_non_null": decision_origins.count(
                    "provider reported token usage (Gemini path)"
                ),
                "no_agent_run": decision_origins.count(
                    "no AgentRun (mock path per discriminator)"
                ),
                "provider_usage_null": decision_origins.count(
                    "provider reported no token usage (seed/contract path)"
                ),
            }
            self.stdout.write(
                "  decision provenance verdict: "
                + " ".join(f"{key}={value}" for key, value in decision_counts.items())
            )
            fixture_artifacts = sum(
                origin == "mock engineering fixture signature"
                for origin in artifact_origins
            )
            template_artifacts = sum(
                origin == "static EngineeringService template signature"
                for origin in artifact_origins
            )
            seeded_artifact_count = artifact_origins.count("offline seed provider")
            recorded_provider_count = sum(
                origin.startswith("provider=") for origin in artifact_origins
            )
            unknown_artifact_count = sum(
                origin
                == "no known fixture/template signature; provider origin is unrecorded"
                for origin in artifact_origins
            )
            self.stdout.write(
                "  artifact provenance verdict: "
                f"fixture_signatures={fixture_artifacts} "
                f"static_templates={template_artifacts} "
                f"offline_seed={seeded_artifact_count} "
                f"recorded_providers={recorded_provider_count} "
                f"unknown={unknown_artifact_count}; "
                + (
                    "no fixture or static-template signature detected"
                    if not fixture_artifacts and not template_artifacts
                    else "fixture or static-template content detected"
                )
            )

    @staticmethod
    def _decision_origin(decision, options, run, seeded: bool) -> str:
        if decision.question in FIXTURE_QUESTIONS:
            return "mock mentor fixture signature"
        keys = [option.key for option in options]
        if seeded or (
            decision.card_key == "mvp_scope"
            and keys == ["order_status", "all_features"]
        ):
            return "offline seed provider"
        if run is None:
            return "no AgentRun (mock path per discriminator)"
        if run.tokens_used is not None:
            return "provider reported token usage (Gemini path)"
        return "provider reported no token usage (seed/contract path)"

    @staticmethod
    def _artifact_origin(artifact, seeded: bool) -> str:
        if artifact.content in FIXTURE_ARTIFACTS:
            return "mock engineering fixture signature"
        if seeded:
            return "offline seed provider"
        if is_legacy_static_template(artifact):
            return "static EngineeringService template signature"
        if artifact.generation_provider:
            return f"provider={artifact.generation_provider}"
        return "no known fixture/template signature; provider origin is unrecorded"
