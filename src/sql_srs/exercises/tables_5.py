from datetime import datetime, timedelta
from random import Random

import pandas as pd
from duckdb import DuckDBPyConnection as Connection
from numpy.random import RandomState

from sql_srs import paths
from sql_srs.exercises.frames import create_table


def add_tables(con: Connection, rng: Random, np_rng: RandomState) -> None:
    # exercise 42
    datapop = {
        "year": [2016, 2017, 2018, 2019, 2020] * 3,
        "region": (["IDF"] * 5) + (["HDF"] * 5) + (["PACA"] * 5),
        "population": [1010000, 1020000, 1030000, 1040000, 1000000]
        + [910000, 920000, 930000, 940000, 900000]
        + [810000, 820000, 830000, 840000, 950000],
    }

    region_population = pd.DataFrame(datapop)
    create_table(con, "region_population", region_population)

    dpt_to_region_mapping = {
        "59": "HDF",
        "62": "HDF",
        "75": "IDF",
        "95": "IDF",
        "83": "PACA",
        "84": "PACA",
    }

    # exercise 43

    # Real figures. Source: Insee, see content/data/README.md
    department_population = pd.read_csv(
        paths.DATASETS / "population_by_department.csv", dtype={"department": str}
    )
    department_population["region"] = department_population["department"].apply(
        lambda x: dpt_to_region_mapping.get(x)
    )
    department_population = department_population[
        ["region", "department", "year", "population"]
    ]

    create_table(con, "department_population", department_population)

    # Exercise 49

    num_samples = 1000

    contracts = ["senior", "youth", "expat", "family", "employee"]
    gender = ["man", "woman"]
    treatment_type = {
        "pharmacy": 15,
        "general_consultation": 25,
        "hospitalization": 2800,
        "lab_test": 150,
        "radiology": 1300,
        "maternity": 1700,
    }
    age_group = ["18-25", "25-45", "45-65", "65+"]
    year = [2017, 2018, 2019]

    # Initialize empty lists to store the data
    contracts_data = []
    gender_data = []
    treatment_data = []
    age_group_data = []
    year_data = []
    cost_data = []

    # Generate random data for each category
    for _ in range(num_samples):
        contracts_data.append(rng.choice(contracts))
        gender_data.append(rng.choice(gender))
        if gender_data == "woman":
            treatment_choice = rng.choice(list(treatment_type.keys()))
        else:
            treatment_options = list(treatment_type.keys())
            treatment_options.remove("maternity")
            treatment_choice = rng.choice(treatment_options)

        treatment_data.append(treatment_choice)
        cost_mean = treatment_type[treatment_choice]
        cost_data.append(
            np_rng.normal(cost_mean, cost_mean // 3.5)
        )  # Assuming a standard deviation of 50 for costs
        age_group_data.append(rng.choice(age_group))
        year_data.append(rng.choice(year))
    healthcare = pd.DataFrame(
        {
            "contract_type": contracts_data,
            "gender": gender_data,
            "treatment_type": treatment_data,
            "age_group": age_group_data,
            "year": year_data,
            "refunded_amount": cost_data,
        }
    )

    create_table(con, "healthcare", healthcare)

    ####

    furniture_data = [
        ("Chairs", "Chair 1", 5.2),
        ("Chairs", "Chair 2", 4.5),
        ("Chairs", "Chair 3", 6.8),
        ("Sofas", "Sofa 1", 25.5),
        ("Sofas", "Sofa 2", 20.3),
        ("Sofas", "Sofa 3", 30.0),
        ("Tables", "Table 1", 15.0),
        ("Tables", "Table 2", 12.5),
        ("Tables", "Table 3", 18.2),
    ]

    # Create a pandas DataFrame from the predefined data
    furniture_data = pd.DataFrame(
        furniture_data, columns=["category", "item", "weight"]
    )

    create_table(con, "furniture_data", furniture_data)

    #### Exercises 59-62

    door_sensor = pd.read_csv(paths.DATASETS / "door_sensor.csv", parse_dates=["date"])

    create_table(con, "door_sensor", door_sensor)

    ##### EXercises 63

    start_date = datetime(2023, 9, 1)
    end_date = datetime(2023, 9, 30)
    date_range = [
        start_date + timedelta(days=x) for x in range((end_date - start_date).days + 1)
    ]

    sales_data = [rng.randint(1, 7) * 1000 for _ in range(len(date_range))]

    sales_data = pd.DataFrame({"date": date_range, "daily_sales": sales_data})

    create_table(con, "sales_data", sales_data)

    ###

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
            100000,
            70000,
            90000,
            65000,
            100000,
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
        "sex": [
            "M",
            "M",
            "M",
            "F",
            "F",
            "M",
            "F",
            "M",
            "M",
            "F",
            "F",
            "M",
            "F",
            "M",
            "M",
        ],
    }
    wages_2 = pd.DataFrame(data)
    create_table(con, "wages_2", wages_2)
