"""The made-up datasets must match the script that writes them."""

import runpy

import pytest

from sql_srs.paths import DATASETS, ROOT

SCRIPT = runpy.run_path(str(ROOT / "scripts" / "make_datasets.py"))


@pytest.mark.parametrize("name", SCRIPT["MAKERS"])
def test_file_comes_from_the_script(name):
    assert (DATASETS / name).read_text() == SCRIPT["make_csv"](name)
