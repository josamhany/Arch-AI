"""Development-only persistence model for the mentor mock."""

from django.db import models

from apps.contracts.enums import MentoringMode


class MockMentorState(models.Model):
    """Persist per-project state for the M1 mock mentor."""

    project = models.OneToOneField(
        "projects.Project",
        on_delete=models.CASCADE,
        primary_key=True,
        db_column="project_id",
    )
    stage_index = models.SmallIntegerField(default=0)
    turn_count = models.SmallIntegerField(default=0)
    messages = models.JSONField(default=list)
    decisions = models.JSONField(default=list)
    mode = models.CharField(max_length=12, default=MentoringMode.LEARN.value)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "mock_mentor_state"
