from datetime import timedelta

import streamlit as st

from sql_srs.insights import MAIN_TOPICS, main_topic
from sql_srs.models import Exercise, Progress, Tomorrow
from sql_srs.review import is_due
from sql_srs.trainer import MAX_ADDED, Trainer
from sql_srs.ui.layout import (
    DIFFICULTY_COLORS,
    ICONS,
    card,
    empty_state,
    page_title,
)
from sql_srs.ui.state import get_exercises, get_trainer

SEARCH = "title_search"
BUTTON_WIDTH = 124


def exercises() -> None:
    page_title(
        "Exercises",
        "Tomorrow's review is prepared for you. "
        "Add the exercises you want in it: they replace new ones picked at random.",
        ICONS["exercises"],
    )
    trainer = get_trainer()
    show_tomorrow(trainer.tomorrow(), trainer.added())
    shown = choose_exercises()
    if shown:
        show_list(trainer, shown)
    else:
        empty_state(
            ":material/search_off:",
            "No exercise has this title",
            "Try another word, or pick a topic.",
        )
        st.button("Clear the search", on_click=clear_search)


def show_tomorrow(tomorrow: Tomorrow, added: tuple[int, ...]) -> None:
    with card("tomorrow", gap="xxsmall"):
        st.subheader(f":material/event: {describe(tomorrow)}", anchor=False)
        if added:
            titles = " · ".join(get_exercises()[i].title for i in added)
            st.caption(f"Your choice: {titles}")


def describe(tomorrow: Tomorrow) -> str:
    noun = "exercise" if tomorrow.total == 1 else "exercises"
    parts = [f"Tomorrow's review: {tomorrow.total} {noun}"]
    if tomorrow.chosen:
        parts.append(f"{tomorrow.chosen} chosen by you")
    if tomorrow.automatic:
        count = tomorrow.automatic if tomorrow.chosen else "all"
        parts.append(f"{count} picked automatically")
    return ", ".join(parts)


def choose_exercises() -> list[Exercise]:
    """Return the exercises of one topic, or those found by title in all of them."""
    every = sorted(
        get_exercises().values(),
        key=lambda exercise: list(DIFFICULTY_COLORS).index(exercise.difficulty),
    )
    used = {main_topic(exercise) for exercise in every}
    topics = [topic for topic in MAIN_TOPICS if topic in used]
    search = st.text_input(
        "Search by title",
        key=SEARCH,
        placeholder="Search in all the topics",
        icon=":material/search:",
        type="search",
        live=True,
        label_visibility="collapsed",
    )
    words = search.strip().lower()
    topic = st.pills(
        "Topic",
        topics,
        default=topics[0],
        required=True,
        key="topic",
        disabled=bool(words),
        label_visibility="collapsed",
    )
    if words:
        return [exercise for exercise in every if words in exercise.title.lower()]
    return [exercise for exercise in every if main_topic(exercise) == topic]


def clear_search() -> None:
    st.session_state[SEARCH] = ""


def show_list(trainer: Trainer, shown: list[Exercise]) -> None:
    progress, added = trainer.progress(), trainer.added()
    st.caption("From easy to hard. Click a title to read the question.")
    with card("list", gap="xsmall"):
        for exercise in shown:
            with st.container(horizontal=True, wrap=False, key=f"row-{exercise.id}"):
                show_choice(trainer, exercise.id, progress[exercise.id], added)
                show_title(exercise, progress[exercise.id])


def show_title(exercise: Exercise, progress: Progress) -> None:
    color = DIFFICULTY_COLORS[exercise.difficulty]
    label = (
        f"**{exercise.title}** "
        f":{color}-badge[{exercise.difficulty.capitalize()}] "
        f":gray[Level&nbsp;{progress.level}]"
    )
    with st.expander(label, key=f"question-{exercise.id}", type="compact"):
        st.write(exercise.question)


def show_choice(
    trainer: Trainer, exercise_id: int, progress: Progress, added: tuple[int, ...]
) -> None:
    """Show the button to add or remove the exercise, or why there is none."""
    if exercise_id in added:
        st.button(
            "Remove",
            key=f"remove-{exercise_id}",
            icon=":material/check:",
            type="primary",
            width=BUTTON_WIDTH,
            on_click=trainer.remove_from_tomorrow,
            args=(exercise_id,),
        )
        return
    is_planned = is_due(progress, trainer.today + timedelta(days=1))
    is_full = len(added) >= MAX_ADDED
    help_ = f"You can add up to {MAX_ADDED} exercises." if is_full else None
    st.button(
        "Already due" if is_planned else "Add",
        key=f"add-{exercise_id}",
        icon=None if is_planned else ":material/add:",
        type="tertiary" if is_planned else "secondary",
        width=BUTTON_WIDTH,
        help="It comes back by tomorrow on its own." if is_planned else help_,
        disabled=is_planned or is_full,
        on_click=trainer.add_to_tomorrow,
        args=(exercise_id,),
    )
