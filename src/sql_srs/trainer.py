"""Link between the review rules and the storage: what the interface calls."""

from collections.abc import Iterable
from dataclasses import replace
from datetime import date, timedelta
from random import Random

from sql_srs import review
from sql_srs.models import DailyPlan, DayStats, Outcome, Progress, Tomorrow
from sql_srs.storage import ProgressStore

MAX_ADDED = 10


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
            added = self.store.load_added()
            drawn = review.draw_exercises(
                self.progress(), count, self.today, self._rng, added
            )
            plan = DailyPlan(self.today, drawn)
            self.store.save_plan(plan)
            self.store.save_added(())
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

    def added(self) -> tuple[int, ...]:
        """Exercises the user added to the review of tomorrow."""
        self.plan()  # a new day first takes those added the day before
        return self.store.load_added()

    def add_to_tomorrow(self, exercise_id: int) -> None:
        added = self.added()
        if exercise_id not in added and len(added) < MAX_ADDED:
            self.store.save_added((*added, exercise_id))

    def remove_from_tomorrow(self, exercise_id: int) -> None:
        self.store.save_added(tuple(i for i in self.added() if i != exercise_id))

    def tomorrow(self) -> Tomorrow:
        """Foresee the review of tomorrow, if nothing else is reviewed today."""
        added, progress = self.added(), self.progress()
        day = self.today + timedelta(days=1)
        count = self.store.load_settings().exercises_per_day
        total = len(review.draw_exercises(progress, count, day, self._rng, added))
        due = sum(review.is_due(p, day) for p in progress.values())
        extra = sum(not review.is_due(progress[i], day) for i in added)
        return Tomorrow(due=due, added=extra, new=total - due - extra)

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
