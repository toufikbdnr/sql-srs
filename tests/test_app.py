"""Behaviour of the pages, on top of the real storage."""

import re
from datetime import date, timedelta

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from sql_srs import paths
from sql_srs.exercises.library import load_exercises
from sql_srs.models import DailyPlan, Progress
from sql_srs.storage import SqliteStore
from sql_srs.ui import practice

TODAY = date.today()


def in_days(days):
    return TODAY + timedelta(days=days)


def answer(exercise_id):
    return (paths.ANSWERS / f"{exercise_id}.sql").read_text()


def store():
    return SqliteStore(paths.PROGRESS_DB)


def test_demo_keeps_progress_in_memory(generated_folder, monkeypatch):
    monkeypatch.setenv("SQL_SRS_DEMO", "1")
    app = AppTest.from_file(str(paths.ROOT / "streamlit_app.py"), default_timeout=30)
    assert not app.run().exception
    assert app.metric[0].value != "0"
    assert not paths.PROGRESS_DB.exists()


@pytest.fixture
def open_page(generated_folder, monkeypatch):
    # AppTest cannot drive a custom component: a text area replaces the editor.
    def text_editor(key, query, schema, on_run, status, runs):
        st.caption(status)
        st.text_area(
            "Query", query, key=key, on_change=lambda: on_run(st.session_state[key])
        )

    monkeypatch.setattr(practice, "sql_editor", text_editor)

    def open_(page):
        # AppTest cannot switch to a page made from a function: open it directly.
        script = f"from sql_srs.ui.{page} import {page}\n{page}()"
        app = AppTest.from_string(script, default_timeout=30).run()
        assert not app.exception
        return app

    return open_


@pytest.fixture
def start_exercise(open_page):
    """Open exercise 3 at a given level, with exercise 6 also planned today."""

    def start(level):
        store().save_progress(3, Progress(level, due=TODAY))
        store().save_plan(DailyPlan(TODAY, (3, 6)))
        return open_page("practice")

    return start


def submit(app, query):
    app.text_area[0].set_value(query).run()
    assert not app.exception


def click(app, label):
    next(b for b in app.button if b.label == label).click().run()
    assert not app.exception


def test_app_starts_on_the_home_page(generated_folder):
    app = AppTest.from_file(str(paths.ROOT / "streamlit_app.py"), default_timeout=30)
    assert not app.run().exception
    assert app.button[0].label == "Start today's review (5 due)"


@pytest.mark.parametrize(
    "page", ["home", "practice", "exercises", "dashboard", "settings"]
)
def test_page_opens_for_a_new_user(open_page, page):
    open_page(page)


@pytest.mark.parametrize("level, days", [(0, 1), (2, 4), (6, 64)])
def test_correct_answer_raises_the_level(start_exercise, level, days):
    app = start_exercise(level)
    submit(app, answer(3))
    assert app.success[0].value.startswith("**Correct!**")
    progress = store().load_progress()[3]
    assert (progress.level, progress.due) == (level + 1, in_days(days))
    assert store().load_plan().outcomes == {3: "done"}


@pytest.mark.parametrize(
    "query",
    [
        "SELECT 1 AS hour",
        "SELECT * FROM missing",
        "SELEC",
        "SELECT * FROM hours CROSS JOIN quarters LIMIT 2",
        "SELECT 0 AS hour, 0 AS quarter FROM hours CROSS JOIN quarters",
        "SELECT * FROM hours CROSS JOIN quarters ORDER BY hour DESC",
    ],
)
def test_wrong_answer_is_explained_and_changes_nothing(start_exercise, query):
    app = start_exercise(2)
    submit(app, query)
    assert len(app.warning) + len(app.error) == 1
    assert store().load_progress()[3].level == 2
    assert store().load_plan().outcomes == {}


def test_answer_can_be_corrected(start_exercise):
    app = start_exercise(2)
    submit(app, "SELEC")
    submit(app, answer(3))
    assert not app.error
    assert store().load_progress()[3].level == 3


def test_success_leads_to_the_next_exercise(start_exercise):
    app = start_exercise(2)
    submit(app, answer(3))
    click(app, "Next exercise")
    assert app.header[0].value == "Detailed orders"


def test_session_progress_follows_the_reviews(start_exercise):
    app = start_exercise(2)
    assert app.get("progress")[0].proto.value == 0
    submit(app, answer(3))
    assert app.get("progress")[0].proto.value == 50


def test_schema_shows_types_and_five_rows(start_exercise):
    app = start_exercise(0)
    types, preview = app.dataframe[0].value, app.dataframe[1].value
    assert types.to_dict("list") == {"Column": ["hour"], "Type": ["BIGINT"]}
    assert len(preview) == 5


def test_rows_and_duration_are_shown_after_a_run(start_exercise):
    app = start_exercise(0)
    submit(app, answer(3))
    assert any(re.fullmatch(r"20 rows in \d+ ms", c.value) for c in app.caption)


def test_nothing_to_review_is_explained(open_page):
    for exercise_id in range(1, 85):
        store().save_progress(exercise_id, Progress(7, due=TODAY))
    app = open_page("practice")
    assert app.subheader[0].value == "Nothing to review today"


def test_dashboard_without_review_is_explained(open_page):
    app = open_page("dashboard")
    assert app.subheader[0].value == "No review yet"
    assert not app.get("plotly_chart")


def test_dashboard_shows_charts_after_a_review(start_exercise, open_page):
    submit(start_exercise(0), answer(3))
    assert len(open_page("dashboard").get("plotly_chart")) == 5


def titles(app):
    """Titles of the exercise cards on screen."""
    known = {f"**{exercise.title}**" for exercise in load_exercises().values()}
    return [m.value.strip("*") for m in app.markdown if m.value in known]


def test_filters_open_the_sections_that_match(open_page):
    store().save_progress(75, Progress(7, reviews=7))
    store().save_progress(76, Progress(0, reviews=1, due=TODAY))
    app = open_page("exercises")
    assert len(titles(app)) == 16  # the joins, the only section open
    app.text_input[0].set_value("row NUMBERS").run()
    assert len(titles(app)) == 3
    app.selectbox(key="status_filter").set_value("Mastered").run()
    assert titles(app) == ["Row numbers"]
    app.selectbox(key="status_filter").set_value("In progress").run()
    assert titles(app) == ["Row numbers by department"]
    app.selectbox(key="difficulty_filter").set_value("hard").run()
    assert app.subheader[1].value == "No exercise matches these filters"
    click(app, "Clear the filters")
    assert len(titles(app)) == 16


def test_only_the_differences_can_be_shown(start_exercise):
    app = start_exercise(0)
    submit(
        app,
        "SELECT hour, if(hour = 9, 99, quarter) AS quarter FROM hours, quarters",
    )
    assert [len(table.value) for table in app.dataframe[-2:]] == [20, 20]
    app.toggle[0].set_value(True).run()
    assert not app.exception
    assert [len(table.value) for table in app.dataframe[-2:]] == [4, 4]


def test_answer_counts_once(start_exercise):
    app = start_exercise(2)
    submit(app, answer(3))
    submit(app, answer(3) + "\n-- again")
    assert store().load_progress()[3].level == 3


def test_hint_costs_one_level_once(start_exercise):
    app = start_exercise(3)
    click(app, "Hint")
    assert store().load_progress()[3].level == 2
    assert next(b for b in app.button if b.label == "Hint").disabled


def test_solution_restarts_the_exercise(start_exercise):
    app = start_exercise(3)
    click(app, "Solution")
    progress = store().load_progress()[3]
    assert (progress.level, progress.due) == (0, in_days(1))
    assert store().load_plan().outcomes == {3: "failed"}
    submit(app, answer(3))
    assert store().load_progress()[3].level == 0


def test_lower_level_can_be_chosen(start_exercise):
    app = start_exercise(3)
    submit(app, answer(3))
    click(app, "1")
    progress = store().load_progress()[3]
    assert (progress.level, progress.due) == (1, in_days(2))


def test_done_exercise_is_not_offered_again_in_a_new_session(start_exercise, open_page):
    submit(start_exercise(0), answer(3))
    assert open_page("practice").header[0].value == "Detailed orders"


def test_exercise_can_be_chosen(start_exercise):
    app = start_exercise(0)
    app.selectbox(key="chosen_exercise").set_value(6).run()
    assert app.header[0].value == "Detailed orders"


def test_summary_is_shown_when_every_exercise_is_done(start_exercise):
    app = start_exercise(0)
    click(app, "Solution")
    click(app, "Next exercise")
    click(app, "Solution")
    click(app, "See the summary")
    assert app.subheader[0].value == "All done for today"


def test_exercise_can_be_added_to_tomorrow_and_removed(open_page):
    app = open_page("exercises")
    assert app.subheader[0].value.endswith("Tomorrow's review: 5 exercises")
    click(app, "Add to tomorrow's review")
    assert store().load_added() == (1,)
    assert "1 added by you" in app.caption[1].value
    click(app, "Undo")
    assert store().load_added() == ()
    assert "added" not in app.caption[1].value


def test_exercise_already_due_cannot_be_added(open_page):
    store().save_progress(1, Progress(2, due=in_days(1)))
    app = open_page("exercises")
    assert app.button(key="add-1").disabled
    assert not app.button(key="add-2").disabled


@pytest.mark.parametrize(
    "text, saved", [("1, 1, 2, 3, 5, 8, 13", True), ("3, 2, 1", False), ("a", False)]
)
def test_only_valid_intervals_are_saved(open_page, text, saved):
    app = open_page("settings")
    app.text_input[0].set_value(text)
    click(app, "Save")
    assert (store().load_settings().intervals[2] == 2) == saved
