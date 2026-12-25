"""Resources shared by the pages."""

import os
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

from sql_srs import paths
from sql_srs.demo import build_demo_store
from sql_srs.exercises.database import get_database
from sql_srs.exercises.library import load_exercises
from sql_srs.models import Exercise
from sql_srs.sql_runner import run_query, table_columns
from sql_srs.storage import ProgressStore, SqliteStore
from sql_srs.trainer import Trainer


@st.cache_resource
def get_exercises() -> dict[int, Exercise]:
    return load_exercises()


@st.cache_resource(show_spinner="Preparing the exercises...")
def get_exercise_database() -> Path:
    return get_database()


def is_demo() -> bool:
    """Tell if the app runs online, where each visitor has their own progress."""
    return os.environ.get("SQL_SRS_DEMO") == "1"


def get_store() -> ProgressStore:
    if not is_demo():
        return SqliteStore(paths.PROGRESS_DB)
    if "demo_store" not in st.session_state:
        st.session_state.demo_store = build_demo_store(get_exercises(), date.today())
    return st.session_state.demo_store


def get_trainer() -> Trainer:
    return Trainer(get_store(), get_exercises(), date.today())


@st.cache_data
def expected_rows(exercise_id: int) -> pd.DataFrame:
    answer = get_exercises()[exercise_id].answer
    return run_query(get_exercise_database(), answer).rows


@st.cache_data
def table_rows(table: str) -> pd.DataFrame:
    return run_query(get_exercise_database(), f'SELECT * FROM "{table}"').rows


@st.cache_data
def table_types(table: str) -> dict[str, str]:
    return table_columns(get_exercise_database(), table)
