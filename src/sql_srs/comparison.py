"""Compare the learner's result with the expected one, and locate the differences."""

import json
from collections import Counter
from dataclasses import dataclass

import duckdb
import pandas as pd

from sql_srs.sql_runner import MAX_ROWS, QueryResult


@dataclass(frozen=True, eq=False)
class Check:
    """The verdict. Each table of differences holds True for a cell to point out."""

    correct: bool
    message: str
    result_differences: pd.DataFrame | None = None
    expected_differences: pd.DataFrame | None = None


def check_result(result: QueryResult, expected: pd.DataFrame, answer: str) -> Check:
    """Compare a result with the expected one.

    Extra columns and the order of the columns are ignored. The order of the
    rows only matters when the answer ends with an ORDER BY.
    """
    rows = result.rows
    if result.truncated:
        return Check(False, f"Your result has more than {MAX_ROWS} rows.")
    columns = list(expected.columns)
    missing = [column for column in columns if column not in rows.columns]
    if missing:
        every_row = range(len(expected))
        return Check(
            False,
            f"{_plural(len(missing), 'column')} missing: {_names(missing)}.",
            expected_differences=_mark(expected, every_row, missing),
        )
    actual_values, expected_values = _rows(rows, columns), _rows(expected, columns)
    extra = _unmatched(actual_values, expected_values)
    absent = _unmatched(expected_values, actual_values)
    if extra or absent:
        blamed = _different_columns(actual_values, expected_values, columns)
        return Check(
            False,
            _describe(len(rows), len(expected), len(extra), len(absent), blamed),
            _mark(rows, extra, blamed or columns),
            _mark(expected, absent, blamed or columns),
        )
    misplaced = _misplaced(rows, expected, answer)
    if misplaced:
        return Check(
            False,
            "The rows are right, but not in the right order. "
            f"The first one out of place is row {misplaced[0] + 1}.",
            _mark(rows, misplaced, columns),
            _mark(expected, misplaced, columns),
        )
    return Check(True, "Correct!")


def _describe(
    actual: int, expected: int, extra: int, absent: int, blamed: list[str]
) -> str:
    if actual == expected:
        where = f", in {_names(blamed)}" if blamed else ""
        verb = "differs" if extra == 1 else "differ"
        return f"{extra} of {_plural(expected, 'row')} {verb}{where}."
    details = [f"Your result has {_plural(actual, 'row')} instead of {expected}."]
    if absent:
        details.append(f"{_plural(absent, 'expected row')} missing.")
    if extra:
        details.append(f"{_plural(extra, 'row')} not expected.")
    return " ".join(details)


def _names(columns: list[str]) -> str:
    return ", ".join(f"`{column}`" for column in columns)


def _plural(count: int, noun: str) -> str:
    return f"{count} {noun}" if count == 1 else f"{count} {noun}s"


def _unmatched(rows: list[tuple], others: list[tuple]) -> list[int]:
    """Return the positions of the rows that have no equal among the others."""
    available = Counter(others)
    positions = []
    for position, row in enumerate(rows):
        if available[row]:
            available[row] -= 1
        else:
            positions.append(position)
    return positions


def _different_columns(
    actual: list[tuple], expected: list[tuple], columns: list[str]
) -> list[str]:
    """Return the columns whose values differ, or [] when they cannot be blamed.

    With another number of rows, whole rows are wrong. With the same values in
    every column, they are combined in the wrong way.
    """
    if len(actual) != len(expected):
        return []
    return [
        column
        for position, column in enumerate(columns)
        if Counter(row[position] for row in actual)
        != Counter(row[position] for row in expected)
    ]


def _misplaced(rows: pd.DataFrame, expected: pd.DataFrame, answer: str) -> list[int]:
    keys = _order_columns(answer)
    if keys is None:
        return []
    # Rows with equal keys may come in any order.
    compared = keys if keys and set(keys) <= set(expected.columns) else None
    columns = compared or list(expected.columns)
    pairs = zip(_rows(rows, columns), _rows(expected, columns), strict=True)
    return [i for i, (actual, wanted) in enumerate(pairs) if actual != wanted]


def _mark(
    frame: pd.DataFrame, rows: list[int] | range, columns: list[str]
) -> pd.DataFrame:
    marks = pd.DataFrame(False, index=frame.index, columns=frame.columns)
    marks.loc[frame.index[list(rows)], columns] = True
    return marks


def _rows(frame: pd.DataFrame, columns: list[str]) -> list[tuple]:
    values = frame[columns].astype(object).itertuples(index=False, name=None)
    return [tuple(_normalize(value) for value in row) for row in values]


def _normalize(value: object) -> object:
    """Make equal the values that only differ by their type."""
    if pd.api.types.is_scalar(value) and pd.isna(value):
        return None
    if isinstance(value, bool | str):
        return value
    try:
        return float(f"{float(value):.9g}")
    except (TypeError, ValueError):
        return str(value)


def _order_columns(query: str) -> list[str] | None:
    """Return the columns of the final ORDER BY, or None without ORDER BY.

    The list is empty when the rows are sorted by something else than columns.
    """
    with duckdb.connect() as con:
        text = con.execute("SELECT json_serialize_sql(?::VARCHAR)", [query]).fetchone()
    node = json.loads(text[0])["statements"][0]["node"]
    for modifier in node["modifiers"]:
        if modifier["type"] == "ORDER_MODIFIER":
            names = [
                order["expression"].get("column_names", [None])[-1]
                for order in modifier["orders"]
            ]
            return names if None not in names else []
    return None
