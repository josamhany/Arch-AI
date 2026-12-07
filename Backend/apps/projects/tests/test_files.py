"""Upload and authenticated download tests."""

import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework.test import APIClient

from apps.intelligence.services import KnowledgeService
from apps.projects.models import Project, ProjectMember

pytestmark = pytest.mark.django_db


def pdf_fixture(text="ArchAI PDF extraction fixture."):
    stream = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode()
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>"
        ),
        b"<< /Length "
        + str(len(stream)).encode()
        + b" >>\nstream\n"
        + stream
        + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    output = bytearray(b"%PDF-1.4\n")
    offsets = []
    for index, value in enumerate(objects, start=1):
        offsets.append(len(output))
        output.extend(f"{index} 0 obj\n".encode())
        output.extend(value)
        output.extend(b"\nendobj\n")
    xref_offset = len(output)
    output.extend(f"xref\n0 {len(objects) + 1}\n".encode())
    output.extend(b"0000000000 65535 f \n")
    for offset in offsets:
        output.extend(f"{offset:010d} 00000 n \n".encode())
    output.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_offset}\n%%EOF\n"
        ).encode()
    )
    return bytes(output)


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
        assert uploaded.data["extraction_status"] == "ok"
        assert uploaded.data["text_preview"] == "Project proposal"
        download = client.get(uploaded.data["download_url"])

    assert download.status_code == 200
    assert download["Content-Disposition"].startswith("attachment;")
    assert download["X-Content-Type-Options"] == "nosniff"


def test_upload_extracts_text_from_a_real_pdf_fixture(tmp_path, monkeypatch):
    user = get_user_model().objects.create_user(
        "pdfowner@example.test",
        "ArchAI-Secure-Password-42!",
    )
    project = Project.objects.create(owner=user, title="PDF project")
    ProjectMember.objects.create(project=project, user=user, role="owner")
    client = APIClient()
    client.force_authenticate(user)
    monkeypatch.setattr(
        "apps.projects.services.registry.knowledge",
        lambda: KnowledgeService(),
    )
    upload = SimpleUploadedFile(
        "proposal.pdf",
        pdf_fixture(),
        content_type="application/pdf",
    )

    with override_settings(MEDIA_ROOT=tmp_path):
        response = client.post(
            f"/api/v1/projects/{project.pk}/files",
            {"file": upload},
            format="multipart",
        )

    assert response.status_code == 201
    assert response.data["extraction_status"] == "ok"
    assert "ArchAI PDF extraction fixture" in response.data["text_preview"]


def test_corrupt_pdf_upload_is_retained_with_failed_extraction(tmp_path, monkeypatch):
    user = get_user_model().objects.create_user(
        "corruptpdf@example.test",
        "ArchAI-Secure-Password-42!",
    )
    project = Project.objects.create(owner=user, title="Corrupt PDF project")
    ProjectMember.objects.create(project=project, user=user, role="owner")
    client = APIClient()
    client.force_authenticate(user)
    monkeypatch.setattr(
        "apps.projects.services.registry.knowledge",
        lambda: KnowledgeService(),
    )
    upload = SimpleUploadedFile(
        "corrupt.pdf",
        b"%PDF-1.4\nnot a valid PDF",
        content_type="application/pdf",
    )

    with override_settings(MEDIA_ROOT=tmp_path):
        response = client.post(
            f"/api/v1/projects/{project.pk}/files",
            {"file": upload},
            format="multipart",
        )

    assert response.status_code == 201
    assert response.data["extraction_status"] == "failed"
    assert response.data["text_preview"] == ""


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
