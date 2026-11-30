"""Assign a learner to an instructor."""

from django.core.management.base import BaseCommand, CommandError

from apps.accounts.models import User
from apps.instructor.models import InstructorAssignment


class Command(BaseCommand):
    """Create or reactivate an instructor-to-learner assignment."""

    help = "Assign an active learner to an instructor by email."

    def add_arguments(self, parser) -> None:
        parser.add_argument("--instructor", required=True, help="Instructor email.")
        parser.add_argument("--learner", required=True, help="Learner email.")

    def handle(self, *args, **options) -> None:
        inst_email = options["instructor"].strip().lower()
        learner_email = options["learner"].strip().lower()

        instructor = User.objects.filter(email__iexact=inst_email).first()
        if instructor is None or not instructor.is_instructor:
            raise CommandError(f"Instructor {inst_email!r} was not found.")

        learner = User.objects.filter(email__iexact=learner_email).first()
        if learner is None or not learner.is_learner:
            raise CommandError(f"Learner {learner_email!r} was not found.")

        assignment, _ = InstructorAssignment.objects.update_or_create(
            instructor=instructor,
            learner=learner,
            defaults={"active": True},
        )
        self.stdout.write(
            self.style.SUCCESS(
                f"Assigned {learner.email} to {instructor.email} ({assignment.pk})."
            )
        )
