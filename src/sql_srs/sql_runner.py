"""Run the learner's SQL in a locked DuckDB.

DuckDB cannot be a complete sandbox: the online app must hold no secret.
"""

from dataclasses import dataclass
from pathlib import Path
from threading import Timer
from time import perf_counter

import duckdb
import pandas as pd

TIMEOUT_SECONDS = 5.0
ROWS_PER_VECTOR = 2048
MAX_VECTORS = 5
MAX_ROWS = ROWS_PER_VECTOR * MAX_VECTORS

LOCKED = {
    "enable_external_access": "false",
    "autoinstall_known_extensions": "false",
    "autoload_known_extensions": "false",
    "allow_community_extensions": "false",
    "python_enable_replacements": "false",
    "memory_limit": "256MB",
    "max_temp_directory_size": "0KB",
    "threads": "2",
    "lock_configuration": "true",
}


class QueryError(Exception):
    """The query cannot be run. The message is meant for the learner."""


@dataclass(frozen=True)
class QueryResult:
    rows: pd.DataFrame
    truncated: bool
    seconds: float = 0.0


def run_query(
    database: Path, query: str, timeout: float = TIMEOUT_SECONDS
) -> QueryResult:
    """Run one SELECT query, limited in time, memory and rows."""
    with duckdb.connect(str(database), read_only=True, config=LOCKED) as con:
        timer = Timer(timeout, con.interrupt)
        timer.start()
        start = perf_counter()
        try:
            statements = con.extract_statements(query)
            if len(statements) != 1:
                raise QueryError("Please write exactly one query.")
            if statements[0].type != duckdb.StatementType.SELECT:
                raise QueryError("Only SELECT queries are allowed.")
            cursor = con.execute(statements[0])
            rows = cursor.fetch_df_chunk(MAX_VECTORS)
            truncated = len(rows) == MAX_ROWS and cursor.fetchone() is not None
            seconds = perf_counter() - start
        except duckdb.InterruptException as error:
            raise QueryError(f"Stopped after {timeout:g} seconds.") from error
        except duckdb.OutOfMemoryException as error:
            raise QueryError("The query needs too much memory.") from error
        except duckdb.Error as error:
            raise QueryError(str(error)) from error
        finally:
            timer.cancel()
    return QueryResult(rows, truncated, seconds)


def table_columns(database: Path, table: str) -> dict[str, str]:
    """Return the type of each column of a table."""
    with duckdb.connect(str(database), read_only=True, config=LOCKED) as con:
        rows = con.execute(
            "SELECT column_name, data_type FROM duckdb_columns() "
            "WHERE table_name = ? ORDER BY column_index",
            [table],
        ).fetchall()
    return dict(rows)
