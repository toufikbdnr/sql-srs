"""Elements shared by the pages."""

from collections.abc import Iterable, Mapping
from pathlib import Path

import pandas as pd
import streamlit as st
from streamlit.delta_generator import DeltaGenerator

from sql_srs.models import Difficulty, Exercise

LOGO = Path(__file__).parent / "logo.svg"
ICON = Path(__file__).parent / "icon.svg"
ISSUES_URL = "https://github.com/toufikbdnr/sql-srs/issues"

ROW_HEIGHT = 35

# One outlined icon per page, used in the menu, the titles and the links.
ICONS = {
    "home": ":material/home:",
    "practice": ":material/code:",
    "exercises": ":material/menu_book:",
    "dashboard": ":material/bar_chart:",
    "settings": ":material/settings:",
}
DIFFICULTY_COLORS: dict[Difficulty, str] = {
    "easy": "green",
    "medium": "yellow",
    "hard": "red",
}

# What the theme cannot set: side margins, card background, no ligatures in
# the SQL, and a dark text on the orange buttons (white is hard to read there).
STYLE = """
<style>
[data-testid="stMainBlockContainer"] { padding-inline: clamp(1rem, 3vw, 3rem); }
/* As high as the list on the right, which is hidden after a success. */
.st-key-exercise-title { min-height: 2.5rem; }
[class*="st-key-card-"] { background: #161b22; }
/* The titles of the exercises, in line with their buttons and not grey. */
.st-key-card-list summary { min-height: 2.5rem; align-items: center; }
.st-key-card-list summary, .st-key-card-list summary * { opacity: 1; }
.st-key-card-list summary strong { color: #e6e9ef; }
[data-testid^="stBaseButton-primary"]:not(:disabled) { color: #1c0f04; }
[data-testid^="stBaseButton-primary"] p { font-weight: 600; }
[data-testid="stProgressBarTrack"] { background: #2b323d; }
code { font-variant-ligatures: none; }
</style>
"""


def apply_style() -> None:
    st.html(STYLE)


def show_badges(exercise: Exercise, tags: Iterable[str]) -> None:
    """Show the difficulty and the tags on one line."""
    with st.container(horizontal=True, gap="xsmall"):
        st.badge(
            exercise.difficulty.capitalize(),
            color=DIFFICULTY_COLORS[exercise.difficulty],
        )
        for tag in tags:
            st.badge(tag, color="gray")


def page_title(title: str, subtitle: str, icon: str) -> None:
    with st.container(gap="xxsmall"):
        st.header(f"{icon} {title}", anchor=False)
        st.caption(subtitle)


def go_to(page: str) -> None:
    from sql_srs.ui.pages import PAGES  # the pages import this module

    st.switch_page(PAGES[page])


def empty_state(
    icon: str, title: str, text: str, links: Mapping[str, str] | None = None
) -> None:
    """Explain why there is nothing to see, and where to go.

    `links` maps the pages to the text of their button. The first one stands out.
    """
    with card(
        f"empty-{title}",
        horizontal_alignment="center",
        vertical_alignment="center",
        height="stretch",
        gap="small",
    ):
        st.space("small")
        st.header(icon, anchor=False, text_alignment="center")
        st.subheader(title, anchor=False, text_alignment="center")
        st.caption(text, text_alignment="center")
        if links:
            with st.container(horizontal=True, horizontal_alignment="center"):
                for rank, (page, label) in enumerate(links.items()):
                    if st.button(
                        label,
                        key=f"go-{title}-{page}",
                        icon=ICONS[page],
                        type="secondary" if rank else "primary",
                    ):
                        go_to(page)
        st.space("small")


def card(name: str, **options) -> DeltaGenerator:
    return st.container(border=True, key=f"card-{name}", **options)


def show_rows(
    rows: pd.DataFrame,
    max_rows: int,
    key: str | None = None,
    cell_styles: pd.DataFrame | None = None,
) -> None:
    """Show a table without empty lines, that scrolls beyond `max_rows`.

    `cell_styles` holds the CSS of each cell.
    """
    data = rows
    if cell_styles is not None:
        data = rows.style.apply(lambda _: cell_styles, axis=None).format(format_cell)
    lines = min(len(rows), max_rows) + 1
    st.dataframe(data, height=lines * ROW_HEIGHT + 3, hide_index=True, key=key)


def format_cell(value: object) -> str:
    """Write a value as the tables without style do."""
    if pd.isna(value):
        return "None"
    if isinstance(value, float):
        return f"{value:.4f}".rstrip("0").rstrip(".")
    return str(value)
