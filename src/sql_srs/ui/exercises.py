from datetime import date

import pandas as pd
import streamlit as st

from sql_srs.insights import TOPICS
from sql_srs.models import Exercise, Progress
from sql_srs.review import LAST_LEVEL
from sql_srs.trainer import MAX_PLANNED_FOR_TOMORROW, Trainer
from sql_srs.ui.layout import (
    DIFFICULTY_COLORS,
    ICONS,
    card,
    empty_state,
    page_title,
    show_badges,
    show_rows,
)
from sql_srs.ui.state import expected_rows, get_exercises, get_trainer, table_rows

PANEL_HEIGHT = 640
PREVIEW_ROWS = 5
FILTERS = ("topic_filter", "difficulty_filter", "level_filter")


def exercises() -> None:
    page_title(
        "Exercises", "Browse them all, and pick some for tomorrow.", ICONS["exercises"]
    )
    trainer = get_trainer()
    progress = trainer.progress()
    catalog, preview = st.columns([3, 2], gap="medium")
    with catalog:
        exercise_id = show_catalog(progress)
    with preview, card("preview", height=PANEL_HEIGHT):
        if exercise_id is None:
            st.caption("The exercise you select is previewed here.")
        else:
            show_preview(trainer, get_exercises()[exercise_id])


def clear_filters() -> None:
    for key in FILTERS:
        st.session_state[key] = []


def show_catalog(progress: dict[int, Progress]) -> int | None:
    """Show the filtered exercises, and return the one selected."""
    topics_column, difficulty_column, levels_column = st.columns(3)
    topics = topics_column.multiselect(
        "Topics", TOPICS, placeholder="All topics", key=FILTERS[0]
    )
    difficulties = difficulty_column.multiselect(
        "Difficulty",
        DIFFICULTY_COLORS,
        format_func=str.capitalize,
        placeholder="Any difficulty",
        key=FILTERS[1],
    )
    levels = levels_column.multiselect(
        "Levels", range(LAST_LEVEL + 1), placeholder="All levels", key=FILTERS[2]
    )
    themes = {theme for topic in topics for theme in TOPICS[topic]}
    shown = [
        exercise
        for exercise in get_exercises().values()
        if (not topics or themes & set(exercise.themes))
        and (not difficulties or exercise.difficulty in difficulties)
        and (not levels or progress[exercise.id].level in levels)
    ]
    if not shown:
        empty_state(
            ":material/filter_alt_off:",
            "No exercise matches these filters",
            "Remove a filter to see more exercises.",
        )
        st.button("Clear the filters", on_click=clear_filters)
        return None
    table = pd.DataFrame(
        {
            "Exercise": [exercise.title for exercise in shown],
            "Difficulty": [[e.difficulty.capitalize()] for e in shown],
            "Themes": [list(exercise.themes) for exercise in shown],
            "Level": [progress[exercise.id].level for exercise in shown],
            "Next review": pd.to_datetime(
                [next_review(progress[exercise.id]) for exercise in shown]
            ),
        }
    )
    event = st.dataframe(
        table,
        key="catalog",
        height=PANEL_HEIGHT - 84,
        hide_index=True,
        placeholder="",
        on_select="rerun",
        selection_mode="single-row-required",
        column_config={
            "Exercise": st.column_config.TextColumn(width=250),
            "Difficulty": st.column_config.MultiselectColumn(
                options=[name.capitalize() for name in DIFFICULTY_COLORS],
                color=list(DIFFICULTY_COLORS.values()),
                width=90,
            ),
            "Themes": st.column_config.ListColumn(width=190),
            "Level": st.column_config.ProgressColumn(
                min_value=0, max_value=LAST_LEVEL, format="%d", width="small"
            ),
            "Next review": st.column_config.DateColumn(format="D MMM", width="small"),
        },
    )
    rows = event.selection.rows
    return shown[rows[0] if rows and rows[0] < len(shown) else 0].id


def next_review(progress: Progress) -> date | None:
    """A mastered exercise keeps its last date, but never comes back."""
    return None if progress.level == LAST_LEVEL else progress.due


def show_preview(trainer: Trainer, exercise: Exercise) -> None:
    st.header(exercise.title, anchor=False)
    show_badges(exercise, exercise.themes)
    st.write(exercise.question)
    st.button(
        "Practice tomorrow",
        icon=":material/event:",
        on_click=trainer.plan_for_tomorrow,
        args=(exercise.id,),
        disabled=not trainer.can_plan_for_tomorrow(exercise.id),
        help=f"For new exercises, up to {MAX_PLANNED_FOR_TOMORROW} at a time.",
    )
    st.markdown("**Expected result**")
    show_rows(expected_rows(exercise.id), PREVIEW_ROWS)
    for name in exercise.tables:
        st.markdown(f"Table `{name}`")
        show_rows(table_rows(name), PREVIEW_ROWS)
