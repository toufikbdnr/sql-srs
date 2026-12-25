from datetime import date

from sql_srs.demo import build_demo_store
from sql_srs.trainer import Trainer

TODAY = date(2026, 1, 10)
IDS = range(1, 85)


def test_demo_leaves_the_review_of_today_to_do():
    store = build_demo_store(IDS, TODAY)
    assert TODAY not in store.load_history()
    assert Trainer(store, IDS, TODAY).plan().remaining


def test_demo_shows_varied_progress():
    progress = build_demo_store(IDS, TODAY).load_progress()
    assert len({p.level for p in progress.values()}) >= 5


def test_visitors_do_not_share_their_progress():
    first, second = (build_demo_store(IDS, TODAY) for _ in range(2))
    before = second.load_progress()
    trainer = Trainer(first, IDS, TODAY)
    trainer.fail(trainer.plan().remaining[0])
    assert second.load_progress() == before
