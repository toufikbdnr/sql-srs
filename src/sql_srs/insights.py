"""Figures shown on the home page and the dashboard, as pure functions."""

from collections import Counter
from collections.abc import Container, Iterable, Mapping
from datetime import date, timedelta

from sql_srs.models import DayStats, Exercise, Progress
from sql_srs.review import LAST_LEVEL

# The exercises use 33 themes: too many to compare on one chart.
TOPICS = {
    "Joins": {"CROSS JOIN", "INNER JOIN", "LEFT JOIN", "OUTER JOIN", "SELF JOIN"},
    "Filters": {"WHERE", "HAVING", "QUALIFY", "FILTER"},
    "Aggregates": {"SUM", "AVG", "COUNT", "MAX"},
    "Grouping": {"GROUP BY"},
    "Grouping sets": {"GROUPING SETS", "ROLLUP", "CUBE"},
    "Windows": {"OVER", "PARTITION BY"},
    "Window frames": {"ROWS BETWEEN", "PRECEDING", "FOLLOWING", "CURRENT ROW"},
    "Ranking": {"ROW_NUMBER", "RANK", "DENSE_RANK"},
    "Sorting": {"ORDER BY", "DESC", "LIMIT"},
    "Expressions": {"CASE WHEN", "COALESCE", "CAST"},
    "CTEs": {"CTE"},
}


# An exercise is filed under its most advanced topic, the last one of this list.
# Filters and sorting only ever support another topic.
MAIN_TOPICS = (
    "Sorting",
    "Filters",
    "Joins",
    "Aggregates",
    "Grouping",
    "Expressions",
    "CTEs",
    "Windows",
    "Grouping sets",
    "Ranking",
    "Window frames",
)


def main_topic(exercise: Exercise) -> str:
    return max(topics_of(exercise), key=MAIN_TOPICS.index)


def topics_of(exercise: Exercise) -> list[str]:
    return [topic for topic, themes in TOPICS.items() if themes & set(exercise.themes)]


def average_level(
    exercises: Iterable[Exercise],
    progress: Mapping[int, Progress],
    themes: Container[str],
) -> float:
    """Average level of the exercises that use at least one of the themes."""
    levels = [
        progress[exercise.id].level
        for exercise in exercises
        if any(theme in themes for theme in exercise.themes)
    ]
    return sum(levels) / len(levels) if levels else 0.0


def topic_mastery(
    exercises: Iterable[Exercise], progress: Mapping[int, Progress]
) -> dict[str, float]:
    exercises = list(exercises)
    return {
        topic: average_level(exercises, progress, themes)
        for topic, themes in TOPICS.items()
    }


def streak(history: Iterable[date], today: date) -> int:
    """Count the days in a row with a review. Today may still be to come."""
    reviewed = set(history)
    day = today if today in reviewed else today - timedelta(days=1)
    count = 0
    while day in reviewed:
        count += 1
        day -= timedelta(days=1)
    return count


def success_rate(history: Mapping[date, DayStats]) -> float | None:
    done = sum(stats.done for stats in history.values())
    total = done + sum(stats.failed for stats in history.values())
    return done / total if total else None


def activity(
    history: Mapping[date, DayStats], today: date, weeks: int
) -> list[list[tuple[date, int] | None]]:
    """Return the reviews of each day, by weekday (Monday first) then by week.

    The last week is the current one: its days to come are None.
    """
    monday = today - timedelta(days=today.weekday())
    first = monday - timedelta(weeks=weeks - 1)
    calendar = []
    for weekday in range(7):
        days = [first + timedelta(weeks=week, days=weekday) for week in range(weeks)]
        calendar.append(
            [(d, _reviews(history, d)) if d <= today else None for d in days]
        )
    return calendar


def _reviews(history: Mapping[date, DayStats], day: date) -> int:
    stats = history.get(day)
    return stats.done + stats.failed if stats else 0


def upcoming_reviews(
    progress: Mapping[int, Progress], today: date, days: int
) -> dict[date, int]:
    """Number of reviews planned on each of the next days, from tomorrow."""
    planned = Counter(p.due for p in progress.values() if p.level < LAST_LEVEL)
    return {
        day: planned[day]
        for day in (today + timedelta(days=n) for n in range(1, days + 1))
    }
