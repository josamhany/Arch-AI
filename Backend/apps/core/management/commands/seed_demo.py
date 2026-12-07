"""Seed demo users, instructor assignment, and a sample project in Requirements."""

import os
from uuid import uuid4

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.accounts.models import User
from apps.contracts.dtos import DomainEvent, ProjectBriefDTO
from apps.contracts.enums import CompetencyArea, EventType, Level, StageKey
from apps.contracts.registry import registry
from apps.gamification.services import GamificationService
from apps.instructor.models import InstructorAssignment
from apps.projects.models import Project
from apps.projects.services import BriefService, ProjectService


class Command(BaseCommand):
    """Create idempotent demo data for local testing and committee walkthroughs."""

    help = (
        "Seed demo learner, instructor, admin, assignment, and Support Chatbot project."
    )

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "--force",
            action="store_true",
            help="Allow running when DEBUG is False.",
        )

    def handle(self, *args, **options) -> None:
        if not settings.DEBUG and not options["force"]:
            raise CommandError(
                "Refusing to run seed_demo when DEBUG=False without --force."
            )

        if settings.SERVICE_BACKENDS.get("mentor") != "mock":
            raise CommandError(
                "seed_demo requires SERVICE_BACKENDS mentor=mock because it "
                "builds state with the mock mentor. Switch mentor to mock and "
                "restart the command."
            )

        password = os.environ.get("DEMO_PASSWORD") or os.environ.get(
            "SEED_DEMO_PASSWORD"
        )
        if not password:
            raise CommandError(
                "Set DEMO_PASSWORD (or SEED_DEMO_PASSWORD) before running seed_demo."
            )

        call_command("seed_onboarding")
        call_command("seed_achievements")

        with transaction.atomic():
            learner, created_learner = User.objects.get_or_create(
                email="learner@example.com",
                defaults={
                    "full_name": "Sara Ahmed",
                    "role": "learner",
                },
            )
            if created_learner:
                learner.set_password(password)
                learner.save(update_fields=["password"])

            learner.profile.apply_assessment(
                {
                    CompetencyArea.ARCHITECTURE.value: 60,
                    CompetencyArea.DATABASE.value: 40,
                    CompetencyArea.BACKEND.value: 80,
                    CompetencyArea.SECURITY.value: 55,
                    CompetencyArea.AI.value: 70,
                    CompetencyArea.DEVOPS.value: 45,
                },
                Level.INTERMEDIATE,
            )
            learner.profile.goals = (
                "Build an AI customer support assistant with clean architecture."
            )
            learner.profile.save(update_fields=["goals", "updated_at"])
            GamificationService.handle_onboarding(learner)

            instructor, created_inst = User.objects.get_or_create(
                email="instructor@example.com",
                defaults={
                    "full_name": "Dr. Hany Mansour",
                    "role": "instructor",
                },
            )
            if created_inst:
                instructor.set_password(password)
                instructor.save(update_fields=["password"])

            admin_user, created_admin = User.objects.get_or_create(
                email="admin@example.com",
                defaults={
                    "full_name": "Platform Admin",
                    "role": "instructor",
                    "is_staff": True,
                    "is_superuser": True,
                },
            )
            if created_admin:
                admin_user.set_password(password)
                admin_user.save(update_fields=["password"])

            InstructorAssignment.objects.get_or_create(
                instructor=instructor,
                learner=learner,
                defaults={"active": True},
            )

            project = Project.objects.filter(
                owner=learner,
                title="Support Chatbot",
            ).first()
            if project is None:
                project = ProjectService.create(
                    learner,
                    "Support Chatbot",
                    (
                        "An AI customer support assistant for a small online shop "
                        "that answers FAQs and tracks order status."
                    ),
                )
                brief = ProjectBriefDTO(
                    problem=(
                        "Online shop owners spend hours answering repetitive "
                        "customer support questions."
                    ),
                    target_users=["Shop owners", "Online shoppers"],
                    scope=[
                        "Answer product and shipping FAQs",
                        "Look up order status safely",
                        "Escalate complex tickets to human agents",
                    ],
                    assumptions=[
                        "English-first interface",
                        "PostgreSQL primary database",
                    ],
                    open_questions=[],
                    source_file_ids=[],
                )
                BriefService.update(project, brief.to_dict())
                BriefService.confirm(project, learner)

                # Advance mock mentor through discovery into requirements
                mentor = registry.mentor()
                mentor.start_discovery(learner.pk, project.pk, project.idea_text, [])
                mentor.start_discovery(learner.pk, project.pk, project.idea_text, [])
                mentor.send_message(
                    learner.pk,
                    project.pk,
                    "Our shop handles 200 support tickets per day.",
                    None,
                )
                reply = mentor.send_message(
                    learner.pk,
                    project.pk,
                    "We need order tracking and FAQ retrieval.",
                    None,
                )
                if reply.decision is not None:
                    opt_id = reply.decision.options[0].id
                    mentor.submit_decision(
                        learner.pk,
                        project.pk,
                        reply.decision.id,
                        opt_id,
                        (
                            "We will prioritize FAQ and order tracking first because "
                            "they resolve 80% of repetitive tickets."
                        ),
                    )
                registry.event_sink().publish(
                    DomainEvent(
                        event_id=uuid4(),
                        type=EventType.STAGE_STARTED,
                        occurred_at=project.created_at,
                        user_id=learner.pk,
                        project_id=project.pk,
                        stage_key=StageKey.REQUIREMENTS,
                        payload={
                            "progress_pct": 10,
                            "stage_key": StageKey.REQUIREMENTS.value,
                        },
                    )
                )

        self.stdout.write(
            self.style.SUCCESS(
                "Demo data ready: learner@example.com, instructor@example.com, "
                "admin@example.com (project: Support Chatbot)"
            )
        )
