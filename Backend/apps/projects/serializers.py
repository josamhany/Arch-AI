"""Project, membership, and uploaded-file response serializers."""

from rest_framework import serializers

from .models import Project, ProjectFile, ProjectMember


class ProjectWriteSerializer(serializers.Serializer):
    """Validate project create and update fields."""

    title = serializers.CharField(min_length=3, max_length=200)
    idea_text = serializers.CharField(required=False, allow_blank=True)


class ProjectPatchSerializer(serializers.Serializer):
    """Validate editable project fields."""

    title = serializers.CharField(min_length=3, max_length=200, required=False)
    idea_text = serializers.CharField(required=False, allow_blank=True)


class ProjectSerializer(serializers.ModelSerializer):
    """Return a project with caller role and owner identity."""

    role = serializers.SerializerMethodField()
    owner = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = (
            "id",
            "title",
            "idea_text",
            "status",
            "brief_confirmed",
            "cached_stage_key",
            "cached_progress_pct",
            "role",
            "owner",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields

    def get_role(self, obj) -> str | None:
        request = self.context.get("request")
        return obj.role_of(request.user) if request else None

    def get_owner(self, obj) -> dict:
        return {"id": str(obj.owner_id), "full_name": obj.owner.full_name}


class MemberCreateSerializer(serializers.Serializer):
    """Validate project member additions."""

    email = serializers.EmailField()
    role = serializers.ChoiceField(choices=("collaborator", "reviewer"))


class ProjectMemberSerializer(serializers.ModelSerializer):
    """Return a membership and the exact user fields in the API contract."""

    user = serializers.SerializerMethodField()

    class Meta:
        model = ProjectMember
        fields = ("user", "role", "added_at")

    def get_user(self, obj) -> dict:
        return {
            "id": str(obj.user_id),
            "full_name": obj.user.full_name,
            "email": obj.user.email,
        }


class ProjectFileSerializer(serializers.ModelSerializer):
    """Return safe uploaded-file metadata and its authenticated URL."""

    text_preview = serializers.SerializerMethodField()
    download_url = serializers.SerializerMethodField()

    class Meta:
        model = ProjectFile
        fields = (
            "id",
            "original_name",
            "mime_type",
            "size_bytes",
            "extraction_status",
            "text_preview",
            "created_at",
            "download_url",
        )

    def get_text_preview(self, obj) -> str:
        return obj.text_preview()

    def get_download_url(self, obj) -> str:
        return f"/api/v1/projects/{obj.project_id}/files/{obj.pk}/download"


class DiscoveryStartSerializer(serializers.Serializer):
    """Validate the discovery request forwarded to MentorPort."""

    idea_text = serializers.CharField(min_length=20, max_length=5000)
    file_ids = serializers.ListField(
        child=serializers.UUIDField(),
        required=False,
        default=list,
    )


class BriefUpdateSerializer(serializers.Serializer):
    """Validate learner-edited brief fields."""

    problem = serializers.CharField(required=False, allow_blank=True)
    target_users = serializers.ListField(
        child=serializers.CharField(),
        required=False,
    )
    scope = serializers.ListField(child=serializers.CharField(), required=False)
    assumptions = serializers.ListField(
        child=serializers.CharField(),
        required=False,
    )
    open_questions = serializers.ListField(
        child=serializers.CharField(),
        required=False,
    )
    source_file_ids = serializers.ListField(
        child=serializers.UUIDField(),
        required=False,
    )
