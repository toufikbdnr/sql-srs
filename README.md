# SQL-SRS

Practice SQL with spaced repetition: 84 exercises, from joins to window
functions, that come back just before you forget them.

**[Try the online demo](https://sql-srs-tb.streamlit.app)**

![Practice page: question and tables on the left, SQL editor on the right, results below with the differences in color](docs/practice.png)

## How it works

1. Write a query. It runs at once on real tables, and its result is compared with the expected one.
2. Each success raises the level of the exercise and doubles the wait before the next review: 1 day, 2, 4, up to 64.
3. A hint costs one level. The solution sends the exercise back to level 0, for the next day.
4. At level 7, the exercise is mastered.

The dashboard shows what you know by topic, your streak, and the reviews to come.

![Dashboard: key figures, activity calendar, radar chart by topic, levels, past and planned reviews](docs/dashboard.png)

## Run it

You need [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/toufikbdnr/sql-srs.git
cd sql-srs
uv sync
uv run streamlit run streamlit_app.py
```

Your progress is saved in `data/progress.sqlite`, on your machine.

To try the online demo mode, with sample progress kept in memory for each visitor:

```bash
SQL_SRS_DEMO=1 uv run streamlit run streamlit_app.py
```

## Under the hood

| Part | Role |
|---|---|
| `src/sql_srs/review.py` | Spaced repetition rules, as pure functions |
| `src/sql_srs/storage/` | Progress behind one interface: SQLite locally, memory online |
| `src/sql_srs/sql_runner.py` | Runs the queries |
| `src/sql_srs/comparison.py` | Checks the results and locates the differences |
| `src/sql_srs/exercises/` | Loads the exercises and builds the DuckDB database |
| `src/sql_srs/ui/` | Streamlit pages |
| `frontend/` | SQL editor, built with CodeMirror 6 |
| `content/` | Questions, answers and datasets |

Queries run in DuckDB, read-only, without access to files or network, and with
limits on time and memory. This is not a complete sandbox: do not host the app
next to secrets.

## Development

```bash
uv run pytest
uv run ruff check .
```

After a change in `frontend/editor.js`, rebuild the editor:

```bash
cd frontend && npm ci && npm run build
```

Found a bug or a wrong answer? [Open an issue](https://github.com/toufikbdnr/sql-srs/issues).

## Data and licences

The code is under the [MIT licence](LICENSE). It does not cover the datasets and fonts:

| Files | Origin |
|---|---|
| `population_by_department.csv` | Source: Insee, Licence Ouverte 2.0 |
| Every other table | Made up for the exercises |
| `static/fonts/` | Inter and JetBrains Mono, SIL Open Font License 1.1 |

Details are in [content/data](content/data/README.md).
