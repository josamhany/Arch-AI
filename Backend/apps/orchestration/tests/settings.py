"""Register the candidate app in the isolated test process only."""

from config.settings.test import *  # noqa: F403
from config.settings.test import INSTALLED_APPS as PLATFORM_APPS

INSTALLED_APPS = [*PLATFORM_APPS, "apps.orchestration.apps.OrchestrationConfig"]
