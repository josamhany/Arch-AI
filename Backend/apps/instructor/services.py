"""Instructor learner and project-report queries."""

from django.db.models import Avg, Count, Max

from apps.contracts.ports import PortUnavailable
from apps.contracts.registry import registry
from apps.core.exceptions import NotFound
from apps.progress.services import ProgressService
from apps.projects.models import Project
from apps.projects.serializers import ProjectSerializer

from .models import InstructorAssignment


class InstructorReportService:
    """Return information limited to active instructor assignments."""

    @staticmethod
    def list_learners(instructor, search: str | None = None) -> list[dict]:
        """Summarize each assigned learner from M1-owned cached values."""
        assignments = InstructorAssignment.objects.filter(
            instructor=instructor,
            active=True,
        ).select_related("learner")
        learners = [assignment.learner for assignment in assignments]
        if search:
            search_lower = search.lower()
            learners = [
                learner
                for learner in learners
                if search_lower in learner.full_name.lower()
                or search_lower in learner.email.lower()
            ]
        rows = []
        for learner in learners:
            projects = Project.objects.filter(owner=learner).exclude(status="archived")
            metrics = projects.aggregate(
                project_count=Count("id"),
                avg_progress_pct=Avg("cached_progress_pct"),
                last_activity=Max("updated_at"),
            )
            rows.append(
                {
                    "learner": {
                        "id": str(learner.pk),
                        "full_name": learner.full_name,
                        "email": learner.email,
                    },
                    "level": learner.profile.level,
                    "project_count": metrics["project_count"],
                    "avg_progress_pct": round(metrics["avg_progress_pct"] or 0),
                    "total_xp": learner.profile.total_xp,
                    "last_activity": metrics["last_activity"],
                }
            )
        return rows

    @staticmethod
    def learner_projects(instructor, learner_id) -> tuple[object, list[Project]]:
        """Return a learner's projects only when assigned."""
        assignment = (
            InstructorAssignment.objects.filter(
                instructor=instructor,
                learner_id=learner_id,
                active=True,
            )
            .select_related("learner")
            .first()
        )
        if assignment is None:
            raise NotFound("Learner was not found.")
        projects = list(
            Project.objects.filter(owner=assignment.learner).exclude(status="archived")
        )
        return assignment.learner, projects

    @staticmethod
    def project_report(instructor, project_id) -> dict:
        """Aggregate the assigned project and degrade optional port sections."""
        assignment = (
            InstructorAssignment.objects.filter(
                instructor=instructor,
                active=True,
                learner__owned_projects__pk=project_id,
            )
            .select_related("learner", "learner__profile")
            .first()
        )
        if assignment is None:
            raise NotFound("Project was not found.")
        project = Project.objects.get(pk=project_id, owner=assignment.learner)
        learner = assignment.learner
        progress = ProgressService.project_progress(learner, project)
        decisions = competency = ai_contribution = None
        degraded = []
        try:
            decisions = [
                item.to_dict()
                for item in registry.mentor().list_decisions(project.pk, None)
            ]
        except PortUnavailable:
            degraded.append("decisions")
        try:
            competency = [
                item.to_dict()
                for item in registry.knowledge().get_competency(learner.pk, project.pk)
            ]
        except PortUnavailable:
            degraded.append("competency")
        try:
            ai_contribution = (
                registry.mentor().get_agent_contribution(project.pk).to_dict()
            )
        except PortUnavailable:
            degraded.append("ai_contribution")
        return {
            "project": ProjectSerializer(project).data,
            "learner": {
                "id": str(learner.pk),
                "full_name": learner.full_name,
                "level": learner.profile.level,
            },
            "progress": {
                "percent_complete": progress["percent_complete"],
                "stages": progress["stages"],
                "blockers": progress["blockers"],
            },
            "decisions": decisions,
            "competency": competency,
            "ai_contribution": ai_contribution,
            "degraded": degraded,
        }
