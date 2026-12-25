import time

import duckdb
import pandas as pd
import pytest

from sql_srs.sql_runner import (
    MAX_ROWS,
    QueryError,
    run_query,
    table_columns,
)


@pytest.fixture
def database(tmp_path):
    path = tmp_path / "test.duckdb"
    with duckdb.connect(str(path)) as con:
        con.execute("CREATE TABLE items (name VARCHAR, price INTEGER)")
        con.execute("INSERT INTO items VALUES ('tea', 3), ('coffee', 2)")
    return path


def test_select_returns_rows(database):
    result = run_query(database, "SELECT name FROM items ORDER BY price;")
    assert result.rows["name"].tolist() == ["coffee", "tea"]
    assert not result.truncated
    assert 0 < result.seconds < 5


def test_table_columns(database):
    assert table_columns(database, "items") == {"name": "VARCHAR", "price": "INTEGER"}


@pytest.mark.parametrize(
    "query",
    [
        "SELECT * FROM read_csv('{file}')",
        "SELECT * FROM read_text('{file}')",
        "SELECT * FROM '{file}'",
        "SELECT * FROM glob('/*')",
        "SELECT * FROM read_csv('https://example.com/a.csv')",
        "SELECT getenv('HOME')",
        "SELECT * FROM secret_frame",
        "COPY items TO '{file}.out'",
        "ATTACH '{file}.db'",
        "INSTALL httpfs",
        "LOAD httpfs",
        "SET enable_external_access = true",
        "SET memory_limit = '10GB'",
        "RESET lock_configuration",
        "PRAGMA enable_profiling",
        "DROP TABLE items",
        "DELETE FROM items",
        "INSERT INTO items VALUES ('a', 1)",
        "CREATE TABLE other AS SELECT 1",
        "SELECT 1; DROP TABLE items",
        "",
    ],
)
def test_forbidden_queries_are_refused(database, tmp_path, query):
    secret_frame = pd.DataFrame({"secret": [1]})  # must stay out of reach
    file = tmp_path / "secret.csv"
    file.write_text("password\n1234\n")

    with pytest.raises(QueryError):
        run_query(database, query.format(file=file))

    assert secret_frame.shape == (1, 1)
    assert {p.name for p in tmp_path.iterdir()} == {"secret.csv", "test.duckdb"}
    assert len(run_query(database, "SELECT * FROM items").rows) == 2


@pytest.mark.parametrize(
    "query",
    [
        "SELECT count(*) FROM range(1000000000) a, range(1000000000) b",
        """
        WITH RECURSIVE t(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM t)
        SELECT max(n) FROM t
        """,
    ],
)
def test_endless_query_is_stopped(database, query):
    start = time.monotonic()
    with pytest.raises(QueryError):
        run_query(database, query, timeout=0.5)
    assert time.monotonic() - start < 5


def test_huge_result_is_cut(database):
    result = run_query(database, "SELECT * FROM range(100000)")
    assert result.truncated
    assert len(result.rows) == MAX_ROWS
