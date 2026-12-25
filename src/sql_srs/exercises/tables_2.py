from random import Random

import pandas as pd
from duckdb import DuckDBPyConnection as Connection

from sql_srs.exercises.frames import create_table, to_frame


def add_tables(con: Connection, rng: Random) -> None:

    # Exercises 11, 12, 13

    customers_data_2 = {
        "customer_id": [11, 12, 13, 14, 15],
        "customer_name": ["Zeinaba", "Tancrède", "Israel", "Kaouter", "Alan"],
    }
    customers_data_2 = to_frame(customers_data_2)
    create_table(con, "customers_data_2", customers_data_2)

    stores_data_2 = {"store_id": [1, 2, 3, 4], "customer_id": [11, 12, 13, 15]}
    stores_data_2 = to_frame(stores_data_2)
    create_table(con, "stores_data_2", stores_data_2)

    store_products_data_2 = {
        "store_id": [1, 1, 1, 2, 2, 3, 4],
        "product_id": [101, 103, 105, 101, 103, 104, 105],
    }
    store_products_data_2 = to_frame(store_products_data_2)
    create_table(con, "store_products_data_2", store_products_data_2)

    p_names = [
        "Cherry coke",
        "Laptop",
        "Ipad",
        "Book",
    ]
    products_data_2 = {
        "product_id": [100, 101, 103, 104],
        "product_name": p_names,
        "product_price": [3, 800, 400, 30],
    }
    products_data_2 = to_frame(products_data_2)
    create_table(con, "products_data_2", products_data_2)

    # data exercise 14
    employees = {
        "employee_id": [11, 12, 13, 14, 15],
        "employee_name": ["Sophie", "Sylvie", "Daniel", "Kaouter", "David"],
        "manager_id": [13, None, 12, 13, 11],
    }

    employees = to_frame(employees)
    create_table(con, "employees", employees)

    # data exercise 15

    sales = {
        "order_id": list(range(1110, 1198)),
        "customer_id": rng.choices([11, 12, 13, 14, 15, 11, 12, 13, 14], k=88),
    }

    sales = pd.DataFrame(sales)
    sales["date"] = [d // 3 + 1 for d in range(1, 89)]
    create_table(con, "sales", sales)

    # data Exercise 16, 26

    person_names = ["Benjamin", "Florian", "Tarik", "Bob", "Sirine", "Alice"]

    meetings_data = []
    for meeting_id in range(150):
        persons_in_meet = rng.sample(person_names, rng.randint(1, 5))
        for person_name in persons_in_meet:
            meetings_data.append((meeting_id, person_name))

    meetings_df = pd.DataFrame(meetings_data, columns=["meeting_id", "person_name"])

    meeting_durations = []
    for meeting_id in meetings_df["meeting_id"].unique():
        duration = rng.randint(10, 60)  # You can adjust the range as needed
        meeting_durations.append((meeting_id, duration))

    durations_df = pd.DataFrame(
        meeting_durations, columns=["meeting_id", "duration_minutes"]
    )

    durations_df["duration_minutes"].mean()
    meetings_with_flo = meetings_df[meetings_df["person_name"] == "Florian"][
        "meeting_id"
    ].unique()
    # meetings_with_ben = meetings_df[meetings_df["person_name"] == "Benjamin"]["meeting_id"].unique()
    # s=set(meetings_with_ben) & set(meetings_with_flo)
    # Meetings with Florian last longer than the others.
    with_florian = durations_df["meeting_id"].isin(meetings_with_flo)
    durations_df.loc[with_florian, "duration_minutes"] += [
        rng.randint(50, 55) for _ in range(with_florian.sum())
    ]
    merged_df = meetings_df.merge(durations_df, on="meeting_id")

    create_table(con, "durations_df", durations_df)
    create_table(con, "merged_df", merged_df)
