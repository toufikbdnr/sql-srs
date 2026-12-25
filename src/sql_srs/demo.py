"""Sample progress, so that a visitor of the online demo sees a lived-in app."""

from collections.abc import Iterable
from datetime import date, timedelta
from random import Random

from sql_srs.storage import MemoryStore
from sql_srs.trainer import Trainer

DAYS = 90
SUCCESS_RATE = 0.9
DAYS_OFF = {17, 18, 31, 45}


def build_demo_store(exercise_ids: Iterable[int], today: date) -> MemoryStore:
    """Play the past days with the real review rules. Today is left to do."""
    exercise_ids = tuple(exercise_ids)
    store = MemoryStore()
    rng = Random(0)
    for days_ago in range(DAYS, 0, -1):
        if days_ago in DAYS_OFF:
            continue
        trainer = Trainer(store, exercise_ids, today - timedelta(days=days_ago), rng)
        for exercise_id in trainer.plan().exercise_ids:
            if rng.random() < SUCCESS_RATE:
                trainer.succeed(exercise_id)
            else:
                trainer.fail(exercise_id)
    return store
