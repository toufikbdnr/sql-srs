import pandas as pd

from sql_srs.comparison import check_result
from sql_srs.sql_runner import QueryResult

EXPECTED = pd.DataFrame({"name": ["tea", "tea", "milk"], "price": [1, 2, None]})


def check(rows, answer="SELECT name, price FROM t"):
    return check_result(QueryResult(pd.DataFrame(rows), False), EXPECTED, answer)


def test_order_of_rows_and_columns_is_ignored():
    rows = {
        "price": [None, 2.0, 1.0],
        "name": ["milk", "tea", "tea"],
        "extra": [1, 2, 3],
    }
    assert check(rows).correct


def test_order_of_rows_matters_with_a_final_order_by():
    answer = "SELECT name, price FROM t ORDER BY name DESC"
    assert check(
        {"name": ["tea", "tea", "milk"], "price": [2, 1, None]}, answer
    ).correct
    assert not check(
        {"name": ["milk", "tea", "tea"], "price": [None, 1, 2]}, answer
    ).correct


def test_order_by_inside_a_window_or_a_cte_is_not_final():
    answer = "WITH a AS (SELECT * FROM t ORDER BY name) SELECT rank() OVER (ORDER BY name) FROM a"
    assert check(
        {"name": ["milk", "tea", "tea"], "price": [None, 1, 2]}, answer
    ).correct


def marked(differences):
    """List the cells pointed out, as (row, column)."""
    return [
        (row, column)
        for row in range(len(differences))
        for column in differences.columns
        if differences[column].iloc[row]
    ]


def test_missing_column_is_pointed_out():
    verdict = check({"name": ["tea", "tea", "milk"]})
    assert verdict.message == "1 column missing: `price`."
    assert marked(verdict.expected_differences) == [(r, "price") for r in range(3)]


def test_wrong_values_are_pointed_out_in_their_column():
    verdict = check({"name": ["tea", "tea", "milk"], "price": [1, 5, None]})
    assert verdict.message == "1 of 3 rows differs, in `price`."
    assert marked(verdict.result_differences) == [(1, "price")]
    assert marked(verdict.expected_differences) == [(1, "price")]


def test_values_combined_in_the_wrong_way_point_out_whole_rows():
    verdict = check({"name": ["milk", "tea", "tea"], "price": [1, 2, None]})
    assert verdict.message == "2 of 3 rows differ."
    assert marked(verdict.result_differences) == [
        (0, "name"),
        (0, "price"),
        (2, "name"),
        (2, "price"),
    ]


def test_missing_and_unexpected_rows_are_counted():
    verdict = check({"name": ["tea", "beer"], "price": [1, 9]})
    assert verdict.message == (
        "Your result has 2 rows instead of 3. 2 expected rows missing. "
        "1 row not expected."
    )
    assert marked(verdict.result_differences) == [(1, "name"), (1, "price")]


def test_duplicated_rows_are_counted():
    rows = {"name": ["tea", "tea", "tea", "milk"], "price": [1, 1, 2, None]}
    verdict = check(rows)
    assert marked(verdict.result_differences) == [(1, "name"), (1, "price")]
    assert marked(verdict.expected_differences) == []


def test_misplaced_rows_are_pointed_out():
    rows = {"name": ["tea", "milk", "tea"], "price": [1, None, 2]}
    verdict = check(rows, "SELECT name, price FROM t ORDER BY name DESC")
    assert "right order" in verdict.message
    assert "row 2" in verdict.message
    assert {row for row, _ in marked(verdict.result_differences)} == {1, 2}


def test_empty_result_is_explained():
    verdict = check({"name": [], "price": []})
    assert verdict.message.startswith("Your result has 0 rows instead of 3.")
    assert len(marked(verdict.expected_differences)) == 6
