import numpy as np
import pandas as pd
from duckdb import DuckDBPyConnection as Connection

from sql_srs import paths
from sql_srs.exercises.frames import create_table


def add_tables(con: Connection) -> None:

    # Exercise 17
    grades = pd.DataFrame(
        [
            [10, 20, 10, 0, 10, 20, 10, 0, 5, 15],
            [10, 10, 10, 10, 10, 10, 10, 10, 10, 10],
        ]
    ).T
    grades.columns = ["philosophy", "maths"]
    # grades = to_frame(grades)
    create_table(con, "grades", grades)

    # Exercise 18

    lille_prices = pd.DataFrame(
        [
            [4000, 3500, 5000, 6000, 4000, 4000, 3000, 4500, 5000, 6000],
            [3000, 3500, 3200, 3500, 4000, 3800, 3500, 3000, 4000, 3000],
        ]
    ).T
    lille_prices.columns = ["old_town", "wazemmes"]
    # lille_prices = to_frame(lille_prices)
    create_table(con, "lille_prices", lille_prices)

    # Exercise 19

    customers_19 = ["Oussama", "Julie", "Chris", "Tom"]
    sales_19 = [120, 49, 35, 23, 19, 5.99, 20, 18.77, 39, 10, 17, 12]

    sales_19 = pd.DataFrame(sales_19)
    sales_19.columns = ["amount"]
    sales_19["customers_19"] = customers_19 * 3
    # sales_19 = to_frame(sales_19)
    create_table(con, "sales_19", sales_19)

    # Exercise 20, 21

    [f"2023-08-{str(x).zfill(2)}" for x in range(7, 21)]

    flat_sales = pd.DataFrame(
        [
            [0, "old_town", 460000],
            [1, "old_town", 430000],
            [2, "old_town", 450000],
            [3, np.nan, 470000],
            [4, "old_town", 440000],
            [10, "gambetta", 336000],
            [11, np.nan, 333000],
            [12, "gambetta", 335000],
            [13, "gambetta", 337000],
            [14, "gambetta", 334000],
            [20, "city_centre", 356000],
            [21, "city_centre", 353000],
            [22, np.nan, 355000],
            [23, "city_centre", 357000],
            [24, "city_centre", 354000],
            [30, "wazemmes", 260000],
            [31, np.nan, 230000],
            [32, "wazemmes", 250000],
            [33, "wazemmes", 270000],
            [34, "wazemmes", 240000],
        ]
    )

    flat_sales.columns = ["flat_id", "neighborhood", "price"]
    # flat_sales = to_frame(flat_sales)
    create_table(con, "flat_sales", flat_sales)

    # Exercise 22,23,24,25

    apartment_sales = pd.read_csv(
        paths.DATASETS / "apartment_sales.csv", parse_dates=["sale_date"]
    )
    create_table(con, "apartment_sales", apartment_sales)

    # Exercise 27,28

    df_27 = pd.DataFrame(
        [[1, 1, 1, 2, 2, 3, 3], [1, np.nan, np.nan, 2, 2, np.nan, 3]]
    ).T
    df_27.columns = ["col1", "col2"]
    create_table(con, "df_27", df_27)
