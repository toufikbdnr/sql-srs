"""Spaced repetition rules, as pure functions: no clock, no storage."""

from collections.abc import Collection, Mapping
from dataclasses import replace
from datetime import date, timedelta
from random import Random

from sql_srs.models import Progress

LAST_LEVEL = 7


def is_new(progress: Progress) -> bool:
    return progress.level == 0 and progress.due is None


def is_due(progress: Progress, today: date) -> bool:
    """Tell if a review is planned today or late. Mastered exercises never are."""
    return (
        progress.due is not None
        and progress.due <= today
        and progress.level < LAST_LEVEL
    )


def draw_exercises(
    progress: Mapping[int, Progress],
    count: int,
    today: date,
    rng: Random,
    added: Collection[int] = (),
) -> tuple[int, ...]:
    """Pick the due exercises, those added by the user, then new ones up to `count`."""
    due = sorted(
        (i for i, p in progress.items() if is_due(p, today)),
        key=lambda i: (progress[i].due, i),
    )
    chosen = [*due, *(i for i in added if i in progress and i not in due)]
    new = sorted(i for i, p in progress.items() if is_new(p) and i not in chosen)
    missing = min(max(count - len(chosen), 0), len(new))
    return (*chosen, *rng.sample(new, missing))


def succeed(progress: Progress, intervals: tuple[int, ...], today: date) -> Progress:
    """Raise the level, and wait for the delay of the level just passed."""
    delay = intervals[min(progress.level, len(intervals) - 1)]
    level = min(progress.level + 1, LAST_LEVEL)
    return _reviewed(progress, level, delay, today)


def fail(progress: Progress, today: date) -> Progress:
    """Go back to level 0, with a review tomorrow."""
    return _reviewed(progress, 0, 1, today)


def take_hint(progress: Progress) -> Progress:
    return replace(progress, level=max(progress.level - 1, 0))


def choose_level(
    progress: Progress, level: int, intervals: tuple[int, ...], today: date
) -> Progress:
    """Replace the level just reached by a lower one, to review sooner."""
    return replace(progress, level=level, due=today + timedelta(days=intervals[level]))


def total_level(progress: Mapping[int, Progress]) -> int:
    return sum(p.level for p in progress.values())


def _reviewed(progress: Progress, level: int, delay: int, today: date) -> Progress:
    return Progress(
        level=level,
        reviews=progress.reviews + 1,
        last_reviewed=today,
        due=today + timedelta(days=delay),
    )
