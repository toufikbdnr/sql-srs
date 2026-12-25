"""Compare the result of every answer with a recorded one.

Record again, after checking why results changed, with:
    UPDATE_GOLDEN=1 uv run pytest tests/test_answers.py
"""

import hashlib
import json
import math
import os
import re
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

from sql_srs.comparison import check_result
from sql_srs.exercises.library import load_exercises
from sql_srs.paths import ANSWERS
from sql_srs.sql_runner import run_query, table_columns

GOLDEN_PATH = Path(__file__).parent / "golden" / "answers.json"
EXERCISES = load_exercises()
EXERCISE_IDS = list(EXERCISES)
MAX_ROWS_SHOWN = 20


def normalize(value):
    """Hide type differences between library versions, not value differences."""
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, (int, float, Decimal)):
        return None if math.isnan(value) else round(float(value), 6)
    return str(value)


def summarize(database, exercise_id):
    with duckdb.connect(str(database), read_only=True) as con:
        cursor = con.execute(EXERCISES[exercise_id].answer)
        columns = [column[0] for column in cursor.description]
        rows = sorted(
            ([normalize(value) for value in row] for row in cursor.fetchall()),
            key=repr,
        )
    return {
        "columns": columns,
        "row_count": len(rows),
        "first_rows": rows[:MAX_ROWS_SHOWN],
        "digest": hashlib.sha256(json.dumps(rows).encode()).hexdigest(),
    }


def test_every_answer_file_is_covered():
    assert {int(path.stem) for path in ANSWERS.glob("*.sql")} == set(EXERCISE_IDS)


@pytest.mark.skipif("UPDATE_GOLDEN" not in os.environ, reason="records the results")
def test_record_golden(exercise_database):
    golden = {i: summarize(exercise_database, i) for i in EXERCISE_IDS}
    lines = (f"{json.dumps(str(i))}: {json.dumps(s)}" for i, s in golden.items())
    GOLDEN_PATH.write_text("{\n" + ",\n".join(lines) + "\n}\n")


@pytest.mark.parametrize("exercise_id", EXERCISE_IDS)
def test_answer_result_is_unchanged(exercise_database, exercise_id):
    golden = json.loads(GOLDEN_PATH.read_text())
    assert summarize(exercise_database, exercise_id) == golden[str(exercise_id)]


@pytest.mark.parametrize("exercise_id", EXERCISE_IDS)
def test_answer_is_accepted_by_the_app(exercise_database, exercise_id):
    exercise = EXERCISES[exercise_id]
    result = run_query(exercise_database, exercise.answer)
    assert not result.truncated
    assert not result.rows.empty
    assert check_result(result, result.rows, exercise.answer).correct


@pytest.mark.parametrize("exercise_id", EXERCISE_IDS)
def test_hints_are_used_in_the_answer(exercise_id):
    exercise = EXERCISES[exercise_id]
    query = " ".join(re.sub("--.*", "", exercise.answer).upper().split())
    words = {"CTE": "WITH ", "SELF JOIN": "JOIN"}
    synonyms = query.replace("MEAN(", "AVG(")
    assert [t for t in exercise.themes if words.get(t, t) not in synonyms] == []


@pytest.mark.parametrize("exercise_id", EXERCISE_IDS)
def test_exercise_tables_exist(exercise_database, exercise_id):
    exercise = EXERCISES[exercise_id]
    assert exercise.question
    assert all(table_columns(exercise_database, table) for table in exercise.tables)


@pytest.mark.parametrize("exercise_id", EXERCISE_IDS)
def test_names_and_values_have_no_stray_spaces(exercise_database, exercise_id):
    for table in EXERCISES[exercise_id].tables:
        rows = run_query(exercise_database, f'SELECT * FROM "{table}"').rows
        texts = [*rows.columns, *rows.select_dtypes("str").stack().dropna()]
        assert [text for text in texts if text != text.strip()] == []
