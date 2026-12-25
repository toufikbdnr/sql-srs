"""Progress kept in memory: used by the online demo, one store per visitor."""

from datetime import date

from sql_srs.models import DailyPlan, DayStats, Progress, Settings


class MemoryStore:
    def __init__(self) -> None:
        self._progress: dict[int, Progress] = {}
        self._settings = Settings()
        self._plan: DailyPlan | None = None
        self._added: tuple[int, ...] = ()
        self._history: dict[date, DayStats] = {}

    def load_progress(self) -> dict[int, Progress]:
        return dict(self._progress)

    def save_progress(self, exercise_id: int, progress: Progress) -> None:
        self._progress[exercise_id] = progress

    def load_settings(self) -> Settings:
        return self._settings

    def save_settings(self, settings: Settings) -> None:
        self._settings = settings

    def load_plan(self) -> DailyPlan | None:
        return self._plan

    def save_plan(self, plan: DailyPlan) -> None:
        self._plan = plan

    def load_added(self) -> tuple[int, ...]:
        return self._added

    def save_added(self, exercise_ids: tuple[int, ...]) -> None:
        self._added = exercise_ids

    def load_history(self) -> dict[date, DayStats]:
        return dict(sorted(self._history.items()))

    def save_day(self, day: date, stats: DayStats) -> None:
        self._history[day] = stats

    def save_review(
        self, exercise_id: int, progress: Progress, plan: DailyPlan, stats: DayStats
    ) -> None:
        self.save_progress(exercise_id, progress)
        self.save_plan(plan)
        self.save_day(plan.day, stats)
