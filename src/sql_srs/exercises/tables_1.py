from datetime import datetime, timedelta
from random import Random

import pandas as pd
from duckdb import DuckDBPyConnection as Connection
from numpy.random import RandomState

from sql_srs.exercises.frames import create_table, to_frame


def add_tables(con: Connection, rng: Random, np_rng: RandomState) -> None:

    # Exercise 1
    beverages = """
    beverage,price
    orange juice,2.5
    Espresso,2
    Tea,3
    """
    beverages = to_frame(beverages)
    create_table(con, "beverages", beverages)

    food_items = """
    food_item,food_price
    cookie juice,2.5
    croissant,2
    muffin,3
    """
    food_items = to_frame(food_items)
    create_table(con, "food_items", food_items)

    # Exercise 2

    sizes = """
    size
    XS
    S
    M
    L
    XL
    """
    sizes = to_frame(sizes)
    create_table(con, "sizes", sizes)

    trademarks = """
    trademark
    Nike
    Asphalte
    Abercrombie
    Levi's
    """
    trademarks = to_frame(trademarks)
    create_table(con, "trademarks", trademarks)

    # Exercise 3
    hours = """
    hour
    08
    09
    10
    11
    12
    """
    hours = to_frame(hours)
    create_table(con, "hours", hours)
    quarters = """
    quarter
    00
    15
    30
    45
    """
    quarters = to_frame(quarters)
    create_table(con, "quarters", quarters)

    # Exercise 4, 5
    salaries = """
    salary,employee_id
    2000,1 
    2500,2
    2200,3 
    """
    salaries = to_frame(salaries)
    create_table(con, "salaries", salaries)

    seniorities = """
    employee_id,seniority 
    1,2 years
    2,4 years 
    """
    seniorities = to_frame(seniorities)
    create_table(con, "seniorities", seniorities)

    # Exercise 5

    pokemon_info = {
        "pokemon_id": [1, 2, 3, 4, 5],
        "name": ["Bulbasaur", "Ivysaur", "Venusaur", "Charmander", "Charmeleon"],
        "type": ["Grass", "Grass", "Grass", "Fire", "Fire"],
        "evolves_from": [None, "Bulbasaur", "Ivysaur", None, "Charmander"],
    }
    pokemon_info = to_frame(pokemon_info)
    create_table(con, "pokemon_info", pokemon_info)

    pokemon_abilities = {
        "pokemon_id": [1, 2, 3, 4, 5],
        "ability_name": ["Overgrow", "Overgrow", "Overgrow", "Blaze", "Blaze"],
    }
    pokemon_abilities = to_frame(pokemon_abilities)
    create_table(con, "pokemon_abilities", pokemon_abilities)

    # Exercises 6, 7, 8

    orders_data = {
        "order_id": [1, 2, 3, 4, 5],
        "customer_id": [101, 102, 103, 104, 105],
    }
    orders_data = to_frame(orders_data)
    create_table(con, "orders_data", orders_data)

    order_details_data = {
        "order_id": [1, 2, 3, 4, 5],
        "product_id": [102, 104, 101, 103, 105],
        "quantity": [2, 1, 3, 2, 1],
    }
    order_details_data = to_frame(order_details_data)
    create_table(con, "order_details_data", order_details_data)

    customers_data = {
        "customer_id": [101, 102, 103, 104, 105, 106],
        "customer_name": [
            "Toufik",
            "Daniel",
            "Tancrède",
            "Kaouter",
            "Jean-Nicolas",
            "David",
        ],
    }
    customers_data = to_frame(customers_data)
    create_table(con, "customers_data", customers_data)

    p_names = ["Laptop", "Ipad", "Book", "Crisps"]
    products_data = {
        "product_id": [101, 103, 104, 105],
        "product_name": p_names,
        "product_price": [800, 400, 30, 2],
    }
    products_data = to_frame(products_data)
    create_table(con, "products_data", products_data)

    # Table exercise 9
    divisions = ["Electronics", "Fashion", "Home"]

    categories_by_division = {
        "Electronics": ["Phones", "Computers"],
        "Fashion": ["Clothes", "Accessories"],
        "Home": ["Furniture", "Decoration"],
    }

    product_names = {
        "Phones": [
            "iPhone 13",
            "Samsung Galaxy S21",
            "Google Pixel 6",
            "OnePlus 9",
            "Xiaomi Mi 11",
            "Sony Xperia 5 III",
            "Huawei P40 Pro",
            "LG Velvet",
            "Motorola Edge",
            "Nokia 8.3",
        ],
        "Computers": [
            "MacBook Pro",
            "Dell XPS 15",
            "HP Spectre x360",
            "Lenovo ThinkPad",
            "Asus ROG Zephyrus",
            "Microsoft Surface Laptop",
            "Acer Predator Helios",
            "Razer Blade",
            "MSI Prestige",
            "LG Gram",
        ],
        "Clothes": [
            "Linen shirt",
            "Summer dress",
            "Slim jeans",
            "Leather jacket",
            "Wool jumper",
            "Chinos",
            "Graphic T-shirt",
            "Ruffled blouse",
            "Fitted blazer",
            "Denim shorts",
        ],
        "Accessories": [
            "Dress watch",
            "Backpack",
            "Sunglasses",
            "Leather belt",
            "Silk scarf",
            "Earrings",
            "Felt hat",
            "Metal bracelet",
            "Silk tie",
            "Leather wallet",
        ],
        "Furniture": [
            "Modular sofa",
            "Wooden dining table",
            "King-size bed",
            "Ergonomic chair",
            "Glass desk",
            "Wall shelf",
            "Wooden sideboard",
            "Recliner",
            "Coffee table",
            "Chest of drawers",
        ],
        "Decoration": [
            "Ceramic vase",
            "Abstract painting",
            "Scented candle",
            "Cushions",
            "Wall clock",
            "House plant",
            "Pendant light",
            "Framed mirror",
            "Woven rug",
            "Bronze figurine",
        ],
    }

    items = []
    product_id_counter = 1
    category_id = 0

    for division_id, division_name in enumerate(divisions):
        for category in categories_by_division[division_name]:
            category_id += 1
            for _ in range(15):
                item = {
                    "product_id": product_id_counter,
                    "division_id": division_id,
                    "division_name": division_name,
                    "category_name": category,
                    "category_id": category_id,
                    "product_name": rng.choice(product_names[category]),
                    "unit_price": round(rng.uniform(10, 1000), 2),
                }
                items.append(item)
                product_id_counter += 1

    df = pd.DataFrame(items)
    products = df[["product_id", "unit_price", "product_name"]].to_dict()
    products = to_frame(products)
    create_table(con, "products", products)

    product_categories = df[["category_id", "category_name", "product_id"]].to_dict()
    product_categories = to_frame(product_categories)
    create_table(con, "product_categories", product_categories)

    division_categories = (
        df[["division_id", "division_name", "category_id"]].drop_duplicates().to_dict()
    )
    division_categories = to_frame(division_categories)
    create_table(con, "division_categories", division_categories)

    # One month of sales

    first_day = datetime(2023, 7, 1)
    last_day = datetime(2023, 7, 31)
    days_in_month = (last_day - first_day).days + 1

    product_sales = []

    for day in range(days_in_month):
        sale_date = first_day + timedelta(days=day)
        n_sales_that_day = range(1, rng.randint(5, 20))
        for _ in n_sales_that_day:
            products_in_that_sale = products.sample(
                rng.randint(1, 10), random_state=np_rng
            )
            for _, row in products_in_that_sale.iterrows():
                quantity_sold = rng.randint(1, 10)
                total_amount = row["unit_price"] * quantity_sold
                product_sales.append(
                    {
                        "date": sale_date,
                        "product_id": row["product_id"],
                        "quantity_sold": quantity_sold,
                        "unit_price": row["unit_price"],
                        "total_amount": total_amount,
                    }
                )
    product_sales = pd.DataFrame(product_sales).to_dict()

    product_sales = to_frame(product_sales)
    create_table(con, "product_sales", product_sales)
