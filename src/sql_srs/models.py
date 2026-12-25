"""Data exchanged between the review logic, the storage and the interface."""

from dataclasses import dataclass, field
from datetime import date
from typing import Literal

Outcome = Literal["done", "failed"]
Difficulty = Literal["easy", "medium", "hard"]


@dataclass(frozen=True)
class Exercise:
    id: int
    title: str
    difficulty: Difficulty
    question: str
    tables: tuple[str, ...]
    themes: tuple[str, ...]
    answer: str


@dataclass(frozen=True)
class Progress:
    """Progress on one exercise. A new exercise has no dates."""

    level: int = 0
    reviews: int = 0
    last_reviewed: date | None = None
    due: date | None = None


@dataclass(frozen=True)
class Settings:
    exercises_per_day: int = 5
    # Days to wait after a success at level 0, 1, 2...
    intervals: tuple[int, ...] = (1, 2, 4, 8, 16, 32, 64)


@dataclass(frozen=True)
class DailyPlan:
    """Exercises drawn for one day, and the outcome of those already reviewed."""

    day: date
    exercise_ids: tuple[int, ...]
    outcomes: dict[int, Outcome] = field(default_factory=dict)

    @property
    def remaining(self) -> tuple[int, ...]:
        return tuple(i for i in self.exercise_ids if i not in self.outcomes)

    def count(self, outcome: Outcome) -> int:
        return list(self.outcomes.values()).count(outcome)


@dataclass(frozen=True)
class Tomorrow:
    """Number of exercises foreseen tomorrow, by the reason they are there."""

    due: int
    added: int
    new: int

    @property
    def total(self) -> int:
        return self.due + self.added + self.new


@dataclass(frozen=True)
class DayStats:
    """Results of one day, kept to draw the progress over time."""

    total_level: int
    done: int
    failed: int
