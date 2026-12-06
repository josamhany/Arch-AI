"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.permissions import AllowAny, IsAdminUser

from apps.core import pages
from apps.core.views import HealthView

schema_permissions = [AllowAny] if settings.DEBUG else [IsAdminUser]

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", pages.home, name="home"),
    path("login/", pages.login_page, name="login-page"),
    path("register/", pages.register_page, name="register-page"),
    path("onboarding/", pages.onboarding_page, name="onboarding-page"),
    path("projects/", pages.projects_page, name="projects-page"),
    path("projects/new/", pages.project_new_page, name="project-new-page"),
    path(
        "projects/<uuid:project_id>/discovery/",
        pages.discovery_page,
        name="discovery-page",
    ),
    path(
        "projects/<uuid:project_id>/workspace/",
        pages.workspace_page,
        name="workspace-page",
    ),
    path(
        "projects/<uuid:project_id>/dashboard/",
        pages.project_dashboard_page,
        name="project-dashboard-page",
    ),
    path("me/", pages.dashboard_page, name="dashboard-page"),
    path("me/profile/", pages.profile_page, name="profile-page"),
    path("me/achievements/", pages.achievements_page, name="achievements-page"),
    path("instructor/", pages.instructor_learners_page, name="instructor-page"),
    path(
        "instructor/projects/<uuid:project_id>/",
        pages.instructor_report_page,
        name="instructor-report-page",
    ),
    path("api/v1/health", HealthView.as_view(), name="health"),
    path(
        "api/v1/schema/",
        SpectacularAPIView.as_view(permission_classes=schema_permissions),
        name="schema",
    ),
    path(
        "api/v1/docs/",
        SpectacularSwaggerView.as_view(
            url_name="schema",
            permission_classes=schema_permissions,
        ),
        name="docs",
    ),
    path("api/v1/", include("apps.accounts.urls")),
    path("api/v1/", include("apps.onboarding.urls")),
    path("api/v1/", include("apps.projects.urls")),
    path("api/v1/", include("apps.gamification.urls")),
    path("api/v1/", include("apps.workspace.urls")),
    path("api/v1/", include("apps.engineering.urls")),
    path("api/v1/", include("apps.progress.urls")),
    path("api/v1/", include("apps.instructor.urls")),
]
