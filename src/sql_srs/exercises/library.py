"""Load the exercises from the content folder."""

import tomllib
from typing import get_args

from sql_srs import paths
from sql_srs.models import Difficulty, Exercise


def load_exercises() -> dict[int, Exercise]:
    """Return the exercises by id. Raise an error if one is incomplete."""
    with (paths.CONTENT / "exercises.toml").open("rb") as file:
        entries = tomllib.load(file)["exercises"]
    exercises = {}
    for entry in entries:
        exercise_id = entry["id"]
        if exercise_id in exercises:
            raise ValueError(f"Exercise {exercise_id} is defined twice")
        exercises[exercise_id] = Exercise(
            id=exercise_id,
            title=entry["title"],
            difficulty=_difficulty(entry),
            question=entry["question"],
            tables=tuple(entry["tables"]),
            themes=tuple(entry["themes"]),
            answer=(paths.ANSWERS / f"{exercise_id}.sql").read_text().strip(),
        )
    return exercises


def _difficulty(entry: dict) -> Difficulty:
    if entry["difficulty"] not in get_args(Difficulty):
        raise ValueError(f"Exercise {entry['id']} has an unknown difficulty")
    return entry["difficulty"]
