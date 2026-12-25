from dataclasses import replace

import streamlit as st

from sql_srs.trainer import Trainer
from sql_srs.ui.layout import ICONS, ISSUES_URL, card, page_title
from sql_srs.ui.state import get_trainer

INTERVALS_COUNT = 7
MAX_INTERVAL = 150


def parse_intervals(text: str) -> tuple[int, ...] | None:
    """Read "1, 2, 4..." and return None unless the delays are valid."""
    try:
        intervals = tuple(int(part) for part in text.split(","))
    except ValueError:
        return None
    valid = (
        len(intervals) == INTERVALS_COUNT
        and list(intervals) == sorted(intervals)
        and intervals[0] > 0
        and intervals[-1] < MAX_INTERVAL
    )
    return intervals if valid else None


def settings() -> None:
    page_title("Settings", "Set the pace of your reviews.", ICONS["settings"])
    trainer = get_trainer()
    form, help_ = st.columns([3, 2], gap="large")
    with form, card("form"):
        show_settings(trainer)
    with help_, card("help"):
        st.subheader("How the delays work", anchor=False)
        st.write(
            "A success at level 0 brings the exercise back after the first delay, "
            "a success at level 1 after the second one, and so on. "
            "Asking for the solution sends it back to level 0."
        )
        st.link_button("Report a problem", ISSUES_URL, icon=":material/bug_report:")


def show_settings(trainer: Trainer) -> None:
    current = trainer.store.load_settings()
    with st.form("settings", border=False):
        count = st.slider("Exercises per day", 1, 20, current.exercises_per_day)
        text = st.text_input(
            "Days before the next review, from level 0 to level 6",
            ", ".join(map(str, current.intervals)),
        )
        submitted = st.form_submit_button("Save", type="primary")
    if submitted:
        intervals = parse_intervals(text)
        if intervals is None:
            st.warning("Please enter 7 numbers in ascending order, from 1 to 149.")
        else:
            trainer.store.save_settings(
                replace(current, exercises_per_day=count, intervals=intervals)
            )
            st.success("Saved. The number of exercises applies from tomorrow.")
