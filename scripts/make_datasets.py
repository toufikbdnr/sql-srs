"""Write the made-up datasets of content/data. The seeds give the same files every time.

Run with: uv run python scripts/make_datasets.py
"""

import math
from collections.abc import Callable
from datetime import date, timedelta
from pathlib import Path
from random import Random

import pandas as pd

DATASETS = Path(__file__).parents[1] / "content" / "data"

# --- Apartment sales -------------------------------------------------------------

SALES_COUNT = 5000
TOWN_STARTS = [
    "Alder",
    "Birch",
    "Bramble",
    "Cinder",
    "Clover",
    "Copper",
    "Ember",
    "Fallow",
    "Fern",
    "Gorse",
    "Hazel",
    "Heather",
    "Juniper",
    "Larch",
    "Marl",
    "Osier",
    "Quill",
    "Rowan",
    "Sorrel",
    "Thistle",
]
TOWN_ENDS = [
    "bourne",
    "brook",
    "combe",
    "dale",
    "ford",
    "gate",
    "holt",
    "mere",
    "wick",
    "worth",
]
STREET_NAMES = [
    f"{first} {second}"
    for first in [
        "Amber",
        "Baker",
        "Canal",
        "Cedar",
        "Garden",
        "Harbour",
        "Lantern",
        "Mill",
        "Old",
        "Orchard",
    ]
    for second in [
        "Bridge",
        "Corner",
        "Field",
        "Hill",
        "Market",
        "Meadow",
        "Park",
        "Well",
    ]
]
STREET_TYPES = ["STREET", "AVENUE", "LANE", "SQUARE", "ROAD", "COURT"]
STREET_TYPE_WEIGHTS = [60, 15, 8, 6, 8, 3]


def apartment_sales(rng: Random) -> pd.DataFrame:
    """Sales in 200 towns: a few large ones, and many with a handful of sales."""
    names = [start + end for start in TOWN_STARTS for end in TOWN_ENDS]
    rng.shuffle(names)
    towns = [
        {
            "town": name.upper(),
            "town_code": 100 + rank,
            "department_code": rng.choice([1, 2]),
            "price_per_m2": rng.randint(1200, 3200),
        }
        for rank, name in enumerate(names)
    ]
    weights = [1 / (rank + 1) for rank in range(len(towns))]
    rows = []
    for _ in range(SALES_COUNT):
        town = rng.choices(towns, weights)[0]
        rooms = rng.choices(range(1, 8), [14, 24, 26, 18, 11, 5, 2])[0]
        area = round(rooms * rng.uniform(14, 26) + 8, 2)
        price = area * town["price_per_m2"] * rng.uniform(0.7, 1.4)
        street = rng.randrange(len(STREET_NAMES))
        is_measured = rng.random() < 0.3
        has_land = rng.random() < 0.4
        rows.append(
            {
                "sale_date": date(2022, 1, 1) + timedelta(days=rng.randrange(365)),
                "sale_price": round(price, -2),
                "street_number": None if rng.random() < 0.02 else rng.randint(1, 250),
                "street_type": rng.choices(STREET_TYPES, STREET_TYPE_WEIGHTS)[0],
                "street_code": 1000 + street,
                "street_name": STREET_NAMES[street].upper(),
                "postal_code": town["department_code"] * 10000 + town["town_code"],
                "town": town["town"],
                "department_code": town["department_code"],
                "town_code": town["town_code"],
                "first_lot_area": area if is_measured else None,
                "main_rooms": rooms,
                "land_area": rng.randint(30, 1200) if has_land else None,
            }
        )
    return pd.DataFrame(rows).astype({"street_number": "Int64", "land_area": "Int64"})


# --- Football season -------------------------------------------------------------

CLUBS = [
    "Riverton", "Ashmoor", "Blackfen", "Coldwater", "Dunmarsh", "Eastmere",
    "Foxhollow", "Glenport", "Highcliff", "Ironbridge Utd", "Kingsreach", "Longbarrow",
    "Millhaven", "Northgate", "Oakvale", "Pinecrest", "Redstone", "Saltmarsh",
    "Thornbury Vale", "Westhaven",
]  # fmt: skip
BOOKMAKERS = ["B365", "BW", "GB", "IW", "LB", "SB", "WH", "SJ", "VC", "BS"]
MAX_GOALS = 10


def football_season(rng: Random) -> pd.DataFrame:
    """Every club plays every other one twice. Results follow their strength."""
    strengths = {club: rng.uniform(0.75, 1.35) for club in CLUBS}
    strengths["Riverton"] = 1.4
    first_day = date(2010, 8, 7)
    matches = [
        football_match(rng, first_day + timedelta(weeks=week), home, away, strengths)
        for week, games in enumerate(fixtures(CLUBS))
        for home, away in games
    ]
    return pd.DataFrame(matches)


def fixtures(clubs: list[str]) -> list[list[tuple[str, str]]]:
    """Plan two rounds with the circle method: one club is fixed, the others turn."""
    first_round = []
    others = clubs[1:]
    for week in range(len(others)):
        order = [clubs[0], *others[week:], *others[:week]]
        pairs = zip(order[: len(order) // 2], reversed(order), strict=False)
        first_round.append([(b, a) if week % 2 else (a, b) for a, b in pairs])
    return first_round + [[(b, a) for a, b in games] for games in first_round]


def football_match(
    rng: Random, day: date, home: str, away: str, strengths: dict[str, float]
) -> dict[str, object]:
    home_mean = 1.4 * strengths[home] / strengths[away]
    away_mean = 1.0 * strengths[away] / strengths[home]
    home_goals, away_goals = poisson(rng, home_mean), poisson(rng, away_mean)
    home_half = sum(rng.random() < 0.45 for _ in range(home_goals))
    away_half = sum(rng.random() < 0.45 for _ in range(away_goals))
    home_on_target = home_goals + poisson(rng, 3)
    away_on_target = away_goals + poisson(rng, 2.5)
    match = {
        "Div": "D1",
        "Date": day,
        "HomeTeam": home,
        "AwayTeam": away,
        "FTHG": home_goals,
        "FTAG": away_goals,
        "FTR": outcome(home_goals, away_goals),
        "HTHG": home_half,
        "HTAG": away_half,
        "HTR": outcome(home_half, away_half),
        "HS": home_on_target + poisson(rng, 7),
        "AS": away_on_target + poisson(rng, 6),
        "HST": home_on_target,
        "AST": away_on_target,
    }
    means = {"F": 14, "C": 5, "Y": 1.8, "R": 0.1}
    for event, mean in means.items():
        match[f"H{event}"] = poisson(rng, mean)
        match[f"A{event}"] = poisson(rng, mean)
    return match | betting_odds(rng, home_mean, away_mean)


def betting_odds(
    rng: Random, home_mean: float, away_mean: float
) -> dict[str, float | int]:
    """Odds of made-up quotes, with the usual margin of the bookmakers."""
    scores = {
        (h, a): poisson_probability(home_mean, h) * poisson_probability(away_mean, a)
        for h in range(MAX_GOALS + 1)
        for a in range(MAX_GOALS + 1)
    }
    chances = {
        "H": sum(p for (h, a), p in scores.items() if h > a),
        "D": sum(p for (h, a), p in scores.items() if h == a),
        "A": sum(p for (h, a), p in scores.items() if h < a),
    }
    over = sum(p for (h, a), p in scores.items() if h + a > 2.5)
    odds: dict[str, float | int] = {
        f"{bookmaker}{result}": quote(chance, rng.uniform(1.04, 1.12))
        for bookmaker in BOOKMAKERS
        for result, chance in chances.items()
    }
    odds["Bb1X2"] = rng.randint(24, 40)
    for result, chance in chances.items():
        odds |= market(result, chance)
    odds["BbOU"] = rng.randint(18, 35)
    odds |= market(">2.5", over) | market("<2.5", 1 - over)
    odds["BbAH"] = rng.randint(10, 25)
    odds["BbAHh"] = round((away_mean - home_mean) * 4) / 4
    share = rng.uniform(0.47, 0.53)
    return odds | market("AHH", share) | market("AHA", 1 - share)


def market(name: str, chance: float) -> dict[str, float]:
    """Best and average quotes among all the bookmakers."""
    return {f"BbMx{name}": quote(chance, 1.01), f"BbAv{name}": quote(chance, 1.07)}


def quote(chance: float, margin: float) -> float:
    return round(max(1 / (chance * margin), 1.01), 2)


def outcome(home_goals: int, away_goals: int) -> str:
    if home_goals == away_goals:
        return "D"
    return "H" if home_goals > away_goals else "A"


def poisson_probability(mean: float, count: int) -> float:
    return math.exp(-mean) * mean**count / math.factorial(count)


def poisson(rng: Random, mean: float) -> int:
    draw, count = rng.random(), 0
    while (draw := draw - poisson_probability(mean, count)) > 0:
        count += 1
    return count


# --- Door sensor -----------------------------------------------------------------

SUNDAY = 6
VISITORS_BY_WEEKDAY = [4300, 4500, 4900, 4700, 5600, 6200]


def door_sensor(rng: Random) -> pd.DataFrame:
    """Daily visitors of a store over three months. It is closed on Sundays."""
    days = [date(2023, 8, 1) + timedelta(days=n) for n in range(92)]
    days = [day for day in days if day.weekday() != SUNDAY]
    counts = [
        round(VISITORS_BY_WEEKDAY[day.weekday()] * rng.uniform(0.75, 1.2), -1)
        for day in days
    ]
    frame = pd.DataFrame(
        {
            "date": days,
            "sensor_id": "door_a",
            "visitor_count": counts,
            # Sunday would be 1, so Monday is 2.
            "weekday": [day.weekday() + 2 for day in days],
        }
    )
    months = [day.month for day in days]
    averages = frame.groupby(months)["visitor_count"].transform("mean").round(1)
    frame["monthly_average"] = averages
    frame["threshold_twenty_pct"] = (averages * 0.8).round(1)
    return frame


MAKERS: dict[str, Callable[[Random], pd.DataFrame]] = {
    "apartment_sales.csv": apartment_sales,
    "season_1011.csv": football_season,
    "door_sensor.csv": door_sensor,
}


def make_csv(name: str) -> str:
    return MAKERS[name](Random(name)).to_csv(index=False, lineterminator="\n")


if __name__ == "__main__":
    for file_name in MAKERS:
        (DATASETS / file_name).write_text(make_csv(file_name))
