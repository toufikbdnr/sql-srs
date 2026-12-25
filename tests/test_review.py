from datetime import date, timedelta
from random import Random

import pytest

from sql_srs import review
from sql_srs.models import Progress

TODAY = date(2026, 3, 10)
INTERVALS = (1, 2, 4, 8, 16, 32, 64)


def in_days(days):
    return TODAY + timedelta(days=days)


def draw(progress, count, seed=0):
    return review.draw_exercises(progress, count, TODAY, Random(seed))


def test_draw_picks_the_requested_number_of_new_exercises():
    assert len(set(draw({i: Progress() for i in range(10)}, 5))) == 5


def test_draw_depends_only_on_its_arguments():
    progress = {i: Progress() for i in range(50)}
    assert draw(progress, 5, seed=1) == draw(progress, 5, seed=1)
    assert draw(progress, 5, seed=1) != draw(progress, 5, seed=2)


def test_overdue_then_due_exercises_come_before_new_ones():
    progress = {
        1: Progress(),
        2: Progress(level=2, due=TODAY),
        3: Progress(level=1, due=in_days(-3)),
    }
    assert draw(progress, 3) == (3, 2, 1)


def test_every_due_exercise_is_drawn_even_above_the_limit():
    progress = {i: Progress(level=1, due=TODAY) for i in range(8)}
    assert len(draw(progress, 5)) == 8


def test_exercises_planned_later_or_mastered_are_not_drawn():
    progress = {
        1: Progress(level=2, due=in_days(1)),
        2: Progress(level=7, due=TODAY),
        3: Progress(level=0, due=in_days(1)),
    }
    assert draw(progress, 5) == ()


@pytest.mark.parametrize("level, delay", enumerate(INTERVALS))
def test_success_raises_the_level_and_spaces_reviews(level, delay):
    progress = review.succeed(Progress(level, reviews=3), INTERVALS, TODAY)
    assert progress == Progress(level + 1, 4, TODAY, in_days(delay))


def test_success_at_the_last_level_keeps_it():
    assert review.succeed(Progress(7), INTERVALS, TODAY).level == 7


def test_failure_restarts_from_zero_with_a_review_tomorrow():
    progress = review.fail(Progress(5, reviews=3), TODAY)
    assert progress == Progress(0, 4, TODAY, in_days(1))


@pytest.mark.parametrize("level, expected", [(3, 2), (0, 0)])
def test_hint_costs_one_level(level, expected):
    assert review.take_hint(Progress(level)).level == expected


def test_choosing_a_lower_level_shortens_the_delay():
    progress = Progress(4, 1, TODAY, in_days(8))
    lowered = review.choose_level(progress, 1, INTERVALS, TODAY)
    assert lowered == Progress(1, 1, TODAY, in_days(2))
