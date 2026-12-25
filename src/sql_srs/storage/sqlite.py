"""Progress kept in a local SQLite file."""

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path

from sql_srs.models import DailyPlan, DayStats, Progress, Settings

SCHEMA = """
CREATE TABLE progress (
    exercise_id INTEGER PRIMARY KEY,
    level INTEGER NOT NULL,
    reviews INTEGER NOT NULL,
    last_reviewed TEXT,
    due TEXT
);
CREATE TABLE settings (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    exercises_per_day INTEGER NOT NULL,
    intervals TEXT NOT NULL
);
CREATE TABLE daily_plan (
    position INTEGER PRIMARY KEY,
    day TEXT NOT NULL,
    exercise_id INTEGER NOT NULL UNIQUE,
    outcome TEXT
);
CREATE TABLE history (
    day TEXT PRIMARY KEY,
    total_level INTEGER NOT NULL,
    done INTEGER NOT NULL,
    failed INTEGER NOT NULL
);
"""
ADDED_SCHEMA = """
CREATE TABLE added (
    position INTEGER PRIMARY KEY,
    exercise_id INTEGER NOT NULL UNIQUE
)
"""
SCHEMA_VERSION = 2
OLD_NEVER = "2100-01-01"


class SqliteStore:
    def __init__(self, path: Path) -> None:
        self._path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as con:
            con.execute("BEGIN IMMEDIATE")
            version = con.execute("PRAGMA user_version").fetchone()[0]
            if version < 1:
                for statement in filter(str.strip, SCHEMA.split(";")):
                    con.execute(statement)
                if con.execute(
                    "SELECT 1 FROM sqlite_master WHERE name = 'exercise_progress'"
                ).fetchone():
                    _import_old_tables(con)
            if version < SCHEMA_VERSION:
                con.execute(ADDED_SCHEMA)
                con.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        """Open the database, commit on success, roll back on error."""
        con = sqlite3.connect(self._path)
        try:
            with con:
                yield con
        finally:
            con.close()

    def load_progress(self) -> dict[int, Progress]:
        with self._connect() as con:
            rows = con.execute(
                "SELECT exercise_id, level, reviews, last_reviewed, due "
                "FROM progress ORDER BY exercise_id"
            ).fetchall()
        return {
            exercise_id: Progress(level, reviews, _to_date(last), _to_date(due))
            for exercise_id, level, reviews, last, due in rows
        }

    def save_progress(self, exercise_id: int, progress: Progress) -> None:
        with self._connect() as con:
            _write_progress(con, exercise_id, progress)

    def load_settings(self) -> Settings:
        with self._connect() as con:
            row = con.execute(
                "SELECT exercises_per_day, intervals FROM settings"
            ).fetchone()
        return Settings(row[0], tuple(json.loads(row[1]))) if row else Settings()

    def save_settings(self, settings: Settings) -> None:
        with self._connect() as con:
            _write_settings(con, settings)

    def load_plan(self) -> DailyPlan | None:
        with self._connect() as con:
            rows = con.execute(
                "SELECT day, exercise_id, outcome FROM daily_plan ORDER BY position"
            ).fetchall()
        if not rows:
            return None
        return DailyPlan(
            day=date.fromisoformat(rows[0][0]),
            exercise_ids=tuple(exercise_id for _, exercise_id, _ in rows),
            outcomes={i: outcome for _, i, outcome in rows if outcome},
        )

    def save_plan(self, plan: DailyPlan) -> None:
        with self._connect() as con:
            _write_plan(con, plan)

    def load_added(self) -> tuple[int, ...]:
        with self._connect() as con:
            rows = con.execute("SELECT exercise_id FROM added ORDER BY position")
            return tuple(exercise_id for (exercise_id,) in rows)

    def save_added(self, exercise_ids: tuple[int, ...]) -> None:
        with self._connect() as con:
            con.execute("DELETE FROM added")
            con.executemany(
                "INSERT INTO added (exercise_id) VALUES (?)",
                [(exercise_id,) for exercise_id in exercise_ids],
            )

    def load_history(self) -> dict[date, DayStats]:
        with self._connect() as con:
            rows = con.execute(
                "SELECT day, total_level, done, failed FROM history ORDER BY day"
            ).fetchall()
        return {date.fromisoformat(day): DayStats(*stats) for day, *stats in rows}

    def save_review(
        self, exercise_id: int, progress: Progress, plan: DailyPlan, stats: DayStats
    ) -> None:
        with self._connect() as con:
            _write_progress(con, exercise_id, progress)
            _write_plan(con, plan)
            _write_day(con, plan.day, stats)


def _to_date(text: str | None) -> date | None:
    return date.fromisoformat(text) if text else None


def _to_text(day: date | None) -> str | None:
    return day.isoformat() if day else None


def _write_progress(
    con: sqlite3.Connection, exercise_id: int, progress: Progress
) -> None:
    con.execute(
        "INSERT OR REPLACE INTO progress "
        "(exercise_id, level, reviews, last_reviewed, due) VALUES (?, ?, ?, ?, ?)",
        (
            exercise_id,
            progress.level,
            progress.reviews,
            _to_text(progress.last_reviewed),
            _to_text(progress.due),
        ),
    )


def _write_settings(con: sqlite3.Connection, settings: Settings) -> None:
    con.execute(
        "INSERT OR REPLACE INTO settings (id, exercises_per_day, intervals) "
        "VALUES (1, ?, ?)",
        (settings.exercises_per_day, json.dumps(settings.intervals)),
    )


def _write_plan(con: sqlite3.Connection, plan: DailyPlan) -> None:
    con.execute("DELETE FROM daily_plan")
    con.executemany(
        "INSERT INTO daily_plan (day, exercise_id, outcome) VALUES (?, ?, ?)",
        [(_to_text(plan.day), i, plan.outcomes.get(i)) for i in plan.exercise_ids],
    )


def _write_day(con: sqlite3.Connection, day: date, stats: DayStats) -> None:
    con.execute(
        "INSERT OR REPLACE INTO history (day, total_level, done, failed) "
        "VALUES (?, ?, ?, ?)",
        (_to_text(day), stats.total_level, stats.done, stats.failed),
    )


def _import_old_tables(con: sqlite3.Connection) -> None:
    """Copy the progress saved by the first SQLite version, left untouched."""
    for exercise_id, level, reviews, last, due in con.execute(
        "SELECT exercise_id, level, attempt_count, last_reviewed, due_date "
        "FROM exercise_progress"
    ).fetchall():
        dates = [None if day == OLD_NEVER else _to_date(day) for day in (last, due)]
        _write_progress(con, exercise_id, Progress(level, reviews, *dates))

    state = {
        key: json.loads(value)
        for key, value in con.execute("SELECT key, value FROM app_state").fetchall()
    }
    if not state:
        return
    _write_settings(
        con,
        Settings(state["options"]["exercises_per_day"], tuple(state["data_diary"])),
    )
    names = {"Done": "done", "Fail": "failed"}
    _write_plan(
        con,
        DailyPlan(
            day=date.fromisoformat(state["tokens_day"][0]),
            exercise_ids=tuple(int(i) for i in state["daily_table"]),
            outcomes={int(i): names[o] for i, o in state["daily_done"].items()},
        ),
    )
    for day, (total_level, (done, failed)) in state["daily_tracking"].items():
        _write_day(con, date.fromisoformat(day), DayStats(total_level, done, failed))
