"""Django-rendered shells for the learner and instructor pages."""

from functools import wraps
from uuid import UUID

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET

from apps.instructor.models import InstructorAssignment
from apps.projects.models import Project


def _render(request, template, page, project_id=None):
    user = request.user
    return render(
        request,
        template,
        {
            "page": page,
            "bootstrap": {
                "apiBase": "/api/v1",
                "page": page,
                "projectId": str(project_id) if project_id else None,
                "user": (
                    {
                        "id": str(user.pk),
                        "fullName": user.full_name,
                        "role": user.role,
                    }
                    if user.is_authenticated
                    else None
                ),
            },
        },
    )


def _role_required(role):
    def decorator(view):
        @wraps(view)
        @login_required(login_url="/login/")
        def guarded(request, *args, **kwargs):
            if request.user.role != role:
                return render(request, "403.html", status=403)
            return view(request, *args, **kwargs)

        return guarded

    return decorator


@require_GET
def home(request):
    if not request.user.is_authenticated:
        return _render(request, "landing.html", "landing")
    if request.user.is_instructor:
        return redirect("/instructor/")
    if not request.user.profile.onboarding_completed:
        return redirect("/onboarding/")
    return redirect("/projects/")


@require_GET
def login_page(request):
    if request.user.is_authenticated:
        return home(request)
    return _render(request, "accounts/login.html", "login")


@require_GET
def register_page(request):
    if request.user.is_authenticated:
        return home(request)
    return _render(request, "accounts/register.html", "register")


@_role_required("learner")
def onboarding_page(request):
    return _render(request, "onboarding/onboarding.html", "onboarding")


@_role_required("learner")
def projects_page(request):
    return _render(request, "projects/projects.html", "projects")


@_role_required("learner")
def project_new_page(request):
    return _render(request, "projects/project_new.html", "project-new")


@login_required(login_url="/login/")
def discovery_page(request, project_id: UUID):
    get_object_or_404(Project.objects.filter(members__user=request.user), pk=project_id)
    return _render(
        request,
        "projects/discovery.html",
        "discovery",
        project_id,
    )


@login_required(login_url="/login/")
def workspace_page(request, project_id: UUID):
    project = get_object_or_404(
        Project.objects.filter(members__user=request.user),
        pk=project_id,
    )
    if project.status != "active":
        return redirect(f"/projects/{project.pk}/discovery/")
    return _render(
        request,
        "workspace/workspace.html",
        "workspace",
        project_id,
    )


@login_required(login_url="/login/")
def project_dashboard_page(request, project_id: UUID):
    get_object_or_404(Project.objects.filter(members__user=request.user), pk=project_id)
    return _render(
        request,
        "workspace/dashboard.html",
        "project-dashboard",
        project_id,
    )


@_role_required("learner")
def dashboard_page(request):
    return _render(request, "workspace/dashboard.html", "dashboard")


@login_required(login_url="/login/")
def profile_page(request):
    return _render(request, "me/profile.html", "profile")


@login_required(login_url="/login/")
def achievements_page(request):
    return _render(request, "me/achievements.html", "achievements")


@_role_required("instructor")
def instructor_learners_page(request):
    return _render(request, "instructor/learners.html", "instructor-learners")


@_role_required("instructor")
def instructor_report_page(request, project_id: UUID):
    assigned_project = Project.objects.filter(
        owner__in=InstructorAssignment.objects.filter(
            instructor=request.user,
            active=True,
        ).values("learner_id"),
        pk=project_id,
    )
    get_object_or_404(assigned_project)
    return _render(
        request,
        "instructor/project_report.html",
        "instructor-report",
        project_id,
    )
