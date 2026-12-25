from datetime import timedelta
from typing import Literal

import streamlit as st

from sql_srs.insights import MAIN_TOPICS, main_topic
from sql_srs.models import Exercise, Progress, Tomorrow
from sql_srs.review import LAST_LEVEL, is_due, is_new
from sql_srs.trainer import MAX_ADDED, Trainer
from sql_srs.ui.layout import (
    DIFFICULTY_COLORS,
    ICONS,
    card,
    empty_state,
    page_title,
    show_badges,
)
from sql_srs.ui.state import get_exercises, get_trainer

CARDS_PER_ROW = 3
SEARCH, DIFFICULTY, STATUS = FILTERS = (
    "title_filter",
    "difficulty_filter",
    "status_filter",
)
Status = Literal["New", "In progress", "Mastered"]
STATUSES: tuple[Status, ...] = ("New", "In progress", "Mastered")


def exercises() -> None:
    page_title(
        "Exercises",
        "Each day brings the reviews that are due, then new exercises. "
        "Add the ones you want to be sure to practice tomorrow.",
        ICONS["exercises"],
    )
    trainer = get_trainer()
    show_tomorrow(trainer.tomorrow())
    show_filters()
    show_sections(trainer)


def show_tomorrow(tomorrow: Tomorrow) -> None:
    noun = "exercise" if tomorrow.total == 1 else "exercises"
    reasons = {
        "added by you": tomorrow.added,
        "due for review": tomorrow.due,
        "new, picked at random": tomorrow.new,
    }
    with card("tomorrow", gap="xxsmall"):
        st.subheader(
            f":material/event: Tomorrow's review: {tomorrow.total} {noun}",
            anchor=False,
        )
        st.caption(" · ".join(f"{n} {reason}" for reason, n in reasons.items() if n))


def show_filters() -> None:
    title, difficulty, status = st.columns([2, 1, 1])
    title.text_input(
        "Search by title",
        key=SEARCH,
        placeholder="Search by title",
        icon=":material/search:",
        type="search",
        live=True,
        label_visibility="collapsed",
        on_change=open_sections,
    )
    difficulty.selectbox(
        "Difficulty",
        DIFFICULTY_COLORS,
        index=None,
        key=DIFFICULTY,
        format_func=str.capitalize,
        placeholder="Any difficulty",
        label_visibility="collapsed",
        on_change=open_sections,
    )
    status.selectbox(
        "Status",
        STATUSES,
        index=None,
        key=STATUS,
        placeholder="Any status",
        label_visibility="collapsed",
        on_change=open_sections,
    )


def open_sections() -> None:
    """Open every section to show what matches, or only the first one."""
    is_filtered = any(st.session_state[key] for key in FILTERS)
    for topic in MAIN_TOPICS:
        st.session_state[section_key(topic)] = is_filtered
    if not is_filtered:
        st.session_state[section_key(main_topic(first_exercise()))] = True


def first_exercise() -> Exercise:
    return next(iter(get_exercises().values()))


def section_key(topic: str) -> str:
    return f"section-{topic}"


def clear_filters() -> None:
    st.session_state[SEARCH] = ""
    st.session_state[DIFFICULTY] = st.session_state[STATUS] = None
    open_sections()


def show_sections(trainer: Trainer) -> None:
    progress, added = trainer.progress(), trainer.added()
    sections: dict[str, list[Exercise]] = {topic: [] for topic in MAIN_TOPICS}
    for exercise in get_exercises().values():
        if matches_filters(exercise, progress[exercise.id]):
            sections[main_topic(exercise)].append(exercise)
    if not any(sections.values()):
        empty_state(
            ":material/filter_alt_off:",
            "No exercise matches these filters",
            "Remove a filter to see more exercises.",
        )
        st.button("Clear the filters", on_click=clear_filters)
        return
    for topic, shown in sections.items():
        if shown:
            show_section(trainer, topic, shown, progress, added)


def matches_filters(exercise: Exercise, progress: Progress) -> bool:
    title, difficulty, status = (st.session_state[key] for key in FILTERS)
    return (
        title.strip().lower() in exercise.title.lower()
        and difficulty in (None, exercise.difficulty)
        and status in (None, status_of(progress))
    )


def status_of(progress: Progress) -> Status:
    if progress.level == LAST_LEVEL:
        return "Mastered"
    return "New" if is_new(progress) else "In progress"


def show_section(
    trainer: Trainer,
    topic: str,
    shown: list[Exercise],
    progress: dict[int, Progress],
    added: tuple[int, ...],
) -> None:
    count = sum(exercise.id in added for exercise in shown)
    label = f"**{topic}** :gray[· {len(shown)}]"
    if count:
        label += f" :green[· {count} added]"
    section = st.expander(
        label,
        expanded=topic == main_topic(first_exercise()),
        key=section_key(topic),
        on_change="rerun",
    )
    if not section.open:
        return
    with section:
        for start in range(0, len(shown), CARDS_PER_ROW):
            row = shown[start : start + CARDS_PER_ROW]
            for column, exercise in zip(st.columns(CARDS_PER_ROW), row, strict=False):
                with column:
                    show_card(trainer, exercise, progress[exercise.id], added)


def show_card(
    trainer: Trainer, exercise: Exercise, progress: Progress, added: tuple[int, ...]
) -> None:
    with card(f"exercise-{exercise.id}", gap="small"):
        st.markdown(f"**{exercise.title}**")
        show_badges(exercise, [f"Level {progress.level} of {LAST_LEVEL}"])
        show_choice(trainer, exercise.id, progress, added)
        with st.expander("Question", type="compact"):
            st.write(exercise.question)


def show_choice(
    trainer: Trainer, exercise_id: int, progress: Progress, added: tuple[int, ...]
) -> None:
    """Show the button to add the exercise, or why it is already there."""
    if exercise_id in added:
        with st.container(horizontal=True, vertical_alignment="center"):
            st.badge("Added", icon=":material/check:", color="green")
            st.button(
                "Undo",
                key=f"remove-{exercise_id}",
                icon=":material/undo:",
                type="tertiary",
                on_click=trainer.remove_from_tomorrow,
                args=(exercise_id,),
            )
        return
    is_planned = is_due(progress, trainer.today + timedelta(days=1))
    is_full = len(added) >= MAX_ADDED
    help_ = f"You can add up to {MAX_ADDED} exercises." if is_full else None
    st.button(
        "Already due" if is_planned else "Add to tomorrow's review",
        key=f"add-{exercise_id}",
        icon=":material/event_available:" if is_planned else ":material/add:",
        help="It comes back by tomorrow on its own." if is_planned else help_,
        disabled=is_planned or is_full,
        on_click=trainer.add_to_tomorrow,
        args=(exercise_id,),
    )
