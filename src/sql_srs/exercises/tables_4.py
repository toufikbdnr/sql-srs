import pandas as pd
from duckdb import DuckDBPyConnection as Connection

from sql_srs import paths
from sql_srs.exercises.frames import create_table


def add_tables(con: Connection) -> None:

    # Exercise 29

    data = {
        "name": [
            "Toufik",
            "Jean-Nicolas",
            "Daniel",
            "Kaouter",
            "Sylvie",
            "Sebastien",
            "Diane",
            "Romain",
            "François",
            "Anna",
            "Zeinaba",
            "Gregory",
            "Karima",
            "Arthur",
            "Benjamin",
        ],
        "wage": [
            60000,
            75000,
            55000,
            80000,
            70000,
            90000,
            65000,
            72000,
            68000,
            85000,
            100000,
            120000,
            95000,
            83000,
            110000,
        ],
        "department": [
            "IT",
            "HR",
            "SALES",
            "IT",
            "IT",
            "HR",
            "SALES",
            "IT",
            "HR",
            "SALES",
            "IT",
            "IT",
            "HR",
            "SALES",
            "CEO",
        ],
    }
    wages = pd.DataFrame(data)
    create_table(con, "wages", wages)

    # Exercise 30
    data = {
        "order_id": [1, 2, 3, 4, 5],
        "order_date": [
            "2023-01-15",
            "2023-02-20",
            "2023-03-05",
            "2023-04-10",
            "2023-05-18",
        ],
        "order_amount": [120, 450, 800, 60, 1500],
    }

    new_orders = pd.DataFrame(data)
    create_table(con, "new_orders", new_orders)

    # exercise 32, 46

    data = {
        "order_id": [1, 2, 3, 4, 5, 6],
        "product_id": [101, 102, 101, 103, 102, 103],
        "quantity": [5, 3, 2, 4, 6, 2],
        "price_per_unit": [10.0, 25.0, 10.0, 8.0, 25.0, 8.0],
        "discount_code": [None, "DISCOUNT10", "DISCOUNT20", None, None, "UNKNOWN"],
    }

    discounted = pd.DataFrame(data)
    create_table(con, "discounted", discounted)

    # exercise 34,35

    season_1011 = pd.read_csv(paths.DATASETS / "season_1011.csv", parse_dates=["Date"])
    create_table(con, "season_1011", season_1011)

    # exercise 36-41

    data = {
        "store_id": [
            "Armentieres",
            "Armentieres",
            "Armentieres",
            "Armentieres",
            "Lille",
            "Lille",
            "Lille",
            "Lille",
            "Douai",
            "Douai",
            "Douai",
            "Douai",
        ],
        "product_name": [
            "redbull",
            "chips",
            "wine",
            "redbull",
            "redbull",
            "chips",
            "wine",
            "icecream",
            "redbull",
            "chips",
            "wine",
            "icecream",
        ],
        "amount": [45, 60, 60, 45, 100, 140, 190, 170, 55, 70, 20, 45],
    }
    stores_3 = pd.DataFrame(data)
    create_table(con, "stores_3", stores_3)
