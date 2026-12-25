import { basicSetup } from "codemirror";
import { autocompletion, closeCompletion } from "@codemirror/autocomplete";
import { SQLDialect, sql } from "@codemirror/lang-sql";
import { HighlightStyle, syntaxHighlighting } from "@codemirror/language";
import { Compartment, Prec } from "@codemirror/state";
import { EditorView, keymap } from "@codemirror/view";
import { tags } from "@lezer/highlight";

// Only what a learner needs from DuckDB, to keep the completion short.
const DuckDB = SQLDialect.define({
  keywords:
    "all and as asc between by case cast cross cube current desc distinct else end except " +
    "exists false filter first following from full group grouping having if ilike in inner " +
    "intersect is join last lateral left like limit natural not null nulls offset on or " +
    "order outer over partition preceding qualify range recursive right rollup row rows " +
    "select sets then true unbounded union using values when where window with",
  types:
    "bigint boolean date decimal double float integer interval smallint text time timestamp varchar",
  builtin:
    "abs avg ceil coalesce concat count date_diff date_part date_trunc dense_rank first_value " +
    "floor greatest lag last_value lead least length lower max mean median min mode nth_value " +
    "ntile nullif percent_rank rank replace round row_number stddev strftime string_agg substr " +
    "sum trim try_cast upper",
  doubleDollarQuotedStrings: true,
});

const theme = EditorView.theme({
  "&": {
    color: "var(--st-text-color)",
    backgroundColor: "var(--st-background-color)",
    border: "1px solid var(--st-border-color)",
    borderRadius: "var(--st-base-radius)",
    fontSize: "0.95rem",
  },
  "&.cm-focused": { outline: "none", borderColor: "var(--st-primary-color)" },
  ".cm-scroller": {
    fontFamily: "var(--st-code-font)",
    fontVariantLigatures: "none", // show ">=" as it is typed
    height: "22rem",
    overflow: "auto",
  },
  ".cm-content": { caretColor: "var(--st-text-color)" },
  ".cm-cursor": { borderLeftColor: "var(--st-text-color)" },
  ".cm-gutters": {
    color: "var(--st-text-color)",
    backgroundColor: "transparent",
    border: "none",
    opacity: "0.5",
  },
  ".cm-activeLine, .cm-activeLineGutter": { backgroundColor: "transparent" },
  "&.cm-focused > .cm-scroller > .cm-selectionLayer .cm-selectionBackground, .cm-selectionBackground":
    { backgroundColor: "var(--st-primary-color)", opacity: "0.3" },
  ".cm-tooltip": {
    color: "var(--st-text-color)",
    backgroundColor: "var(--st-background-color)",
    border: "1px solid var(--st-border-color)",
  },
  ".cm-tooltip.cm-tooltip-autocomplete > ul": { fontFamily: "var(--st-code-font)" },
  ".cm-tooltip-autocomplete ul li[aria-selected]": {
    color: "#1c0f04",
    background: "var(--st-primary-color)",
  },
});

const colors = HighlightStyle.define([
  { tag: tags.keyword, color: "var(--st-orange-text-color)", fontWeight: "600" },
  { tag: [tags.string, tags.special(tags.string)], color: "var(--st-green-text-color)" },
  { tag: [tags.number, tags.bool, tags.null], color: "var(--st-blue-text-color)" },
  { tag: [tags.typeName, tags.standard(tags.name)], color: "var(--st-violet-text-color)" },
  { tag: tags.comment, color: "var(--st-gray-text-color)", fontStyle: "italic" },
]);

// One editor per component on the page, kept between two Streamlit reruns.
const instances = new WeakMap();

function language(schema) {
  return sql({ dialect: DuckDB, schema, upperCaseKeywords: true });
}

function create(parentElement, data) {
  const instance = { schema: JSON.stringify(data.schema), language: new Compartment() };
  const run = () => {
    closeCompletion(instance.view);
    instance.status.textContent = "Running…";
    instance.send("run", { query: instance.view.state.doc.toString() });
    return true;
  };
  instance.view = new EditorView({
    doc: data.query,
    parent: parentElement.querySelector(".editor"),
    root: parentElement instanceof ShadowRoot ? parentElement : document,
    extensions: [
      Prec.highest(keymap.of([{ key: "Mod-Enter", run }])),
      basicSetup,
      autocompletion({ icons: false }),
      instance.language.of(language(data.schema)),
      syntaxHighlighting(colors),
      theme,
      EditorView.lineWrapping,
      EditorView.contentAttributes.of({ "aria-label": "SQL query" }),
    ],
  });
  instance.status = parentElement.querySelector(".status");
  const button = parentElement.querySelector("button");
  button.addEventListener("click", run);
  const mac = /Mac|iPhone|iPad/.test(navigator.platform);
  parentElement.querySelector(".shortcut").innerHTML =
    `Press <kbd>${mac ? "⌘" : "Ctrl"}</kbd> <kbd>Enter</kbd> to run`;
  return instance;
}

export default function ({ parentElement, data, setTriggerValue }) {
  let instance = instances.get(parentElement);
  if (!instance) {
    instance = create(parentElement, data);
    instances.set(parentElement, instance);
  }
  instance.send = setTriggerValue;
  // `data.runs` changes at every run, so "Running…" is always replaced.
  instance.status.textContent = data.status;

  const schema = JSON.stringify(data.schema);
  if (schema !== instance.schema) {
    instance.schema = schema;
    instance.view.dispatch({
      effects: instance.language.reconfigure(language(data.schema)),
    });
  }

  return () => {
    instance.view.destroy();
    instances.delete(parentElement);
  };
}
