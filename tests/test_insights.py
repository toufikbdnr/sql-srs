from datetime import date, timedelta

import pytest

from sql_srs.exercises.library import load_exercises
from sql_srs.insights import (
    MAIN_TOPICS,
    TOPICS,
    activity,
    main_topic,
    streak,
    success_rate,
    topic_mastery,
    topics_of,
    upcoming_reviews,
)
from sql_srs.models import DayStats, Exercise, Progress

TODAY = date(2026, 1, 10)


def days_ago(*counts):
    return [TODAY - timedelta(days=n) for n in counts]


def exercise(id_, *themes):
    return Exercise(id_, "", "easy", "", (), themes, "")


def test_every_theme_belongs_to_one_topic():
    used = {theme for e in load_exercises().values() for theme in e.themes}
    grouped = [theme for themes in TOPICS.values() for theme in themes]
    assert sorted(grouped) == sorted(used)


def test_topics_of_an_exercise_are_listed_once():
    assert topics_of(exercise(1, "SUM", "AVG", "CTE")) == ["Aggregates", "CTEs"]


def test_main_topic_is_the_most_advanced_one():
    assert main_topic(exercise(1, "SUM", "ORDER BY", "OVER")) == "Windows"


def test_every_topic_has_a_rank():
    assert set(MAIN_TOPICS) == set(TOPICS)


def test_topic_mastery_averages_levels_and_counts_an_exercise_once():
    exercises = [exercise(1, "SUM", "AVG"), exercise(2, "SUM", "CTE")]
    mastery = topic_mastery(exercises, {1: Progress(5), 2: Progress(2)})
    assert mastery["Aggregates"] == 3.5
    assert mastery["CTEs"] == 2
    assert mastery["Joins"] == 0


@pytest.mark.parametrize(
    "days, expected",
    [([], 0), ([0], 1), ([1], 1), ([2], 0), ([0, 1, 2, 4], 3), ([1, 2], 2)],
)
def test_streak(days, expected):
    assert streak(days_ago(*days), TODAY) == expected


def test_activity_is_a_calendar_of_full_weeks():
    monday, saturday = date(2026, 1, 5), TODAY
    history = {monday: DayStats(3, 3, 1), date(2025, 12, 28): DayStats(1, 1, 0)}
    calendar = activity(history, saturday, weeks=2)
    assert [len(days) for days in calendar] == [2] * 7
    assert calendar[0] == [(date(2025, 12, 29), 0), (monday, 4)]
    assert calendar[5][1] == (saturday, 0)
    assert calendar[6] == [(date(2026, 1, 4), 0), None]


def test_success_rate():
    first, second = days_ago(1, 0)
    history = {first: DayStats(3, 3, 0), second: DayStats(3, 0, 1)}
    assert success_rate(history) == 0.75
    assert success_rate({}) is None


def test_upcoming_reviews_skip_today_and_mastered_exercises():
    tomorrow = TODAY + timedelta(days=1)
    progress = {
        1: Progress(1, due=TODAY),
        2: Progress(1, due=tomorrow),
        3: Progress(7, due=tomorrow),
        4: Progress(),
    }
    assert upcoming_reviews(progress, TODAY, 2) == {
        tomorrow: 1,
        TODAY + timedelta(days=2): 0,
    }
