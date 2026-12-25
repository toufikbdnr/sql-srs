import pytest

from sql_srs import paths
from sql_srs.exercises.database import build_database


@pytest.fixture(scope="session")
def exercise_database(tmp_path_factory):
    path = tmp_path_factory.mktemp("exercises") / "exercises.duckdb"
    build_database(path)
    return path


@pytest.fixture(scope="session")
def shared_folder(tmp_path_factory):
    return tmp_path_factory.mktemp("generated")


@pytest.fixture
def generated_folder(shared_folder, tmp_path, monkeypatch):
    """Keep the tests away from the real data folder."""
    monkeypatch.setattr(paths, "GENERATED", shared_folder)
    monkeypatch.setattr(paths, "PROGRESS_DB", tmp_path / "progress.sqlite")
    return tmp_path
