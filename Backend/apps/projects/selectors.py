"""Project queries with membership and assignment visibility rules."""

from django.db.models import Q, QuerySet

from apps.core.exceptions import NotFound

from .models import Project


def projects_for_user(user, status: str | None = None) -> QuerySet[Project]:
    """Return projects visible to a learner or an instructor."""
    projects = Project.objects.filter(members__user=user).distinct()
    if user.role != "learner":
        return Project.objects.none()
    if status:
        projects = projects.filter(status=status)
    else:
        projects = projects.exclude(status="archived")
    return projects


def get_project_for_user(user, project_id) -> Project:
    """Return a project only when the caller has a membership row."""
    project = (
        Project.objects.filter(pk=project_id, members__user=user).distinct().first()
    )
    if project is None:
        raise NotFound("Project was not found.")
    return project


def get_project_for_instructor(instructor, project_id) -> Project:
    """Return a learner project when the instructor is actively assigned."""
    from apps.instructor.models import InstructorAssignment

    project = Project.objects.filter(pk=project_id).filter(
        Q(
            owner__in=InstructorAssignment.objects.filter(
                instructor=instructor,
                active=True,
            ).values("learner_id")
        )
    )
    result = project.first()
    if result is None:
        raise NotFound("Project was not found.")
    return result
