"""Onboarding score calculations."""

from collections.abc import Mapping, Sequence

from apps.contracts.enums import CompetencyArea, Level


def compute_scores(
    questions: Sequence[object],
    answers: Mapping[str, str],
) -> dict[str, int]:
    """Return weighted correct-answer percentages for every competency area."""
    totals = {area.value: 0 for area in CompetencyArea}
    earned = {area.value: 0 for area in CompetencyArea}
    for question in questions:
        area = question.area
        weight = question.weight
        totals[area] += weight
        if answers.get(str(question.pk)) == question.correct_option_id:
            earned[area] += weight
    return {
        area: round(100 * earned[area] / totals[area]) if totals[area] else 0
        for area in totals
    }


def level_from_scores(scores: Mapping[str, int]) -> Level:
    """Return the onboarding level from the overall assessment percentage."""
    overall = round(sum(scores.values()) / len(scores)) if scores else 0
    if overall < 40:
        return Level.BEGINNER
    if overall < 75:
        return Level.INTERMEDIATE
    return Level.ADVANCED


def weakest_areas(scores: Mapping[str, int]) -> list[str]:
    """Return every competency area tied for the lowest score."""
    if not scores:
        return []
    lowest = min(scores.values())
    return [area for area, score in scores.items() if score == lowest]
