"""Progress and database-only dashboard queries."""

from apps.contracts.enums import DecisionStatus
from apps.contracts.ports import PortUnavailable
from apps.contracts.registry import registry
from apps.core.exceptions import UpstreamUnavailable
from apps.gamification.services import GamificationService


class ProgressService:
    """Build project progress from ports and dashboard data from local caches."""

    @staticmethod
    def project_progress(user, project) -> dict:
        """Return live stage, decision, blocker, and XP summaries."""
        degraded = []
        try:
            stages = registry.mentor().get_stage_map(project.pk)
        except (PortUnavailable, UpstreamUnavailable):
            stages = []
            degraded.append("stages")
        try:
            decisions = registry.mentor().list_decisions(project.pk, None)
        except (PortUnavailable, UpstreamUnavailable):
            decisions = []
            degraded.append("decisions")
        try:
            blockers = registry.mentor().get_blockers(project.pk)
        except (PortUnavailable, UpstreamUnavailable):
            blockers = []
            degraded.append("blockers")
        total = len(stages)
        percent = (
            round(
                100 * sum(stage.status.value == "completed" for stage in stages) / total
            )
            if total
            else 0
        )
        decisions_summary = {
            "total": len(decisions),
            "approved": sum(
                item.status == DecisionStatus.APPROVED for item in decisions
            ),
            "submitted": sum(
                item.status == DecisionStatus.SUBMITTED for item in decisions
            ),
            "needs_revision": sum(
                item.status == DecisionStatus.NEEDS_REVISION for item in decisions
            ),
            "open": sum(item.status == DecisionStatus.OPEN for item in decisions),
        }
        recent_achievements = [
            item
            for item in GamificationService.list_achievements(user)
            if item["earned"]
        ][-3:]
        return {
            "project_id": str(project.pk),
            "percent_complete": percent,
            "stages": [stage.to_dict() for stage in stages],
            "decisions_summary": decisions_summary,
            "recent_decisions": [item.to_dict() for item in decisions[-5:]],
            "blockers": [item.to_dict() for item in blockers],
            "xp": GamificationService.summary(user),
            "achievements_recent": recent_achievements,
            "degraded": degraded,
        }

    @staticmethod
    def user_dashboard(user) -> dict:
        """Build the dashboard exclusively from M1-owned cached data."""
        from apps.projects.models import Project

        projects = Project.objects.filter(members__user=user).exclude(status="archived")
        achievements = [
            item
            for item in GamificationService.list_achievements(user)
            if item["earned"]
        ][-3:]
        return {
            "onboarding_completed": user.profile.onboarding_completed,
            "xp": GamificationService.summary(user),
            "projects": [
                {
                    "id": str(project.pk),
                    "title": project.title,
                    "status": project.status,
                    "cached_stage_key": project.cached_stage_key,
                    "cached_progress_pct": project.cached_progress_pct,
                    "updated_at": project.updated_at.isoformat(),
                }
                for project in projects.order_by("-updated_at")
            ],
            "achievements_recent": achievements,
        }
