"""Build the DuckDB file holding the tables of the exercises."""

import hashlib
import os
import tempfile
from pathlib import Path
from random import Random

import duckdb
from numpy.random import RandomState

from sql_srs import paths
from sql_srs.exercises import tables_1, tables_2, tables_3, tables_4, tables_5

SEED = 0


def get_database() -> Path:
    """Return the database, built again whenever its sources change."""
    path = paths.GENERATED / f"exercises-{_sources_digest()}.duckdb"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as folder:
            new = Path(folder) / path.name
            build_database(new)
            os.replace(new, path)
    return path


def build_database(path: Path) -> None:
    """Create every table. The fixed seed gives the same data everywhere."""
    rng = Random(SEED)
    np_rng = RandomState(SEED)
    with duckdb.connect(str(path)) as con:
        tables_1.add_tables(con, rng, np_rng)
        tables_2.add_tables(con, rng)
        tables_3.add_tables(con)
        tables_4.add_tables(con)
        tables_5.add_tables(con, rng, np_rng)


def _sources_digest() -> str:
    digest = hashlib.sha256(duckdb.__version__.encode())
    code = Path(__file__).parent.glob("*.py")
    for source in sorted([*code, *paths.DATASETS.iterdir()]):
        digest.update(source.read_bytes())
    return digest.hexdigest()[:12]
