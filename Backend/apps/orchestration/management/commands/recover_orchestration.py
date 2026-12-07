from django.core.management.base import BaseCommand, CommandError

from ...decisions import resume_attempt
from ...events import drain_project, pending_events
from ...models import Decision


class Command(BaseCommand):
    help = "Resume submitted evaluations and deliver pending workflow events."

    def handle(self, *args, **options):
        failed = 0
        pending = Decision.objects.filter(status="submitted").values_list(
            "stage__project_id", "pk"
        )
        for project_id, decision_id in pending.iterator():
            try:
                resume_attempt(project_id, decision_id)
            except Exception:
                failed += 1
                self.stderr.write(f"Evaluation remains pending for {decision_id}")
        for project_id in (
            pending_events().order_by().values_list("project_id", flat=True).distinct()
        ):
            try:
                drain_project(project_id)
            except Exception:
                failed += 1
                self.stderr.write(f"Event delivery remains pending for {project_id}")
        if failed:
            raise CommandError(f"{failed} recovery operations require another attempt.")
