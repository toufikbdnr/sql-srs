"""Helpers to fill the database of the exercises."""

import io

import pandas as pd
from duckdb import DuckDBPyConnection


def to_frame(data: str | dict) -> pd.DataFrame:
    """Build a DataFrame from indented CSV text or from a dictionary of columns."""
    if isinstance(data, str):
        lines = "\n".join(line.strip() for line in data.strip().splitlines())
        return pd.read_csv(io.StringIO(lines))
    return pd.DataFrame(data)


def create_table(con: DuckDBPyConnection, name: str, frame: pd.DataFrame) -> None:
    con.register("new_table", frame)
    con.execute(f"CREATE TABLE {name} AS SELECT * FROM new_table")
    con.unregister("new_table")
