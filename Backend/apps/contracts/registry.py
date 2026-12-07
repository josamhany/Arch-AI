"""Resolve the configured implementation for each shared service port."""

from collections.abc import Mapping

from django.core.exceptions import ImproperlyConfigured
from django.utils.module_loading import import_string

from .ports import EngineeringPort, EventSink, KnowledgePort, MentorPort

# TODO(M2): [INT-001] Provide MentorService in apps/orchestration/services.py;
# used by M1 workspace and project services; mock lives at
# apps/contracts/mocks/mentor.py.
# TODO(M3): [INT-003] Provide KnowledgeService in apps/intelligence/services.py;
# used by M1 instructor and workspace services; mock lives at
# apps/contracts/mocks/knowledge.py.
SERVICE_BACKENDS: dict[str, dict[str, str]] = {
    "mentor": {
        "mock": "apps.contracts.mocks.mentor.MockMentor",
        "real": "apps.orchestration.services.MentorService",
    },
    "knowledge": {
        "mock": "apps.contracts.mocks.knowledge.MockKnowledge",
        "real": "apps.intelligence.services.KnowledgeService",
    },
    "engineering": {
        "mock": "apps.contracts.mocks.engineering.MockEngineering",
        "real": "apps.engineering.services.EngineeringService",
    },
}


class ServiceRegistry:
    """Cache and provide configured implementations of the shared ports."""

    def __init__(
        self,
        backend_overrides: Mapping[str, str] | None = None,
        event_sink: EventSink | None = None,
    ) -> None:
        self._backend_overrides = dict(backend_overrides or {})
        self._event_sink_override = event_sink
        self._instances: dict[str, object] = {}

    def _backends(self) -> dict[str, str]:
        from django.conf import settings

        selected = dict(settings.SERVICE_BACKENDS)
        selected.update(self._backend_overrides)
        expected = set(SERVICE_BACKENDS)
        if set(selected) != expected:
            missing = ", ".join(sorted(expected - set(selected)))
            extra = ", ".join(sorted(set(selected) - expected))
            raise ImproperlyConfigured(
                f"SERVICE_BACKENDS mismatch; missing={missing or 'none'}, "
                f"extra={extra or 'none'}."
            )
        for service, backend in selected.items():
            if backend not in {"mock", "real", "http"}:
                raise ImproperlyConfigured(
                    f"Invalid SERVICE_BACKENDS value for {service}: {backend!r}."
                )
        return selected

    def _resolve(self, service: str) -> object:
        if service in self._instances:
            return self._instances[service]

        backend = self._backends()[service]
        import_path = SERVICE_BACKENDS[service].get(backend)
        if import_path is None:
            raise ImproperlyConfigured(
                f"The {backend!r} backend for {service!r} has no configured "
                "implementation. HTTP clients are not part of this step."
            )
        try:
            implementation = import_string(import_path)
        except (ImportError, AttributeError) as exc:
            raise ImproperlyConfigured(
                f"Could not load {service!r} backend {backend!r} from "
                f"{import_path!r}. Confirm the owning member supplied the class."
            ) from exc

        if service == "mentor" and backend == "mock":
            instance = implementation(event_sink=self.event_sink())
        elif service == "engineering" and backend == "mock":
            instance = implementation(
                stage_provider=lambda project_id: self.mentor().get_stage_map(
                    project_id
                )
            )
        else:
            instance = implementation()
        self._instances[service] = instance
        return instance

    def mentor(self) -> MentorPort:
        """Return the configured mentor implementation."""
        instance = self._resolve("mentor")
        if not isinstance(instance, MentorPort):
            raise ImproperlyConfigured("Configured mentor does not satisfy MentorPort.")
        return instance

    def knowledge(self) -> KnowledgePort:
        """Return the configured knowledge implementation."""
        instance = self._resolve("knowledge")
        if not isinstance(instance, KnowledgePort):
            raise ImproperlyConfigured(
                "Configured knowledge service does not satisfy KnowledgePort."
            )
        return instance

    def engineering(self) -> EngineeringPort:
        """Return the configured engineering implementation."""
        instance = self._resolve("engineering")
        if not isinstance(instance, EngineeringPort):
            raise ImproperlyConfigured(
                "Configured engineering service does not satisfy EngineeringPort."
            )
        return instance

    def event_sink(self) -> EventSink:
        """Return the configured local event sink."""
        if self._event_sink_override is not None:
            return self._event_sink_override
        if "event_sink" not in self._instances:
            from apps.gamification.services import PlatformEventSink

            self._instances["event_sink"] = PlatformEventSink()
        instance = self._instances["event_sink"]
        if not isinstance(instance, EventSink):
            raise ImproperlyConfigured("Configured sink does not satisfy EventSink.")
        return instance


class NullConfirmedBriefReceiver:
    """Accept a confirmed brief without starting an orchestration workflow."""

    def accept_confirmed_brief(
        self,
        *,
        confirmation_id,
        user_id,
        project_id,
        brief,
    ) -> None:
        """Do nothing while the mentor backend is a mock."""
        return None


def confirmed_brief_receiver():
    """Return the receiver that starts the workflow for a confirmed brief."""
    from django.conf import settings

    if settings.SERVICE_BACKENDS.get("mentor") == "mock":
        return NullConfirmedBriefReceiver()
    from apps.orchestration.services import ConfirmedBriefReceiver

    return ConfirmedBriefReceiver()


registry = ServiceRegistry()
