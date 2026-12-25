"""Storage of the user's progress, behind a single interface."""

from datetime import date
from typing import Protocol

from sql_srs.models import DailyPlan, DayStats, Progress, Settings
from sql_srs.storage.memory import MemoryStore
from sql_srs.storage.sqlite import SqliteStore

__all__ = ["MemoryStore", "ProgressStore", "SqliteStore"]


class ProgressStore(Protocol):
    def load_progress(self) -> dict[int, Progress]: ...

    def save_progress(self, exercise_id: int, progress: Progress) -> None: ...

    def load_settings(self) -> Settings: ...

    def save_settings(self, settings: Settings) -> None: ...

    def load_plan(self) -> DailyPlan | None: ...

    def save_plan(self, plan: DailyPlan) -> None: ...

    def load_added(self) -> tuple[int, ...]:
        """Exercises added by the user to the next daily plan."""
        ...

    def save_added(self, exercise_ids: tuple[int, ...]) -> None: ...

    def load_history(self) -> dict[date, DayStats]: ...

    def save_review(
        self, exercise_id: int, progress: Progress, plan: DailyPlan, stats: DayStats
    ) -> None:
        """Save all the effects of one review, or none of them."""
        ...
