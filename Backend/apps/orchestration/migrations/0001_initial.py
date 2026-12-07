import uuid

from django.conf import settings
from django.db import migrations, models
from django.db.models import F, Q


class Migration(migrations.Migration):
    initial = True
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("projects", "0001_initial"),
    ]
    operations = [
        migrations.CreateModel(
            name="ProjectStage",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        primary_key=True,
                        default=uuid.uuid4,
                        editable=False,
                        serialize=False,
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "project",
                    models.ForeignKey("projects.Project", on_delete=models.CASCADE),
                ),
                (
                    "key",
                    models.CharField(
                        max_length=32,
                        choices=[
                            ("discovery", "Discovery"),
                            ("requirements", "Requirements"),
                            ("architecture", "Architecture"),
                            ("database", "Database"),
                            ("ai_integration", "Ai Integration"),
                            ("backend_api", "Backend Api"),
                            ("frontend_ux", "Frontend Ux"),
                            ("qa_security", "Qa Security"),
                            ("devops", "Devops"),
                            ("final_review", "Final Review"),
                        ],
                    ),
                ),
                ("position", models.PositiveSmallIntegerField()),
                (
                    "status",
                    models.CharField(
                        max_length=16,
                        choices=[
                            ("locked", "Locked"),
                            ("current", "Current"),
                            ("in_review", "In Review"),
                            ("completed", "Completed"),
                        ],
                    ),
                ),
                ("started_at", models.DateTimeField(null=True)),
                ("completed_at", models.DateTimeField(null=True)),
            ],
            options={
                "db_table": "project_stages",
                "constraints": [
                    models.UniqueConstraint(
                        fields=["project", "key"], name="m2_stage_key"
                    ),
                    models.UniqueConstraint(
                        fields=["project", "position"], name="m2_stage_position"
                    ),
                    models.UniqueConstraint(
                        fields=["project"],
                        condition=Q(status__in=["current", "in_review"]),
                        name="m2_one_active_stage",
                    ),
                    models.CheckConstraint(
                        condition=Q(position__range=(1, 10)), name="m2_stage_range"
                    ),
                    models.CheckConstraint(
                        condition=Q(
                            key__in=[
                                "discovery",
                                "requirements",
                                "architecture",
                                "database",
                                "ai_integration",
                                "backend_api",
                                "frontend_ux",
                                "qa_security",
                                "devops",
                                "final_review",
                            ]
                        ),
                        name="m2_stage_known",
                    ),
                    models.CheckConstraint(
                        condition=(
                            Q(
                                status="locked",
                                started_at__isnull=True,
                                completed_at__isnull=True,
                            )
                            | Q(
                                status__in=["current", "in_review"],
                                started_at__isnull=False,
                                completed_at__isnull=True,
                            )
                            | Q(
                                status="completed",
                                started_at__isnull=False,
                                completed_at__isnull=False,
                                completed_at__gte=F("started_at"),
                            )
                        ),
                        name="m2_stage_times",
                    ),
                ],
            },
        ),
        migrations.CreateModel(
            name="Decision",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        primary_key=True,
                        default=uuid.uuid4,
                        editable=False,
                        serialize=False,
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "stage",
                    models.ForeignKey(
                        "orchestration.projectstage", on_delete=models.CASCADE
                    ),
                ),
                ("card_key", models.CharField(max_length=64)),
                ("question", models.TextField()),
                (
                    "status",
                    models.CharField(
                        max_length=20,
                        choices=[
                            ("open", "Open"),
                            ("submitted", "Submitted"),
                            ("needs_revision", "Needs Revision"),
                            ("approved", "Approved"),
                        ],
                        default="open",
                    ),
                ),
                ("selected_option_key", models.CharField(max_length=64, null=True)),
                ("justification", models.TextField(blank=True, default="")),
                ("feedback", models.TextField(blank=True, default="")),
                ("attempts", models.PositiveIntegerField(default=0)),
                (
                    "submitted_by",
                    models.ForeignKey(
                        settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT
                    ),
                ),
                ("decided_at", models.DateTimeField(null=True)),
            ],
            options={
                "db_table": "decisions",
                "constraints": [
                    models.UniqueConstraint(
                        fields=["stage", "card_key"], name="m2_stage_card"
                    ),
                    models.CheckConstraint(
                        condition=(
                            Q(status="approved", decided_at__isnull=False)
                            | Q(
                                status__in=["open", "submitted", "needs_revision"],
                                decided_at__isnull=True,
                            )
                        ),
                        name="m2_decision_outcome",
                    ),
                ],
                "indexes": [
                    models.Index(
                        fields=["stage", "created_at", "id"],
                        name="m2_stage_decision_order",
                    )
                ],
            },
        ),
        migrations.CreateModel(
            name="DecisionOption",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        primary_key=True,
                        default=uuid.uuid4,
                        editable=False,
                        serialize=False,
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "decision",
                    models.ForeignKey(
                        "orchestration.decision", on_delete=models.CASCADE
                    ),
                ),
                ("key", models.CharField(max_length=64)),
                ("position", models.PositiveSmallIntegerField()),
                ("label", models.CharField(max_length=255)),
                ("pros", models.JSONField(default=list)),
                ("cons", models.JSONField(default=list)),
            ],
            options={
                "db_table": "decision_options",
                "constraints": [
                    models.UniqueConstraint(
                        fields=["decision", "key"], name="m2_option_key"
                    ),
                    models.UniqueConstraint(
                        fields=["decision", "position"], name="m2_option_position"
                    ),
                    models.CheckConstraint(
                        condition=Q(position__gte=1), name="m2_option_one_based"
                    ),
                ],
            },
        ),
        migrations.CreateModel(
            name="StageApproval",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        primary_key=True,
                        default=uuid.uuid4,
                        editable=False,
                        serialize=False,
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "stage",
                    models.OneToOneField(
                        "orchestration.projectstage", on_delete=models.CASCADE
                    ),
                ),
                (
                    "triggered_by",
                    models.ForeignKey(
                        settings.AUTH_USER_MODEL, on_delete=models.PROTECT
                    ),
                ),
                ("basis", models.CharField(max_length=32)),
                (
                    "decision",
                    models.ForeignKey(
                        "orchestration.decision", null=True, on_delete=models.RESTRICT
                    ),
                ),
                ("evidence", models.JSONField(default=dict)),
                ("policy_version", models.CharField(max_length=64)),
                ("approved_at", models.DateTimeField()),
            ],
            options={
                "db_table": "stage_approvals",
            },
        ),
        migrations.CreateModel(
            name="AgentRun",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        primary_key=True,
                        default=uuid.uuid4,
                        editable=False,
                        serialize=False,
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "project",
                    models.ForeignKey("projects.Project", on_delete=models.CASCADE),
                ),
                (
                    "stage",
                    models.ForeignKey(
                        "orchestration.projectstage", on_delete=models.CASCADE
                    ),
                ),
                (
                    "actor",
                    models.ForeignKey(
                        settings.AUTH_USER_MODEL, on_delete=models.PROTECT
                    ),
                ),
                ("agent_key", models.CharField(max_length=64)),
                (
                    "mode",
                    models.CharField(
                        max_length=16,
                        choices=[
                            ("learn", "Learn"),
                            ("pair", "Pair"),
                            ("assist", "Assist"),
                            ("review", "Review"),
                            ("recovery", "Recovery"),
                        ],
                    ),
                ),
                (
                    "status",
                    models.CharField(
                        max_length=16,
                        choices=[(s, s) for s in ("running", "succeeded", "failed")],
                    ),
                ),
                ("input_version", models.PositiveBigIntegerField()),
                ("started_at", models.DateTimeField()),
                ("lease_until", models.DateTimeField()),
                ("finished_at", models.DateTimeField(null=True)),
                ("tokens_used", models.PositiveIntegerField(null=True)),
                ("error_code", models.CharField(max_length=64, blank=True)),
            ],
            options={
                "db_table": "agent_runs",
                "indexes": [
                    models.Index(
                        fields=["project", "agent_key", "status"], name="m2_run_summary"
                    )
                ],
                "constraints": [
                    models.UniqueConstraint(
                        fields=["project"],
                        condition=Q(status="running"),
                        name="m2_one_running_turn",
                    ),
                ],
            },
        ),
        migrations.CreateModel(
            name="MentorMessage",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        primary_key=True,
                        default=uuid.uuid4,
                        editable=False,
                        serialize=False,
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "project",
                    models.ForeignKey("projects.Project", on_delete=models.CASCADE),
                ),
                (
                    "stage",
                    models.ForeignKey(
                        "orchestration.projectstage",
                        null=True,
                        on_delete=models.CASCADE,
                    ),
                ),
                (
                    "author",
                    models.ForeignKey(
                        settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT
                    ),
                ),
                (
                    "run",
                    models.ForeignKey(
                        "orchestration.agentrun", null=True, on_delete=models.RESTRICT
                    ),
                ),
                (
                    "decision",
                    models.ForeignKey(
                        "orchestration.decision", null=True, on_delete=models.RESTRICT
                    ),
                ),
                ("sequence", models.PositiveBigIntegerField()),
                (
                    "role",
                    models.CharField(
                        max_length=12,
                        choices=[
                            ("user", "User"),
                            ("mentor", "Mentor"),
                            ("system", "System"),
                        ],
                    ),
                ),
                (
                    "mode",
                    models.CharField(
                        max_length=16,
                        choices=[
                            ("learn", "Learn"),
                            ("pair", "Pair"),
                            ("assist", "Assist"),
                            ("review", "Review"),
                            ("recovery", "Recovery"),
                        ],
                    ),
                ),
                ("content_md", models.TextField()),
                ("sources", models.JSONField(default=list)),
            ],
            options={
                "db_table": "mentor_messages",
                "constraints": [
                    models.UniqueConstraint(
                        fields=["project", "sequence"], name="m2_message_sequence"
                    ),
                    models.CheckConstraint(
                        condition=~Q(role="user") | Q(author__isnull=False),
                        name="m2_message_author",
                    ),
                ],
            },
        ),
        migrations.CreateModel(
            name="WorkflowCheckpoint",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        primary_key=True,
                        default=uuid.uuid4,
                        editable=False,
                        serialize=False,
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "project",
                    models.ForeignKey("projects.Project", on_delete=models.CASCADE),
                ),
                ("version", models.PositiveBigIntegerField()),
                ("kind", models.CharField(max_length=32)),
                (
                    "actor",
                    models.ForeignKey(
                        settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT
                    ),
                ),
                (
                    "decision",
                    models.ForeignKey(
                        "orchestration.decision", null=True, on_delete=models.RESTRICT
                    ),
                ),
                ("attempt_no", models.PositiveIntegerField(null=True)),
                ("dedupe_key", models.CharField(max_length=160, null=True)),
                ("data", models.JSONField(default=dict)),
                ("events", models.JSONField(default=list)),
                ("delivered_count", models.PositiveSmallIntegerField(default=0)),
            ],
            options={
                "db_table": "workflow_checkpoints",
                "indexes": [
                    models.Index(
                        fields=["project", "kind", "version"],
                        name="m2_checkpoint_lookup",
                    )
                ],
                "constraints": [
                    models.UniqueConstraint(
                        fields=["project", "version"], name="m2_checkpoint_version"
                    ),
                    models.UniqueConstraint(
                        fields=["project", "dedupe_key"], name="m2_checkpoint_dedupe"
                    ),
                    models.UniqueConstraint(
                        fields=["project"],
                        condition=Q(kind="brief_confirmed"),
                        name="m2_one_confirmed_brief",
                    ),
                    models.UniqueConstraint(
                        fields=["decision", "attempt_no", "kind"],
                        name="m2_checkpoint_attempt",
                    ),
                ],
            },
        ),
    ]
