"""Upload and authenticated download tests."""

import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework.test import APIClient

from apps.projects.models import Project, ProjectMember

pytestmark = pytest.mark.django_db


def test_upload_stores_supported_file_and_download_requires_membership(tmp_path):
    user = get_user_model().objects.create_user(
        "fileowner@example.test",
        "ArchAI-Secure-Password-42!",
    )
    project = Project.objects.create(owner=user, title="Files project")
    ProjectMember.objects.create(project=project, user=user, role="owner")
    client = APIClient()
    client.force_authenticate(user)
    upload = SimpleUploadedFile(
        "proposal.txt",
        b"Project proposal",
        content_type="text/plain",
    )

    with override_settings(MEDIA_ROOT=tmp_path):
        uploaded = client.post(
            f"/api/v1/projects/{project.pk}/files",
            {"file": upload},
            format="multipart",
        )
        assert uploaded.status_code == 201
        assert uploaded.data["extraction_status"] == "pending"
        assert uploaded.data["text_preview"] == ""
        download = client.get(uploaded.data["download_url"])

    assert download.status_code == 200
    assert download["Content-Disposition"].startswith("attachment;")
    assert download["X-Content-Type-Options"] == "nosniff"


def test_upload_rejects_unsupported_type_and_oversize_file():
    user = get_user_model().objects.create_user(
        "filelimit@example.test",
        "ArchAI-Secure-Password-42!",
    )
    project = Project.objects.create(owner=user, title="Files project")
    ProjectMember.objects.create(project=project, user=user, role="owner")
    client = APIClient()
    client.force_authenticate(user)

    unsupported = client.post(
        f"/api/v1/projects/{project.pk}/files",
        {"file": SimpleUploadedFile("program.exe", b"no")},
        format="multipart",
    )
    with override_settings(MAX_UPLOAD_BYTES=2):
        oversized = client.post(
            f"/api/v1/projects/{project.pk}/files",
            {"file": SimpleUploadedFile("large.txt", b"long")},
            format="multipart",
        )

    assert unsupported.status_code == 415
    assert unsupported.data["error"]["code"] == "unsupported_file_type"
    assert oversized.status_code == 413
    assert oversized.data["error"]["code"] == "file_too_large"
