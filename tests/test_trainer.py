from datetime import date, timedelta
from random import Random

import pytest

from sql_srs.models import DayStats, Progress
from sql_srs.storage import MemoryStore
from sql_srs.trainer import Trainer

TODAY = date(2026, 3, 10)


@pytest.fixture
def store():
    return MemoryStore()


def open_app(store, days=0, exercises=range(1, 21)):
    return Trainer(store, exercises, TODAY + timedelta(days=days), Random(0))


def test_plan_stays_the_same_all_day(store):
    plan = open_app(store).plan()
    assert len(plan.exercise_ids) == 5
    assert open_app(store).plan() == plan


def test_success_is_recorded_with_the_statistics(store):
    first = open_app(store).plan().exercise_ids[0]
    open_app(store).succeed(first)
    assert store.load_progress()[first].level == 1
    assert first not in open_app(store).plan().remaining
    assert store.load_history() == {TODAY: DayStats(1, 1, 0)}


def test_same_exercise_counts_once_a_day(store):
    trainer = open_app(store)
    first = trainer.plan().exercise_ids[0]
    trainer.succeed(first)
    trainer.succeed(first)
    trainer.fail(first)
    assert store.load_progress()[first].level == 1


def test_reviewed_exercise_comes_back_when_due(store):
    first = open_app(store).plan().exercise_ids[0]
    open_app(store).succeed(first)
    assert open_app(store, days=1).plan().exercise_ids[0] == first


def test_late_exercise_is_not_forgotten(store):
    first = open_app(store).plan().exercise_ids[0]
    open_app(store).fail(first)
    assert open_app(store, days=30).plan().exercise_ids[0] == first


def test_hint_shortens_the_next_delay(store):
    store.save_progress(1, Progress(level=3, due=TODAY))
    trainer = open_app(store)
    trainer.take_hint(1)
    assert trainer.succeed(1).due == TODAY + timedelta(days=4)


def test_choosing_a_lower_level_updates_the_statistics(store):
    store.save_progress(1, Progress(level=3, due=TODAY))
    trainer = open_app(store)
    trainer.succeed(1)
    trainer.choose_level(1, 1)
    assert store.load_progress()[1].level == 1
    assert store.load_history() == {TODAY: DayStats(1, 1, 0)}


def test_exercises_added_later_are_available(store):
    open_app(store, exercises=[1]).plan()
    assert set(open_app(store, exercises=[1, 2]).progress()) == {1, 2}


def test_planning_for_tomorrow_is_limited_to_new_exercises(store):
    trainer = open_app(store)
    store.save_progress(20, Progress(level=1))
    assert not trainer.can_plan_for_tomorrow(20)
    for exercise_id in range(1, 11):
        assert trainer.can_plan_for_tomorrow(exercise_id)
        trainer.plan_for_tomorrow(exercise_id)
    assert not trainer.can_plan_for_tomorrow(11)
    assert set(range(1, 11)) <= set(open_app(store, days=1).plan().exercise_ids)
