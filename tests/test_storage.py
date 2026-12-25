import json
import sqlite3
from datetime import date

import pytest

from sql_srs.models import DailyPlan, DayStats, Progress, Settings
from sql_srs.storage import MemoryStore, SqliteStore

DAY = date(2026, 3, 10)
PROGRESS = Progress(2, 3, DAY, date(2026, 3, 14))
PLAN = DailyPlan(DAY, (6, 3), {3: "done"})


@pytest.fixture(params=["memory", "sqlite"])
def open_store(request, tmp_path):
    """Return a function that opens the same store again."""
    if request.param == "sqlite":
        return lambda: SqliteStore(tmp_path / "data" / "progress.sqlite")
    store = MemoryStore()
    return lambda: store


def test_new_store_is_empty(open_store):
    store = open_store()
    assert store.load_progress() == {}
    assert store.load_settings() == Settings()
    assert store.load_plan() is None
    assert store.load_added() == ()
    assert store.load_history() == {}


def test_saved_data_is_found_again(open_store):
    settings = Settings(3, (1, 1, 2, 3, 5, 8, 13))
    store = open_store()
    store.save_progress(1, Progress())
    store.save_settings(settings)
    store.save_review(3, PROGRESS, PLAN, DayStats(2, 1, 0))
    store.save_added((8, 1))

    store = open_store()
    assert store.load_progress() == {1: Progress(), 3: PROGRESS}
    assert store.load_settings() == settings
    assert store.load_plan() == PLAN
    assert store.load_added() == (8, 1)
    assert store.load_history() == {DAY: DayStats(2, 1, 0)}


def test_new_plan_replaces_the_previous_one(open_store):
    store = open_store()
    store.save_plan(PLAN)
    store.save_plan(DailyPlan(date(2026, 3, 11), (8,)))
    assert store.load_plan() == DailyPlan(date(2026, 3, 11), (8,))


def test_failed_review_saves_nothing(tmp_path):
    store = SqliteStore(tmp_path / "progress.sqlite")
    with pytest.raises(sqlite3.IntegrityError):
        store.save_review(3, PROGRESS, PLAN, DayStats(None, 1, 0))
    assert store.load_progress() == {}
    assert store.load_plan() is None


def test_database_of_the_previous_version_is_completed(tmp_path):
    path = tmp_path / "progress.sqlite"
    SqliteStore(path).save_progress(3, PROGRESS)
    with sqlite3.connect(path) as con:
        con.execute("DROP TABLE added")
        con.execute("PRAGMA user_version = 1")

    store = SqliteStore(path)
    store.save_added((3,))
    assert store.load_progress() == {3: PROGRESS}
    assert store.load_added() == (3,)


def test_progress_of_the_first_sqlite_version_is_imported(tmp_path):
    path = tmp_path / "progress.sqlite"
    state = {
        "options": {"exercises_per_day": 4},
        "data_diary": [1, 2, 3, 4, 5, 6, 7],
        "tokens_day": ["2026-03-10"] * 4,
        "daily_table": {"3": {}, "6": {}},
        "daily_done": {"3": "Done"},
        "daily_tracking": {"2026-03-10": [2, [1, 0]]},
        "for_tomorrow": {},
    }
    with sqlite3.connect(path) as con:
        con.execute(
            "CREATE TABLE exercise_progress "
            "(exercise_id, level, attempt_count, last_reviewed, due_date)"
        )
        con.execute("CREATE TABLE app_state (key, value)")
        con.execute(
            "INSERT INTO exercise_progress VALUES "
            "(3, 2, 3, '2026-03-10', '2026-03-14'), (4, 0, 0, '2100-01-01', '2100-01-01')"
        )
        con.executemany(
            "INSERT INTO app_state VALUES (?, ?)",
            [(key, json.dumps(value)) for key, value in state.items()],
        )

    store = SqliteStore(path)

    assert store.load_progress() == {3: PROGRESS, 4: Progress()}
    assert store.load_settings() == Settings(4, (1, 2, 3, 4, 5, 6, 7))
    assert store.load_plan() == DailyPlan(DAY, (3, 6), {3: "done"})
    assert store.load_history() == {DAY: DayStats(2, 1, 0)}
