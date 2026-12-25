"""SQL editor: a CodeMirror component, built from the frontend folder."""

from collections.abc import Callable, Mapping
from pathlib import Path

import streamlit as st

HTML = """
<div class="editor"></div>
<div class="bar">
  <span class="status" role="status"></span>
  <span class="shortcut"></span>
  <button type="button">Run</button>
</div>
"""

CSS = """
.bar { display: flex; align-items: center; gap: 0.75rem; margin-top: 0.75rem; }
button {
  padding: 0.45rem 1.5rem;
  color: #1c0f04;
  background: var(--st-primary-color);
  border: none;
  border-radius: var(--st-button-radius);
  font: 600 1rem var(--st-font);
  cursor: pointer;
}
button:hover { filter: brightness(1.1); }
button:focus-visible { outline: 2px solid var(--st-text-color); outline-offset: 2px; }

.status { flex: 1; font-variant-numeric: tabular-nums; }
kbd {
  padding: 0.1rem 0.4rem;
  border: 1px solid var(--st-border-color);
  border-radius: 0.3rem;
  font: inherit;
}
.shortcut, .status { font: 0.85rem var(--st-font); color: var(--st-text-color); opacity: 0.7; }
"""

BUNDLE = Path(__file__).parent / "editor.bundle.js"


def sql_editor(
    key: str,
    query: str,
    schema: Mapping[str, list[str]],
    on_run: Callable[[str], None],
    status: str = "",
    runs: int = 0,
) -> None:
    """Show the editor, and call `on_run` with the query each time it is run.

    `schema` maps each table to its columns, for the completion.
    `status` describes the last run, and `runs` counts them.
    """

    def handle_run() -> None:
        submitted = st.session_state[key].run
        if submitted:
            on_run(submitted["query"])

    component = st.components.v2.component(
        "sql_editor", html=HTML, css=CSS, js=BUNDLE.read_text()
    )
    component(
        key=key,
        data={
            "query": query,
            "schema": dict(schema),
            "status": status,
            "runs": runs,
        },
        on_run_change=handle_run,
    )
