"""Instructor-to-learner assignment records."""

from uuid import uuid4

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone


class InstructorAssignment(models.Model):
    """An active or inactive instructor assignment."""

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="learner_assignments",
    )
    learner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="instructor_assignments",
    )
    active = models.BooleanField(default=True)
    assigned_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "instructor_assignments"
        constraints = [
            models.UniqueConstraint(
                fields=["instructor", "learner"],
                name="instructor_learner_uniq",
            ),
            models.CheckConstraint(
                condition=~Q(instructor=models.F("learner")),
                name="instructor_learner_distinct",
            ),
        ]
        indexes = [
            models.Index(fields=["learner"], name="assignment_learner_idx"),
            models.Index(
                fields=["instructor", "active"],
                name="assign_instructor_active_idx",
            ),
        ]

    def clean(self) -> None:
        """Require the assigned account roles to match the relationship."""
        errors = {}
        if self.instructor_id and self.instructor.role != "instructor":
            errors["instructor"] = "The assigned account must be an instructor."
        if self.learner_id and self.learner.role != "learner":
            errors["learner"] = "The assigned account must be a learner."
        if errors:
            raise ValidationError(errors)
