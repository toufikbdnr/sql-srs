from dataclasses import dataclass

import pandas as pd
import streamlit as st

from sql_srs.comparison import Check, check_result
from sql_srs.insights import topics_of
from sql_srs.models import DailyPlan, Exercise, Outcome
from sql_srs.review import LAST_LEVEL
from sql_srs.sql_runner import QueryError, QueryResult, run_query
from sql_srs.trainer import Trainer
from sql_srs.ui.editor import sql_editor
from sql_srs.ui.layout import card, empty_state, show_badges, show_rows
from sql_srs.ui.state import (
    expected_rows,
    get_exercise_database,
    get_exercises,
    get_trainer,
    table_rows,
    table_types,
)


@dataclass
class Attempt:
    """What happened since the exercise was opened."""

    exercise_id: int
    query: str = ""
    result: QueryResult | None = None
    check: Check | None = None
    error: str | None = None
    hint: bool = False
    outcome: Outcome | None = None
    runs: int = 0

    @property
    def status(self) -> str:
        """Describe the last run, under the editor."""
        if self.error:
            return "Query failed"
        if self.result is None:
            return ""
        count = len(self.result.rows)
        rows = (
            f"{count:,}{'+' * self.result.truncated} {'row' if count == 1 else 'rows'}"
        )
        return f"{rows} in {self.result.seconds * 1000:,.0f} ms"


PANEL_HEIGHT = 440
SCHEMA_ROWS = 8
PREVIEW_ROWS = 5
RESULT_ROWS = 8
MAX_STYLED_CELLS = 50_000
WRONG_CELL = "background-color: #5b1a2b; color: #ffe4e9"
EXPECTED_CELL = "background-color: #0f4a44; color: #dcfff9"


@st.fragment
def practice() -> None:
    trainer = get_trainer()
    plan = trainer.plan()
    attempt = current_attempt(plan)
    if attempt:
        show_exercise(trainer, plan, attempt)
    else:
        show_summary(trainer, plan)


def current_attempt(plan: DailyPlan) -> Attempt | None:
    """Return the open attempt, or start the next exercise of the day."""
    attempt = st.session_state.get("attempt")
    if attempt and (attempt.outcome or attempt.exercise_id in plan.remaining):
        return attempt
    if not plan.remaining:
        return None
    return open_exercise(plan.remaining[0])


def open_exercise(exercise_id: int | None = None) -> Attempt:
    attempt = Attempt(exercise_id or st.session_state.chosen_exercise)
    st.session_state.attempt = attempt
    return attempt


def close_exercise() -> None:
    del st.session_state.attempt


def submit(trainer: Trainer, attempt: Attempt, query: str) -> None:
    attempt.query = query
    attempt.runs += 1
    attempt.result = attempt.check = attempt.error = None
    exercise = get_exercises()[attempt.exercise_id]
    try:
        attempt.result = run_query(get_exercise_database(), query)
    except QueryError as error:
        attempt.error = str(error)
        return
    attempt.check = check_result(
        attempt.result, expected_rows(exercise.id), exercise.answer
    )
    if attempt.check.correct and not attempt.outcome:
        trainer.succeed(exercise.id)
        attempt.outcome = "done"


def ask_hint(trainer: Trainer, attempt: Attempt) -> None:
    trainer.take_hint(attempt.exercise_id)
    attempt.hint = True


def ask_solution(trainer: Trainer, attempt: Attempt) -> None:
    trainer.fail(attempt.exercise_id)
    attempt.outcome = "failed"


def show_summary(trainer: Trainer, plan: DailyPlan) -> None:
    if not plan.exercise_ids:
        empty_state(
            ":material/event_available:",
            "Nothing to review today",
            "No review is due and you have started every exercise. "
            "Come back tomorrow, or look at what is planned.",
            {
                "dashboard": "See the planned reviews",
                "exercises": "Browse the exercises",
            },
        )
        return
    solved = plan.count("done")
    empty_state(
        ":material/task_alt:",
        "All done for today",
        f"You solved {solved} of {len(plan.exercise_ids)} exercises on your own. "
        "The next ones will be ready tomorrow.",
        {"dashboard": "See your progress", "exercises": "Pick exercises for tomorrow"},
    )
    progress = trainer.progress()
    st.dataframe(
        [
            {
                "Exercise": get_exercises()[i].title,
                "Result": "Solved" if outcome == "done" else "To learn again",
                "Level": progress[i].level,
                "Next review": progress[i].due,
            }
            for i, outcome in plan.outcomes.items()
        ],
        hide_index=True,
        column_config={
            "Level": st.column_config.ProgressColumn(
                min_value=0, max_value=LAST_LEVEL, format="%d"
            ),
            "Next review": st.column_config.DateColumn(format="D MMM YYYY"),
        },
    )


def show_exercise(trainer: Trainer, plan: DailyPlan, attempt: Attempt) -> None:
    exercise = get_exercises()[attempt.exercise_id]
    level = trainer.progress()[exercise.id].level
    show_header(plan, attempt, exercise, level)
    statement, editor = st.columns([2, 3], gap="medium")
    with statement, card("statement", height=PANEL_HEIGHT):
        show_statement(trainer, attempt, exercise)
    with editor, card("editor", height=PANEL_HEIGHT):
        sql_editor(
            key=f"editor_{exercise.id}",
            query=attempt.query,
            schema={table: list(table_types(table)) for table in exercise.tables},
            on_run=lambda query: submit(trainer, attempt, query),
            status=attempt.status,
            runs=attempt.runs,
        )
    show_feedback(trainer, plan, attempt, level)
    show_results(attempt)


def show_header(
    plan: DailyPlan, attempt: Attempt, exercise: Exercise, level: int
) -> None:
    total, reviewed = len(plan.exercise_ids), len(plan.outcomes)
    st.progress(reviewed / total, f"Today's session: {reviewed} of {total} done")
    title, day = st.columns([3, 2], gap="medium", vertical_alignment="center")
    with title.container(
        horizontal=True, vertical_alignment="center", key="exercise-title"
    ):
        st.header(exercise.title, anchor=False, width="content")
        st.badge(f"Level {level} of {LAST_LEVEL}", color="orange")
    with day.container(
        horizontal=True,
        horizontal_alignment="right",
        vertical_alignment="center",
    ):
        if not attempt.outcome:
            st.selectbox(
                "Exercises left today",
                plan.remaining,
                index=plan.remaining.index(exercise.id),
                format_func=lambda i: get_exercises()[i].title,
                key="chosen_exercise",
                on_change=open_exercise,
                label_visibility="collapsed",
                width=280,
            )


def show_statement(trainer: Trainer, attempt: Attempt, exercise: Exercise) -> None:
    question, schema = st.tabs(["Question", "Schema"])
    with question:
        # The exact themes are the hint: until then, show only broad topics.
        is_revealed = attempt.hint or attempt.outcome
        show_badges(exercise, exercise.themes if is_revealed else topics_of(exercise))
        st.write(exercise.question)
        show_help(trainer, attempt, exercise)
        for table in exercise.tables:
            columns = ", ".join(table_types(table))
            st.markdown(f"{table_title(table)}  \n:small[:gray[{columns}]]")
    with schema:
        for table in exercise.tables:
            show_schema(table)


def table_title(table: str) -> str:
    return f":material/table: **{table}** :gray[· {len(table_rows(table))} rows]"


def show_schema(table: str) -> None:
    types = table_types(table)
    st.markdown(table_title(table))
    show_rows(
        pd.DataFrame({"Column": types.keys(), "Type": types.values()}),
        SCHEMA_ROWS,
        key=f"types_{table}",
    )
    st.caption(f"First {PREVIEW_ROWS} rows")
    show_rows(table_rows(table).head(PREVIEW_ROWS), PREVIEW_ROWS, key=f"rows_{table}")


def show_help(trainer: Trainer, attempt: Attempt, exercise: Exercise) -> None:
    if not attempt.outcome:
        with st.container(horizontal=True):
            st.button(
                "Hint",
                icon=":material/lightbulb:",
                help="Costs one level",
                disabled=attempt.hint,
                on_click=ask_hint,
                args=(trainer, attempt),
            )
            st.button(
                "Solution",
                icon=":material/visibility:",
                help="Restarts the exercise from level 0",
                on_click=ask_solution,
                args=(trainer, attempt),
            )
    if attempt.hint:
        st.info(f"Useful here: {', '.join(exercise.themes)}")
    if attempt.outcome == "failed":
        st.code(exercise.answer, language="sql", wrap_lines=True)


def show_feedback(
    trainer: Trainer, plan: DailyPlan, attempt: Attempt, level: int
) -> None:
    """Show the banner of the last run, next to the button to go on."""
    with st.container(horizontal=True, vertical_alignment="center"):
        show_banner(attempt)
        if attempt.outcome == "done" and level > 0:
            show_level_choice(trainer, attempt, level)
        if attempt.outcome:
            st.button(
                "Next exercise" if plan.remaining else "See the summary",
                type="primary",
                icon=":material/arrow_forward:",
                icon_position="right",
                on_click=close_exercise,
            )
    if attempt.error:
        st.code(attempt.error, language=None, wrap_lines=True)


def show_banner(attempt: Attempt) -> None:
    if attempt.error:
        st.error("**Your query has an error**", icon=":material/error:")
    elif attempt.check and attempt.check.correct:
        st.success("**Correct!** Your result matches.", icon=":material/check_circle:")
    elif attempt.check:
        st.warning(
            f"**Not yet.** {attempt.check.message}", icon=":material/difference:"
        )
    elif attempt.outcome == "failed":
        st.info(
            "The solution is on the left. This exercise comes back tomorrow.",
            icon=":material/event_repeat:",
        )


def show_level_choice(trainer: Trainer, attempt: Attempt, level: int) -> None:
    with st.popover("Too hard?", width="content"):
        st.write(f"You reached level {level}. Pick a lower one to review it sooner.")
        with st.container(horizontal=True):
            for lower in range(level):
                st.button(
                    str(lower),
                    key=f"level_{lower}",
                    on_click=trainer.choose_level,
                    args=(attempt.exercise_id, lower),
                )


def show_results(attempt: Attempt) -> None:
    check = attempt.check
    expected = expected_rows(attempt.exercise_id)
    only_differences = False
    if check and check.expected_differences is not None:
        only_differences = st.toggle(
            "Show only the differences", key=f"only_differences_{attempt.exercise_id}"
        )
    left, right = st.columns(2, gap="medium")
    with left:
        st.subheader("Your result", anchor=False)
        if attempt.result:
            show_compared_rows(
                attempt.result.rows,
                check.result_differences if check else None,
                WRONG_CELL,
                only_differences,
            )
        else:
            text = "Fix the error" if attempt.error else "Write a query and run it"
            empty_state(
                ":material/table_view:",
                "No result yet",
                f"{text} to see its rows here.",
            )
    with right:
        st.subheader("Expected result", anchor=False)
        show_compared_rows(
            expected,
            check.expected_differences if check else None,
            EXPECTED_CELL,
            only_differences,
        )


def show_compared_rows(
    rows: pd.DataFrame,
    differences: pd.DataFrame | None,
    style: str,
    only_differences: bool,
) -> None:
    """Show a result, with the cells that differ in color."""
    if differences is None:
        show_rows(rows, RESULT_ROWS)
        return
    if only_differences:
        kept = differences.any(axis=1)
        rows, differences = rows[kept], differences[kept]
    if rows.empty and only_differences:
        st.caption("No difference on this side.")
    elif rows.size > MAX_STYLED_CELLS:
        show_rows(rows, RESULT_ROWS)
    else:
        show_rows(
            rows, RESULT_ROWS, cell_styles=differences.replace({True: style, False: ""})
        )
