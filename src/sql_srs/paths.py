"""Location of the files used by the app."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONTENT = ROOT / "content"
ANSWERS = CONTENT / "answers"
DATASETS = CONTENT / "data"
GENERATED = ROOT / "data"
PROGRESS_DB = GENERATED / "progress.sqlite"
