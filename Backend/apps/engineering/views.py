"""Member-authenticated delivery for private project exports."""

from django.http import FileResponse
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.core.exceptions import Conflict, NotFound
from apps.projects.selectors import get_project_for_user

from .models import ExportRecord


class ExportDownloadView(APIView):
    """Stream a ready ZIP only to a member of its project."""

    permission_classes = [IsAuthenticated]

    def get(self, request, project_id, export_id):
        project = get_project_for_user(request.user, project_id)
        export = ExportRecord.objects.filter(
            project=project,
            pk=export_id,
        ).first()
        if export is None:
            raise NotFound("Export was not found.")
        if not export.file or export.status != "ready":
            raise Conflict("The export is not ready for download.")
        try:
            stream = export.file.open("rb")
        except FileNotFoundError as exc:
            raise NotFound("The export file is no longer available.") from exc
        response = FileResponse(
            stream,
            as_attachment=True,
            filename=f"project-{project.pk}.zip",
            content_type="application/zip",
        )
        response["Cache-Control"] = "private, no-store"
        return response
