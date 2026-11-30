"""XP awards, level thresholds, and achievement seed data."""

XP_TABLE = {
    "onboarding.completed": 50,
    "project.created": 20,
    "brief.confirmed": 20,
    "decision.approved": 30,
    "stage.completed": 100,
    "artifact.approved": 40,
    "export.created": 20,
    "project.completed": 200,
}

LEVEL_THRESHOLDS = [0, 100, 250, 500, 850, 1300, 1900, 2600, 3500, 4600]


def xp_for(event_type: str) -> int:
    """Return the base XP value for a domain event."""
    return XP_TABLE.get(event_type, 0)


def level_for(total_xp: int) -> int:
    """Return the learner's current XP level."""
    for index in range(len(LEVEL_THRESHOLDS) - 1, -1, -1):
        if total_xp >= LEVEL_THRESHOLDS[index]:
            if index == len(LEVEL_THRESHOLDS) - 1:
                return index + 1 + (total_xp - LEVEL_THRESHOLDS[index]) // 1200
            return index + 1
    return 1


def xp_into_level(total_xp: int) -> int:
    """Return XP earned within the current level."""
    level = level_for(total_xp)
    if level <= len(LEVEL_THRESHOLDS):
        threshold = LEVEL_THRESHOLDS[level - 1]
    else:
        threshold = LEVEL_THRESHOLDS[-1] + (level - len(LEVEL_THRESHOLDS)) * 1200
    return total_xp - threshold


def xp_for_next(total_xp: int) -> int:
    """Return XP needed to complete the current level."""
    level = level_for(total_xp)
    if level < len(LEVEL_THRESHOLDS):
        return LEVEL_THRESHOLDS[level] - LEVEL_THRESHOLDS[level - 1]
    return 1200
