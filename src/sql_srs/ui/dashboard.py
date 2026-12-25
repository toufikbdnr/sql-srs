from collections import Counter
from datetime import date, timedelta

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from sql_srs import insights
from sql_srs.models import DayStats, Progress
from sql_srs.review import LAST_LEVEL
from sql_srs.ui.charts import (
    ACCENT,
    ACCENT_AREA,
    ACTIVITY,
    CHART_HEIGHT,
    FAILED,
    GRID,
    SOLVED,
    SURFACE,
    show_chart,
)
from sql_srs.ui.layout import ICONS, card, empty_state, page_title
from sql_srs.ui.state import get_exercises, get_trainer

DAYS_AHEAD = 14
DAYS_BEFORE = 30
WEEKS_OF_ACTIVITY = 53


def dashboard() -> None:
    page_title("Dashboard", "What you know, and what comes next.", ICONS["dashboard"])
    trainer = get_trainer()
    progress = trainer.progress()
    history = trainer.store.load_history()
    show_figures(progress, history, len(trainer.plan().remaining), trainer.today)

    if not history:
        empty_state(
            ":material/monitoring:",
            "No review yet",
            "Your activity, your levels and your mastery by topic will show up here "
            "after your first exercise.",
            {"practice": "Start the first review", "exercises": "Browse the exercises"},
        )
        return

    with card("activity"):
        show_activity(history, trainer.today)

    radar, levels = st.columns(2, gap="medium")
    with radar, card("radar"):
        st.subheader("Mastery by topic", anchor=False)
        show_chart(mastery_radar(progress), "mastery")
    with levels, card("levels", height="stretch"):
        st.subheader("Exercises by level", anchor=False)
        show_chart(level_bars(progress), "levels")

    past, future = st.columns(2, gap="medium")
    with past, card("past", height="stretch"):
        st.subheader(f"Reviews in the last {DAYS_BEFORE} days", anchor=False)
        show_chart(history_bars(history, trainer.today), "history")
    with future, card("future", height="stretch"):
        st.subheader(f"Reviews planned in the next {DAYS_AHEAD} days", anchor=False)
        if any(insights.upcoming_reviews(progress, trainer.today, DAYS_AHEAD).values()):
            show_chart(upcoming_bars(progress, trainer.today), "upcoming")
        else:
            st.caption("Nothing planned yet. Solve an exercise to schedule its review.")

    with card("themes"):
        st.subheader("Every theme", anchor=False)
        show_themes(progress)


def show_figures(
    progress: dict[int, Progress],
    history: dict[date, DayStats],
    due: int,
    today: date,
) -> None:
    rate = insights.success_rate(history)
    started = sum(p.reviews > 0 for p in progress.values())
    mastered = sum(p.level == LAST_LEVEL for p in progress.values())
    figures = {
        "Due today": due,
        "Day streak": insights.streak(history, today),
        "Started": f"{started} / {len(progress)}",
        "Mastered": mastered,
        "Success rate": "–" if rate is None else f"{rate:.0%}",
    }
    for column, (label, value) in zip(st.columns(len(figures)), figures.items()):
        with column, card(f"figure-{label}"):
            st.metric(label, value)


def show_activity(history: dict[date, DayStats], today: date) -> None:
    calendar = insights.activity(history, today, WEEKS_OF_ACTIVITY)
    total = sum(day[1] for days in calendar for day in days if day)
    title, legend = st.columns([3, 1], vertical_alignment="center")
    title.subheader(f"{total} reviews in the last year", anchor=False)
    squares = "".join(
        f'<span style="width:12px;height:12px;border-radius:3px;background:{color}">'
        "</span>"
        for color in ACTIVITY
    )
    legend.html(
        '<div style="display:flex;gap:4px;align-items:center;justify-content:flex-end;'
        f'font-size:0.8rem;opacity:0.8">Less {squares} More</div>'
    )
    show_chart(activity_calendar(calendar), "activity", height=190)


def activity_calendar(calendar: list[list[tuple[date, int] | None]]) -> go.Figure:
    """One square per day, one column per week."""
    mondays = [day[0] for day in calendar[0] if day]
    steps = len(ACTIVITY)
    trace = go.Heatmap(
        z=[
            [activity_step(day[1]) if day else None for day in days]
            for days in calendar
        ],
        text=[
            [f"{day[0]:%a %d %b %Y}: {day[1]} reviews" if day else "" for day in days]
            for days in calendar
        ],
        hovertemplate="%{text}<extra></extra>",
        hoverongaps=False,
        colorscale=[
            [bound / steps, color]
            for step, color in enumerate(ACTIVITY)
            for bound in (step, step + 1)
        ],
        zmin=-0.5,
        zmax=steps - 0.5,
        xgap=4,
        ygap=4,
        showscale=False,
    )
    months = [
        week
        for week, monday in enumerate(mondays)
        if monday.day <= 7 and week < len(mondays) - 1
    ]
    return go.Figure(trace).update_layout(
        margin={"t": 0, "b": 20, "l": 34, "r": 0},
        xaxis={
            "tickvals": months,
            "ticktext": [f"{mondays[week]:%b}" for week in months],
            "showgrid": False,
            "zeroline": False,
        },
        yaxis={
            "tickvals": [0, 2, 4],
            "ticktext": ["Mon", "Wed", "Fri"],
            "autorange": "reversed",
            "showgrid": False,
            "zeroline": False,
        },
    )


def activity_step(reviews: int) -> int:
    """Return the color step: 0, 1 to 3, 4 to 6, 7 to 9, 10 or more reviews."""
    return min((reviews + 2) // 3, len(ACTIVITY) - 1)


def mastery_radar(progress: dict[int, Progress]) -> go.Figure:
    mastery = insights.topic_mastery(get_exercises().values(), progress)
    topics, levels = list(mastery), list(mastery.values())
    trace = go.Scatterpolar(
        theta=[*topics, topics[0]],
        r=[*levels, levels[0]],
        fill="toself",
        fillcolor=ACCENT_AREA,
        line={"color": ACCENT, "width": 2},
        mode="lines+markers",
        marker={"size": 8},
        hovertemplate="%{theta}: level %{r:.1f}<extra></extra>",
    )
    return go.Figure(trace).update_layout(
        margin={"t": 30, "b": 30, "l": 70, "r": 70},
        polar={
            "bgcolor": "rgba(0, 0, 0, 0)",
            "radialaxis": {
                "range": [0, LAST_LEVEL],
                "tickvals": [1, 3, 5, 7],
                "tickangle": 74,
                "gridcolor": GRID,
                "angle": 74,
                "showline": False,
            },
            "angularaxis": {"rotation": 90, "gridcolor": GRID, "linecolor": GRID},
        },
    )


def level_bars(progress: dict[int, Progress]) -> go.Figure:
    counts = Counter(p.level for p in progress.values())
    levels = list(range(LAST_LEVEL + 1))
    values = [counts[level] for level in levels]
    return bars(
        go.Bar(
            x=levels,
            y=values,
            text=[value or "" for value in values],
            textposition="outside",
            cliponaxis=False,
            marker_color=ACCENT,
            hovertemplate="Level %{x}: %{y} exercises<extra></extra>",
        )
    ).update_layout(xaxis={"title": "Level", "dtick": 1})


def history_bars(history: dict[date, DayStats], today: date) -> go.Figure:
    days = [today - timedelta(days=n) for n in reversed(range(DAYS_BEFORE))]
    empty = DayStats(0, 0, 0)
    solved = [history.get(day, empty).done for day in days]
    failed = [history.get(day, empty).failed for day in days]
    figure = bars(
        go.Bar(x=days, y=solved, name="Solved", marker_color=SOLVED),
        go.Bar(x=days, y=failed, name="Solution asked", marker_color=FAILED),
    )
    return figure.update_layout(
        barmode="stack",
        legend={"orientation": "h", "y": 1.15, "traceorder": "normal"},
        hovermode="x unified",
    )


def upcoming_bars(progress: dict[int, Progress], today: date) -> go.Figure:
    upcoming = insights.upcoming_reviews(progress, today, DAYS_AHEAD)
    return bars(
        go.Bar(
            x=list(upcoming),
            y=list(upcoming.values()),
            marker_color=ACCENT,
            hovertemplate="%{x|%d %b}: %{y} reviews<extra></extra>",
        )
    )


def bars(*traces: go.Bar) -> go.Figure:
    return (
        go.Figure(traces)
        .update_traces(marker_line={"color": SURFACE, "width": 2})
        .update_layout(
            margin={"t": 30, "b": 10, "l": 10, "r": 10},
            bargap=0.35,
            barcornerradius=4,
            yaxis={
                "gridcolor": GRID,
                "tickformat": "d",
                # Keep whole numbers on the axis when there are few reviews.
                "autorangeoptions": {"include": [0, 5]},
            },
        )
    )


def show_themes(progress: dict[int, Progress]) -> None:
    exercises = get_exercises().values()
    counts = Counter(theme for exercise in exercises for theme in exercise.themes)
    st.dataframe(
        pd.DataFrame(
            {
                "Topic": topic,
                "Theme": theme,
                "Exercises": counts[theme],
                "Average level": insights.average_level(exercises, progress, {theme}),
            }
            for topic, themes in insights.TOPICS.items()
            for theme in sorted(themes)
        ),
        height=CHART_HEIGHT,
        hide_index=True,
        column_config={
            "Average level": st.column_config.ProgressColumn(
                min_value=0, max_value=LAST_LEVEL, format="%.1f"
            )
        },
    )
