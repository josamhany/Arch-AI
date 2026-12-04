"""Internal pre-execution check for trusted M4 callers."""

from django.conf import settings
from django.db import transaction
from django.utils.module_loading import import_string

from apps.contracts.enums import StageKey
from apps.core.exceptions import PermissionDenied

from .events import append_checkpoint
from .models import ProjectStage, StageApproval


class ToolAuthorization:
    def __init__(self, rules=None, actor_allowed=None):
        self.rules = (
            getattr(settings, "M2_TOOL_STAGE_RULES", {}) if rules is None else rules
        )
        self.actor_allowed = (
            getattr(settings, "M2_TOOL_ACTOR_POLICY", None)
            if actor_allowed is None
            else actor_allowed
        )

    @transaction.atomic
    def authorize(self, *, project_id, user_id, tool_key):
        stages = (
            self.rules.get(tool_key)
            if isinstance(self.rules, dict) and isinstance(tool_key, str)
            else None
        )
        if (
            not isinstance(stages, (list, tuple))
            or not stages
            or not all(s in [k.value for k in StageKey] for s in stages)
        ):
            raise PermissionDenied("Unknown tool or prerequisites.")
        root = (
            ProjectStage.objects.select_for_update()
            .filter(project_id=project_id, key="discovery")
            .first()
        )
        if (
            not root
            or not ProjectStage.objects.filter(
                project_id=project_id, status="current"
            ).exists()
        ):
            raise PermissionDenied("No active workflow.")
        try:
            policy = self.actor_allowed
            if isinstance(policy, str):
                policy = import_string(policy)
            permitted = (
                callable(policy)
                and policy(project_id=project_id, user_id=user_id, tool_key=tool_key)
                is True
            )
        except Exception:
            permitted = False
        if not permitted:
            raise PermissionDenied("Tool execution is not authorized for this actor.")
        approvals = dict(
            StageApproval.objects.filter(
                stage__project_id=project_id,
                stage__key__in=stages,
                stage__status="completed",
            ).values_list("stage__key", "pk")
        )
        if set(approvals) != set(stages):
            raise PermissionDenied("Required stage approvals are missing.")
        row = append_checkpoint(
            project_id,
            "tool_authorized",
            actor_id=user_id,
            data={
                "tool": tool_key,
                "approvals": {key: str(pk) for key, pk in approvals.items()},
            },
        )
        return row.pk
