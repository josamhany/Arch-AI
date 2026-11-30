"""Instructor assignment visibility tests."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.instructor.models import InstructorAssignment
from apps.projects.models import Project

pytestmark = pytest.mark.django_db


def test_instructor_only_lists_assigned_learners():
    user_model = get_user_model()
    instructor = user_model.objects.create_instructor(
        "teacher@example.test",
        "ArchAI-Secure-Password-42!",
        full_name="Teacher",
    )
    learner = user_model.objects.create_user(
        "assigned@example.test",
        "ArchAI-Secure-Password-42!",
        full_name="Assigned Learner",
    )
    unassigned = user_model.objects.create_user(
        "unassigned@example.test",
        "ArchAI-Secure-Password-42!",
        full_name="Unassigned Learner",
    )
    InstructorAssignment.objects.create(instructor=instructor, learner=learner)
    project = Project.objects.create(owner=learner, title="Learner project")
    Project.objects.create(owner=unassigned, title="Private project")
    client = APIClient()
    client.force_authenticate(instructor)

    response = client.get("/api/v1/instructor/learners")

    assert response.status_code == 200
    assert response.data["count"] == 1
    assert response.data["results"][0]["learner"]["id"] == str(learner.pk)
    projects = client.get(f"/api/v1/instructor/learners/{learner.pk}/projects")
    report = client.get(f"/api/v1/instructor/projects/{project.pk}/report")
    assert projects.status_code == 200
    assert projects.data["projects"][0]["id"] == str(project.pk)
    assert report.status_code == 200
    assert report.data["project"]["id"] == str(project.pk)
    assert "ai_contribution" in report.data
    hidden = client.get(f"/api/v1/instructor/learners/{unassigned.pk}/projects")
    assert hidden.status_code == 404
