"""Link between the review rules and the storage: what the interface calls."""

from collections.abc import Iterable
from dataclasses import replace
from datetime import date
from random import Random

from sql_srs import review
from sql_srs.models import DailyPlan, DayStats, Outcome, Progress
from sql_srs.storage import ProgressStore

MAX_PLANNED_FOR_TOMORROW = 10


class Trainer:
    def __init__(
        self,
        store: ProgressStore,
        exercise_ids: Iterable[int],
        today: date,
        rng: Random | None = None,
    ) -> None:
        self.store = store
        self.today = today
        self._exercise_ids = tuple(exercise_ids)
        self._rng = rng or Random()

    def progress(self) -> dict[int, Progress]:
        """Progress on every exercise, including those never seen."""
        saved = self.store.load_progress()
        return {i: saved.get(i, Progress()) for i in self._exercise_ids}

    def plan(self) -> DailyPlan:
        """Exercises of the day, drawn the first time they are asked for."""
        plan = self.store.load_plan()
        if plan is None or plan.day != self.today:
            count = self.store.load_settings().exercises_per_day
            drawn = review.draw_exercises(self.progress(), count, self.today, self._rng)
            plan = DailyPlan(self.today, drawn)
            self.store.save_plan(plan)
        return plan

    def succeed(self, exercise_id: int) -> Progress:
        intervals = self.store.load_settings().intervals
        current = self.progress()[exercise_id]
        return self._record(
            exercise_id, "done", review.succeed(current, intervals, self.today)
        )

    def fail(self, exercise_id: int) -> Progress:
        current = self.progress()[exercise_id]
        return self._record(exercise_id, "failed", review.fail(current, self.today))

    def take_hint(self, exercise_id: int) -> Progress:
        progress = review.take_hint(self.progress()[exercise_id])
        self.store.save_progress(exercise_id, progress)
        return progress

    def choose_level(self, exercise_id: int, level: int) -> Progress:
        intervals = self.store.load_settings().intervals
        progress = review.choose_level(
            self.progress()[exercise_id], level, intervals, self.today
        )
        self._save(exercise_id, progress, self.plan())
        return progress

    def can_plan_for_tomorrow(self, exercise_id: int) -> bool:
        """Only new exercises can be planned, up to a daily limit."""
        progress = self.progress()
        planned = [
            p for p in progress.values() if p.due and p.level == 0 and not p.reviews
        ]
        return (
            review.is_new(progress[exercise_id])
            and len(planned) < MAX_PLANNED_FOR_TOMORROW
        )

    def plan_for_tomorrow(self, exercise_id: int) -> None:
        current = self.progress()[exercise_id]
        self.store.save_progress(
            exercise_id, review.plan_for_tomorrow(current, self.today)
        )

    def _record(
        self, exercise_id: int, outcome: Outcome, progress: Progress
    ) -> Progress:
        plan = self.plan()
        if exercise_id in plan.outcomes:  # already reviewed today
            return self.progress()[exercise_id]
        plan = replace(plan, outcomes={**plan.outcomes, exercise_id: outcome})
        self._save(exercise_id, progress, plan)
        return progress

    def _save(self, exercise_id: int, progress: Progress, plan: DailyPlan) -> None:
        total = review.total_level({**self.progress(), exercise_id: progress})
        stats = DayStats(total, plan.count("done"), plan.count("failed"))
        self.store.save_review(exercise_id, progress, plan, stats)
