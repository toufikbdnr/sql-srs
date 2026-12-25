from datetime import date

import plotly.graph_objects as go
import streamlit as st

from sql_srs import insights
from sql_srs.models import DailyPlan, DayStats, Progress
from sql_srs.review import LAST_LEVEL, total_level
from sql_srs.trainer import Trainer
from sql_srs.ui.charts import ACCENT, ACCENT_AREA, show_chart
from sql_srs.ui.layout import ICONS, card, go_to
from sql_srs.ui.state import get_exercises, get_trainer

STEPS = (
    (
        ICONS["practice"],
        "Solve",
        "Write a real query. It runs at once and is checked for you.",
    ),
    (
        ":material/event_repeat:",
        "Review",
        "Each success doubles the wait: 1 day, 2, 4, 8, up to 64.",
    ),
    (
        ":material/trending_up:",
        "Master",
        "Succeed seven times in a row and the exercise is mastered.",
    ),
)


def home() -> None:
    trainer = get_trainer()
    plan = trainer.plan()
    progress = trainer.progress()
    intro, overview = st.columns([1, 1], gap="xlarge", vertical_alignment="center")
    with intro:
        show_intro(plan)
    with overview, card("overview", gap="medium"):
        show_overview(trainer, plan, progress)
    st.space("medium")
    for column, (icon, title, text) in zip(st.columns(3, gap="medium"), STEPS):
        with column, card(title, height="stretch"):
            st.subheader(f"{icon} {title}", anchor=False)
            st.write(text)


def show_intro(plan: DailyPlan) -> None:
    st.title("Learn SQL that sticks", anchor=False)
    st.write(
        f"{len(get_exercises())} SQL exercises, from joins to window functions, "
        "brought back just before you forget them."
    )
    st.space("small")
    due = len(plan.remaining)
    label = f"Start today's review ({due} due)" if due else "Today's review is done"
    if st.button(
        label,
        type="primary",
        size="large",
        icon=":material/play_arrow:" if due else ":material/check:",
        disabled=not due,
    ):
        go_to("practice")


def show_overview(
    trainer: Trainer, plan: DailyPlan, progress: dict[int, Progress]
) -> None:
    st.subheader("Your progress", anchor=False)
    total, reviewed = len(plan.exercise_ids), len(plan.outcomes)
    st.progress(
        reviewed / total if total else 1.0, f"Today: {reviewed} of {total} reviewed"
    )
    history = trainer.store.load_history()
    days = insights.streak(history, trainer.today)
    started = sum(p.reviews > 0 for p in progress.values())
    mastered = sum(p.level == LAST_LEVEL for p in progress.values())
    streak, learning, done = st.columns(3)
    streak.metric("Day streak", days)
    learning.metric("Started", f"{started} / {len(progress)}")
    done.metric("Mastered", mastered)
    if history:
        st.metric("Total level", total_level(progress))
        show_chart(level_curve(history), "total-level", height=130)
    else:
        st.caption("Solve your first exercise to see your progress grow here.")


def level_curve(history: dict[date, DayStats]) -> go.Figure:
    trace = go.Scatter(
        x=list(history),
        y=[stats.total_level for stats in history.values()],
        fill="tozeroy",
        fillcolor=ACCENT_AREA,
        line={"color": ACCENT, "width": 2},
        hovertemplate="%{x|%d %b}: %{y}<extra></extra>",
    )
    return go.Figure(trace).update_layout(
        margin={"t": 5, "b": 5, "l": 0, "r": 0},
        xaxis={"visible": False},
        yaxis={"visible": False},
    )
